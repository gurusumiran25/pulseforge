"""Power BI Service transport; caller supplies an authorized access token."""
import json
import re
from urllib.request import Request, urlopen
from uuid import UUID


class PowerBIService:
    def __init__(self, workspace_id, dataset_id, access_token):
        self.base = (
            "https://api.powerbi.com/v1.0/myorg/groups/"
            + str(UUID(workspace_id)) + "/datasets/" + str(UUID(dataset_id))
        )
        if not access_token or "\n" in access_token or "\r" in access_token:
            raise ValueError("Valid access token required")
        self._token = access_token

    def _request(self, path, method="GET", payload=None):
        request = Request(
            self.base + path,
            data=None if payload is None else json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + self._token,
                     "Content-Type": "application/json"},
            method=method,
        )
        with urlopen(request, timeout=30) as response:
            body = response.read()
            return {"status": response.status,
                    "request_id": response.headers.get("RequestId"),
                    "location": response.headers.get("Location"),
                    "body": json.loads(body) if body else None}

    def parameters(self):
        return self._request("/parameters")

    def update_snapshot(self, snapshot):
        if not re.fullmatch(r"[0-9a-f]{64}", snapshot):
            raise ValueError("Invalid snapshot ID")
        return self._request("/Default.UpdateParameters", "POST", {
            "updateDetails": [{"name": "SnapshotId", "newValue": snapshot}]
        })

    def start_refresh(self):
        return self._request("/refreshes", "POST", {"notifyOption": "NoNotification"})

    def refresh_history(self):
        return self._request("/refreshes?$top=10")
