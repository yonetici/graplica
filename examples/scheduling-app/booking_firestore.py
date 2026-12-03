"""Store the demo's single slot per team in the local Firestore emulator."""
import json
from http.client import HTTPConnection, HTTPException
from uuid import UUID, uuid4


class StorageUnavailable(Exception):
    pass


class EmulatorReservations:
    def __init__(self, namespace, slot):
        # UUID validation keeps each acceptance run in its own collection tree.
        self.root = ("/v1/projects/demo-graplica/databases/(default)/documents/"
                     f"runs/{UUID(namespace)}/teams")
        self.slot = slot

    def request(self, method, path, body=None):
        connection = HTTPConnection("127.0.0.1", 8080, timeout=5)
        try:
            connection.request(method, path, body=json.dumps(body) if body else None,
                               headers={"Content-Type": "application/json", "Authorization": "Bearer owner"})
            response = connection.getresponse()
            return response.status, json.load(response)
        except (OSError, HTTPException, ValueError) as error:
            raise StorageUnavailable from error
        finally:
            connection.close()

    def __call__(self, tenant, key, create):
        collection = f"{self.root}/{tenant}/slots"
        if create:
            receipt = str(uuid4())
            values = {"key": key, "receipt": receipt, "slot": self.slot}
            fields = {name: {"stringValue": value} for name, value in values.items()}
            status, data = self.request("POST", collection + "?documentId=appointment", {"fields": fields})
            if status in (200, 201):
                return 201, {"receipt": receipt, "slot": self.slot}
            if status != 409 or data.get("error", {}).get("status") != "ALREADY_EXISTS":
                raise StorageUnavailable
        status, data = self.request("GET", collection + "/appointment")
        if status == 404 and not create:
            return 404, {"error": "Reservation not found"}
        if status != 200:
            raise StorageUnavailable
        try:
            fields = data["fields"]
            if fields["key"]["stringValue"] == key:
                return 200, {name: fields[name]["stringValue"] for name in ("receipt", "slot")}
        except (KeyError, TypeError) as error:
            raise StorageUnavailable from error
        if create:
            return 409, {"error": "This appointment has already been reserved"}
        return 404, {"error": "Reservation not found"}
