"""Run one refresh under a shared-filesystem dataset lock."""
from services.analytics.bi_orchestrator import orchestrate_refresh
from services.analytics.bi_refresh_state import (
    dataset_lock, read_checkpoint, save_checkpoint,
)


def run_refresh(service, snapshot_root, state_root, now=None):
    with dataset_lock(state_root):
        previous = read_checkpoint(state_root)
        result = orchestrate_refresh(
            service, snapshot_root, last_confirmed_snapshot=previous, now=now
        )
        if result["status"] == "completed":
            save_checkpoint(
                state_root, result["confirmed_snapshot"], result["request_id"]
            )
        return result
