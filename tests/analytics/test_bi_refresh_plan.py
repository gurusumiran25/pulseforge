from unittest.mock import patch

import pytest

from services.analytics.bi_refresh_plan import refresh_plan


@pytest.mark.parametrize("previous,action", [(None, "update_parameter_then_refresh"),
    ("b" * 64, "update_parameter_then_refresh"), ("a" * 64, "noop")])
def test_refresh_plan(previous, action):
    with patch("services.analytics.bi_refresh_plan.verify_refresh", return_value={
        "snapshot": "a" * 64, "latest_event_utc": "2026-11-29T00:00:00+00:00"
    }) as verify:
        plan = refresh_plan("snapshot-root", previous)
    verify.assert_called_once_with("snapshot-root", now=None)
    assert plan["action"] == action
    assert plan["target_snapshot"] == "a" * 64
    assert plan["previous_snapshot"] == previous
    assert plan["requires_serial_execution"]
    assert not plan["service_execution_verified"]


def test_invalid_snapshot_blocks_plan():
    with patch("services.analytics.bi_refresh_plan.verify_refresh",
               side_effect=ValueError("Invalid snapshot")):
        with pytest.raises(ValueError, match="Invalid snapshot"):
            refresh_plan("snapshot-root")
