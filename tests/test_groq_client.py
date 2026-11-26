import sys
from types import ModuleType, SimpleNamespace

import pytest

from llm.client import DEFAULT_GROQ_MODEL, LLMClient


def _fake_groq_module(captured):
    module = ModuleType("groq")

    class FakeGroq:
        def __init__(self, **kwargs):
            captured["init"] = kwargs
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def create(self, **kwargs):
            captured["request"] = kwargs
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Grounded answer"))])

    module.Groq = FakeGroq
    return module


def test_groq_client_uses_supported_default_model(monkeypatch):
    captured = {}
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setitem(sys.modules, "groq", _fake_groq_module(captured))

    client = LLMClient()
    answer = client.generate("What is this?", "Source: main.py")

    assert client.model == DEFAULT_GROQ_MODEL
    assert answer == "Grounded answer"
    assert captured["init"]["api_key"] == "test-key"
    assert captured["request"]["model"] == DEFAULT_GROQ_MODEL
    assert captured["request"]["temperature"] == 0


def test_groq_client_requires_api_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        LLMClient()


def test_groq_client_rejects_retired_llama_model(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    with pytest.raises(ValueError, match="retired"):
        LLMClient(model="llama-3.1-8b-instant")


def test_enterprise_override_can_use_retired_model(monkeypatch):
    captured = {}
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_ALLOW_RETIRED_MODEL", "true")
    monkeypatch.setitem(sys.modules, "groq", _fake_groq_module(captured))
    client = LLMClient(model="llama-3.1-8b-instant")
    assert client.model == "llama-3.1-8b-instant"


def test_groq_only_client_rejects_non_groq_provider(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    with pytest.raises(ValueError, match="Groq only"):
        LLMClient(provider="openai")


def test_workbench_is_groq_only_and_uses_rose_atelier_theme():
    from pathlib import Path
    app = Path("ui/app.py").read_text(encoding="utf-8")
    ask = Path("ui/pages/ask.py").read_text(encoding="utf-8")
    css = Path("ui/styles/theme.css").read_text(encoding="utf-8")
    assert 'GROQ_MODELS' in app
    assert 'provider = "Groq"' in ask
    assert "Gemini" not in app and "Gemini" not in ask
    assert "--rose:" in css and "radial-gradient(circle" in css
    assert "--paper:" in css and "--champagne:" in css
