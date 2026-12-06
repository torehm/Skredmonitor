"""Etterprøvbare koblingsforslag mellom mediesaker, Regobs og DATEX."""
import datetime as dt
import hashlib
import math
import re
from dataclasses import dataclass
from itertools import combinations

from datex import SLIDE_WORDS, parse_time

RULE_VERSION = "1"
MIN_SCORE = 8
MIN_MARGIN = 2
BROAD_NAMES = {
    "vestland", "sogn og fjordane", "sogn", "nordfjord", "hordaland",
    "hardanger", "nordhordland", "sunnhordland", "sotra",
}
STOP_WORDS = {
    "test", "vegmelding", "stengt", "stengjer", "stengte", "traff", "vegen", "skred",
    "etter", "ved", "mellom", "skjedde", "ukjent", "skredtype", "melding",
}
ROAD_REFERENCE = re.compile(
    r"\b(europave[gi]|fylkesve[gi]|riksve[gi]|fv|rv|ev|e)\.?\s*(\d+[a-z]?)\b", re.I
)
ROAD_PREFIX = {"EUROPAVEG":"E", "EUROPAVEI":"E", "EV":"E", "FYLKESVEG":"FV",
               "FYLKESVEI":"FV", "RIKSVEG":"RV", "RIKSVEI":"RV"}
RISK = re.compile(r"\b(?:skredfaren?|rasfaren?|fare for (?:ras|skred))\b", re.I)


def road_numbers(text):
    return sorted({ROAD_PREFIX.get(prefix.upper(),prefix.upper()) + number.upper()
                   for prefix,number in ROAD_REFERENCE.findall(text)})


def map_point(value):
    if (isinstance(value, (list, tuple)) and len(value) == 2
            and all(isinstance(item, (float, int)) for item in value)
            and 59.4 <= value[0] <= 62.5 and 4 <= value[1] <= 8.5):
        return value
    return None


@dataclass
class Record:
    source: str
    item: dict
    time: dt.datetime
    time_field: str
    roads: set
    names: set
    municipality: str
    types: set
    words: set
    point: list | tuple | None

    @property
    def id(self):
        return self.item["id"]


def record(source, item):
    fields = {
        "media": ("published",),
        "regobs": ("event_time", "observed"),
        "datex": ("created", "valid_from"),
    }
    field = next((key for key in fields[source] if parse_time(item.get(key))), "")
    if not field or (source == "media" and item.get("publication_estimated")):
        return None
    title = item.get("title", "")
    if source != "regobs" and (RISK.search(title) and item.get("road_hit") is not True):
        return None
    types = {item["slide_type"]} if item.get("slide_type") else set()
    types.discard("Ukjent skredtype")
    if not types:
        types = {name for name, pattern in SLIDE_WORDS.items()
                 if re.search(rf"\b(?:{pattern})(?:et|a|ene|er|ar)?\b", title, re.I)}
    names = {place.casefold() for place in [*item.get("places", []), item.get("municipality") or ""]
             if place and place.casefold() not in BROAD_NAMES}
    roads = set(road_numbers(" ".join([title, *item.get("road_numbers", [])])))
    contextual_words = set(re.findall(r"[^\W\d_]{4,}", " ".join([*names,*types]).casefold()))
    words = set(re.findall(r"[^\W\d_]{4,}", title.casefold())) - STOP_WORDS - contextual_words
    point = None
    if source == "regobs":
        point = map_point(item.get("stop")) or map_point(item.get("start"))
    elif source == "datex" and not item.get("lines"):
        point = map_point(item.get("position"))
    return Record(source, item, parse_time(item[field]), field, roads, names,
                  item.get("municipality_id") or "", types, words, point)


def vector(point, origin):
    # Lokal equirektangulær avstand i km ved Vestlands breddegrader.
    return ((point[1] - origin[1]) * 111.32 * math.cos(math.radians(origin[0])),
            (point[0] - origin[0]) * 111.32)


def segment_distance(point, start, end):
    x, y = vector(start, point)
    bx, by = vector(end, point)
    dx, dy = bx - x, by - y
    length_squared = dx * dx + dy * dy
    along = min(1, max(0, -(x * dx + y * dy) / length_squared)) if length_squared else 0
    return math.hypot(x + along * dx, y + along * dy)


def geographic_distance(a, b):
    if a.point and b.point:
        return math.hypot(*vector(a.point, b.point))
    event, message = (a, b) if a.source == "regobs" else (b, a)
    if event.source == "regobs" and event.point and message.source == "datex":
        segments = [(p, q) for line in message.item.get("lines", [])
                    for p, q in zip(line, line[1:]) if map_point(p) and map_point(q)]
        if segments:
            return min(segment_distance(event.point, p, q) for p, q in segments)
    return None


def compare(a, b):
    hours = abs((a.time - b.time).total_seconds()) / 3600
    if a.source == "media" and b.time_field == "event_time" and (b.time - a.time).total_seconds() > 7200:
        return None
    if hours > 36 or (a.roads and b.roads and not a.roads & b.roads):
        return None
    if a.types and b.types and not a.types & b.types:
        return None
    if a.item.get("road_hit") is not None and b.item.get("road_hit") is not None and a.item["road_hit"] != b.item["road_hit"]:
        return None
    # Sogn og Fjordane/Hordaland er grove søkeområder. Faktiske kommunekoder
    # og publisert geometri veier tyngre enn medienes søkeområder.
    if a.municipality and b.municipality and a.municipality != b.municipality:
        return None
    distance = geographic_distance(a,b)
    if distance is not None and distance > 12:
        return None
    shared_names = a.names & b.names
    same_municipality = a.municipality and a.municipality == b.municipality
    shared_road = a.roads & b.roads
    segment = b.item.get("road_name")
    same_segment = segment and len(segment) >= 6 and (
        segment.casefold() == (a.item.get("road_name") or "").casefold()
        or segment.casefold() in a.item.get("title", "").casefold()
    )
    if not (shared_names or same_municipality or (distance is not None and distance <= 5) or same_segment):
        return None

    reasons = [{"rule":"time", "value":round(hours, 1), "points":2 if hours <= 12 else 1}]
    if shared_road:
        reasons.append({"rule":"road", "value":sorted(shared_road), "points":4})
    if same_segment:
        reasons.append({"rule":"segment", "value":segment, "points":3})
    if shared_names:
        reasons.append({"rule":"place", "value":sorted(shared_names), "points":3})
    elif same_municipality:
        reasons.append({"rule":"municipality", "value":a.municipality, "points":3})
    if a.types & b.types:
        reasons.append({"rule":"type", "value":sorted(a.types & b.types), "points":2})
    if distance is not None and distance <= 5:
        reasons.append({"rule":"distance", "value":round(distance, 2), "points":4 if distance <= 2 else 2})
    shared_words = a.words & b.words
    if len(shared_words) >= 2 and len(shared_words) / len(a.words | b.words) >= 0.35:
        reasons.append({"rule":"text", "value":sorted(shared_words), "points":1})
    score = sum(reason["points"] for reason in reasons)
    if score >= MIN_SCORE:
        return score, reasons
    return None


def make_proposals(articles, registrations, traffic):
    groups = {
        source: [result for item in items if (result := record(source,item)) is not None]
        for source, items in (("media",articles), ("regobs",registrations), ("datex",traffic))
    }
    records = {entry.id:entry for group in groups.values() for entry in group}
    links = []
    for (source_a, group_a), (source_b, group_b) in combinations(groups.items(), 2):
        ranked = {}
        for a in group_a:
            for b in group_b:
                matched = compare(a,b)
                if matched:
                    score, reasons = matched
                    ranked.setdefault(a.id,[]).append((score,b.id,reasons))
                    ranked.setdefault(b.id,[]).append((score,a.id,reasons))
        for choices in ranked.values():
            choices.sort(key=lambda candidate: (-candidate[0], candidate[1]))
        for a in group_a:
            if a.id not in ranked:
                continue
            score, b_id, reasons = ranked[a.id][0]
            if ranked[b_id][0][1] != a.id or any(
                len(ranked[id_]) > 1 and score - ranked[id_][1][0] < MIN_MARGIN for id_ in (a.id,b_id)
            ):
                continue
            b = records[b_id]
            digest = hashlib.sha256(f"{a.id}\0{b.id}".encode()).hexdigest()[:16]
            links.append({
                "id": "link-" + digest, "status":"proposed", "rule_version":RULE_VERSION,
                "records":[a.id,b.id], "sources":[source_a,source_b], "score":score,
                "time_fields":[a.time_field,b.time_field], "reasons":reasons,
            })
    indirect = {}
    for article in groups["media"]:
        related = [(records[link["records"][1]],link) for link in links if link["records"][0] == article.id]
        candidates = [(source,link) for source,link in related if source.point]
        if not candidates:
            continue
        candidates.sort(key=lambda pair: pair[0].source != "regobs")
        source, link = candidates[0]
        if any(math.hypot(*vector(other.point, source.point)) > 2 for other, _ in candidates):
            continue
        if any((distance := geographic_distance(source, other)) is not None and distance > 5
               for other, _ in related if not other.point):
            continue
        indirect[article.id] = {
            "kind":"indirect", "coordinates":list(source.point), "source_record_id":source.id, "proposal_id":link["id"],
        }
    return sorted(links,key=lambda link:link["id"]), indirect
