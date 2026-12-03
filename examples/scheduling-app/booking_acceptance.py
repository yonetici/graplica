"""Exercise the local demo over HTTP using a disposable database."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
import tempfile
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4
import unittest

from booking_server import make_server, SLOT


@contextmanager
def running(db, namespace):
    with make_server(db, 0, emulator_namespace=namespace) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        try:
            teams = {team: credential for credential, team in server.credentials.items()}
            yield "http://127.0.0.1:%d" % server.server_port, teams
        finally:
            server.shutdown()
            thread.join()


def call(base, credential, key, method="PUT"):
    headers = {"Authorization": credential, "X-Appointment-UTC": SLOT}
    request = Request(base + "/api/reservations/" + key, headers=headers, method=method)
    try:
        response = urlopen(request, timeout=8)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


class BookingAcceptance(unittest.TestCase):
    firestore = False

    def setUp(self):
        self.namespace = str(uuid4()) if self.firestore else None

    def test_public_api_concurrency_replay_and_tenant_scope(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "appointments.sqlite"
            with running(db, self.namespace) as (base, teams):
                keys = [str(uuid4()), str(uuid4())]
                barrier = threading.Barrier(2)

                def attempt(key):
                    barrier.wait(timeout=5)
                    return call(base, teams["studio"], key)

                with ThreadPoolExecutor(max_workers=2) as pool:
                    results = list(pool.map(attempt, keys))
                self.assertEqual(sorted(code for code, _ in results), [201, 409])
                winner = next(i for i, (code, _) in enumerate(results) if code == 201)
                key, accepted = keys[winner], results[winner][1]
                self.assertEqual(call(base, teams["studio"], key), (200, accepted))
                self.assertEqual(call(base, teams["agency"], key, "GET")[0], 404)
                self.assertEqual(call(base, "invalid", key, "GET")[0], 401)
                # Even the same request key and slot form an independent booking in a second team.
                code, other = call(base, teams["agency"], key)
                self.assertEqual(code, 201)
                self.assertNotEqual(other["receipt"], accepted["receipt"])
            with running(db, self.namespace) as (base, teams):
                self.assertEqual(call(base, teams["studio"], key), (200, accepted))
                self.assertEqual(call(base, teams["agency"], key, "GET"), (200, other))
            if self.firestore:
                self.check_emulator_records(key, {"studio": accepted, "agency": other})
                return
            conn = sqlite3.connect(db)
            try:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM reservations").fetchone()[0], 2)
            finally:
                conn.close()

    def check_emulator_records(self, key, receipts):
        root = ("http://127.0.0.1:8080/v1/projects/demo-graplica/databases/(default)"
                f"/documents/runs/{self.namespace}/teams")
        for team, expected in receipts.items():
            collection = f"{root}/{team}/slots"
            request = Request(collection, headers={"Authorization": "Bearer owner"})
            with urlopen(request, timeout=5) as response:
                listing = json.load(response)
            self.assertFalse(listing.get("nextPageToken"))
            documents = listing["documents"]
            self.assertEqual(len(documents), 1)
            fields = documents[0]["fields"]
            self.assertEqual(fields["key"]["stringValue"], key)
            self.assertEqual(fields["receipt"]["stringValue"], expected["receipt"])
            self.assertEqual(fields["slot"]["stringValue"], SLOT)
            # The browser has no Firestore credentials. Its only entry is the booking API.
            with self.assertRaises(HTTPError) as denied:
                urlopen(collection + "/appointment", timeout=5)
            with denied.exception as response:
                self.assertEqual(response.code, 403)

    def test_concurrent_same_request_returns_one_receipt(self):
        with tempfile.TemporaryDirectory() as temp, running(Path(temp) / "demo.sqlite", self.namespace) as (base, teams):
            key = str(uuid4())
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(lambda _: call(base, teams["studio"], key), range(4)))
            self.assertEqual(sorted(code for code, _ in results), [200, 200, 200, 201])
            self.assertEqual(len({row["receipt"] for _, row in results}), 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firestore-emulator", action="store_true")
    BookingAcceptance.firestore = parser.parse_args().firestore_emulator
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BookingAcceptance)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():
        raise SystemExit(1)
    print("HTTP acceptance passed: slot collision, replay, restart and tenant isolation.")
