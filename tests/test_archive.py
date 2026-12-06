import json
import tempfile
import unittest
from pathlib import Path

from archive_store import update_archive
from fetch import article_key


class ArchiveTests(unittest.TestCase):
    def test_initialisering_deduplisering_og_bevart_historikk(self):
        old = {"id": "legacy", "url": "https://news.google.com/rss/articles/ABC?oc=5", "title": "Tidlig"}
        revised = {**old, "id": "stable", "url": "https://news.google.com/rss/articles/ABC", "title": "Revidert"}
        previous = {"articles": [old], "traffic": [{"id": "road-old", "valid_to": "2026-12-01T00:00:00Z"}]}
        snapshot = {"articles": [revised], "regobs": [{"id": "regobs-1", "stop": [60.5, 5.5]}],
                    "indirect_positions": {"stable": {"coordinates": [60.5, 5.5], "source_record_id": "regobs-1"}}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "archive.json"
            self.assertTrue(update_archive(path, previous, snapshot, "2026-12-06T00:00:00Z", article_key))
            baseline = path.read_bytes()
            self.assertFalse(update_archive(path, {}, snapshot, "2026-12-07T00:00:00Z", article_key))
            self.assertFalse(update_archive(path, {}, {}, "2026-12-08T00:00:00Z", article_key))
            self.assertEqual(path.read_bytes(), baseline)
            archive = json.loads(baseline)
            self.assertEqual(archive["started"], "2026-12-06T00:00:00Z")
            self.assertEqual([row["record"]["id"] for row in archive["records"]], ["stable", "regobs-1", "road-old"])
            self.assertEqual(archive["records"][0]["indirect"]["source_record_id"], "regobs-1")

    def test_ukjent_arkiv_overskrives_ikke(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "archive.json"
            path.write_text('{"version":99}')
            with self.assertRaises(ValueError):
                update_archive(path, {}, {}, "", article_key)
            self.assertEqual(path.read_text(), '{"version":99}')
