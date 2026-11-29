import json

import pytest

from services.analytics.bi_refresh_state import (
    dataset_lock, read_checkpoint, save_checkpoint,
)


def test_exclusive_lock(tmp_path):
    with dataset_lock(tmp_path):
        with pytest.raises(FileExistsError):
            with dataset_lock(tmp_path):
                pytest.fail("Second lock acquired")
    with dataset_lock(tmp_path):
        assert (tmp_path / "refresh.lock").exists()
    assert not (tmp_path / "refresh.lock").exists()


def test_lock_released_on_exception(tmp_path):
    with pytest.raises(RuntimeError):
        with dataset_lock(tmp_path):
            raise RuntimeError("failure")
    assert not (tmp_path / "refresh.lock").exists()


def test_checkpoint_roundtrip(tmp_path):
    assert read_checkpoint(tmp_path) is None
    with dataset_lock(tmp_path):
        save_checkpoint(tmp_path, "a" * 64, "r1")
        assert read_checkpoint(tmp_path) == "a" * 64
        save_checkpoint(tmp_path, "b" * 64, "r2")
    assert read_checkpoint(tmp_path) == "b" * 64
    assert json.loads((tmp_path / "checkpoint.json").read_text())["request_id"] == "r2"


@pytest.mark.parametrize("state", [
    {"version": 2, "snapshot": "a" * 64},
    {"version": 1, "snapshot": "../bad"},
    {},
])
def test_corrupt_checkpoint(tmp_path, state):
    (tmp_path / "checkpoint.json").write_text(json.dumps(state))
    with pytest.raises(ValueError):
        read_checkpoint(tmp_path)


@pytest.mark.parametrize("snapshot,request_id", [("bad", "r1"), ("a" * 64, "")])
def test_invalid_save_preserves_checkpoint(tmp_path, snapshot, request_id):
    save_checkpoint(tmp_path, "b" * 64, "r0")
    with pytest.raises(ValueError):
        save_checkpoint(tmp_path, snapshot, request_id)
    assert read_checkpoint(tmp_path) == "b" * 64
