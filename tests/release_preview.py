"""Bygg en isolert forhåndsvisning med den ordinære innhentingsflyten og lokale svar."""
import argparse
import datetime as dt
import json
import shutil
from pathlib import Path
from unittest.mock import patch

import fetch

FIXTURES = Path(__file__).parent / "fixtures"
ASSETS = ("index.html", "review.mjs", "archive.mjs", "regobs.ico")
RSS = "https://example.invalid/rss-release"


class PreviewClock(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 6, 12, tzinfo=dt.timezone.utc).astimezone(tz)


def build_preview(target):
    target.mkdir(parents=True, exist_ok=True)
    snapshot = target / "data.json"
    position_config = target / "positions-config.mjs"
    if position_config.exists() or any((target / name).exists() for name in (*ASSETS, "data.json", "archive.json")):
        raise FileExistsError(f"Forhåndsvisningen trenger en tom målmappe: {target}")
    for name in ASSETS:
        shutil.copyfile(fetch.ROOT / "docs" / name, target / name)
    position_config.write_text("export const positionsUrl = null;\n", encoding="utf-8")
    shutil.copyfile(FIXTURES / "dashboard.json", snapshot)

    # Samkjør Fv 53-eksempelet på tvers av de eksisterende råformat-fixturene.
    registrations = json.loads((FIXTURES / "regobs.json").read_text(encoding="utf-8"))
    registrations[0]["DtObsTime"] = "2026-12-06T10:00:00+01:00"
    registrations[0]["LandSlideObs"]["DtLandSlideTime"] = "2026-12-06T09:30:00+01:00"
    datex_xml = (FIXTURES / "datex.xml").read_bytes().replace(b"E16", b"Fv 53").replace(
        "Voss – Vaksdal".encode(), "Førde – Vassenden".encode()
    ).replace(b"60.629 6.420 60.618 6.365 60.603 6.310", b"61.44 5.85 61.45 5.86 61.46 5.87")

    def read(url, **kwargs):
        if getattr(url, "full_url", None) == fetch.regobs.SEARCH:
            hazard = json.loads(url.data)["SelectedGeoHazards"][0]
            field = "AvalancheObs" if hazard == 10 else "LandSlideObs"
            return json.dumps([registration for registration in registrations if field in registration]).encode()
        if url == RSS:
            return (FIXTURES / "release-media.xml").read_bytes()
        if url.startswith(fetch.NVE + "/Warning/County/46/1/"):
            return (FIXTURES / "nve.json").read_bytes()
        if url.startswith(fetch.datex.MUNICIPALITY_URL):
            return b'{"fylkesnummer":"46","kommunenummer":"4647","kommunenavn":"Sunnfjord"}'
        raise AssertionError(f"Uventet kilde i testen: {url}")

    def no_network(*args, **kwargs):
        raise AssertionError("Nettverk er sperret for syntetiske data")

    with (
        patch.object(fetch, "DATA", snapshot),
        patch.object(fetch.dt, "datetime", PreviewClock),
        patch.object(fetch, "build_tasks", return_value=[("Testavis Sunnfjord", RSS, "sf", False, True)]),
        patch.object(fetch, "http_get", side_effect=read),
        patch.object(fetch.datex, "get_snapshot", return_value=datex_xml),
        patch.object(fetch.urllib.request, "urlopen", side_effect=no_network),
        patch.object(fetch.urllib.request, "build_opener", side_effect=no_network),
        patch.object(fetch.time, "sleep"),
        patch.dict(fetch.os.environ, {"DATEX_USERNAME":"fixture", "DATEX_PASSWORD":"fixture", "NTFY_TOPIC":""}),
    ):
        fetch.main()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    build_preview(parser.parse_args().target)
