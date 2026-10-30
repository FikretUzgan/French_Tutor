"""Live gateway smoke tests - skipped unless ``RUN_LLM_LIVE=1``.

``python -m pytest tests/test_llm_live.py -q`` runs offline (skipped).
``$env:RUN_LLM_LIVE=1`` plus a real key in ``data/api.key`` runs the three calls
below; ``tools/eval_llm.py`` covers the wider prompt evaluation set.
"""

from __future__ import annotations

import os

import pytest

from core.config import settings
from services import grading, llm

LIVE = os.getenv("RUN_LLM_LIVE") == "1"
pytestmark = pytest.mark.skipif(not LIVE, reason="set RUN_LLM_LIVE=1 to call the gateway")


@pytest.fixture()
def live(monkeypatch):
    """Undo the suite-wide kill switch for this module only."""
    monkeypatch.setattr(settings, "LLM_DISABLED", False, raising=False)
    llm.reset_client()
    if not llm.is_configured():
        pytest.skip("no LLM key available")
    yield
    llm.reset_client()


def test_gateway_answers_a_plain_prompt(live):
    reply = llm.chat([{"role": "user", "content": "Réponds en français: bonjour"}], max_tokens=64)
    assert reply.strip()


def test_json_call_returns_schema_valid_json(live):
    schema = {
        "type": "object",
        "properties": {"word": {"type": "string"}, "count": {"type": "integer", "minimum": 1}},
        "required": ["word", "count"],
        "additionalProperties": False,
    }
    data = llm.json_call(
        [{"role": "user", "content": "Give one French word and the number 3."}],
        schema=schema,
        max_tokens=200,
    )
    assert isinstance(data["word"], str) and data["word"].strip()
    assert data["count"] == 3


def test_writing_grade_lands_in_the_expected_band(live):
    result = grading.grade_writing(
        prompt="Write two sentences: your name and where you live.",
        answer="Je m'appelle Selim. J'habite à Ankara.",
        level="A1.1",
        criteria=["task", "grammar"],
    )
    assert result["pending"] is False
    assert 60 <= result["details"]["score"] <= 100
    assert result["feedback"]
