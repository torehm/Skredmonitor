import datetime as dt
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import regobs

ROWS = json.loads((Path(__file__).parent / "fixtures" / "regobs.json").read_text(encoding="utf-8"))


class RegobsTests(unittest.TestCase):
    def test_skiller_treff_avkreftelse_og_ukjent(self):
        for title, expected in (
            ("Steinsprang traff vegen", True),
            ("Raset gjekk over E39", True),
            ("Skredet traff ikkje vegen", False),
            ("Skredet stoppa før vegen", False),
            ("Veg stengd på grunn av skredfare", None),
            ("Ikkje stein på vegen", None),
            ("Veg berørt", None),
            ("Skredet kunne ha truffet vegen", None),
            ("Raset traff vegen. Raset stoppa før vegen.", None),
        ):
            with self.subTest(title=title):
                self.assertIs(regobs.road_impact(title), expected)

    def test_posisjoner_observator_og_vegstatus(self):
        road, snow, unknown = map(regobs.normalize, ROWS)
        self.assertEqual(road["regions"], ["sf"])
        self.assertEqual(road["slide_type"], "Steinsprang")
        self.assertTrue(road["road_hit"])
        self.assertEqual(road["stop"], [61.45, 5.86])
        self.assertNotEqual(road["stop"], road["observation_position"])
        self.assertEqual(road["event_time"], "2026-12-05T09:30:00+01:00")
        self.assertEqual(snow["regions"], ["ho"])
        self.assertFalse(snow["road_hit"])
        self.assertIsNone(snow["observer"])
        self.assertTrue(unknown["road_affected"])
        self.assertIsNone(unknown["road_hit"])
        self.assertIsNone(unknown["start"])
        self.assertIsNone(unknown["stop"])

    def test_lesesok_med_sider_og_duplikater(self):
        offsets = []

        def read(request):
            self.assertEqual(request.full_url, regobs.SEARCH)
            self.assertEqual(request.get_method(), "POST")
            query = json.loads(request.data)
            self.assertEqual(query["Counties"], ["46"])
            hazard = query["SelectedGeoHazards"][0]
            self.assertEqual(query["SelectedRegistrationTypes"], [{"Id": 26 if hazard == 10 else 71}])
            offsets.append((hazard, query["Offset"]))
            if hazard == 10:
                return json.dumps(ROWS[1:2])
            return json.dumps([ROWS[0], ROWS[0]] if query["Offset"] == 0 else ROWS[2:])

        with patch.object(regobs, "PAGE_SIZE", 2):
            events = regobs.fetch(read, dt.datetime(2026, 12, 6, tzinfo=dt.timezone.utc), 21)
        self.assertEqual(offsets, [(10, 0), (20, 0), (20, 2)])
        self.assertEqual([e["id"] for e in events], ["regobs-101", "regobs-102", "regobs-103"])
