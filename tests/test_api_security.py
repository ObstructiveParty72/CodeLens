import pytest
from fastapi import HTTPException
from backend.main import require_api_key, validate_repository_target


def test_api_requires_configured_key(monkeypatch):
    monkeypatch.delenv("CODELENS_API_KEY", raising=False)
    with pytest.raises(HTTPException) as exc:
        require_api_key(None)
    assert exc.value.status_code == 503


def test_api_rejects_wrong_key(monkeypatch):
    monkeypatch.setenv("CODELENS_API_KEY", "expected-secret")
    with pytest.raises(HTTPException) as exc:
        require_api_key("wrong-secret")
    assert exc.value.status_code == 401


def test_api_accepts_correct_key(monkeypatch):
    monkeypatch.setenv("CODELENS_API_KEY", "expected-secret")
    assert require_api_key("expected-secret") is None


def test_api_rejects_non_github_remote():
    with pytest.raises(HTTPException) as exc:
        validate_repository_target("https://example.com/owner/repo.git")
    assert exc.value.status_code == 400
