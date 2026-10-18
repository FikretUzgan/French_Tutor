"""Weakness tracking (derived from attempts) and review cards for missed quiz items."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import db_core
import db_curriculum
import db_srs
from core.config import settings
from routers import curriculum as curriculum_router_module
from routers import srs as srs_router_module
from routers import vocabulary as vocabulary_router_module
from services import curriculum_service, vocab_practice, weakness

TMP_DIR = Path(__file__).resolve().parent / "_tmp"
NOW = datetime(2026, 10, 18, 9, 0, 0)


@pytest.fixture()
def db(monkeypatch):
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"weak_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    db_curriculum.init_tables(force=True)
    db_srs.init_tables(force=True)
    db_core.init_db()
    db_core.set_app_setting("starting_level", "B2.2")
    yield db_file
    for leftover in TMP_DIR.glob(db_file.name + "*"):
        leftover.unlink(missing_ok=True)


@pytest.fixture()
def client(db):
    app = FastAPI()
    for module in (curriculum_router_module, srs_router_module, vocabulary_router_module):
        app.include_router(module.router)
    return TestClient(app)


def attempt(day: int, correct: bool, skill: str = "grammar", n: int = 1) -> None:
    for _ in range(n):
        db_curriculum.record_attempt(
            week=curriculum_service.day_to_week(day), day=day,
            item_id=f"d{day}-q01", skill=skill, correct=correct,
        )


# -- weakness tracking -------------------------------------------------------

def test_no_attempts_no_weaknesses(db):
    result = weakness.weaknesses()
    assert result["tags"] == [] and result["skills"] == []
    assert weakness.review_suggestions() == []


def test_topic_needs_three_attempts_before_it_is_judged(db):
    attempt(141, False, n=2)
    assert weakness.weaknesses()["tags"] == []
    attempt(141, False)
    tag = weakness.weaknesses()["tags"][0]
    assert tag["tag"] == "futur_simple" and tag["attempts"] == 3 and tag["weak"] is True


def test_topic_comes_from_the_days_first_tag_and_merges_days(db):
    attempt(141, True, n=3)           # 100 %
    attempt(142, False, n=3)          # 0 %
    tag = weakness.weaknesses()["tags"][0]  # both days share futur_simple
    assert tag["tag"] == "futur_simple"
    assert (tag["attempts"], tag["correct"], tag["accuracy"]) == (6, 3, 0.5)
    assert tag["days"] == [142, 141]  # worst day first


def test_review_day_counts_under_its_real_topic_not_under_review(db):
    attempt(145, False, n=3)          # day 145 is tagged [review, futur_simple]
    tags = weakness.weaknesses()["tags"]
    assert [t["tag"] for t in tags] == ["futur_simple"] and tags[0]["days"] == [145]


def test_good_accuracy_is_not_weak(db):
    attempt(141, True, n=8)
    attempt(141, False, n=2)          # 80 %
    tag = weakness.weaknesses()["tags"][0]
    assert tag["accuracy"] == 0.8 and tag["weak"] is False
    assert weakness.review_suggestions() == []


def test_only_the_recent_window_counts_so_topics_recover(db):
    attempt(141, False, n=10)
    attempt(141, True, n=weakness.WINDOW)   # the old mistakes fall out of the window
    tag = weakness.weaknesses()["tags"][0]
    assert tag["attempts"] == weakness.WINDOW and tag["accuracy"] == 1.0
    assert weakness.review_suggestions() == []


def test_skills_are_tracked_and_sorted_weakest_first(db):
    attempt(141, True, skill="grammar", n=3)
    attempt(141, False, skill="listening", n=3)
    skills = weakness.weaknesses()["skills"]
    assert [s["skill"] for s in skills] == ["listening", "grammar"]
    assert skills[0]["weak"] is True and skills[1]["weak"] is False


def test_weaknesses_endpoint(client):
    attempt(141, False, n=3)
    data = client.get("/api/curriculum/weaknesses").json()
    assert data["tags"][0]["tag"] == "futur_simple"
    assert data["threshold"] == 0.7


# -- item cards ---------------------------------------------------------------

def test_wrong_quiz_answer_creates_a_review_card_due_tomorrow(client):
    result = client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "acheterai"}).json()
    assert result["correct"] is False and result["review_card_created"] is True
    card = db_srs.get_card_by_card_id("d141-q03")
    assert card["kind"] == "item" and card["day"] == 141 and card["week"] == 29
    assert datetime.fromisoformat(card["next_review_date"]) > datetime.now() + timedelta(hours=23)


def test_correct_answer_creates_no_card(client):
    result = client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "achèterai"}).json()
    assert result["correct"] is True and "review_card_created" not in result
    assert db_srs.get_card_by_card_id("d141-q03") is None


def test_practice_items_and_non_replayable_items_never_become_cards(client):
    for item_id, answer in (("d141-p03", "x"),      # practice, not quiz
                            ("d141-q05", "x"),      # listen_mcq
                            ("d141-q07", "x")):     # rule
        result = client.post("/api/curriculum/check", json={"item_id": item_id, "answer": answer}).json()
        assert result["review_card_created"] is False
    assert db_srs.get_srs_items(kind="item") == []


def test_second_miss_does_not_duplicate_the_card(client):
    for _ in range(2):
        client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "x"})
    assert len(db_srs.get_srs_items(kind="item")) == 1


def test_unrecorded_checks_make_no_card(client):
    client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "x", "record": False})
    assert db_srs.get_srs_items() == []


def test_missed_exam_item_becomes_a_card_when_replayable(db):
    item = {**curriculum_service.find_item("d141-q02"), "day": 141}
    assert vocab_practice.register_missed_item(item, now=NOW) is True
    assert vocab_practice.register_missed_item(item, now=NOW) is False  # already there
    reading = {"id": "d160-q09", "type": "mcq", "text": "A passage", "day": 160}
    assert vocab_practice.register_missed_item(reading) is False        # needs its text


def test_item_question_shapes_and_no_answer_leak(db):
    for item_id in ("d141-q01", "d141-q02", "d141-q06"):
        db_srs.add_item_card(item_id, 141, now=NOW - timedelta(days=2))
    session = vocab_practice.practice_questions("daily", now=NOW)
    by_id = {q["card_id"]: q for q in session["questions"]}
    assert set(by_id) == {"d141-q01", "d141-q02", "d141-q06"}
    assert by_id["d141-q01"]["options"] == ["prendrons", "prenderons", "prendrerons"]  # mcq keeps its own
    assert by_id["d141-q02"]["options"] == []                    # fill_blank is typed
    assert by_id["d141-q06"]["options"] == ["vrai", "faux"]
    for question in by_id.values():
        assert question["kind"] == "item"
        assert question["question"].startswith("Review")
    assert "finirez" not in by_id["d141-q02"]["question"]
    assert "correct_answer" not in by_id["d141-q02"]


def test_item_card_answers_are_graded_and_reschedule(db):
    db_srs.add_item_card("d141-q03", 141, now=NOW - timedelta(days=2))
    almost = vocab_practice.check("d141-q03", "acheterai", "daily", now=NOW)
    assert almost["almost_correct"] is True and almost["correct"] is False

    wrong = vocab_practice.check("d141-q03", "x", "daily", now=NOW)
    assert wrong["correct_answer"] == "achèterai" and "achèterai" in wrong["feedback"]

    right = vocab_practice.check("d141-q03", "achèterai", "daily", now=NOW)
    assert right["correct"] is True and right["srs"]["repetitions"] == 1
    assert right["kind"] == "item" and right["audio_text"] == ""


def test_vocabulary_views_ignore_item_cards(client):
    attempt(141, True)
    client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "x"})
    stats = client.get("/api/vocabulary/stats").json()
    assert stats["total_vocab"] == 5 and stats["review_items"] == 1
    words = client.get("/api/vocabulary").json()["words"]
    assert len(words) == 5 and all(w["kind"] == "word" for w in words)
    srs = client.get("/api/srs/stats").json()
    assert srs["total_items"] == 6 and srs["by_kind"] == {"word": 5, "item": 1}
    items = client.get("/api/srs/items").json()["items"]
    assert {i["kind"] for i in items} == {"word", "item"}


def test_vocabulary_stats_weak_topics_come_from_attempts(client):
    attempt(141, False, n=3)
    topics = client.get("/api/vocabulary/stats").json()["weak_topics"]
    assert topics[0]["topic"] == "futur_simple" and topics[0]["accuracy_percentage"] == 0.0
    assert topics[0]["days"] == [141]


# -- exam ---------------------------------------------------------------------

def test_exam_result_proposes_weak_topics_as_review(client):
    attempt(141, False, n=3)
    payload = client.post("/api/curriculum/exam/submit", json={"day": 160, "answers": {}}).json()
    suggestions = payload["review_suggestions"]
    assert [s["tag"] for s in suggestions] == ["futur_simple"]  # the exam itself is no topic
    assert suggestions[0]["days"] == [141]


def test_exam_answers_count_for_skills_but_not_for_topics(client):
    client.post("/api/curriculum/exam/submit", json={"day": 160, "answers": {}})
    data = client.get("/api/curriculum/weaknesses").json()
    assert data["tags"] == []
    assert data["skills"] and all(s["weak"] for s in data["skills"])


def test_exam_without_weak_topics_has_empty_suggestions(client):
    payload = client.post("/api/curriculum/exam/submit", json={"day": 160, "answers": {}}).json()
    assert payload["review_suggestions"] == [] or all(
        s["tag"] != "futur_simple" for s in payload["review_suggestions"]
    )


# -- schema migration ---------------------------------------------------------

def test_cards_table_created_before_item_cards_gets_the_kind_column(monkeypatch):
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"migrate_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    try:
        conn = sqlite3.connect(db_file)
        conn.execute(
            """CREATE TABLE vocab_cards (
                srs_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL DEFAULT 1,
                card_id TEXT NOT NULL, week INTEGER, day INTEGER, status TEXT NOT NULL DEFAULT 'new',
                repetitions INTEGER NOT NULL DEFAULT 0, interval_days INTEGER NOT NULL DEFAULT 0,
                ease_factor REAL NOT NULL DEFAULT 2.5, lapses INTEGER NOT NULL DEFAULT 0,
                correct_count INTEGER NOT NULL DEFAULT 0, wrong_count INTEGER NOT NULL DEFAULT 0,
                next_review_date TEXT NOT NULL, last_reviewed TEXT, created_at TEXT NOT NULL,
                UNIQUE (user_id, card_id))"""
        )
        conn.execute(
            "INSERT INTO vocab_cards (card_id, week, day, next_review_date, created_at) "
            "VALUES ('v0701', 29, 141, 'x', 'x')"
        )
        conn.commit()
        conn.close()

        db_srs.init_tables(force=True)
        assert db_srs.get_card_by_card_id("v0701")["kind"] == "word"
    finally:
        for leftover in TMP_DIR.glob(db_file.name + "*"):
            leftover.unlink(missing_ok=True)
