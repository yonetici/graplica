"""Local two-team appointment demo. Run with --db PATH and open a printed link."""
import argparse
from contextlib import closing
from functools import partial
from booking_firestore import EmulatorReservations, StorageUnavailable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
import sqlite3
from uuid import uuid4

SLOT = "2026-12-03T23:30:00.000Z"
REQUEST_PATH = re.compile(r"/api/reservations/([a-f0-9-]{36})")
ASSETS = {"/": ("confirm.html", "text/html"), "/confirm.js": ("confirm.js", "text/javascript")}


def initialize(db):
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS reservations (
            tenant TEXT NOT NULL, request_id TEXT NOT NULL, slot TEXT NOT NULL,
            receipt TEXT NOT NULL, PRIMARY KEY (tenant, request_id), UNIQUE (tenant, slot)
        )""")


def reservation(db, tenant, key, create):
    with closing(sqlite3.connect(db, timeout=5)) as conn, conn:
        if create:
            conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT receipt, slot FROM reservations WHERE tenant=? AND request_id=?",
                           (tenant, key)).fetchone()
        if row:
            return 200, {"receipt": row[0], "slot": row[1]}
        if not create:
            return 404, {"error": "Reservation not found"}
        receipt = str(uuid4())
        try:
            conn.execute("INSERT INTO reservations VALUES (?, ?, ?, ?)", (tenant, key, SLOT, receipt))
        except sqlite3.IntegrityError:
            return 409, {"error": "This appointment has already been reserved"}
        return 201, {"receipt": receipt, "slot": SLOT}


class Handler(BaseHTTPRequestHandler):
    def log_request(self, code="-", size="-"):
        # Booking request keys are in URLs. Keep only the method and result.
        self.log_message("%s %s", self.command, code)

    def respond(self, code, body, content_type="application/json"):
        if content_type == "application/json":
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def booking(self, create):
        match = REQUEST_PATH.fullmatch(self.path)
        if not match:
            return self.respond(404, {"error": "Unknown route"})
        tenant = self.server.credentials.get(self.headers.get("Authorization", ""))
        if not tenant:
            return self.respond(401, {"error": "Open a current team link"})
        if create and self.headers.get("X-Appointment-UTC") != SLOT:
            return self.respond(422, {"error": "Unknown appointment"})
        try:
            code, data = self.server.reserve(tenant, match[1], create)
        except (sqlite3.OperationalError, StorageUnavailable):
            return self.respond(503, {"error": "Storage unavailable. Retry the same request."})
        self.respond(code, data)

    def do_PUT(self):
        self.booking(True)

    def do_GET(self):
        if self.path in ASSETS:
            filename, mime = ASSETS[self.path]
            return self.respond(200, Path(__file__).with_name(filename).read_bytes(), mime)
        self.booking(False)


def make_server(db, port, *, emulator_namespace=None):
    if emulator_namespace is None:
        initialize(db)
        reserve = partial(reservation, db)
    else:
        reserve = EmulatorReservations(emulator_namespace, SLOT)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.reserve = reserve
    server.credentials = {"Bearer " + secrets.token_urlsafe(32): team for team in ("studio", "agency")}
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    storage = parser.add_mutually_exclusive_group(required=True)
    storage.add_argument("--db", type=Path)
    storage.add_argument("--firestore-emulator", action="store_true", help="Use local Firestore on port 8080")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    namespace = "00000000-0000-0000-0000-000000000001" if args.firestore_emulator else None
    with make_server(args.db, args.port, emulator_namespace=namespace) as server:
        for credential, team in server.credentials.items():
            print("%s: http://127.0.0.1:%d/#team=%s&token=%s" %
                  (team, server.server_port, team, credential.removeprefix("Bearer ")), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
