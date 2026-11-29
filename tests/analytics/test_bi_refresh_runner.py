from unittest.mock import Mock, patch

import pytest

from services.analytics.bi_refresh_runner import run_refresh
from services.analytics.bi_refresh_state import read_checkpoint, save_checkpoint


@pytest.mark.parametrize("status", ["failed", "unconfirmed", "blocked"])
def test_unresolved_intent(tmp_path, status):
    save_checkpoint(tmp_path, "b" * 64, "old")
    with patch("services.analytics.bi_refresh_runner.orchestrate_refresh") as run:
        run.return_value = {"status": status}
        assert run_refresh(Mock(), "snapshots", tmp_path)["status"] == status
        assert read_checkpoint(tmp_path) == "b" * 64
        assert (tmp_path / "pending.refresh").exists()
        assert run_refresh(Mock(), "snapshots", tmp_path)["status"] == "blocked"
        run.assert_called_once()


def test_success(tmp_path):
    with patch("services.analytics.bi_refresh_runner.orchestrate_refresh") as run:
        run.return_value = {"status": "completed", "confirmed_snapshot": "a" * 64,
                            "request_id": "r1"}
        assert run_refresh(Mock(), "snapshots", tmp_path)["status"] == "completed"
        assert read_checkpoint(tmp_path) == "a" * 64
        assert not (tmp_path / "pending.refresh").exists()


def test_noop(tmp_path):
    with patch("services.analytics.bi_refresh_runner.orchestrate_refresh") as run:
        run.return_value = {"status": "noop"}
        assert run_refresh(Mock(), "snapshots", tmp_path)["status"] == "noop"
        assert not (tmp_path / "pending.refresh").exists()


def test_exception_preserves_intent(tmp_path):
    with patch("services.analytics.bi_refresh_runner.orchestrate_refresh") as run:
        run.side_effect = RuntimeError("connection lost")
        with pytest.raises(RuntimeError):
            run_refresh(Mock(), "snapshots", tmp_path)
        assert (tmp_path / "pending.refresh").exists()
        assert not (tmp_path / "refresh.lock").exists()
        assert run_refresh(Mock(), "snapshots", tmp_path)["status"] == "blocked"
        run.assert_called_once()
