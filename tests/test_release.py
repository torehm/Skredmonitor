import json
import tempfile
import unittest
from pathlib import Path

from release_preview import build_preview


class ReleaseTests(unittest.TestCase):
    def test_hele_innhentingen_bygger_forhandsvisning_og_historikk(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            build_preview(target)
            data = json.loads((target / "data.json").read_text(encoding="utf-8"))
            archive = json.loads((target / "archive.json").read_text(encoding="utf-8"))
            self.assertEqual(len(data["incident_proposals"]), 3)
            media = next(article for article in data["articles"] if article["url"].endswith("v1-fv53"))
            position = data["indirect_positions"][media["id"]]
            self.assertEqual(position["coordinates"], [61.45, 5.86])
            self.assertEqual(len(data["warnings"]), 2)
            self.assertIsNone(data["media_error"])
            self.assertTrue(all((target / asset).exists() for asset in ("index.html", "archive.mjs", "review.mjs")))
            self.assertEqual({row["category"] for row in archive["records"]}, {"media", "regobs", "traffic"})
            self.assertTrue(any(row.get("indirect") == position for row in archive["records"]))
            with self.assertRaises(FileExistsError):
                build_preview(target)
