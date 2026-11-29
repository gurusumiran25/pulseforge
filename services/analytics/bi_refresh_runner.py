"""Run one refresh under a shared-filesystem dataset lock."""
import os
from pathlib import Path

from services.analytics.bi_orchestrator import orchestrate_refresh
from services.analytics.bi_refresh_state import (
    dataset_lock, read_checkpoint, save_checkpoint,
)


def run_refresh(service, snapshot_root, state_root, now=None):
    with dataset_lock(state_root):
        pending = Path(state_root) / "pending.refresh"
        if pending.exists():
            return {"status": "blocked", "reason": "unresolved refresh intent"}
        previous = read_checkpoint(state_root)
        with pending.open("x", encoding="utf-8") as handle:
            handle.write("Refresh intent; reconcile service history before clearing.\n")
            handle.flush()
            os.fsync(handle.fileno())
        result = orchestrate_refresh(
            service, snapshot_root, last_confirmed_snapshot=previous, now=now
        )
        if result["status"] == "completed":
            save_checkpoint(
                state_root, result["confirmed_snapshot"], result["request_id"]
            )
            pending.unlink()
        elif result["status"] == "noop":
            pending.unlink()
        return result
