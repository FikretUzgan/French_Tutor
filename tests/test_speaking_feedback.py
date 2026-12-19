"""POST /api/curriculum/day/{day}/speaking-feedback: the AI tutor reviews what was said."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import curriculum as curriculum_router_module
from services import curriculum_service


@pytest.fixture(autouse=True)
def _open_every_level(monkeypatch):
    """Free speaking starts at day 101 (A2.1), behind the A1 level exams; the gate is tested elsewhere."""
    monkeypatch.setattr(curriculum_router_module, "guard_day", lambda day, user_id=1: None)


@pytest.fixture()
def client():
    app = FastAPI()
    app.include_router(curriculum_router_module.router)
    return TestClient(app)


def free_speaking_day() -> int:
    """A lesson whose speaking task has no sentence to read (role-play / free talk)."""
    for day in range(1, 200):
        speaking = (curriculum_service.find_day(day)[1].get("sections") or {}).get("SPEAKING")
        if isinstance(speaking, dict) and not speaking.get("reference"):
            return day
    raise AssertionError("no free speaking day found")


def test_the_transcript_is_graded_against_the_lesson_task(client, monkeypatch):
    day = free_speaking_day()
    seen = {}

    def fake_grade(**kwargs):
        seen.update(kwargs)
        return {"correct": True, "feedback": "Clear and polite.", "model_answer": "Bonjour !",
                "details": {"score": 80, "errors": [{"wrong": "je suis 22 ans", "right": "j'ai 22 ans", "why": "age uses avoir"}]}}

    monkeypatch.setattr(curriculum_router_module.grading, "grade_speaking", fake_grade)
    body = client.post(f"/api/curriculum/day/{day}/speaking-feedback",
                       json={"transcript": "Bonjour, je suis 22 ans."}).json()

    speaking = curriculum_service.find_day(day)[1]["sections"]["SPEAKING"]
    assert speaking["scenario"] in seen["prompt"]
    assert seen["transcript"] == "Bonjour, je suis 22 ans."
    assert body["details"]["score"] == 80 and body["graded_by"] == "llm"


def test_without_the_ai_tutor_the_review_is_pending(client):
    # tests run with the LLM disabled (tests/conftest.py)
    body = client.post(f"/api/curriculum/day/{free_speaking_day()}/speaking-feedback",
                       json={"transcript": "Bonjour."}).json()
    assert body["pending"] is True and body["grading_error"]


def test_an_empty_transcript_or_a_day_without_speaking_is_refused(client):
    assert client.post(f"/api/curriculum/day/{free_speaking_day()}/speaking-feedback",
                       json={"transcript": "  "}).status_code == 400
    no_speaking = next(d for d in range(1, 60)
                       if "SPEAKING" not in (curriculum_service.find_day(d)[1].get("sections") or {}))
    assert client.post(f"/api/curriculum/day/{no_speaking}/speaking-feedback",
                       json={"transcript": "Bonjour."}).status_code == 400
