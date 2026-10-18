"""SM-2 cards built from the v3 VOCABULARY blocks, plus the practice/SRS endpoints."""

from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import db_curriculum
import db_srs
from core.config import settings
from routers import homework as homework_router_module
from routers import srs as srs_router_module
from routers import vocabulary as vocabulary_router_module
from services import curriculum_service, vocab_practice

TMP_DIR = Path(__file__).resolve().parent / "_tmp"
NOW = datetime(2026, 10, 18, 9, 0, 0)

#: day 141 owns v0701..v0705 (futur simple, Week 29)
DAY = 141
FIRST_CARD = "v0701"  # l'avenir


@pytest.fixture()
def db(monkeypatch):
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"vocab_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    db_curriculum.init_tables(force=True)
    db_srs.init_tables(force=True)
    yield db_file
    for leftover in TMP_DIR.glob(db_file.name + "*"):
        leftover.unlink(missing_ok=True)


@pytest.fixture()
def client(db):
    app = FastAPI()
    for module in (srs_router_module, vocabulary_router_module, homework_router_module):
        app.include_router(module.router)
    return TestClient(app)


def study(day: int = DAY) -> None:
    """Pretend the learner answered one item of ``day``."""
    db_curriculum.record_attempt(
        week=curriculum_service.day_to_week(day), day=day, item_id=f"d{day}-p01", correct=True
    )


# -- SM-2 --------------------------------------------------------------------

def test_sm2_passing_reviews_grow_the_interval():
    rep, ease, interval = db_srs.sm2_next(0, 2.5, 0, 4)
    assert (rep, interval) == (1, 1)
    rep, ease, interval = db_srs.sm2_next(rep, ease, interval, 4)
    assert (rep, interval) == (2, 3)
    assert ease == 2.5  # quality 4 leaves the ease factor unchanged
    rep, ease, interval = db_srs.sm2_next(rep, ease, interval, 4)
    assert rep == 3 and interval == 8  # round(3 * 2.5)


def test_sm2_failure_restarts_the_card_and_lowers_ease():
    rep, ease, interval = db_srs.sm2_next(5, 2.5, 30, 1)
    assert (rep, interval) == (0, 1)
    assert ease < 2.5


def test_sm2_ease_never_drops_below_floor():
    ease = 2.5
    for _ in range(20):
        _, ease, _ = db_srs.sm2_next(0, ease, 1, 0)
    assert ease == 1.3


# -- cards come from studied days only ----------------------------------------

def test_no_attempts_means_no_cards(db):
    assert db_srs.sync_studied_days(now=NOW) == 0
    assert db_srs.get_srs_items() == []


def test_studied_day_creates_its_five_active_words_once(db):
    study()
    assert db_srs.sync_studied_days(now=NOW) == 5
    assert db_srs.sync_studied_days(now=NOW) == 0  # idempotent
    cards = db_srs.get_srs_items()
    assert [c["card_id"] for c in cards] == [f"v070{n}" for n in range(1, 6)]
    assert all(c["status"] == "new" and c["day"] == DAY and c["week"] == 29 for c in cards)


def test_unwritten_day_creates_nothing(db):
    unwritten_week = next(week for week in range(1, 500) if not curriculum_service.week_path(week).exists())
    study(day=unwritten_week * 5)
    assert db_srs.sync_studied_days(now=NOW) == 0


def test_lesson_id_scheduling_only_for_v3_days(db):
    assert db_srs.ensure_cards_for_lesson("v3-d141") == 5
    assert db_srs.ensure_cards_for_lesson("a2_imparfait_001") == 0


# -- reviews -----------------------------------------------------------------

def test_review_reschedules_and_counts(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    card = db_srs.get_srs_items()[0]

    up = db_srs.review_card(card["srs_id"], 4, now=NOW)
    assert up["status"] == "review" and up["repetitions"] == 1 and up["interval_days"] == 1
    assert up["next_review_date"] == (NOW + timedelta(days=1)).isoformat(timespec="seconds")
    assert up["correct_count"] == 1 and up["lapses"] == 0

    down = db_srs.review_card(card["srs_id"], 1, now=NOW)
    assert down["status"] == "learning" and down["repetitions"] == 0
    assert down["lapses"] == 1 and down["wrong_count"] == 1


def test_review_unknown_card_returns_none(db):
    assert db_srs.review_card(999, 4) is None


def test_due_list_puts_reviewed_cards_before_new_ones(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    cards = db_srs.get_srs_items()
    db_srs.review_card(cards[2]["srs_id"], 1, now=NOW - timedelta(days=3))  # overdue again

    due = db_srs.get_srs_due(limit=10, now=NOW)
    assert due[0]["srs_id"] == cards[2]["srs_id"]
    assert len(due) == 5
    # a card scheduled for tomorrow is not due yet
    db_srs.review_card(cards[0]["srs_id"], 4, now=NOW)
    assert cards[0]["srs_id"] not in [c["srs_id"] for c in db_srs.get_srs_due(limit=10, now=NOW)]


def test_stats_counts(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    first = db_srs.get_srs_items()[0]
    db_srs.review_card(first["srs_id"], 4, now=NOW)
    stats = db_srs.get_srs_stats(now=NOW)
    assert stats["total_items"] == 5
    assert stats["new_items"] == 4
    assert stats["due_today"] == 4
    assert stats["accuracy"] == 100.0


# -- practice questions --------------------------------------------------------

def test_question_never_contains_its_answer(db):
    study()
    session = vocab_practice.practice_questions("daily", limit=5, now=NOW, rng=random.Random(1))
    assert session["count"] == 5
    for question in session["questions"]:
        assert "correct_answer" not in question
        assert "fr" not in question
        assert "l'avenir" not in question["question"]


def test_multiple_choice_has_four_distinct_options_including_the_answer(db):
    study()
    session = vocab_practice.practice_questions("daily", limit=5, now=NOW, rng=random.Random(2))
    for question in session["questions"]:
        entry = curriculum_service.vocab_entry(question["card_id"])
        assert len(question["options"]) == 4
        assert len(set(question["options"])) == 4
        assert entry["fr"] in question["options"]


def test_tiny_deck_falls_back_to_typing(db):
    # only one card in the deck -> no distractors -> empty options
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    with db_srs.get_db_connection() as conn:
        conn.execute("DELETE FROM vocab_cards WHERE card_id != ?", (FIRST_CARD,))
        conn.commit()
    question = vocab_practice.build_question(
        vocab_practice.enrich(db_srs.get_srs_items()[0]),
        pool=[vocab_practice.enrich(db_srs.get_srs_items()[0])],
    )
    assert question["options"] == []


def test_weak_mode_lists_only_missed_cards(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    cards = db_srs.get_srs_items()
    db_srs.review_card(cards[1]["srs_id"], 1, now=NOW)
    db_srs.review_card(cards[0]["srs_id"], 4, now=NOW)

    weak = vocab_practice.practice_questions("weak", now=NOW)
    assert [q["card_id"] for q in weak["questions"]] == [cards[1]["card_id"]]


# -- answer checking -----------------------------------------------------------

def test_correct_answer_in_daily_mode_reschedules_once(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    result = vocab_practice.check(FIRST_CARD, "l'avenir", "daily", now=NOW)
    assert result["correct"] is True
    assert result["srs"]["interval_days"] == 1
    assert db_srs.get_card_by_card_id(FIRST_CARD)["repetitions"] == 1


def test_typographic_apostrophe_and_case_are_accepted(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    assert vocab_practice.check(FIRST_CARD, "L’Avenir", "daily", now=NOW)["correct"] is True


def test_missing_accent_is_almost_and_counts_as_a_lapse(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    result = vocab_practice.check("v0702", "demenager", "daily", now=NOW)  # déménager
    assert result["correct"] is False and result["almost_correct"] is True
    assert "accent" in result["feedback"]
    assert db_srs.get_card_by_card_id("v0702")["lapses"] == 1


def test_wrong_answer_reveals_the_word(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    result = vocab_practice.check(FIRST_CARD, "le passé", "daily", now=NOW)
    assert result["correct"] is False
    assert result["correct_answer"] == "l'avenir"
    assert "l'avenir" in result["feedback"]


def test_other_modes_count_but_do_not_reschedule(db):
    db_srs.ensure_cards_for_day(DAY, now=NOW)
    before = db_srs.get_card_by_card_id(FIRST_CARD)
    result = vocab_practice.check(FIRST_CARD, "l'avenir", "all", now=NOW)
    after = db_srs.get_card_by_card_id(FIRST_CARD)
    assert result["srs"] is None
    assert after["next_review_date"] == before["next_review_date"]
    assert after["repetitions"] == 0 and after["correct_count"] == 1


def test_two_forms_word_accepts_either_form(db):
    # day 143: "le client, la cliente" is v0714
    db_srs.ensure_cards_for_day(143, now=NOW)
    assert vocab_practice.check("v0714", "la cliente", "daily", now=NOW)["correct"] is True
    assert vocab_practice.check("v0714", "le client, la cliente", "daily", now=NOW)["correct"] is True


def test_unknown_card_raises(db):
    with pytest.raises(vocab_practice.UnknownCard):
        vocab_practice.check("v9999", "x", "daily")


# -- HTTP ----------------------------------------------------------------------

def test_practice_endpoint_end_to_end(client):
    study()
    data = client.get("/api/vocabulary/practice", params={"mode": "daily", "limit": 3}).json()
    assert data["count"] == 3 and data["deck_size"] == 5
    question = data["questions"][0]
    checked = client.post(
        "/api/vocabulary/check",
        json={"question_id": question["question_id"], "user_answer": "zzz", "mode": "daily"},
    ).json()
    assert checked["correct"] is False and checked["correct_answer"]
    assert checked["srs"]["interval_days"] == 1


def test_check_unknown_card_is_404(client):
    assert client.post(
        "/api/vocabulary/check", json={"question_id": "v0701", "user_answer": "x"}
    ).status_code == 404


def test_stats_endpoints(client):
    empty = client.get("/api/vocabulary/stats").json()
    assert empty["total_vocab"] == 0

    study()
    stats = client.get("/api/vocabulary/stats").json()
    assert stats["total_vocab"] == 5 and stats["due_today"] == 5
    assert stats["vocab_by_week"] == {"29": 5}
    assert stats["lessons_with_vocab"] == 1
    srs = client.get("/api/srs/stats").json()
    assert srs["total_items"] == 5


def test_srs_review_endpoint(client):
    study()
    items = client.get("/api/srs/items").json()["items"]
    assert len(items) == 5 and items[0]["fr"]
    srs_id = items[0]["srs_id"]

    ok = client.post("/api/srs/review", json={"srs_id": srs_id, "quality": 4}).json()
    assert ok["updated_item"]["repetitions"] == 1 and ok["interval"] == 1
    assert client.post("/api/srs/review", json={"srs_id": 9999, "quality": 4}).status_code == 404
    assert client.post("/api/srs/review", json={"srs_id": srs_id, "quality": 9}).status_code == 422
    assert client.get("/api/srs/due").json()["items_due"] == 4


# -- homework lists come from v3 days -------------------------------------------

def test_homework_days_are_the_v3_days_with_a_homework_section():
    days = curriculum_service.homework_days()
    assert days and all(d["lesson_id"] == f"v3-d{d['day']}" for d in days)
    assert [d["day"] for d in days] == sorted(d["day"] for d in days)


def test_homework_pending_and_stats(client, monkeypatch):
    import db_homework

    monkeypatch.setattr(
        curriculum_service, "homework_days",
        lambda: [{"lesson_id": "v3-d141", "day": 141, "week": 29, "title": "a"},
                 {"lesson_id": "v3-d142", "day": 142, "week": 29, "title": "b"}],
    )
    monkeypatch.setattr(db_homework, "get_submission_by_lesson",
                        lambda lesson_id, user_id=1: {"x": 1} if lesson_id == "v3-d141" else None)
    monkeypatch.setattr(db_homework, "get_user_submissions",
                        lambda user_id=1, limit=50: [{"lesson_id": "v3-d141", "text_score": 80}])

    pending = client.get("/api/homework/pending").json()
    assert pending["pending_count"] == 1 and pending["pending_lessons"][0]["lesson_id"] == "v3-d142"
    stats = client.get("/api/homework/stats").json()
    assert (stats["total_lessons"], stats["submitted"], stats["pending"]) == (2, 1, 1)
    assert stats["completion_rate"] == 50.0 and stats["average_grade"] == 80.0
