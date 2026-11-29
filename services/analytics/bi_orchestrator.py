"""Refresh orchestration; caller must hold an exclusive dataset lock."""
from services.analytics.bi_refresh_monitor import can_start_refresh
from services.analytics.bi_refresh_plan import refresh_plan
from services.analytics.bi_refresh_wait import recovery_plan, wait_for_refresh


def orchestrate_refresh(service, root, last_confirmed_snapshot=None, now=None,
                        waiter=wait_for_refresh):
    plan = refresh_plan(root, last_confirmed_snapshot, now=now)
    if not can_start_refresh(service.refresh_history()):
        return {"status": "blocked", "reason": "unfinished refresh", "plan": plan}
    parameters = service.parameters()["body"]["value"]
    matches = [p for p in parameters if p.get("name") == "SnapshotId"]
    if len(matches) != 1:
        raise ValueError("Expected exactly one SnapshotId parameter")
    current = matches[0].get("currentValue")
    if plan["action"] == "noop" and current == plan["target_snapshot"]:
        return {"status": "noop", "plan": plan}
    if current != plan["target_snapshot"]:
        updated = service.update_snapshot(plan["target_snapshot"])
        if updated["status"] != 200:
            return {"status": "unconfirmed", "stage": "parameter_update", "plan": plan}
    readback = service.parameters()["body"]["value"]
    verified = [p for p in readback if p.get("name") == "SnapshotId"]
    if len(verified) != 1 or verified[0].get("currentValue") != plan["target_snapshot"]:
        return {"status": "unconfirmed", "stage": "parameter_readback", "plan": plan}
    if not can_start_refresh(service.refresh_history()):
        return {"status": "blocked", "reason": "unfinished refresh", "plan": plan}
    submitted = service.start_refresh()
    request_id = submitted.get("request_id")
    if submitted["status"] != 202 or not request_id:
        return {"status": "unconfirmed", "stage": "submission", "plan": plan}
    status = waiter(service, request_id)
    return {"status": status, "request_id": request_id, "plan": plan,
            "recovery": recovery_plan(status, last_confirmed_snapshot),
            "confirmed_snapshot": plan["target_snapshot"] if status == "completed" else None}
