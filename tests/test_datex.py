import datetime as dt
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import datex
import fetch

NOW = dt.datetime(2026, 12, 6, 12, tzinfo=dt.timezone.utc)
SNAPSHOT = (Path(__file__).parent / "fixtures" / "datex.xml").read_bytes()


def municipality(coords):
    if coords[1] >= 8:
        return {"fylkesnummer": "33"}
    if coords[0] > 61:
        return {"fylkesnummer": "46", "kommunenummer": "4643", "kommunenavn": "Årdal"}
    return {"fylkesnummer": "46", "kommunenummer": "4621", "kommunenavn": "Voss"}


class DatexTests(unittest.TestCase):
    def test_gjeldende_skredmeldinger_og_original_geometri(self):
        messages = datex.parse_snapshot(SNAPSHOT, municipality, NOW)
        line, risk = messages
        self.assertEqual(line["id"], "datex-test-line")
        self.assertEqual(line["version"], "3")
        self.assertEqual(line["road_numbers"], ["E16"])
        self.assertEqual(line["road_name"], "Voss – Vaksdal")
        self.assertEqual(line["lines"], [[[60.629,6.42],[60.618,6.365],[60.603,6.31]]])
        self.assertIsNone(line["position"])
        self.assertEqual(line["regions"], ["ho"])
        self.assertNotIn("English", line["title"])
        self.assertEqual(risk["id"], "datex-test-risk")
        self.assertEqual(risk["road_numbers"], ["FV53"])
        self.assertEqual(risk["position"], [61.30,7.80])
        self.assertEqual(risk["regions"], ["sf"])
        self.assertEqual(risk["traffic_status"], "roadClosed")
        self.assertIsNone(risk["valid_to"])

    def test_utlopt_nyeste_versjon_gjenoppliver_ikke_gammel_melding(self):
        snapshot = SNAPSHOT.replace(b"2026-12-09T13:00:00+01:00", b"2026-12-05T13:00:00+01:00")
        messages = datex.parse_snapshot(snapshot, municipality, NOW)
        self.assertEqual([message["id"] for message in messages], ["datex-test-risk"])

    def test_crs84_leses_i_lengdegrad_breddegrad(self):
        snapshot = SNAPSHOT.replace(
            b'urn:ogc:def:crs:EPSG::4326"><l:posList>60.629 6.420 60.618 6.365 60.603 6.310',
            b'urn:ogc:def:crs:OGC::CRS84"><l:posList>6.420 60.629 6.365 60.618 6.310 60.603',
        )
        self.assertEqual(datex.parse_snapshot(snapshot, municipality, NOW), datex.parse_snapshot(SNAPSHOT, municipality, NOW))

    def test_feil_dokument_gir_feilstatus(self):
        with self.assertRaises(ValueError):
            datex.parse_snapshot(b"<html/>", municipality, NOW)

    def test_auth_mangler_eller_kilde_feiler_uten_push(self):
        previous = [{"id":"datex-known"}]
        with patch.dict(os.environ, {"DATEX_USERNAME":"", "DATEX_PASSWORD":""}), patch.object(datex,"get_snapshot") as get:
            self.assertEqual(fetch.fetch_traffic(previous), ([], "disabled"))
            get.assert_not_called()
        with patch.dict(os.environ, {"DATEX_USERNAME":"test", "DATEX_PASSWORD":"test"}):
            with patch.object(datex,"get_snapshot", side_effect=OSError("Kilde utilgjengelig")):
                self.assertEqual(fetch.fetch_traffic(previous), (previous, "error"))
