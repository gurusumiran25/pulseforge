import pytest

from services.analytics.bi_refresh_monitor import can_start_refresh, inspect_refresh


def history(*records):
    return {"body": {"value": list(records)}}


@pytest.mark.parametrize("status,expected", [
    ("Completed", "completed"), ("Failed", "failed"),
    ("Disabled", "failed"), ("Cancelled", "failed"),
    ("Unknown", "pending"), ("InProgress", "pending"),
    ("NotStarted", "pending"), ("Unexpected", "unconfirmed"),
])
def test_lifecycle(status, expected):
    assert inspect_refresh(history({"requestId": "r1", "status": status}), "r1") == expected


def test_exact_identity():
    row = {"requestId": "r2", "status": "Completed"}
    assert inspect_refresh(history(row), "r1") == "unconfirmed"
    assert inspect_refresh(history(row, row), "r2") == "unconfirmed"
    with pytest.raises(ValueError):
        inspect_refresh(history(row), "")


@pytest.mark.parametrize("status,allowed", [
    ("Completed", True), ("Failed", True), ("Cancelled", True),
    ("Disabled", True), ("Unknown", False), ("InProgress", False),
    ("NotStarted", False), ("Unexpected", False), (None, False),
])
def test_concurrency_guard(status, allowed):
    assert can_start_refresh(history(
        {"status": "Completed"}, {"status": status}
    )) is allowed


def test_empty_history():
    assert can_start_refresh(history())
    assert inspect_refresh(history(), "r1") == "unconfirmed"
