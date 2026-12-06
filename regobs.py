"""Les skredregistreringer fra Regobs v5 uten å publisere til tjenesten."""
import datetime as dt
import json
import re
from urllib.request import Request

from linkage import road_numbers

SEARCH = "https://api.regobs.no/v5/Search"
PAGE_SIZE = 100
MAX_PAGES = 10
LANDSLIDE_TYPES = {
    1: "Utglidning", 2: "Jordskred", 4: "Flomskred", 6: "Steinsprang",
    8: "Leirskred", 10: "Leirskred", 11: "Steinskred", 12: "Isskred", 13: "Fjellskred",
}

ROAD_HIT = re.compile(
    r"\b(?:traff|treffer|treft|truffet|gikk over|gjekk over|nådde)\s+(?:helt\s+)?(?:[a-zæøå]+\s+)?"
    r"(?:veg(?:en)?|vei(?:en)?|kjørebanen|køyrebana|(?:e|fv|rv)\s*\d+)\b"
    r"|\b(?:stein(?:ar|er)?|is|skredmass(?:er|ar)|ras|skred)\s+(?:ligger\s+|låg\s+)?"
    r"(?:i (?:vegbanen|veibanen|køyrebana)|på (?:vegen|veien|(?:e|fv|rv)\s*\d+))\b"
    r"|\bblokkert veglengde\s*:\s*(?:&lt;|<)?\s*[1-9]\d*", re.I,
)
ROAD_MISS = re.compile(
    r"\b(?:traff|treffer|nådde)\s+(?:ikkje|ikke|aldri)\s+(?:vegen|veien|(?:e|fv|rv)\s*\d+)\b"
    r"|\b(?:stoppet|stoppa|stanser|stansa)\s+(?:like\s+)?(?:før|ovenfor|ovanfor)\s+(?:vegen|veien)\b", re.I,
)
ROAD_UNCERTAINTY = re.compile(r"\b(?:ikke|ikkje|aldri|ingen|uten|utan|kunne|ville|kan|risiko|fare for)\b", re.I)


def road_impact(text):
    """Klassifiser eksplisitte beskrivelser. Stenging alene gir ukjent treff."""
    missing = bool(ROAD_MISS.search(text))
    # Fjern uttrykkelige avkreftelser før treff sjekkes. Andre negasjoner
    # gjør positive treff usikre, for eksempel «ikkje stein på vegen».
    remaining = ROAD_MISS.sub("", text)
    hit = bool(ROAD_HIT.search(remaining))
    if (hit and ROAD_UNCERTAINTY.search(remaining)) or hit == missing:
        return None
    return hit


def coordinates(lat, lon):
    if (isinstance(lat, (float, int)) and isinstance(lon, (float, int))
            and -90 <= lat <= 90 and -180 <= lon <= 180 and lat != 0 and lon != 0):
        return [lat, lon]
    return None


def normalize(row):
    location = row.get("ObsLocation") or {}
    municipal = str(location.get("MunicipalNo") or "")
    if not re.fullmatch(r"46\d\d", municipal):
        return None
    landslide = row.get("LandSlideObs")
    snow = row.get("AvalancheObs")
    if not (landslide or snow) or not isinstance(row.get("RegId"), int):
        return None
    event = landslide or snow
    if landslide:
        slide_type = LANDSLIDE_TYPES.get(event.get("LandSlideTID"), "Ukjent skredtype")
    else:
        slide_type = "Sørpeskred" if event.get("AvalancheTID") == 30 else "Snøskred"
    impact = event.get("ActivityInfluencedTID") or (row.get("Incident") or {}).get("ActivityInfluencedTID")
    road_hit = road_impact(event.get("Comment") or "")
    observed = row.get("DtObsTime")
    event_time = event.get("DtLandSlideTime") if landslide else event.get("DtAvalancheTime")
    return {
        "id": f"regobs-{row['RegId']}",
        "source": "Regobs",
        "url": f"https://www.regobs.no/registration/{row['RegId']}",
        "observer": (row.get("Observer") or {}).get("NickName") if not row.get("Anonymous") else None,
        "title": event.get("LandSlideName") or event.get("AvalancheName") or slide_type,
        "slide_type": slide_type,
        "road_hit": road_hit,
        "road_numbers": road_numbers(event.get("Comment") or ""),
        "road_affected": impact in (120, 220),
        "event_time": event_time,
        "earliest_event_time": event.get("DtEarliestAvalancheTime"),
        "event_end": event.get("DtLandSlideTimeEnd"),
        "observed": observed,
        "municipality": location.get("MunicipalName"),
        "municipality_id": municipal,
        "regions": ["sf" if municipal == "4602" or 4635 <= int(municipal) <= 4651 else "ho"],
        "start": coordinates(event.get("StartLat"), event.get("StartLong")),
        "stop": coordinates(event.get("StopLat"), event.get("StopLong")),
        "observation_position": coordinates(location.get("Latitude"), location.get("Longitude")),
    }


def fetch(read, now, days):
    query = {
        "Counties": ["46"],
        "FromDtObsTime": (now - dt.timedelta(days=days)).isoformat(timespec="seconds"),
        "ToDtObsTime": now.isoformat(timespec="seconds"),
        "LangKey": 1, "OrderBy": "DtObsTime", "NumberOfRecords": PAGE_SIZE,
    }
    events = {}
    for hazard, registration_type in ((10, 26), (20, 71)):
        query["SelectedGeoHazards"] = [hazard]
        query["SelectedRegistrationTypes"] = [{"Id": registration_type}]
        for page in range(MAX_PAGES):
            query["Offset"] = page * PAGE_SIZE
            request = Request(SEARCH, json.dumps(query).encode(), {
                "Content-Type": "application/json", "Accept": "application/json",
                "User-Agent": "Skredmonitor/0.5",
            })
            rows = json.loads(read(request))
            if not isinstance(rows, list):
                raise ValueError("Regobs returnerte ikke en liste")
            for row in rows:
                event = normalize(row)
                if event:
                    events[event["id"]] = event
            if len(rows) < PAGE_SIZE:
                break
        else:
            raise ValueError("Regobs-søket overskred sidegrensen")
    return sorted(events.values(), key=lambda event: event["id"])
