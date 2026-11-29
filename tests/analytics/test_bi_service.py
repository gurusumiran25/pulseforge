import json
from unittest.mock import patch
from urllib.error import HTTPError

import pytest

from services.analytics.bi_service import PowerBIService

WORKSPACE = "11111111-1111-4111-8111-111111111111"
DATASET = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def service():
    return PowerBIService(WORKSPACE, DATASET, "test-token")


@pytest.mark.parametrize("method,path,verb,payload", [
    ("parameters", "/parameters", "GET", None),
    ("start_refresh", "/refreshes", "POST", {"notifyOption": "NoNotification"}),
    ("refresh_history", "/refreshes?$top=10", "GET", None),
])
def test_requests(service, method, path, verb, payload):
    with patch("services.analytics.bi_service.urlopen") as send:
        response = send.return_value.__enter__.return_value
        response.status = 202
        response.headers = {"RequestId": "request-1"}
        response.read.return_value = b""
        result = getattr(service, method)()
        request = send.call_args.args[0]
        assert request.full_url == service.base + path
        assert request.get_method() == verb
        assert request.get_header("Authorization") == "Bearer test-token"
        assert (json.loads(request.data) if request.data else None) == payload
        assert send.call_args.kwargs["timeout"] == 30
        assert result["request_id"] == "request-1"


def test_snapshot_parameter(service):
    with patch("services.analytics.bi_service.urlopen") as send:
        response = send.return_value.__enter__.return_value
        response.read.return_value = b""
        response.headers = {}
        service.update_snapshot("a" * 64)
        request = send.call_args.args[0]
        assert request.full_url.endswith("/Default.UpdateParameters")
        assert json.loads(request.data) == {
            "updateDetails": [{"name": "SnapshotId", "newValue": "a" * 64}]
        }


@pytest.mark.parametrize("snapshot", ["../bad", "A" * 64, "a" * 63])
def test_invalid_snapshot(service, snapshot):
    with patch("services.analytics.bi_service.urlopen") as send:
        with pytest.raises(ValueError, match="Invalid snapshot"):
            service.update_snapshot(snapshot)
        send.assert_not_called()


@pytest.mark.parametrize("status", [401, 403, 429, 500])
def test_failed_refresh_not_retried(service, status):
    with patch("services.analytics.bi_service.urlopen") as send:
        send.side_effect = HTTPError(service.base, status, "failure", {}, None)
        with pytest.raises(HTTPError) as error:
            service.start_refresh()
        assert error.value.code == status
        assert send.call_count == 1


@pytest.mark.parametrize("token", ["", "bad\nheader", "bad\rheader"])
def test_invalid_token(token):
    with pytest.raises(ValueError):
        PowerBIService(WORKSPACE, DATASET, token)
