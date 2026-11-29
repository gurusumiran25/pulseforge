from unittest.mock import Mock

import pytest

from services.analytics.bi_refresh_wait import recovery_plan, wait_for_refresh


@pytest.mark.parametrize("terminal,expected", [
    ("Completed", "completed"), ("Failed", "failed"),
])
def test_terminal_refresh(terminal, expected):
    service = Mock()
    service.refresh_history.side_effect = [
        {"body": {"value": [{"requestId": "r1", "status": "Unknown"}]}},
        {"body": {"value": [{"requestId": "r1", "status": terminal}]}},
    ]
    elapsed = [0]

    def sleep(seconds):
        elapsed[0] += seconds

    assert wait_for_refresh(service, "r1", timeout=30, interval=5,
                            clock=lambda: elapsed[0], sleep=sleep) == expected
    assert elapsed[0] == 5
    assert service.refresh_history.call_count == 2
    service.start_refresh.assert_not_called()


def test_timeout():
    service = Mock()
    service.refresh_history.return_value = {"body": {"value": []}}
    elapsed = [0]

    def sleep(seconds):
        elapsed[0] += seconds

    assert wait_for_refresh(service, "r1", timeout=12, interval=5,
                            clock=lambda: elapsed[0], sleep=sleep) == "unconfirmed"
    assert elapsed[0] == 12
    assert service.refresh_history.call_count == 3
    service.start_refresh.assert_not_called()


@pytest.mark.parametrize("request_id,timeout,interval", [
    ("", 30, 5), ("r1", 0, 5), ("r1", 30, 0),
])
def test_invalid_bounds(request_id, timeout, interval):
    service = Mock()
    with pytest.raises(ValueError):
        wait_for_refresh(service, request_id, timeout=timeout, interval=interval)
    service.refresh_history.assert_not_called()


@pytest.mark.parametrize("status,previous,action", [
    ("completed", "a" * 64, "none"),
    ("failed", "a" * 64, "verify_previous_snapshot_then_restore"),
    ("failed", None, "manual_reconciliation"),
    ("unconfirmed", "a" * 64, "manual_reconciliation"),
    ("pending", "a" * 64, "manual_reconciliation"),
])
def test_recovery(status, previous, action):
    plan = recovery_plan(status, previous)
    assert plan["action"] == action
    if action != "none":
        assert plan["retry_allowed"] is False
    if action == "verify_previous_snapshot_then_restore":
        assert plan["snapshot"] == previous
