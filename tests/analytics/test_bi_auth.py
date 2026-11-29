import sys
from types import ModuleType
from unittest.mock import Mock

import pytest

from services.analytics.bi_auth import acquire_access_token


@pytest.fixture
def identity(monkeypatch):
    azure = ModuleType("azure")
    module = ModuleType("azure.identity")
    module.ManagedIdentityCredential = Mock()
    monkeypatch.setitem(sys.modules, "azure", azure)
    monkeypatch.setitem(sys.modules, "azure.identity", module)
    return module.ManagedIdentityCredential


@pytest.mark.parametrize("client_id", [None, "managed-client"])
def test_acquire(identity, client_id):
    credential = identity.return_value
    credential.get_token.return_value.token = "mock-token"
    assert acquire_access_token(client_id) == "mock-token"
    identity.assert_called_once_with(client_id=client_id)
    credential.get_token.assert_called_once_with(
        "https://analysis.windows.net/powerbi/api/.default"
    )
    credential.close.assert_called_once()


def test_empty_token(identity):
    credential = identity.return_value
    credential.get_token.return_value.token = ""
    with pytest.raises(ValueError, match="Empty access token"):
        acquire_access_token()
    credential.close.assert_called_once()


def test_auth_failure(identity):
    credential = identity.return_value
    credential.get_token.side_effect = RuntimeError("Authentication failed")
    with pytest.raises(RuntimeError):
        acquire_access_token()
    credential.close.assert_called_once()
