"""API wiring for LLM grading (IS_PLANI.md Faz 3) - no network."""

from __future__ import annotations

import pytest
import threading
import db_core
from fastapi import FastAPI
from fastapi.testclient import TestClient

import routers.curriculum as curriculum_router_module
import routers.homework as homework_router_module
import routers.speaking as speaking_router_module
from services import curriculum_service, llm


@pytest.fixture()
def client(tmp_path):
    from core.database import get_db_path

    assert get_db_path().parent == tmp_path
    db_core.init_db()
    db_core.set_app_setting("starting_level", "B2.2")
    app = FastAPI()
    app.include_router(curriculum_router_module.router)
    app.include_router(homework_router_module.router)
    app.include_router(speaking_router_module.router)
    return TestClient(app)


def _graded(score, **extra):
    payload = {
        "correct": score >= 60,
        "almost_correct": 40 <= score < 60,
        "empty": False,
        "lenient": False,
        "expected": [],
        "explanation": "",
        "feedback": "Graded by rubric.",
        "pending": False,
        "model_answer": "Un modele.",
        "rubric": ["task", "grammar"],
        "details": {"score": float(score), "criteria": {"task": score / 2, "grammar": score / 2}},
        "graded_by": "llm",
    }
    payload.update(extra)
    return payload


# -- /check -----------------------------------------------------------------


def test_open_item_is_graded_when_the_llm_answers(client, monkeypatch):
    threads = {}

    @client.app.middleware("http")
    async def track_loop(request, call_next):
        threads["loop"] = threading.get_ident()
        return await call_next(request)

    def grade(item, answer, level=""):
        threads["grader"] = threading.get_ident()
        return _graded(80)

    monkeypatch.setattr(curriculum_router_module, "_grade_open_item", grade)

    response = client.post("/api/curriculum/check", json={"item_id": "d145-p12", "answer": "Mon texte."})
    assert response.status_code == 200
    assert threads["grader"] != threads["loop"]
    body = response.json()

    assert body["pending"] is False
    assert body["correct"] is True
    assert body["graded_by"] == "llm"
    assert body["details"]["score"] == 80.0
    assert body["attempt_id"]  # the graded attempt is stored


def test_open_item_stays_pending_when_grading_fails(client, monkeypatch):
    def boom(item, answer, level=""):
        raise llm.LLMError("gateway down")

    monkeypatch.setattr(curriculum_router_module, "_grade_open_item", boom)

    body = client.post("/api/curriculum/check", json={"item_id": "d145-p12", "answer": "x"}).json()
    assert body["pending"] is True
    assert "gateway down" in body["grading_error"]
    assert body["attempt_id"] is None


def test_open_item_stays_pending_without_a_key(client, monkeypatch):
    monkeypatch.setattr(curriculum_router_module, "_grade_open_item", lambda *a, **k: None)
    body = client.post("/api/curriculum/check", json={"item_id": "d145-p12", "answer": "x"}).json()
    assert body["pending"] is True
    assert body["model_answer"]  # the UI still shows a model answer


# -- exam -------------------------------------------------------------------


def _exam_answers(day):
    exam = curriculum_service.exam_payload(day)
    answers = {}
    for section in exam["sections"]:
        for item in section["items"]:
            if item["type"] in {"write_free", "speak_read"}:
                answers[item["id"]] = "Mon texte libre."
                continue
            expected = item.get("answer")
            if isinstance(expected, list):
                answers[item["id"]] = expected[0] if expected else ""
            elif isinstance(expected, bool):
                answers[item["id"]] = expected
            else:
                answers[item["id"]] = expected if expected is not None else ""
    return exam, answers


def test_exam_completes_when_production_sections_are_graded(client, monkeypatch):
    exam, answers = _exam_answers(160)

    def grade(item, answer, level=""):
        score = {"PE": 88, "PO": 70}[item.get("section", "").split(":")[-1]]
        return _graded(score)

    monkeypatch.setattr(curriculum_router_module, "_grade_open_item", grade)

    body = client.post(
        "/api/curriculum/exam/submit", json={"day": 160, "answers": answers, "record": False}
    ).json()

    assert body["completed"] is True
    assert body["pending_points"] == 0
    assert body["passed"] is True

    by_code = {section["code"]: section for section in body["sections"]}
    # PE: one 25-point task scored 88 -> 22 points
    assert by_code["PE"]["earned"] == pytest.approx(22.0)
    # PO: two 12.5-point tasks scored 70 -> 17.5 points
    assert by_code["PO"]["earned"] == pytest.approx(17.5)
    assert body["earned_points"] == pytest.approx(by_code["CO"]["earned"] + by_code["CE"]["earned"] + 22.0 + 17.5)


def test_exam_records_partial_credit_for_rubric_items(client, monkeypatch):
    exam, answers = _exam_answers(160)
    monkeypatch.setattr(
        curriculum_router_module, "_grade_open_item", lambda item, answer, level="": _graded(60)
    )

    body = client.post(
        "/api/curriculum/exam/submit", json={"day": 160, "answers": answers, "record": False}
    ).json()

    by_code = {section["code"]: section for section in body["sections"]}
    assert by_code["PE"]["earned"] == pytest.approx(15.0)
    assert by_code["PO"]["earned"] == pytest.approx(15.0)
    # 60/100 still clears the DELF section minimum (5/25 -> 3 points at 60%)
    assert body["completed"] is True


# -- homework ---------------------------------------------------------------


def test_homework_submit_stores_a_review(client, monkeypatch):
    monkeypatch.setattr(
        homework_router_module,
        "_review",
        lambda lesson_id, text: {
            "text_score": 78.0,
            "audio_score": None,
            "passed": True,
            "grammar_feedback": "Watch the agreement.",
            "vocabulary_feedback": "Good range.",
            "pronunciation_feedback": None,
            "overall_feedback": "Solid effort.",
            "corrections": [],
        },
    )

    body = client.post(
        "/api/homework/submit",
        json={"lesson_id": "v3-d141", "homework_text": "Mon texte.", "user_id": 1},
    ).json()

    assert body["status"] == "submitted"
    assert body["feedback"]["text_score"] == 78.0
    assert body["feedback"]["passed"] is True


def test_homework_submit_degrades_without_a_key(client):
    body = client.post(
        "/api/homework/submit",
        json={"lesson_id": "v3-d141", "homework_text": "Mon texte.", "user_id": 1},
    ).json()

    assert body["status"] == "submitted"
    assert body["feedback"]["pending"] is True


def test_homework_check_returns_503_without_a_key(client):
    response = client.post(
        "/api/homework/check", json={"lesson_id": "v3-d141", "homework_text": "Mon texte."}
    )
    assert response.status_code == 503


# -- speaking ---------------------------------------------------------------


def test_roleplay_feedback_endpoint_uses_the_llm(client, monkeypatch):
    from services import grading

    monkeypatch.setattr(
        grading,
        "roleplay_feedback",
        lambda scenario, history, level=None: {
            "summary": "Bonne conversation.",
            "corrections": [{"wrong": "je suis allé", "right": "je suis allée", "why": "accord"}],
            "tip": "Parle plus lentement.",
            "score": 72.0,
        },
    )

    body = client.post(
        "/api/speaking/roleplay/feedback",
        json={"scenario": "Time capsule", "history": [{"role": "user", "content": "Bonjour"}], "level": "A2"},
    ).json()

    assert body["summary"] == "Bonne conversation."
    assert body["corrections"][0]["right"] == "je suis allée"


def test_roleplay_turn_returns_503_without_a_key(client):
    response = client.post(
        "/api/speaking/roleplay",
        json={"scenario": "Cafe", "message": "Bonjour, un cafe s'il vous plait."},
    )
    assert response.status_code == 503


def test_legacy_speaking_feedback_alias_returns_503_without_a_key(client):
    response = client.post(
        "/api/speaking/feedback",
        json={"scenario": "Cafe", "targets": [], "transcribed_text": "Bonjour"},
    )
    assert response.status_code == 503
