"""Les skredrelaterte trafikkmeldinger fra Statens vegvesens DATEX II v3.1."""
import base64
import datetime as dt
import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

URL = "https://datex-server-get-v3-1.atlas.vegvesen.no/datexapi/GetSituation/pullsnapshotdata"
TRAFFIC_URL = "https://www.vegvesen.no/trafikk/"
MUNICIPALITY_URL = "https://ws.geonorge.no/kommuneinfo/v1/punkt"
MAX_XML = 32 * 1024 * 1024
SLIDE_CODES = {
    "avalanches": "Snøskred", "rockfalls": "Steinsprang",
    "landslips": "Ukjent skredtype", "mudSlide": "Ukjent skredtype", "fallingIce": "Isskred",
}
SLIDE_WORDS = {
    "Snøskred": r"snøskred|snøras",
    "Steinsprang": r"steinsprang",
    "Steinskred": r"steinskred|steinras",
    "Jordskred": r"jordskred|jordras",
    "Flomskred": r"flomskred|flaumskred",
    "Isskred": r"isskred|isras|isnedfall",
    "Sørpeskred": r"sørpeskred",
    "Fjellskred": r"fjellskred|fjellras",
    "Leirskred": r"leirskred|kvikkleireskred",
    "Utglidning": r"utglidning|utrasing",
}
ROAD_NUMBER = re.compile(r"\b(?:fv\.?|rv\.?|ev\.?|e)\s*\d+[a-z]?\b", re.I)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get_snapshot(username, password):
    credentials = base64.b64encode(f"{username}:{password}".encode()).decode("ascii")
    request = urllib.request.Request(URL, headers={
        "Authorization": f"Basic {credentials}",
        "Accept": "application/xml",
        "User-Agent": "Skredmonitor/0.6",
    })
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=15) as response:
        xml = response.read(MAX_XML + 1)
    if len(xml) > MAX_XML:
        raise ValueError("DATEX-snapshot overskred størrelsesgrensen")
    return xml


def find_municipality(read, coords):
    lat, lon = coords
    url = MUNICIPALITY_URL + "?" + urllib.parse.urlencode({"nord": lat, "ost": lon, "koordsys": 4258})
    try:
        value = json.loads(read(url))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return {}
        raise
    if not isinstance(value, dict):
        raise ValueError("Uventet svar fra Kommuneinfo")
    return value


def text(node, *names):
    for name in names:
        value = node.findtext(".//" + name)
        if value and value.strip():
            return value.strip()
    return None


def parse_time(value):
    if not value:
        return None
    try:
        when = dt.datetime.fromisoformat(value)
        return when.astimezone(dt.timezone.utc) if when.tzinfo is not None else None
    except ValueError:
        return None


def coordinate(lat, lon):
    if math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180:
        return [lat,lon]
    return None


def geometry(node):
    lines = []
    for line in node.findall(".//gmlLineString"):
        srs = (line.get("srsName") or text(line, "srsName") or "").upper()
        dimension = line.get("srsDimension") or text(line, "srsDimension") or "2"
        lon_first = srs.endswith("CRS84")
        if dimension not in ("2", "3") or not (lon_first or re.search(r"EPSG[^\d]*(?:0/)?(?:4326|4258)$", srs)):
            continue
        try:
            numbers = [float(value) for value in (text(line,"posList") or "").split()]
        except ValueError:
            continue
        step = int(dimension)
        if len(numbers) < 2 * step or len(numbers) % step:
            continue
        points = []
        for index in range(0,len(numbers),step):
            first, second = numbers[index:index+2]
            points.append(coordinate(second, first) if lon_first else coordinate(first, second))
        if all(points):
            lines.append(points)
    point = node.find(".//coordinatesForDisplay")
    if point is None:
        point = node.find(".//pointCoordinates")
    try:
        position = coordinate(float(text(point,"latitude")), float(text(point,"longitude"))) if point is not None else None
    except (TypeError, ValueError):
        position = None
    return position, lines


def classify(record, description):
    record_type = record.get("{http://www.w3.org/2001/XMLSchema-instance}type", "").split(":")[-1]
    if record_type in ("MaintenanceWorks", "ConstructionWorks"):
        return None
    code = text(record,"environmentalObstructionType", "obstructionType")
    for kind, pattern in SLIDE_WORDS.items():
        if re.search(rf"\b(?:{pattern})(?:et|a|ene|er|ar)?\b", description, re.I):
            return kind, code
    if code in SLIDE_CODES:
        return SLIDE_CODES[code], code
    if re.search(r"\b(?:skredfare|rasfare|fare for (?:ras|skred)|(?:ras|skred)(?:et)?\s+(?:på|i|over))\b", description, re.I):
        return "Ukjent skredtype", code
    return None


def parse_snapshot(xml, locate, now):
    if b"<!DOCTYPE" in xml.upper():
        raise ValueError("Uventet dokumenttype i DATEX")
    root = ET.fromstring(xml)
    for node in root.iter():
        node.tag = node.tag.rsplit("}",1)[-1]
    type_attribute = "{http://www.w3.org/2001/XMLSchema-instance}type"
    publication = next((node for node in root.iter() if
        node.tag == "SituationPublication" or node.get(type_attribute, "").split(":")[-1] == "SituationPublication"
    ), None)
    if publication is None:
        raise ValueError("DATEX-svaret var ikke en SituationPublication")
    cached_places = {}
    results = {}
    latest = {}
    for situation in publication.findall(".//situation"):
        for record in situation.findall("situationRecord"):
            record_id = record.get("id")
            if not record_id:
                continue
            version_time = parse_time(text(record,"situationRecordVersionTime"))
            version = record.get("version","")
            rank = (version_time or dt.datetime.min.replace(tzinfo=dt.timezone.utc), int(version) if version.isdecimal() else 0)
            if record_id not in latest or rank >= latest[record_id][0]:
                latest[record_id] = (rank, situation.get("id"), record)
    for record_id, (_, situation_id, record) in latest.items():
        valid_from = text(record,"overallStartTime")
        valid_to = text(record,"overallEndTime")
        end = parse_time(valid_to)
        confidentiality = text(record,"confidentialityOverride")
        if (confidentiality not in (None,"noRestriction")
                or text(record,"validityStatus") == "suspended" or (end and end <= now)):
            continue
        messages = []
        for comment in record.findall(".//generalPublicComment"):
            for value in comment.findall(".//value"):
                content = (value.text or "").strip()
                lang = value.get("lang") or value.get("{http://www.w3.org/XML/1998/namespace}lang") or "no"
                if content and lang.lower() in ("no","nb","nn","nb-no","nn-no","no-no"):
                    messages.append(content)
        description = " — ".join(dict.fromkeys(messages))
        category = classify(record,description)
        if not category:
            continue
        kind, code = category
        position, lines = geometry(record)
        municipal = text(record,"municipalityNumber", "municipalityCode")
        municipality_name = text(record,"municipalityName")
        county = text(record,"countyNumber", "countyCode")
        for named_area in record.findall(".//namedArea"):
            if (text(named_area,"namedAreaType") in ("ruralCounty","order1AdministrativeArea")
                    and text(named_area,"value") == "Vestland"):
                county = "46"
        if municipal and not re.fullmatch(r"\d{4}",municipal):
            municipal = None
        if municipal and not municipal.startswith("46"):
            continue
        if not municipal:
            candidates = [position] if position else []
            for line in lines:
                candidates.extend((line[0],line[len(line)//2],line[-1]))
            for coords in candidates:
                lat, lon = coords
                if not (59.4 <= lat <= 62.5 and 4 <= lon <= 8.5):
                    continue
                key = tuple(coords)
                if key not in cached_places:
                    if len(cached_places) >= 48:
                        raise ValueError("For mange geografiske oppslag i DATEX-snapshotet")
                    cached_places[key] = locate(coords)
                place = cached_places[key]
                if place.get("fylkesnummer") == "46":
                    municipal = place.get("kommunenummer")
                    municipality_name = place.get("kommunenavn")
                    county = "46"
                    break
        if not (municipal or county in ("46", "Vestland")):
            continue
        roads = [node.text.strip() for node in record.findall(".//roadNumber") if node.text and node.text.strip()]
        if not roads:
            roads = [re.sub(r"[ .]", "", match.group().upper()) for match in ROAD_NUMBER.finditer(description)]
        version_time = text(record,"situationRecordVersionTime")
        created = text(record,"situationRecordCreationTime")
        region = "sf" if municipal == "4602" or (municipal and "4635" <= municipal <= "4651") else "ho"
        address = text(record,"urlLinkAddress")
        source_url = address if re.match(r"https://(?:www\.)?vegvesen\.no(?:/|$)", address or "") else TRAFFIC_URL
        road_name = text(record,"roadName", "locationDescription") or text(record,"roadName/value", "locationDescription/value")
        event = {
            "id": f"datex-{record_id}", "situation_id": situation_id,
            "record_id": record_id, "version": record.get("version"),
            "source": "Statens vegvesen", "url": source_url,
            "title": description or f"{kind} – vegmelding",
            "slide_type": kind, "obstruction_code": code,
            "road_numbers": list(dict.fromkeys(roads)),
            "road_name": road_name,
            "municipality": municipality_name, "municipality_id": municipal,
            "regions": [region] if municipal else ["annet"],
            "position": position, "lines": lines,
            "valid_from": valid_from, "valid_to": valid_to,
            "created": created, "version_time": version_time,
            "traffic_status": text(record,"roadOrCarriagewayOrLaneManagementType", "trafficStatus"),
        }
        results[record_id] = event
    return sorted(results.values(), key=lambda item: item["id"])
