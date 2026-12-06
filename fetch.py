#!/usr/bin/env python3
"""Samler skredsaker fra media (via RSS / Google News-søk) og varsler fra NVE/Varsom.
Skriver resultatet til docs/data.json. Kun standardbiblioteket trengs."""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

import archive_store
import datex
import linkage
import regobs

ROOT = Path(__file__).parent
DATA = ROOT / "docs" / "data.json"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
UA = "Mozilla/5.0 (compatible; skredmonitor/1.0; personlig bruk)"
NVE = "https://api01.nve.no/hydrology/forecast/landslide/v1.0.10/api"

# Ord som må stå i tittelen for at saken regnes som en skredsak
KEYWORDS = re.compile(
    r"\b(\w*skred\w*|snøras|steinras|jordras|leirras|isras|fjellras|ras|raste|rasa|"
    r"rasfare|rasfarleg|rasområde\w*|utrasing\w*|steinsprang\w*|kvikkleire\w*|utglidning\w*)\b",
    re.IGNORECASE,
)
# Ord som gir treff i Google-søk
SEARCH_TERMS = "(skred OR ras OR jordskred OR steinskred OR snøskred OR leirskred OR steinsprang)"


def name_regex(names):
    # Store forbokstaver kreves, så «vik» (bukt) ikke forveksles med Vik
    return re.compile(r"\b(" + "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r")\b")


SF_RE = name_regex(CFG["sf_names"])
HO_RE = name_regex(CFG["ho_names"])


def http_get(url, tries=2, timeout=25):
    last = None
    for i in range(tries):
        try:
            req = url if isinstance(url, urllib.request.Request) else urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "*/*"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2)
    raise last


def google_news_url(query):
    q = f"{query} when:{CFG['google_when']}"
    return "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": q, "hl": "no", "gl": "NO", "ceid": "NO:no"}
    )


def parse_feed(xml_bytes, fallback_source):
    """Les medieoppslag. Publiseringstid er ISO 8601 i UTC eller None."""
    root = ET.fromstring(xml_bytes)
    out = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue
        src_el = item.find("source")
        source = (src_el.text.strip() if src_el is not None and src_el.text else fallback_source)
        suffix = f" - {source}"
        if title.endswith(suffix):
            title = title[: -len(suffix)].strip()
        pub = item.findtext("pubDate")
        try:
            date = parsedate_to_datetime(pub)
            published = date.astimezone(dt.timezone.utc).isoformat(timespec="seconds") if date.tzinfo else None
        except (ValueError, TypeError, OverflowError):
            published = None
        out.append({"title": title, "url": link, "source": source, "published": published})
    return out


def detect_regions(text, default):
    regions = set()
    if SF_RE.search(text):
        regions.add("sf")
    if HO_RE.search(text):
        regions.add("ho")
    if not regions:
        regions.add(default if default in ("sf", "ho") else "annet")
    return regions


def detect_places(text):
    """Stadnamn nevnt i tittelen (for kartvisning). Same namn som nøklane i COORDS i index.html."""
    return {m.group(0) for m in SF_RE.finditer(text)} | {m.group(0) for m in HO_RE.finditer(text)}


def article_key(url):
    """Behold hele lenken, med unntak av visningsparameter på Google RSS-lenker."""
    google = re.fullmatch(r"(https://news\.google\.com/rss/articles/[A-Za-z0-9_-]+)(?:\?oc=\d+)?", url)
    return google.group(1) if google else url


def article_observation(article):
    return {
        "title": article["title"],
        "url": article["url"],
        "source": article["source"],
        "published": None if article.get("publication_estimated") else article["published"],
    }


def merge_article(group, article):
    group["regions"] = sorted(set(group["regions"]) | set(article["regions"]))
    group["places"] = sorted(set(group.get("places", [])) | set(article.get("places", [])))
    group["trusted"] = bool(group.get("trusted") or article.get("trusted"))
    for field in ("also", "observations"):
        for entry in article.get(field, []):
            if entry not in group[field]:
                group[field].append(entry)


def refine_publication(article):
    times = [entry["published"] for entry in article["observations"] if entry["published"]]
    article["publication_estimated"] = not times
    article["published"] = min(times, key=dt.datetime.fromisoformat) if times else article["first_seen"]


def group_existing_articles(existing):
    """Grupper like hovedlenker og bevar ID, hovedoppslag og tidligste først sett."""
    groups = {}
    for original in sorted(existing, key=lambda a: (dt.datetime.fromisoformat(a["first_seen"]), a["id"])):
        key = article_key(original["url"])
        article = {
            **original,
            "also": list(original.get("also", [])),
            "observations": list(original.get("observations") or [article_observation(original)]),
        }
        if key in groups:
            merge_article(groups[key], article)
        else:
            groups[key] = article
    return groups


def build_tasks():
    """(navn, url, standardregion, krev_stedsnavn, regional_kilde)

    krev_stedsnavn: saken må nevne et sted i regionen (eller «Vestland») i tittelen.
    regional_kilde: kilden dekker bare Vestland (f.eks. NRK Vestland), så alt derfra beholdes."""
    tasks = []
    for n in CFG["sf_queries"]:
        tasks.append((f"søk {n}", google_news_url(f'{SEARCH_TERMS} "{n}"'), "sf", False, False))
    for n in CFG["ho_queries"]:
        tasks.append((f"søk {n}", google_news_url(f'{SEARCH_TERMS} "{n}"'), "ho", False, False))
    for s in CFG["local_sources"]:
        tasks.append((s["name"], google_news_url(f"{SEARCH_TERMS} site:{s['domain']}"), s["region"], False, False))
    for s in CFG.get("regional_sources", []):
        tasks.append((s["name"], google_news_url(f"{SEARCH_TERMS} site:{s['domain']}"), "annet", False, True))
    for s in CFG["national_sources"]:
        tasks.append((s["name"], google_news_url(f"{SEARCH_TERMS} Vestland site:{s['domain']}"), "annet", True, False))
    for n in CFG["national_queries"]:
        tasks.append((f"søk {n}", google_news_url(f'{SEARCH_TERMS} "{n}"'), "annet", True, False))
    for f in CFG["direct_feeds"]:
        tasks.append((f["name"], f["url"], f["region"], False, True))
    return tasks


def is_blocked(source):
    s = source.lower()
    return any(b.lower() in s for b in CFG.get("blocked_sources", []))


def names_a_place(title):
    return bool(SF_RE.search(title) or HO_RE.search(title) or "Vestland" in title)


class MediaSourcesUnavailable(RuntimeError):
    """Innhentingen fikk ingen brukbare mediesvar."""


def collect_articles(existing):
    now = dt.datetime.now(dt.timezone.utc)
    cutoff = now - dt.timedelta(days=CFG["keep_days"])
    # Grupper historikken først, slik at senere treff beholder opprinnelige ID-er.
    groups = group_existing_articles(
        a for a in existing
        if not is_blocked(a["source"]) and (a["regions"] != ["annet"] or a.get("trusted"))
        and dt.datetime.fromisoformat(a["published"]) >= cutoff
    )
    seen = now.isoformat(timespec="seconds")
    ok = failed = 0
    for name, url, default, strict, trusted in build_tasks():
        try:
            items = parse_feed(http_get(url), name)
            ok += 1
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"  feil: {name}: {e}", file=sys.stderr)
            continue
        for it in items:
            if not KEYWORDS.search(it["title"]) or is_blocked(it["source"]):
                continue
            if strict and not names_a_place(it["title"]):
                continue
            key = article_key(it["url"])
            article = {
                **it,
                "id": "url-" + hashlib.sha256(key.encode()).hexdigest()[:20],
                "first_seen": seen,
                "regions": sorted(detect_regions(it["title"], default)),
                "places": sorted(detect_places(it["title"])),
                "also": [],
                "trusted": trusted,
                "observations": [article_observation(it)],
            }
            if key in groups:
                merge_article(groups[key], article)
            else:
                groups[key] = article
        time.sleep(0.4)
    print(f"Kilder: {ok} ok, {failed} feilet")
    if ok == 0:
        raise MediaSourcesUnavailable("Ingen mediekilder svarte")
    retained = []
    for article in groups.values():
        refine_publication(article)
        # En senere kildeobservasjon kan datere et tidligere udatert oppslag.
        if dt.datetime.fromisoformat(article["published"]) >= cutoff:
            retained.append(article)
    return sorted(
        retained, key=lambda a: (dt.datetime.fromisoformat(a["published"]), a["id"]), reverse=True
    )


def collect_ids(obj, found):
    """Finner (kommunenr, navn) uansett hvor de ligger i NVE-svaret."""
    if isinstance(obj, dict):
        i, n = obj.get("Id"), obj.get("Name")
        if i is not None and n and re.fullmatch(r"46\d\d", str(i)):
            found[str(i)] = n
        for v in obj.values():
            collect_ids(v, found)
    elif isinstance(obj, list):
        for v in obj:
            collect_ids(v, found)


def first(d, *keys):
    for k in keys:
        v = d.get(k)
        if v not in (None, "", []):
            return v
    return None


def fetch_nve():
    """Jordskredvarsler for Vestland (fylke 46), i dag og to dager frem. Nivå 2 og høyere."""
    today = dt.date.today()
    url = f"{NVE}/Warning/County/46/1/{today.isoformat()}/{(today + dt.timedelta(days=2)).isoformat()}"
    raw = json.loads(http_get(url))
    if not isinstance(raw, list):
        raise ValueError(f"Uventet svar fra NVE: {str(raw)[:200]}")
    out = []
    for w in raw:
        try:
            level = int(first(w, "ActivityLevel", "DangerLevel") or 0)
        except (TypeError, ValueError):
            level = 0
        if level < 2:
            continue
        muni = {}
        collect_ids(w, muni)
        regions = set()
        for mid in muni:
            regions.add("sf" if mid == "4602" or 4635 <= int(mid) <= 4651 else "ho")
        out.append({
            "id": str(first(w, "Id", "MasterId") or len(out)),
            "level": level,
            "text": first(w, "MainText", "WarningText", "EmergencyWarning", "LevelText") or "",
            "areas": sorted(muni.values()),
            "regions": sorted(regions) or ["sf", "ho"],
            "valid_from": first(w, "ValidFrom"),
            "valid_to": first(w, "ValidTo"),
        })
    if raw and not out:
        print("NVE: ingen varsler på nivå 2+ (nøkler i første varsel: " + ", ".join(sorted(raw[0].keys())) + ")")
    out.sort(key=lambda x: (-x["level"], x["valid_from"] or ""))
    return out


def site_url():
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if "/" in repo:
        owner, name = repo.split("/", 1)
        return f"https://{owner.lower()}.github.io/{name}/"
    return None


def build_notifications(new_articles):
    """Varsler om nye mediesaker i Sogn og Fjordane. Maks fem enkeltvarsler per kjøring.
    NVE/Varsom-varsler sendes ikke som push, bare vist (skjult som standard) på nettsiden."""
    msgs = []
    if len(new_articles) > 5:
        msgs.append({
            "title": f"{len(new_articles)} nye skredsaker",
            "message": "Nye saker i Sogn og Fjordane" + (" og Hordaland" if "ho" in notify_regions() else ""),
            "click": site_url() or "https://www.varsom.no/flom-og-jordskred/",
            "tags": ["mountain"],
        })
    else:
        for a in new_articles:
            ho_only = "ho" in a["regions"] and "sf" not in a["regions"]
            msgs.append({
                "title": f"Skred{' (Hordaland)' if ho_only else ''}: {a['source']}",
                "message": a["title"],
                "click": a["url"],
                "tags": ["mountain"],
            })
    return msgs


def send_ntfy(msgs):
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic or not msgs:
        return
    server = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    for m in msgs:
        body = json.dumps({"topic": topic, **m}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            server, data=body, headers={"Content-Type": "application/json", "User-Agent": UA}
        )
        try:
            urllib.request.urlopen(req, timeout=20).read()
        except Exception as e:  # noqa: BLE001
            print(f"ntfy feilet: {e}", file=sys.stderr)
        time.sleep(0.5)


def notify_regions():
    """Sogn og Fjordane varsles alltid. Hordaland varsles frem til tidspunktet i config.json (notify_ho_until)."""
    regions = {"sf"}
    until = CFG.get("notify_ho_until")
    if until:
        try:
            if dt.datetime.now(dt.timezone.utc) < dt.datetime.fromisoformat(until):
                regions.add("ho")
        except ValueError:
            print(f"Ugyldig notify_ho_until: {until}", file=sys.stderr)
    return regions


def find_new(prev, articles):
    previous = prev.get("articles", [])
    prev_ids = {a["id"] for a in previous}
    # Eldre tittelgrupper kunne ha egne lenker i also. De er sett tidligere,
    # selv om de nå blir egne mediesaker når de dukker opp på nytt.
    prev_links = {
        article_key(entry["url"])
        for a in previous
        for entry in (a, *a.get("also", []))
    }
    recent = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)
    want = notify_regions()
    new_articles = [
        a for a in articles
        if a["id"] not in prev_ids and article_key(a["url"]) not in prev_links
        and want & set(a["regions"])
        and dt.datetime.fromisoformat(a["published"]) >= recent
    ]
    new_articles.sort(key=lambda a: a["published"])
    return new_articles


def fetch_traffic(previous):
    username = os.environ.get("DATEX_USERNAME")
    password = os.environ.get("DATEX_PASSWORD")
    if not username or not password:
        return [], "disabled"
    try:
        xml = datex.get_snapshot(username, password)
        def locate(coords):
            return datex.find_municipality(lambda url: http_get(url, tries=1, timeout=4), coords)
        messages = datex.parse_snapshot(xml, locate, dt.datetime.now(dt.timezone.utc))
        for message in messages:
            message["road_hit"] = regobs.road_impact(message["title"])
        return messages, "ready"
    except (OSError, ValueError, ET.ParseError) as error:
        # Enkelte nettverksfeil kan inneholde forespørselsdetaljer.
        print(f"DATEX feilet: {type(error).__name__}", file=sys.stderr)
        return previous, "error"


def main():
    prev = {}
    if DATA.exists():
        prev = json.loads(DATA.read_text(encoding="utf-8"))
    media_error = None
    try:
        articles = collect_articles(prev.get("articles", []))
    except MediaSourcesUnavailable as error:
        media_error = str(error)
        articles = prev.get("articles", [])
        print(f"Medier feilet: {error}", file=sys.stderr)
    warnings, warn_err = [], None
    try:
        warnings = fetch_nve()
    except Exception as e:  # noqa: BLE001
        warn_err = str(e)[:200]
        warnings = prev.get("warnings", [])
        print(f"NVE feilet: {e}", file=sys.stderr)
    for article in articles:
        article["road_hit"] = regobs.road_impact(article["title"])
    regobs_error = None
    try:
        registrations = regobs.fetch(
            lambda request: http_get(request, tries=1, timeout=10),
            dt.datetime.now(dt.timezone.utc), CFG["keep_days"],
        )
    except (OSError, ValueError) as error:
        regobs_error = "Kunne ikke hente Regobs"
        registrations = prev.get("regobs", [])
        print(f"Regobs feilet: {error}", file=sys.stderr)
    traffic, traffic_status = fetch_traffic(prev.get("traffic", []))
    links, indirect = linkage.make_proposals(
        articles if not media_error else [], registrations if not regobs_error else [],
        traffic if traffic_status == "ready" else []
    )
    new = {
        "schema_version": 5, "articles": articles, "media_error": media_error,
        "warnings": warnings, "warnings_error": warn_err,
        "regobs": registrations, "regobs_error": regobs_error,
        "traffic": traffic, "traffic_source_status": traffic_status,
        "incident_proposals": links, "indirect_positions": indirect,
    }
    updated = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    try:
        if archive_store.update_archive(DATA.with_name("archive.json"), prev, new, updated, article_key):
            print("Historisk kildearkiv oppdatert.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Historisk arkiv kunne ikke oppdateres: {type(error).__name__}", file=sys.stderr)
    old_cmp = {k: prev.get(k) for k in new}
    if old_cmp == new:
        print("Ingen endringer.")
        return
    new["updated"] = updated
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Skrev {len(articles)} saker og {len(warnings)} varsler.")
    new_articles = [] if media_error else find_new(prev, articles)
    msgs = build_notifications(new_articles)
    if msgs:
        print(f"Sender {len(msgs)} varsel(er) via ntfy" if os.environ.get("NTFY_TOPIC") else "NTFY_TOPIC er ikke satt – sender ikke varsler")
        send_ntfy(msgs)


if __name__ == "__main__":
    main()
