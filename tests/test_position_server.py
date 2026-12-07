"""Tester den felles vurderingsloggen via HTTP og en midlertidig database."""

from contextlib import contextmanager
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from position_server import ENDPOINT, create_server


@contextmanager
def running_server(database, **options):
    with create_server(("127.0.0.1", 0), database, **options) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{ENDPOINT}"
        finally:
            server.shutdown()
            thread.join()


def submit(url, entry):
    request = Request(url, json.dumps(entry).encode(), {"Content-Type": "application/json"})
    with urlopen(request, timeout=5) as response:
        return json.load(response)


def read_log(url):
    with urlopen(url, timeout=5) as response:
        return json.load(response)


class PositionServerTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "positions.sqlite3"
        self.entry = {
            "id": str(uuid4()), "title": "Prøvesak", "target": "test",
            "basis": json.dumps(["test"] + [None] * 7), "reason": "Kontrollert",
            "decision": "corrected", "coordinates": [61.1, 5.2],
        }

    def test_shared_log_persists_and_accepts_reset(self):
        with running_server(self.database) as url:
            self.assertTrue(submit(url, self.entry)["saved"])
            submit(url, self.entry)
            self.assertEqual(len(read_log(url)["entries"]), 1)
        with running_server(self.database) as url:
            self.assertEqual(read_log(url)["entries"][0]["coordinates"], [61.1, 5.2])
            reset = dict(self.entry, id=str(uuid4()), decision="reset")
            submit(url, reset)
            self.assertEqual([e["decision"] for e in read_log(url)["entries"]], ["corrected", "reset"])

    def test_bad_coordinates_and_read_only(self):
        with running_server(self.database) as url:
            with self.assertRaises(HTTPError) as error:
                submit(url, dict(self.entry, coordinates=[True, 5.2]))
            self.assertEqual(error.exception.code, 400)
        with running_server(self.database, read_only=True) as url:
            self.assertEqual(read_log(url), {"entries": [], "writable": False})
            with self.assertRaises(HTTPError) as error:
                submit(url, self.entry)
            self.assertEqual(error.exception.code, 403)
