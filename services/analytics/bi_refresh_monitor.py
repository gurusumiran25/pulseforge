"""Fail-closed refresh history inspection; no automatic retry or rollback."""


def inspect_refresh(history, request_id):
    if not request_id:
        raise ValueError("Refresh request identity required")
    records = history["body"]["value"]
    matches = [row for row in records if row.get("requestId") == request_id]
    if len(matches) != 1:
        return "unconfirmed"
    status = matches[0].get("status")
    return {
        "Completed": "completed",
        "Failed": "failed",
        "Disabled": "failed",
        "Cancelled": "failed",
        "Unknown": "pending",
        "InProgress": "pending",
        "NotStarted": "pending",
    }.get(status, "unconfirmed")


def can_start_refresh(history):
    """Conservatively block when any returned refresh is not terminal."""
    records = history["body"]["value"]
    terminal = {"Completed", "Failed", "Disabled", "Cancelled"}
    return all(row.get("status") in terminal for row in records)
