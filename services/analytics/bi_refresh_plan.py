"""Prepare a refresh plan without performing authenticated Service operations."""
from services.analytics.bi_refresh import verify_refresh


def refresh_plan(root, current_snapshot=None, now=None):
    verified = verify_refresh(root, now=now)
    target = verified["snapshot"]
    return {
        "target_snapshot": target,
        "previous_snapshot": current_snapshot,
        "action": "noop" if current_snapshot == target else "update_parameter_then_refresh",
        "parameter": "SnapshotId",
        "latest_event_utc": verified["latest_event_utc"],
        "requires_serial_execution": True,
        "service_execution_verified": False,
    }
