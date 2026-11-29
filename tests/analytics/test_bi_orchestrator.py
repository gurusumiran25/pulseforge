from unittest.mock import Mock, patch

import pytest

from services.analytics.bi_orchestrator import orchestrate_refresh

TARGET = "a" * 64
PREVIOUS = "b" * 64


@pytest.fixture
def service():
    client = Mock()
    client.refresh_history.return_value = {"body": {"value": []}}
    client.parameters.return_value = {"body": {"value": [
        {"name": "SnapshotId", "currentValue": PREVIOUS}
    ]}}
    def update(snapshot):
        client.parameters.return_value["body"]["value"][0]["currentValue"] = snapshot
        return {"status": 200}

    client.update_snapshot.side_effect = update
    client.start_refresh.return_value = {"status": 202, "request_id": "r1"}
    return client


@pytest.fixture
def plan():
    with patch("services.analytics.bi_orchestrator.refresh_plan") as mocked:
        mocked.return_value = {"target_snapshot": TARGET,
                               "action": "update_parameter_then_refresh"}
        yield mocked.return_value


@pytest.mark.parametrize("status", ["completed", "failed", "unconfirmed"])
def test_refresh(service, plan, status):
    waiter = Mock(return_value=status)
    result = orchestrate_refresh(service, "root", PREVIOUS, waiter=waiter)
    service.update_snapshot.assert_called_once_with(TARGET)
    service.start_refresh.assert_called_once_with()
    waiter.assert_called_once_with(service, "r1")
    assert result["status"] == status
    assert result["confirmed_snapshot"] == (TARGET if status == "completed" else None)


def test_active_refresh(service, plan):
    service.refresh_history.return_value = {"body": {"value": [{"status": "Unknown"}]}}
    assert orchestrate_refresh(service, "root")["status"] == "blocked"
    service.update_snapshot.assert_not_called()
    service.start_refresh.assert_not_called()


def test_noop(service, plan):
    plan["action"] = "noop"
    service.parameters.return_value["body"]["value"][0]["currentValue"] = TARGET
    assert orchestrate_refresh(service, "root", TARGET)["status"] == "noop"
    service.start_refresh.assert_not_called()


def test_parameter_failure(service, plan):
    service.update_snapshot.side_effect = None
    service.update_snapshot.return_value = {"status": 500}
    assert orchestrate_refresh(service, "root")["stage"] == "parameter_update"
    service.start_refresh.assert_not_called()


def test_missing_request_identity(service, plan):
    service.start_refresh.return_value = {"status": 202}
    waiter = Mock()
    assert orchestrate_refresh(service, "root", waiter=waiter)["status"] == "unconfirmed"
    waiter.assert_not_called()
    service.start_refresh.assert_called_once()


def test_missing_parameter(service, plan):
    service.parameters.return_value = {"body": {"value": []}}
    with pytest.raises(ValueError, match="SnapshotId"):
        orchestrate_refresh(service, "root")
    service.start_refresh.assert_not_called()


def test_stale_readback(service, plan):
    service.update_snapshot.side_effect = None
    service.update_snapshot.return_value = {"status": 200}
    result = orchestrate_refresh(service, "root")
    assert result["stage"] == "parameter_readback"
    service.start_refresh.assert_not_called()


def test_late_active_refresh(service, plan):
    service.refresh_history.side_effect = [
        {"body": {"value": []}},
        {"body": {"value": [{"status": "Unknown"}]}},
    ]
    assert orchestrate_refresh(service, "root")["status"] == "blocked"
    service.start_refresh.assert_not_called()
