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
        stack.enter_context(patch.dict(fetch.os.environ, {"DATEX_USERNAME": "", "DATEX_PASSWORD": ""}))
        self.network = stack.enter_context(
            patch.object(fetch.urllib.request, "urlopen", side_effect=AssertionError("Nettverk sperret"))
        )
        self.responses = stack.enter_context(patch.object(fetch, "http_get"))
        self.responses.side_effect = self.fixture_response
        stack.enter_context(patch.object(fetch, "build_tasks", return_value=[
            ("Testavis", "https://example.invalid/rss", "sf", False, False)
        ]))

    def fixture_response(self, url, **kwargs):
        if getattr(url, "full_url", "") == fetch.regobs.SEARCH:
            return (FIXTURES / "regobs.json").read_bytes()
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

    def test_filtrering_beholder_ulike_lenker_med_lik_tittel(self):
        articles = fetch.collect_articles([])
        self.assertEqual(len(articles), 4)
        matches = [a for a in articles if a["title"].startswith("Steinsprang stengjer")]
        self.assertEqual(len(matches), 3)
        self.assertEqual({a["source"] for a in matches}, {"Testavis", "Eksempelavis"})
        self.assertTrue(all(a["places"] == ["Førde"] and a["regions"] == ["sf"] for a in matches))
        self.assertEqual(fetch.detect_regions("Steinsprang mellom Førde og Voss", "annet"), {"sf", "ho"})

    def test_endrede_titler_paa_samme_url_bevarer_begge_observasjoner(self):
        articles = fetch.collect_articles([])
        matching = [a for a in articles if a["url"] == "https://example.invalid/forde"]
        self.assertEqual(len(matching), 1)
        self.assertEqual([item["title"] for item in matching[0]["observations"]], [
            "Steinsprang stengjer vegen i Førde – køyr forsiktig",
            "Vegen i Førde er open etter steinsprang",
        ])
        self.assertEqual(matching[0]["published"], "2026-12-05T08:00:00+00:00")
        self.assertEqual(fetch.collect_articles(articles), articles)

    def test_google_lenke_uten_visningsparameter_har_samme_nokkel(self):
        url = "https://news.google.com/rss/articles/ABC-123"
        self.assertEqual(fetch.article_key(url + "?oc=5"), fetch.article_key(url))
        self.assertNotEqual(fetch.article_key(url + "?id=1"), fetch.article_key(url + "?id=2"))
        original = "https://example.invalid/forde"
        self.assertNotEqual(fetch.article_key(original + "?id=1"), fetch.article_key(original + "?id=2"))

    def test_migrering_bevarer_id_eldste_observasjon_og_varslingshistorikk(self):
        url = "https://example.invalid/forde"
        old = {
            "id": "legacy", "title": "Steinsprang i Førde", "url": url, "source": "Testavis",
            "published": "2026-12-05T08:00:00+00:00", "first_seen": "2026-12-05T08:20:00+00:00",
            "regions": ["sf"], "places": ["Førde"], "also": [
                {"source": "Eksempelavis", "url": "https://example.invalid/forde-andre-kilde"}
            ],
        }
        revision = {
            **old, "id": "legacy-revision", "title": "Vegen opna att i Førde",
            "published": "2026-12-05T09:00:00+00:00", "first_seen": "2026-12-05T09:20:00+00:00",
            "regions": ["ho"], "places": ["Voss"], "also": [],
        }
        previous = [revision, old]
        articles = fetch.collect_articles(previous)
        article = next(a for a in articles if a["url"] == url)
        self.assertEqual(article["id"], "legacy")
        self.assertEqual(article["first_seen"], old["first_seen"])
        self.assertEqual(article["regions"], ["ho", "sf"])
        self.assertEqual(article["places"], ["Førde", "Voss"])
        self.assertEqual(article["also"], old["also"])
        self.assertEqual(len(article["observations"]), 4)
        self.assertNotIn("observations", old)
        notified = {a["url"] for a in fetch.find_new({"articles": previous}, articles)}
        self.assertEqual(notified, {"https://example.invalid/ardal", "https://example.invalid/forde-ny-lenke"})

    def test_ukjent_publiseringstid_bevares_ved_ny_innhenting(self):
        self.media = self.media.replace(b"Sat, 05 Dec 2026 11:00:00 +0100", b"ukjent")
        articles = fetch.collect_articles([])
        article = next(a for a in articles if a["url"].endswith("/ardal"))
        self.assertTrue(article["publication_estimated"])
        self.assertEqual(article["published"], article["first_seen"])
        self.assertIsNone(article["observations"][0]["published"])
        with patch(__name__ + ".NOW", NOW + dt.timedelta(hours=1)):
            self.assertEqual(fetch.collect_articles(articles), articles)
            self.media = self.media.replace(b"<pubDate>ukjent</pubDate>", b"<pubDate>Sat, 05 Dec 2026 11:00:00 +0100</pubDate>")
            refreshed = fetch.collect_articles(articles)
        known = next(a for a in refreshed if a["id"] == article["id"])
        self.assertFalse(known["publication_estimated"])
        self.assertEqual(known["published"], "2026-12-05T10:00:00+00:00")
        self.assertEqual(fetch.find_new({"articles": articles}, refreshed), [])

    def test_datering_av_udatert_sak_utenfor_historikken_fjerner_saken(self):
        original_date = b"Sat, 05 Dec 2026 11:00:00 +0100"
        self.media = self.media.replace(original_date, b"ukjent")
        articles = fetch.collect_articles([])
        self.assertTrue(any(a["url"].endswith("/ardal") for a in articles))
        self.media = self.media.replace(b"<pubDate>ukjent</pubDate>", b"<pubDate>Sun, 01 Nov 2026 08:00:00 +0000</pubDate>")
        refreshed = fetch.collect_articles(articles)
        self.assertFalse(any(a["url"].endswith("/ardal") for a in refreshed))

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
        self.assertEqual(len(new_articles), 3)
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
                self.assertEqual(baseline["schema_version"], 5)
                self.assertIn("Årdal", path.read_text(encoding="utf-8"))
                send.assert_called_once()
                send.reset_mock()
                self.responses.side_effect = lambda url, **kwargs: (
                    self.media if isinstance(url, str) and url.endswith("/rss") else self.fail_nve()
                )
                fetch.main()
                current = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(current["warnings"], baseline["warnings"])
                self.assertEqual(len(baseline["regobs"]), 3)
                self.assertEqual(current["regobs"], baseline["regobs"])
                self.assertEqual(current["regobs_error"], "Kunne ikke hente Regobs")
                self.assertEqual(current["warnings_error"], "Simulert NVE-feil")
                send.assert_not_called()

    @staticmethod
    def fail_nve():
        raise OSError("Simulert NVE-feil")

    def test_alle_mediekilder_nede_bevarer_medier_og_oppdaterer_nve(self):
        articles = fetch.collect_articles([])

        def read(url, **kwargs):
            if url == "https://example.invalid/rss":
                raise OSError("Simulert medieutfall")
            return self.fixture_response(url, **kwargs)

        self.responses.side_effect = read
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "data.json"
            path.write_text(json.dumps({"articles": articles, "warnings": []}), encoding="utf-8")
            with patch.object(fetch, "DATA", path), patch.object(fetch, "send_ntfy") as send:
                fetch.main()
            snapshot = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(snapshot["media_error"], "Ingen mediekilder svarte")
            self.assertEqual([article["id"] for article in snapshot["articles"]], [article["id"] for article in articles])
            self.assertEqual(len(snapshot["warnings"]), 2)
            self.assertEqual(len(snapshot["regobs"]), 3)
            send.assert_not_called()


if __name__ == "__main__":
    unittest.main()
