"""Vocabulary practice must stay inside the learner's level.

An A1 learner's deck held week-29/32 words (days touched while testing), so the
"Daily Review (Curriculum)" queue opened with B2 vocabulary. These tests pin the
level scope, the quiz items that stay reviewable, and the stats the tab shows.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import db_curriculum
import db_srs
from core.config import settings
from services import levels, vocab_practice

TMP_DIR = Path(__file__).resolve().parent.parent / ".pytest_tmp"


@pytest.fixture()
def db(monkeypatch):
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"vocab_scope_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    db_curriculum.init_tables(force=True)
    db_srs.init_tables(force=True)
    yield db_file
    for leftover in TMP_DIR.glob(db_file.name + "*"):
        leftover.unlink(missing_ok=True)


@pytest.fixture()
def a1_2(monkeypatch):
    monkeypatch.setattr(levels, "current_level", lambda: "A1.2")


def words_of(session) -> set[str]:
    return {question["week"] for question in session["questions"]}


# -- scope -----------------------------------------------------------------

def test_the_scope_is_the_current_levels_weeks(a1_2, db):
    assert vocab_practice.scope_weeks() == (11, 20)


def test_scope_info_names_the_week_and_level(a1_2, db):
    info = vocab_practice.scope_info()

    assert info["level"] == "A1.2"
    assert info["first_week"] == 11 and info["last_week"] == 20
    assert info["week"] >= 11
    assert info["week_title"]


# -- daily practice --------------------------------------------------------

def test_daily_review_skips_words_from_other_levels(a1_2, db):
    db_srs.ensure_cards_for_day(51)    # week 11 -- the learner's level
    db_srs.ensure_cards_for_day(141)   # week 29 -- left over from testing

    session = vocab_practice.practice_questions("daily", limit=20)

    assert session["count"] > 0
    assert words_of(session) == {11}


def test_a_level_without_cards_still_shows_its_quiz_items(a1_2, monkeypatch, db):
    # Move the learner down to A1.1 (weeks 1-10) so week 11 is out of scope too.
    monkeypatch.setattr(levels, "current_level", lambda: "A1.1")
    db_srs.add_item_card("d141-q01", 141, now=datetime.now() - timedelta(days=2))

    session = vocab_practice.practice_questions("daily")

    assert [question["card_id"] for question in session["questions"]] == ["d141-q01"]


def test_a_completely_empty_level_falls_back_to_the_deck(monkeypatch, db):
    monkeypatch.setattr(levels, "current_level", lambda: "A1.1")
    db_srs.ensure_cards_for_day(141)

    session = vocab_practice.practice_questions("daily", limit=3)

    assert session["count"] == 3          # never an empty queue when cards exist


def test_all_vocabulary_ignores_the_level(a1_2, db):
    db_srs.ensure_cards_for_day(51)
    db_srs.ensure_cards_for_day(141)

    session = vocab_practice.practice_questions("all", limit=40)

    assert 11 in words_of(session) and 29 in words_of(session)


def test_weekly_seeding_no_longer_happens_behind_the_learners_back(a1_2, db):
    """Daily review must not add a whole week of cards by itself (deck 5 -> 30)."""
    db_srs.ensure_cards_for_day(141)

    vocab_practice.practice_questions("daily")

    assert len(db_srs.get_srs_items(kind=db_srs.KIND_WORD)) == 5


# -- the tab's numbers -----------------------------------------------------

def test_stats_report_the_scope(a1_2, db):
    db_srs.ensure_cards_for_day(51)

    stats = vocab_practice.vocabulary_stats()

    assert stats["scope"]["level"] == "A1.2"
    assert stats["scope"]["first_week"] == 11
