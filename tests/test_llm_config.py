"""LLM configuration and the Deploy gateway client (no network by default)."""

from __future__ import annotations

import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.config import settings
from routers import system as system_router_module
from services import llm

ROOT = Path(__file__).resolve().parent.parent

EXPECTED_BASE_URL = "https://api.deploy.com/api/v1"
EXPECTED_MODEL = "deepseek-ai/deepseek-v4.1-flash-1214"


# -- configuration -----------------------------------------------------------

def test_settings_point_at_the_verified_gateway():
    assert settings.LLM_BASE_URL.rstrip("/") == EXPECTED_BASE_URL
    assert settings.LLM_MODEL == EXPECTED_MODEL


def test_env_example_documents_the_same_gateway():
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert f"LLM_BASE_URL={EXPECTED_BASE_URL}" in example
    assert f"LLM_MODEL={EXPECTED_MODEL}" in example


def test_local_env_matches_the_gateway_and_has_no_key():
    env_file = ROOT / ".env"
    if not env_file.is_file():
        pytest.skip("no local .env")
    env = env_file.read_text(encoding="utf-8")
    assert f"LLM_BASE_URL={EXPECTED_BASE_URL}" in env
    assert f"LLM_MODEL={EXPECTED_MODEL}" in env
    # the key belongs in data/api.txt, never in a config file
    assert "LLM_API_KEY=sk_" not in env


def test_llm_status_endpoint_hides_the_key():
    app = FastAPI()
    app.include_router(system_router_module.router)
    payload = TestClient(app).get("/api/llm/status").json()

    assert payload["base_url"] == EXPECTED_BASE_URL
    assert payload["model"] == EXPECTED_MODEL
    assert payload["method"] == "chat.completions"
    # consistency, not presence: the suite stays green with or without a key
    assert payload["configured"] is llm.is_configured()
    assert "api_key" not in payload
    if settings.LLM_API_KEY:  # empty string is trivially 'in' everything
        assert settings.LLM_API_KEY not in str(payload)


def test_not_configured_without_a_key(monkeypatch):
    monkeypatch.setattr(settings, "LLM_API_KEY", "", raising=False)
    assert llm.is_configured() is False
    with pytest.raises(llm.LLMNotConfigured):
        llm.chat([{"role": "user", "content": "Bonjour"}])
    assert llm.client_info()["configured"] is False


# -- gateway response shape --------------------------------------------------

def test_unwrap_lifts_the_gateway_data_wrapper():
    wrapped = {"success": True, "data": {"choices": [{"message": {"content": "Bonjour"}}]}}
    assert llm.unwrap(wrapped)["choices"][0]["message"]["content"] == "Bonjour"

    plain = {"choices": [{"message": {"content": "Salut"}}]}
    assert llm.unwrap(plain) is not plain  # copied, not mutated
    assert llm.unwrap(plain)["choices"][0]["message"]["content"] == "Salut"


class FakeCompletions:
    def __init__(self, payload):
        self.payload = payload
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return SimpleNamespace(model_dump=lambda: self.payload)


class FakeClient:
    def __init__(self, payload):
        self.chat = SimpleNamespace(completions=FakeCompletions(payload))


def test_chat_reads_content_from_the_wrapped_body():
    payload = {"success": True, "data": {"choices": [{"message": {"content": "  Bonjour !  "}}]}}
    client = FakeClient(payload)

    assert llm.chat([{"role": "user", "content": "Bonjour"}], client=client) == "Bonjour !"

    request = client.chat.completions.requests[0]
    assert request["model"] == EXPECTED_MODEL
    assert request["messages"] == [{"role": "user", "content": "Bonjour"}]


def test_chat_floors_the_token_budget():
    payload = {"choices": [{"message": {"content": "ok"}}]}
    client = FakeClient(payload)
    llm.chat([{"role": "user", "content": "Salut"}], max_tokens=5, client=client)
    assert client.chat.completions.requests[0]["max_tokens"] == llm.MIN_MAX_TOKENS


def test_chat_rejects_an_empty_body():
    client = FakeClient({"success": True, "data": {"choices": []}})
    with pytest.raises(llm.LLMError):
        llm.chat([{"role": "user", "content": "Bonjour"}], client=client)


def test_chat_rejects_empty_content():
    client = FakeClient({"choices": [{"message": {"content": "   "}}]})
    with pytest.raises(llm.LLMError):
        llm.chat([{"role": "user", "content": "Bonjour"}], client=client)


def test_chat_requires_at_least_one_message():
    with pytest.raises(ValueError):
        llm.chat([], client=FakeClient({"choices": [{"message": {"content": "x"}}]}))


# -- optional real call ------------------------------------------------------

@pytest.mark.skipif(os.getenv("RUN_LLM_TESTS") != "1", reason="set RUN_LLM_TESTS=1 for the live gateway test")
def test_live_gateway_answers_with_the_configured_model():
    text = llm.chat(
        [
            {"role": "system", "content": "Tu es un professeur de français."},
            {"role": "user", "content": "Dis bonjour en une phrase."},
        ],
        max_tokens=128,
    )
    assert text.strip()
