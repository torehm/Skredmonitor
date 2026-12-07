"""HTTP-tjeneste for felles kartkorrigeringer i Skredmonitor."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
from uuid import UUID


ENDPOINT = "/api/positions"
MAX_BODY = 16_384


def parse_entry(body):
    entry = json.loads(body)
    if not isinstance(entry, dict):
        raise ValueError("Ugyldig vurdering")
    for key, limit in (("id", 36), ("target", 512), ("title", 1024), ("basis", 8192), ("reason", 600)):
        value = entry.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            raise ValueError(f"Ugyldig felt: {key}")
    if str(UUID(entry["id"])) != entry["id"]:
        raise ValueError("Ugyldig ID")
    basis = json.loads(entry["basis"])
    if not isinstance(basis, list) or len(basis) != 8 or basis[0] != entry["target"]:
        raise ValueError("Ugyldig kartgrunnlag")

    result = {key: entry[key] for key in ("id", "target", "title", "basis", "reason")}
    decision = entry.get("decision")
    if decision == "corrected":
        point = entry.get("coordinates")
        if not isinstance(point, list) or len(point) != 2 or any(type(n) not in (int, float) for n in point):
            raise ValueError("Ugyldig kartpunkt")
        if not (59.4 <= point[0] <= 62.5 and 4 <= point[1] <= 8.5):
            raise ValueError("Kartpunkt utenfor Vestland")
        result["coordinates"] = point
    elif decision != "reset":
        raise ValueError("Ugyldig handling")

    return dict(result, decision=decision, kind="position", shared=True)


class PositionHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, database, origin, read_only, directory, **kwargs):
        self.database = database
        self.origin = origin
        self.read_only = read_only
        self.static = directory is not None
        super().__init__(*args, directory=str(directory), **kwargs)

    def api_response(self, status, value=None):
        body = json.dumps(value).encode() if value is not None else b""
        self.send_response(status)
        if self.origin and self.headers.get("Origin") == self.origin:
            self.send_header("Access-Control-Allow-Origin", self.origin)
        self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.api_response(204 if self.path == ENDPOINT else 404)

    def do_HEAD(self):
        if self.static and self.path != ENDPOINT:
            super().do_HEAD()
        else:
            self.send_error(404)

    def do_GET(self):
        if self.path != ENDPOINT:
            if self.static:
                super().do_GET()
            else:
                self.send_error(404)
            return
        try:
            with closing(sqlite3.connect(self.database)) as db:
                entries = [json.loads(row[0]) for row in db.execute("SELECT entry FROM positions ORDER BY seq")]
        except sqlite3.Error:
            self.api_response(503, {"error": "Vurderingsloggen er utilgjengelig."})
            return
        self.api_response(200, {"entries": entries, "writable": not self.read_only})

    def do_POST(self):
        if self.path != ENDPOINT:
            self.api_response(404)
            return
        if self.read_only:
            self.api_response(403, {"error": "Felles kartkorrigeringer er skrivebeskyttet."})
            return
        if self.headers.get_content_type() != "application/json":
            self.api_response(415)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if size < 1 or size > MAX_BODY:
                self.api_response(413)
                return
            entry = parse_entry(self.rfile.read(size))
            entry["at"] = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        except (ValueError, OverflowError, RecursionError):
            self.api_response(400, {"error": "Ugyldig kartkorrigering."})
            return
        try:
            with closing(sqlite3.connect(self.database)) as db, db:
                db.execute("INSERT INTO positions (id, entry) VALUES (?, ?) ON CONFLICT(id) DO NOTHING",
                           (entry["id"], json.dumps(entry)))
        except sqlite3.Error:
            self.api_response(503, {"error": "Vurderingsloggen er utilgjengelig."})
            return
        self.api_response(200, {"saved": True})


def create_server(address, database, *, origin=None, read_only=False, directory=None):
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS positions (
            seq INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, entry TEXT NOT NULL
        )""")
    handler = partial(PositionHandler, database=database, origin=origin,
                      read_only=read_only, directory=directory)
    return ThreadingHTTPServer(address, handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--origin", help="Tillatt nettleseropprinnelse ved separat nettsted")
    parser.add_argument("--read-only", action="store_true")
    parser.add_argument("--directory", type=Path, help="Valgfri katalog med statisk frontend")
    args = parser.parse_args()
    with create_server((args.bind, args.port), args.db, origin=args.origin,
                       read_only=args.read_only, directory=args.directory) as server:
        server.serve_forever()
