"""Fresh grammar drills stay in studied lessons and keep answer keys private."""

import json
import random

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import db_curriculum
import db_grammar
from routers.grammar import router
from services import grammar_practice


def study(day: int, user_id: int = 1) -> None:
    db_curriculum.record_attempt(week=(day - 1) // 5 + 1, day=day,
                                 item_id=f"d{day:03}-p01", correct=True, user_id=user_id)


def fake_generator(monkeypatch):
    calls = []
    serial = 0

    def generate(messages, **kwargs):
        nonlocal serial
        brief = json.loads(messages[-1]["content"])
        calls.append(brief)
        day = brief["studied_lessons"][-1]["day"]
        questions = []
        for _ in range(brief["question_count"]):
            serial += 1
            if serial % 3 == 1:
                questions.append({"day": day, "kind": "fill_blank",
                                  "prompt": f"Léa ____ {serial} livres. (avoir)",
                                  "answers": ["a"], "tokens": [],
                                  "explanation": "Elle a: present tense of avoir."})
            elif serial % 3 == 2:
                questions.append({"day": day, "kind": "translate",
                                  "prompt": f"She has {serial} books.",
                                  "answers": [f"Elle a {serial} livres."], "tokens": [],
                                  "explanation": "Use elle a with avoir."})
            else:
                questions.append({"day": day, "kind": "reorder",
                                  "prompt": "Put these words in order.",
                                  "answers": [f"Elle a {serial} livres."],
                                  "tokens": ["Elle", "a", str(serial), "livres."],
                                  "explanation": "Subject + verb + object."})
        return {"questions": questions}

    monkeypatch.setattr(grammar_practice.llm, "json_call", generate)
    monkeypatch.setattr(grammar_practice.llm, "is_configured", lambda: True)
    return calls


def test_scope_is_read_only_and_uses_studied_days(monkeypatch):
    assert grammar_practice.scope()["studied_days"] == []
    study(3)
    study(141)
    monkeypatch.setattr(grammar_practice.llm, "is_configured", lambda: True)
    scope = grammar_practice.scope()
    assert scope["studied_days"] == [3]
    assert scope["can_generate"] is True
    assert db_grammar.previous()[0] == set()  # opening tab did not generate a set


def test_each_session_is_new_and_answers_remain_on_server(monkeypatch):
    study(3)
    study(141)
    calls = fake_generator(monkeypatch)
    first = grammar_practice.questions(limit=6, rng=random.Random(2))
    second = grammar_practice.questions(limit=6, rng=random.Random(3))
    assert first["count"] == second["count"] == 6
    assert {q["question"] for q in first["questions"]}.isdisjoint(
        {q["question"] for q in second["questions"] if q["kind"] != "reorder"})
    assert {q["question_id"] for q in first["questions"]}.isdisjoint(
        {q["question_id"] for q in second["questions"]})
    assert all(q["day"] == 3 for q in first["questions"] + second["questions"])
    assert {q["kind"] for q in first["questions"]} == {"fill_blank", "translate", "reorder"}
    assert all("answers" not in q and "explanation" not in q for q in first["questions"])
    assert calls[1]["avoid_repeating"]
    assert len(db_grammar.previous()[0]) == 12


def test_generated_answer_is_graded_without_completing_lesson(monkeypatch):
    study(3)
    fake_generator(monkeypatch)
    data = grammar_practice.questions(limit=3)
    translate = next(q for q in data["questions"] if q["kind"] == "translate")
    stored = db_grammar.get(translate["question_id"])
    assert stored["answers"]
    result = grammar_practice.check(translate["question_id"], stored["answers"][0])
    assert result["correct"] is True
    attempts = db_curriculum.get_attempts(item_id=f"grammar:{translate['question_id']}")
    assert attempts[0]["section"] == "GRAMMAR_DRILL"
    assert "d003-q03" not in db_curriculum.item_progress()[3]
    with pytest.raises(grammar_practice.UnknownQuestion):
        grammar_practice.check(translate["question_id"], "x", user_id=2)


def test_natural_translation_alternative_is_checked_before_marking_wrong(monkeypatch):
    study(3)
    fake_generator(monkeypatch)
    data = grammar_practice.questions(limit=3)
    translate = next(q for q in data["questions"] if q["kind"] == "translate")
    monkeypatch.setattr(grammar_practice.llm, "json_call", lambda *args, **kwargs: {
        "correct": True, "feedback": "Correct equivalent sentence."})
    result = grammar_practice.check(translate["question_id"], "Elle possède 2 livres.")
    assert result["correct"] is True
    assert "equivalent" in result["feedback"]

    monkeypatch.setattr(grammar_practice.llm, "json_call", lambda *args, **kwargs: {
        "correct": False, "feedback": "The subject has changed."})
    wrong = grammar_practice.check(translate["question_id"], "Il possède 2 livres.")
    assert wrong["correct"] is False
    assert "subject" in wrong["feedback"]


def test_invalid_model_question_does_not_enter_deck(monkeypatch):
    study(3)
    monkeypatch.setattr(grammar_practice.llm, "is_configured", lambda: True)
    monkeypatch.setattr(grammar_practice.llm, "json_call", lambda *args, **kwargs: {
        "questions": [{"day": 141, "kind": "translate", "prompt": "Future tense",
                       "answers": ["Elle partira demain."], "tokens": [], "explanation": "Future."}]})
    with pytest.raises(grammar_practice.GenerationError):
        grammar_practice.questions(limit=1)
    assert db_grammar.previous()[0] == set()


def test_repeated_model_output_is_rejected(monkeypatch):
    study(3)
    monkeypatch.setattr(grammar_practice.llm, "is_configured", lambda: True)
    repeated = {"questions": [{"day": 3, "kind": "fill_blank",
                              "prompt": "Léa ____ deux livres rouges. (avoir)",
                              "answers": ["a"], "tokens": [],
                              "explanation": "Use elle a."}]}
    monkeypatch.setattr(grammar_practice.llm, "json_call", lambda *args, **kwargs: repeated)
    first = grammar_practice.questions(limit=1)
    assert first["count"] == 1
    with pytest.raises(grammar_practice.GenerationError):
        grammar_practice.questions(limit=1)
    assert len(db_grammar.previous()[0]) == 1


def test_routes_create_only_on_post(monkeypatch):
    study(3)
    fake_generator(monkeypatch)
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)
    scope = client.get("/api/grammar/scope")
    assert scope.status_code == 200 and scope.json()["can_generate"] is True
    assert db_grammar.previous()[0] == set()
    assert client.get("/api/grammar/practice").status_code == 405
    response = client.post("/api/grammar/practice", json={"limit": 3})
    assert response.status_code == 200 and response.json()["count"] == 3
    item = response.json()["questions"][0]
    stored = db_grammar.get(item["question_id"])
    correct = client.post("/api/grammar/check", json={"question_id": item["question_id"],
                                                    "user_answer": stored["answers"][0]})
    assert correct.status_code == 200 and correct.json()["correct"] is True
    assert client.post("/api/grammar/check", json={"question_id": "unknown",
                                                    "user_answer": "x"}).status_code == 404
