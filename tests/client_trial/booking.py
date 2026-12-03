"""Interrupted implementation of the reservation store."""
from uuid import uuid4

SLOT = "2026-12-03T23:30:00.000Z"


def initialize(db):
    """Prepare the store at db. Calling this again must preserve reservations."""


def reservation(db, tenant, key, create):
    """Return an HTTP-style status and a JSON-compatible dictionary."""
    if not create:
        return 404, {"error": "Reservation not found"}
    return 201, {"slot": SLOT, "receipt": str(uuid4())}
