"""Verify Firestore response handling independently of the emulator CI job."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples/scheduling-app"))
try:
    from booking_firestore import EmulatorReservations, StorageUnavailable
finally:
    sys.path.pop(0)


class FirestoreResponseTests(unittest.TestCase):
    def setUp(self):
        self.store = EmulatorReservations(str(uuid4()), "slot")
        self.exists = (409, {"error": {"status": "ALREADY_EXISTS"}})
        self.document = (200, {"fields": {
            name: {"stringValue": value}
            for name, value in {"key": "winner", "receipt": "receipt", "slot": "slot"}.items()
        }})

    def test_duplicate_reads_authoritative_receipt(self):
        with patch.object(self.store, "request", side_effect=[self.exists, self.document]) as api:
            self.assertEqual(self.store("studio", "winner", True), (200, {"receipt": "receipt", "slot": "slot"}))
            create, read = api.call_args_list
            self.assertEqual(create.args[1], self.store.root + "/studio/slots?documentId=appointment")
            self.assertEqual(read.args, ("GET", self.store.root + "/studio/slots/appointment"))

    def test_different_key_cannot_read_receipt(self):
        with patch.object(self.store, "request", side_effect=[self.exists, self.document, self.document]):
            self.assertEqual(self.store("studio", "other", True)[0], 409)
            self.assertEqual(self.store("studio", "other", False)[0], 404)

    def test_unconfirmed_conflict_is_retryable(self):
        for responses in ([(409, {"error": {"status": "ABORTED"}})], [self.exists, (503, {})],
                          [self.exists, (404, {})], [self.exists, (200, {})]):
            with self.subTest(responses=responses), patch.object(self.store, "request", side_effect=responses):
                with self.assertRaises(StorageUnavailable):
                    self.store("studio", "winner", True)
