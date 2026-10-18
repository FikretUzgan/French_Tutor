"""Strict JSON helper tests (IS_PLANI.md Faz 3) - no network, fake clients only."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from services import llm


class FakeCompletions:
    """Replays canned contents in order; records the requests."""

    def __init__(self, contents):
        self.contents = list(contents)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        content = self.contents.pop(0) if self.contents else ""
        payload = {"choices": [{"message": {"content": content}}]}
        return SimpleNamespace(model_dump=lambda: payload)


class FakeClient:
    def __init__(self, contents):
        self.chat = SimpleNamespace(completions=FakeCompletions(contents))


SCHEMA = {
    "type": "object",
    "properties": {
        "score": {"type": "number", "minimum": 0, "maximum": 100},
        "verdict": {"type": "string", "enum": ["good", "bad"]},
    },
    "required": ["score", "verdict"],
    "additionalProperties": False,
}


# -- extract_json ------------------------------------------------------------


def test_extract_json_accepts_plain_fenced_and_wrapped_replies():
    assert llm.extract_json('{"a": 1}') == {"a": 1}
    assert llm.extract_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert llm.extract_json('Sure! Here it is:\n{"a": 1}\nHope that helps.') == {"a": 1}
    assert llm.extract_json("[1, 2, 3]") == [1, 2, 3]


def test_extract_json_keeps_strings_with_braces_intact():
    text = 'noise {"note": "use {curly} braces", "n": 2} tail'
    assert llm.extract_json(text) == {"note": "use {curly} braces", "n": 2}


def test_extract_json_rejects_prose_only():
    with pytest.raises(llm.LLMJSONError):
        llm.extract_json("I cannot help with that.")
    with pytest.raises(llm.LLMJSONError):
        llm.extract_json("")


# -- validate_json -----------------------------------------------------------


def test_validate_json_reports_missing_required_keys():
    problems = llm.validate_json({"score": 10}, SCHEMA)
    assert any("verdict is required" in problem for problem in problems)


def test_validate_json_checks_types_ranges_and_enums():
    assert llm.validate_json({"score": "high", "verdict": "good"}, SCHEMA)
    assert llm.validate_json({"score": 120, "verdict": "good"}, SCHEMA)
    assert llm.validate_json({"score": 10, "verdict": "maybe"}, SCHEMA)
    assert llm.validate_json({"score": 10, "verdict": "good"}, SCHEMA) == []


def test_validate_json_rejects_extra_keys_when_forbidden():
    problems = llm.validate_json({"score": 1, "verdict": "good", "bonus": 3}, SCHEMA)
    assert any("bonus is not allowed" in problem for problem in problems)


def test_validate_json_walks_arrays_and_nested_objects():
    schema = {
        "type": "object",
        "properties": {
            "errors": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "properties": {"wrong": {"type": "string"}},
                    "required": ["wrong"],
                },
            }
        },
        "required": ["errors"],
    }
    assert llm.validate_json({"errors": []}, schema)
    assert llm.validate_json({"errors": [{"note": "x"}]}, schema)
    assert llm.validate_json({"errors": [{"wrong": "je suis allé"}]}, schema) == []


# -- json_call ---------------------------------------------------------------


def test_json_call_returns_the_parsed_object():
    client = FakeClient(['{"score": 80, "verdict": "good"}'])
    data = llm.json_call([{"role": "user", "content": "grade"}], schema=SCHEMA, client=client)
    assert data == {"score": 80, "verdict": "good"}

    request = client.chat.completions.requests[0]
    assert request["messages"][0]["role"] == "system"
    assert "JSON object" in request["messages"][0]["content"]
    assert request["messages"][-1]["content"] == "grade"


def test_json_call_retries_after_a_broken_reply():
    client = FakeClient([
        "Sorry, I cannot do JSON today.",
        '{"score": 55, "verdict": "bad"}',
    ])
    data = llm.json_call([{"role": "user", "content": "grade"}], schema=SCHEMA, client=client, retries=2)
    assert data["score"] == 55

    repair = client.chat.completions.requests[1]["messages"]
    assert repair[-2]["role"] == "assistant"
    assert "could not be used" in repair[-1]["content"]


def test_json_call_retries_after_a_schema_violation():
    client = FakeClient([
        '{"score": 200, "verdict": "fine"}',
        '{"score": 90, "verdict": "good"}',
    ])
    data = llm.json_call([{"role": "user", "content": "grade"}], schema=SCHEMA, client=client, retries=2)
    assert data == {"score": 90, "verdict": "good"}


def test_json_call_gives_up_after_the_retry_budget():
    client = FakeClient(["nope", "still nope"])
    with pytest.raises(llm.LLMJSONError):
        llm.json_call([{"role": "user", "content": "grade"}], schema=SCHEMA, client=client, retries=2)
    assert len(client.chat.completions.requests) == 2


def test_json_call_requires_an_object_not_an_array():
    client = FakeClient(["[1, 2]", "[3, 4]"])
    with pytest.raises(llm.LLMJSONError):
        llm.json_call([{"role": "user", "content": "grade"}], schema=None, client=client, retries=2)


def test_json_call_without_a_schema_still_parses():
    client = FakeClient(['{"ok": true}'])
    assert llm.json_call([{"role": "user", "content": "x"}], client=client) == {"ok": True}


# -- configuration / kill switch --------------------------------------------


def test_disabled_flag_hides_the_key(monkeypatch):
    from core.config import settings

    monkeypatch.setattr(settings, "LLM_API_KEY", "sk-test", raising=False)
    monkeypatch.setattr(settings, "LLM_DISABLED", True, raising=False)
    assert llm.is_configured() is False
    with pytest.raises(llm.LLMNotConfigured):
        llm.get_client()


def test_cached_client_is_dropped_when_the_key_disappears(monkeypatch):
    from core.config import settings

    monkeypatch.setattr(settings, "LLM_API_KEY", "sk-test", raising=False)
    monkeypatch.setattr(settings, "LLM_DISABLED", False, raising=False)
    monkeypatch.setattr(llm, "_client", SimpleNamespace(), raising=False)

    monkeypatch.setattr(settings, "LLM_API_KEY", "", raising=False)
    with pytest.raises(llm.LLMNotConfigured):
        llm.get_client()
    assert llm._client is None

class BoomThenOk:
    """First request rejects ``response_format`` like an older gateway."""

    def __init__(self, content):
        self.content = content
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        if len(self.requests) == 1:
            raise ValueError("Error code: 400 - unknown parameter: response_format")
        payload = {"choices": [{"message": {"content": self.content}}]}
        return SimpleNamespace(model_dump=lambda: payload)


def test_json_call_asks_for_json_mode_by_default():
    client = FakeClient(['{"ok": true}'])
    llm.json_call([{"role": "user", "content": "x"}], client=client)
    assert client.chat.completions.requests[0]["response_format"] == {"type": "json_object"}


def test_json_call_falls_back_when_the_gateway_rejects_json_mode():
    completions = BoomThenOk('{"ok": true}')
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))

    assert llm.json_call([{"role": "user", "content": "x"}], client=client) == {"ok": True}
    assert "response_format" in completions.requests[0]
    assert "response_format" not in completions.requests[1]

