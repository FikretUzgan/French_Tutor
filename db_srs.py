"""Spaced repetition (SM-2) over the v3 vocabulary cards.

Two kinds of cards, both keyed by their curriculum id:

* ``word``  - one per active ``VOCABULARY`` entry (``v0701``);
* ``item``  - a quiz/exam item the learner got wrong (``d141-q03``).

The table keeps only the learner's scheduling state; the content (the word, or
the item's prompt and answer) is read from the week file when needed, so the
curriculum stays the single source of truth.

Cards are created from the days the learner has attempted at least one item of
(``sync_studied_days``), not from every written week, so the deck grows with
the course instead of arriving all at once.

Dates are stored as local naive ISO strings (``2026-10-18T09:30:00``) so they
sort and compare lexicographically.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import db_curriculum
from core.database import get_db_connection
from services import curriculum_service

logger = logging.getLogger(__name__)

#: SM-2 quality scale used across the app (0-5).
QUALITY_CORRECT = 4
QUALITY_ALMOST = 2  # right word, wrong spelling/accent: counts as a lapse
QUALITY_WRONG = 1

KIND_WORD = "word"
KIND_ITEM = "item"

_initialised = False

_SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS vocab_cards (
        srs_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL DEFAULT 1,
        card_id TEXT NOT NULL,
        kind TEXT NOT NULL DEFAULT 'word',
        week INTEGER,
        day INTEGER,
        status TEXT NOT NULL DEFAULT 'new',
        repetitions INTEGER NOT NULL DEFAULT 0,
        interval_days INTEGER NOT NULL DEFAULT 0,
        ease_factor REAL NOT NULL DEFAULT 2.5,
        lapses INTEGER NOT NULL DEFAULT 0,
        correct_count INTEGER NOT NULL DEFAULT 0,
        wrong_count INTEGER NOT NULL DEFAULT 0,
        next_review_date TEXT NOT NULL,
        last_reviewed TEXT,
        created_at TEXT NOT NULL,
        UNIQUE (user_id, card_id)
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_vocab_cards_due
        ON vocab_cards (user_id, next_review_date)
    """,
]


def init_tables(force: bool = False) -> None:
    """Create the card table if it is missing."""
    global _initialised
    if _initialised and not force:
        return
    with get_db_connection() as conn:
        cursor = conn.cursor()
        for statement in _SCHEMA:
            cursor.execute(statement)
        columns = {row["name"] for row in cursor.execute("PRAGMA table_info(vocab_cards)")}
        if "kind" not in columns:  # table created before item cards existed
            cursor.execute("ALTER TABLE vocab_cards ADD COLUMN kind TEXT NOT NULL DEFAULT 'word'")
        conn.commit()
    _initialised = True


def _stamp(moment: Optional[datetime] = None) -> str:
    return (moment or datetime.now()).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# SM-2
# ---------------------------------------------------------------------------

def sm2_next(repetitions: int, ease_factor: float, interval_days: int,
             quality: int) -> Tuple[int, float, int]:
    """One SM-2 step: ``(repetitions, ease_factor, interval_days)`` after a review.

    ``quality``: 0 blackout, 1 wrong, 2 wrong but close, 3 correct with effort,
    4 correct, 5 perfect. Below 3 the card starts over (interval 1 day).
    """
    quality = max(0, min(5, int(quality)))
    if quality < 3:
        repetitions = 0
        interval_days = 1
    else:
        repetitions += 1
        if repetitions == 1:
            interval_days = 1
        elif repetitions == 2:
            interval_days = 3
        else:
            interval_days = max(1, round(interval_days * ease_factor))
    ease_factor += 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    return repetitions, round(max(1.3, ease_factor), 4), interval_days


# ---------------------------------------------------------------------------
# Card creation
# ---------------------------------------------------------------------------

def ensure_cards_for_day(day: int, user_id: int = 1, now: Optional[datetime] = None) -> int:
    """Create the missing cards for one day's active words; returns how many."""
    init_tables()
    entries = curriculum_service.vocabulary_for_day(day)
    if not entries:
        return 0
    week = curriculum_service.day_to_week(day)
    stamp = _stamp(now)
    created = 0
    with get_db_connection() as conn:
        for entry in entries:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO vocab_cards
                    (user_id, card_id, kind, week, day, next_review_date, created_at)
                VALUES (?, ?, 'word', ?, ?, ?, ?)
                """,
                (user_id, entry["id"], week, day, stamp, stamp),
            )
            created += cursor.rowcount
        conn.commit()
    return created


def ensure_cards_for_lesson(lesson_id: str, user_id: int = 1) -> int:
    """``v3-d141`` -> cards for day 141; legacy lesson ids have none."""
    if lesson_id.startswith("v3-d") and lesson_id[4:].isdigit():
        return ensure_cards_for_day(int(lesson_id[4:]), user_id=user_id)
    return 0


def add_item_card(item_id: str, day: int, user_id: int = 1,
                  now: Optional[datetime] = None) -> bool:
    """Make a card from a missed quiz item, first due tomorrow; ``False`` if it exists."""
    init_tables()
    moment = now or datetime.now()
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO vocab_cards
                (user_id, card_id, kind, week, day, next_review_date, created_at)
            VALUES (?, ?, 'item', ?, ?, ?, ?)
            """,
            (
                user_id, item_id, curriculum_service.day_to_week(day), day,
                _stamp(moment + timedelta(days=1)), _stamp(moment),
            ),
        )
        conn.commit()
        return cursor.rowcount > 0


def sync_studied_days(user_id: int = 1, now: Optional[datetime] = None) -> int:
    """Create cards for every day the learner has attempted; returns how many."""
    created = 0
    for day in db_curriculum.studied_days(user_id=user_id):
        created += ensure_cards_for_day(day, user_id=user_id, now=now)
    return created


# ---------------------------------------------------------------------------
# Reads
# ---------------------------------------------------------------------------

def _rows(query: str, params: Tuple[Any, ...]) -> List[Dict[str, Any]]:
    init_tables()
    with get_db_connection() as conn:
        return [dict(row) for row in conn.execute(query, params).fetchall()]


def get_card(srs_id: int, user_id: int = 1) -> Optional[Dict[str, Any]]:
    rows = _rows("SELECT * FROM vocab_cards WHERE srs_id = ? AND user_id = ?", (srs_id, user_id))
    return rows[0] if rows else None


def get_card_by_card_id(card_id: str, user_id: int = 1) -> Optional[Dict[str, Any]]:
    rows = _rows("SELECT * FROM vocab_cards WHERE card_id = ? AND user_id = ?", (card_id, user_id))
    return rows[0] if rows else None


def _kind_filter(kind: Optional[str]) -> Tuple[str, Tuple[Any, ...]]:
    return (" AND kind = ?", (kind,)) if kind else ("", ())


def get_srs_due(user_id: int = 1, limit: int = 10, now: Optional[datetime] = None,
                kind: Optional[str] = None) -> List[Dict[str, Any]]:
    """Cards due now: reviewed ones first (most overdue first), then new ones."""
    extra, extra_params = _kind_filter(kind)
    return _rows(
        f"""
        SELECT * FROM vocab_cards
        WHERE user_id = ? AND next_review_date <= ?{extra}
        ORDER BY (status = 'new'), next_review_date ASC, srs_id ASC
        LIMIT ?
        """,
        (user_id, _stamp(now)) + extra_params + (max(1, int(limit)),),
    )


def get_srs_items(user_id: int = 1, limit: Optional[int] = None,
                  kind: Optional[str] = None) -> List[Dict[str, Any]]:
    """Every card, ordered by next review date."""
    extra, extra_params = _kind_filter(kind)
    query = (f"SELECT * FROM vocab_cards WHERE user_id = ?{extra} "
             "ORDER BY next_review_date ASC, srs_id ASC")
    params: Tuple[Any, ...] = (user_id,) + extra_params
    if limit:
        query += " LIMIT ?"
        params += (max(1, int(limit)),)
    return _rows(query, params)


def get_weak_cards(user_id: int = 1, limit: int = 10,
                   kind: Optional[str] = None) -> List[Dict[str, Any]]:
    """Cards the learner misses: any lapse or more wrong than right, worst first."""
    extra, extra_params = _kind_filter(kind)
    return _rows(
        f"""
        SELECT * FROM vocab_cards
        WHERE user_id = ? AND (lapses > 0 OR wrong_count > correct_count){extra}
        ORDER BY (wrong_count - correct_count) DESC, ease_factor ASC, srs_id ASC
        LIMIT ?
        """,
        (user_id,) + extra_params + (max(1, int(limit)),),
    )


def get_all_cards(user_id: int = 1, limit: int = 10,
                  kind: Optional[str] = None) -> List[Dict[str, Any]]:
    """A random sample of the whole deck."""
    extra, extra_params = _kind_filter(kind)
    return _rows(
        f"SELECT * FROM vocab_cards WHERE user_id = ?{extra} ORDER BY RANDOM() LIMIT ?",
        (user_id,) + extra_params + (max(1, int(limit)),),
    )


# ---------------------------------------------------------------------------
# Writes
# ---------------------------------------------------------------------------

def review_card(srs_id: int, quality: int, user_id: int = 1,
                now: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    """Apply SM-2 to a card and return the updated card (``None`` if unknown)."""
    card = get_card(srs_id, user_id=user_id)
    if card is None:
        return None

    repetitions, ease, interval = sm2_next(
        card["repetitions"], card["ease_factor"], card["interval_days"], quality
    )
    passed = max(0, min(5, int(quality))) >= 3
    moment = now or datetime.now()
    with get_db_connection() as conn:
        conn.execute(
            """
            UPDATE vocab_cards
            SET repetitions = ?, ease_factor = ?, interval_days = ?,
                next_review_date = ?, last_reviewed = ?, status = ?,
                lapses = lapses + ?, correct_count = correct_count + ?,
                wrong_count = wrong_count + ?
            WHERE srs_id = ? AND user_id = ?
            """,
            (
                repetitions, ease, interval,
                _stamp(moment + timedelta(days=interval)), _stamp(moment),
                "review" if passed else "learning",
                0 if passed else 1, 1 if passed else 0, 0 if passed else 1,
                srs_id, user_id,
            ),
        )
        conn.commit()
    return get_card(srs_id, user_id=user_id)


def record_answer(srs_id: int, correct: bool, user_id: int = 1) -> None:
    """Count an answer without touching the schedule (weak-area / free practice)."""
    column = "correct_count" if correct else "wrong_count"
    with get_db_connection() as conn:
        conn.execute(
            f"UPDATE vocab_cards SET {column} = {column} + 1 WHERE srs_id = ? AND user_id = ?",
            (srs_id, user_id),
        )
        conn.commit()


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def get_srs_stats(user_id: int = 1, now: Optional[datetime] = None,
                  kind: Optional[str] = None) -> Dict[str, Any]:
    """Deck-level numbers for the SRS and vocabulary dashboards."""
    stamp = _stamp(now)
    extra, extra_params = _kind_filter(kind)
    rows = _rows(
        f"""
        SELECT COUNT(*) AS total,
               SUM(CASE WHEN next_review_date <= ? THEN 1 ELSE 0 END) AS due,
               SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END) AS new_cards,
               SUM(CASE WHEN status != 'new' THEN 1 ELSE 0 END) AS seen,
               AVG(CASE WHEN status != 'new' THEN ease_factor END) AS avg_ease,
               AVG(CASE WHEN status != 'new' THEN interval_days END) AS avg_interval,
               SUM(correct_count) AS correct,
               SUM(wrong_count) AS wrong
        FROM vocab_cards WHERE user_id = ?{extra}
        """,
        (stamp, user_id) + extra_params,
    )[0]
    breakdown = {
        row["status"]: row["n"]
        for row in _rows(
            f"SELECT status, COUNT(*) AS n FROM vocab_cards WHERE user_id = ?{extra} GROUP BY status",
            (user_id,) + extra_params,
        )
    }
    by_kind = {
        row["kind"]: row["n"]
        for row in _rows(
            "SELECT kind, COUNT(*) AS n FROM vocab_cards WHERE user_id = ? GROUP BY kind",
            (user_id,),
        )
    }
    answered = (rows["correct"] or 0) + (rows["wrong"] or 0)
    return {
        "total_items": rows["total"] or 0,
        "due_today": rows["due"] or 0,
        "new_items": rows["new_cards"] or 0,
        "average_ease": round(float(rows["avg_ease"] or 2.5), 2),
        "average_interval_days": round(float(rows["avg_interval"] or 0), 1),
        "accuracy": round(100 * (rows["correct"] or 0) / answered, 1) if answered else None,
        "status_breakdown": breakdown,
        "by_kind": by_kind,
    }
