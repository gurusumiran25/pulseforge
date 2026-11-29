import sys
from unittest.mock import patch

import pytest

from services.analytics.bi_refresh_cli import main


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr(sys, "argv", [
        "refresh", "--snapshot-root", "snapshots", "--state-root", "state", "--execute"
    ])
    monkeypatch.setenv("POWERBI_WORKSPACE_ID", "workspace")
    monkeypatch.setenv("POWERBI_DATASET_ID", "dataset")
    monkeypatch.setenv("POWERBI_ACCESS_TOKEN", "sensitive-test-value")


@pytest.mark.parametrize("status,code", [
    ("completed", 0), ("noop", 0), ("failed", 1),
    ("blocked", 1), ("unconfirmed", 1),
])
def test_exit_status(configured, capsys, status, code):
    with patch("services.analytics.bi_refresh_cli.PowerBIService") as client:
        with patch("services.analytics.bi_refresh_cli.run_refresh") as run:
            run.return_value = {"status": status}
            assert main() == code
            client.assert_called_once_with("workspace", "dataset", "sensitive-test-value")
    assert "sensitive-test-value" not in capsys.readouterr().out


def test_explicit_authorization(configured, monkeypatch):
    monkeypatch.setattr(sys, "argv", sys.argv[:-1])
    with patch("services.analytics.bi_refresh_cli.PowerBIService") as client:
        with pytest.raises(SystemExit) as error:
            main()
        assert error.value.code == 2
        client.assert_not_called()


def test_missing_credentials(configured, monkeypatch, capsys):
    monkeypatch.delenv("POWERBI_ACCESS_TOKEN")
    assert main() == 1
    assert "KeyError" in capsys.readouterr().out


def test_sanitized_error(configured, capsys):
    with patch("services.analytics.bi_refresh_cli.PowerBIService") as client:
        client.side_effect = RuntimeError("sensitive-test-value")
        assert main() == 1
    output = capsys.readouterr().out
    assert "RuntimeError" in output
    assert "sensitive-test-value" not in output
