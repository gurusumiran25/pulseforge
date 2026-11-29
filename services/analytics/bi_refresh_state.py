"""Local durable checkpoint and fail-closed lock for a single dataset."""
import json
import os
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def dataset_lock(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    lock = root / "refresh.lock"
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.write(fd, str(os.getpid()).encode())
        yield
    finally:
        os.close(fd)
        lock.unlink()


def read_checkpoint(root):
    path = Path(root) / "checkpoint.json"
    if not path.exists():
        return None
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("version") != 1 or not re.fullmatch(
        r"[0-9a-f]{64}", state.get("snapshot", "")
    ):
        raise ValueError("Invalid refresh checkpoint")
    return state["snapshot"]


def save_checkpoint(root, snapshot, request_id):
    """Call only after correlated successful refresh, under dataset_lock."""
    if not re.fullmatch(r"[0-9a-f]{64}", snapshot) or not request_id:
        raise ValueError("Confirmed snapshot and request identity required")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=root, delete=False) as handle:
            temp = Path(handle.name)
            json.dump({"version": 1, "snapshot": snapshot,
                       "request_id": request_id}, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, root / "checkpoint.json")
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
