"""The dead Gemini integration is gone: key, config field, health flag and call sites."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.config import settings
from services import llm
from routers import speaking as speaking_module
from routers import system as system_module
from services import ai_service, llm

ROOT = Path(__file__).resolve().parent.parent


def test_settings_no_longer_has_the_gemini_key():
    assert not hasattr(settings, "GEMINI_API_KEY")


def test_env_files_are_free_of_the_gemini_key():
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "GEMINI" not in example

    env_file = ROOT / ".env"
    if env_file.is_file():
        assert "GEMINI" not in env_file.read_text(encoding="utf-8")


def test_no_module_reads_the_gemini_key():
    for name in ("main.py", "api_helpers.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "GEMINI_API_KEY" not in text, name
    for name in ("core/config.py", "routers/system.py", "routers/speaking.py", "services/ai_service.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "GEMINI_API_KEY" not in text, name


def test_health_reports_the_llm_not_the_gemini_key():
    app = FastAPI()
    app.include_router(system_module.router)
    payload = TestClient(app).get("/api/health").json()

    assert payload["status"] == "ok"
    assert payload["llm_configured"] is llm.is_configured()
    assert payload["llm_model"] == (settings.LLM_MODEL if llm.is_configured() else None)
    assert "api_key_loaded" not in payload
    if settings.LLM_API_KEY:  # empty string is trivially 'in' everything
        assert settings.LLM_API_KEY not in str(payload)


def test_legacy_gemini_client_raises_a_clear_error():
    with pytest.raises(RuntimeError) as excinfo:
        ai_service._get_genai_client()
    assert "retired" in str(excinfo.value)
    assert "services/llm.py" in str(excinfo.value)


def test_scenario_endpoint_uses_the_new_llm(monkeypatch):
    monkeypatch.setattr(
        speaking_module.llm,
        "chat",
        lambda *args, **kwargs: "**Scenario Title**\nÀ la boulangerie",
    )
    app = FastAPI()
    app.include_router(speaking_module.router)
    payload = TestClient(app).get("/api/speaking/random-scenario").json()

    assert payload["success"] is True
    assert payload["scenario"].startswith("**Scenario Title**")
    assert payload["location"]


def test_scenario_endpoint_degrades_when_the_llm_is_not_configured(monkeypatch):
    """No LLM: the tab still gets a task for the current week (no dead button)."""

    def boom(*args, **kwargs):
        raise llm.LLMNotConfigured("no key")

    monkeypatch.setattr(speaking_module.llm, "chat", boom)
    app = FastAPI()
    app.include_router(speaking_module.router)
    response = TestClient(app).get("/api/speaking/random-scenario")

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["source"] == "fallback"
    assert payload["scenario"]
    assert payload["targets"]
    assert payload["level"] and payload["week"]
