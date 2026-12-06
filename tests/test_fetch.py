"""Tester innhenting med faste klokkeslett, lokale svar og midlertidig utdata."""

import datetime as dt
import json
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import fetch

FIXTURES = Path(__file__).parent / "fixtures"
NOW = dt.datetime(2026, 12, 6, 0, tzinfo=dt.timezone.utc)


class FixedDatetime(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW.astimezone(tz)


class FetchTests(unittest.TestCase):
    def setUp(self):
        self.media = (FIXTURES / "media.xml").read_bytes()
        self.nve = (FIXTURES / "nve.json").read_bytes()
        stack = self.enterContext(ExitStack())
        stack.enter_context(patch.object(fetch.dt, "datetime", FixedDatetime))
        stack.enter_context(patch.object(fetch.time, "sleep"))
        self.network = stack.enter_context(
            patch.object(fetch.urllib.request, "urlopen", side_effect=AssertionError("Nettverk sperret"))
        )
        self.responses = stack.enter_context(patch.object(fetch, "http_get"))
        self.responses.side_effect = self.fixture_response
        stack.enter_context(patch.object(fetch, "build_tasks", return_value=[
            ("Testavis", "https://example.invalid/rss", "sf", False, False)
        ]))

    def fixture_response(self, url):
        if url == "https://example.invalid/rss":
            return self.media
        if url.startswith(fetch.NVE + "/Warning/County/46/1/"):
            return self.nve
        raise AssertionError(f"Uventet kilde: {url}")

    def tearDown(self):
        self.network.assert_not_called()

    def test_parser_bevarer_norske_tegn_og_normaliserer_tid(self):
        rows = fetch.parse_feed(self.media, "Testavis")
        self.assertEqual(rows[0]["title"], "Steinsprang stengjer vegen i Førde – køyr forsiktig")
        self.assertEqual(rows[0]["published"], "2026-12-05T08:00:00+00:00")
        self.assertEqual(rows[4]["title"], "Snøskred ved Årdal og Sørfjorden – æ, ø og å")
        self.assertEqual(rows[4]["source"], "Testavis")

    def test_parser_bevarer_allerede_feilkodet_tekst_i_gyldig_utf8(self):
        # Feilkodet tekst kan ligge i et ellers gyldig UTF-8-dokument.
        xml = self.media.replace("Førde".encode(), "FÃ¸rde".encode())
        rows = fetch.parse_feed(xml, "Testavis")
        self.assertIn("FÃ¸rde", rows[0]["title"])

    def test_filtrering_og_sammenslaaing_av_like_titler(self):
        articles = fetch.collect_articles([])
        self.assertEqual(len(articles), 3)
        earliest = articles[-1]
        self.assertEqual(earliest["places"], ["Førde"])
        self.assertEqual(earliest["regions"], ["sf"])
        self.assertEqual(earliest["also"], [
            {"source": "Eksempelavis", "url": "https://example.invalid/forde-andre-kilde"}
        ])
        self.assertEqual(fetch.detect_regions("Steinsprang mellom Førde og Voss", "annet"), {"sf", "ho"})

    @unittest.expectedFailure
    def test_endrede_titler_paa_samme_url_bor_telle_som_en_sak(self):
        articles = fetch.collect_articles([])
        urls = [article["url"] for article in articles]
        self.assertEqual(len(urls), len(set(urls)))

    def test_nve_filtrerer_nivaa_og_fordeler_kommuner(self):
        warnings = fetch.fetch_nve()
        self.assertEqual([(w["level"], w["regions"], w["areas"]) for w in warnings], [
            (3, ["ho"], ["Voss"]), (2, ["sf"], ["Sunnfjord"])
        ])
        self.assertIn("Førde", warnings[1]["text"])

    def test_push_bygges_for_nye_relevante_saker(self):
        articles = fetch.collect_articles([])
        previous = {"articles": [articles[0]]}
        new_articles = fetch.find_new(previous, articles)
        self.assertEqual(len(new_articles), 2)
        self.assertEqual(fetch.build_notifications(new_articles)[0]["title"], "Skred: Testavis")
        self.assertEqual(len(fetch.build_notifications(new_articles * 3)), 1)

    def test_manglende_emne_hindrer_push(self):
        with patch.dict(fetch.os.environ, {"NTFY_TOPIC": ""}):
            fetch.send_ntfy([{"title": "Test"}])

    def test_hovedkjoring_skriver_lokalt_og_beholder_varsel_ved_nve_feil(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "data.json"
            with patch.object(fetch, "DATA", path), patch.object(fetch, "send_ntfy") as send:
                fetch.main()
                baseline = json.loads(path.read_text(encoding="utf-8"))
                self.assertIn("Årdal", path.read_text(encoding="utf-8"))
                send.assert_called_once()
                send.reset_mock()
                self.responses.side_effect = lambda url: (
                    self.media if url.endswith("/rss") else self.fail_nve()
                )
                fetch.main()
                current = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(current["warnings"], baseline["warnings"])
                self.assertEqual(current["warnings_error"], "Simulert NVE-feil")
                send.assert_not_called()

    @staticmethod
    def fail_nve():
        raise OSError("Simulert NVE-feil")

    def test_alle_mediekilder_nede_bevarer_datafilen(self):
        self.responses.side_effect = OSError("Simulert kildefeil")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "data.json"
            path.write_text('{"articles":[]}', encoding="utf-8")
            with patch.object(fetch, "DATA", path), self.assertRaises(SystemExit):
                fetch.main()
            self.assertEqual(path.read_text(encoding="utf-8"), '{"articles":[]}')


if __name__ == "__main__":
    unittest.main()
