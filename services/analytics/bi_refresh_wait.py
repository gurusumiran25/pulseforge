"""Bounded polling; never resubmit an ambiguous refresh."""
import time

from services.analytics.bi_refresh_monitor import inspect_refresh


def wait_for_refresh(service, request_id, timeout=1800, interval=15,
                     clock=time.monotonic, sleep=time.sleep):
    if not request_id or timeout <= 0 or interval <= 0:
        raise ValueError("Request identity and positive polling bounds required")
    deadline = clock() + timeout
    while clock() < deadline:
        status = inspect_refresh(service.refresh_history(), request_id)
        if status in {"completed", "failed"}:
            return status
        remaining = deadline - clock()
        if remaining > 0:
            sleep(min(interval, remaining))
    return "unconfirmed"


def recovery_plan(status, previous_snapshot):
    if status == "completed":
        return {"action": "none"}
    if status != "failed" or not previous_snapshot:
        return {"action": "manual_reconciliation", "retry_allowed": False}
    return {"action": "verify_previous_snapshot_then_restore",
            "snapshot": previous_snapshot, "retry_allowed": False}
