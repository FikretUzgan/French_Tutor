"""Database access for the v3 curriculum: quiz attempts and exam results.

Tables are created lazily (``CREATE TABLE IF NOT EXISTS``) so the module works
both under the FastAPI startup hook and in isolated unit tests that point the
database at a temporary file.
"""

from __future__ import annotations

import json
import logging
import sqlite3
from typing import Any, Dict, List, Optional

from core.database import get_db_connection, write_connection

logger = logging.getLogger(__name__)

_initialised = False

_SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS quiz_attempts (
        attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER DEFAULT 1,
        week INTEGER NOT NULL,
        day INTEGER NOT NULL,
        section TEXT,
        item_id TEXT NOT NULL,
        item_type TEXT,
        skill TEXT,
        answer TEXT,
        correct BOOLEAN NOT NULL DEFAULT 0,
        almost_correct BOOLEAN NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_quiz_attempts_day
        ON quiz_attempts (user_id, day, item_id)
    """,
    """
    CREATE TABLE IF NOT EXISTS exam_results (
        result_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER DEFAULT 1,
        week INTEGER NOT NULL,
        day INTEGER NOT NULL,
        level_code TEXT,
        total_points REAL,
        earned_points REAL,
        pending_points REAL,
        passed BOOLEAN,
        completed BOOLEAN DEFAULT 0,
        section_scores TEXT,
        answers TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_exam_results_day
        ON exam_results (user_id, day)
    """,
    # Evidence that is not an answer to an item: a speaking recording that was
    # scored on the server, or a "no microphone" skip. One row per (day, kind).
    """
    CREATE TABLE IF NOT EXISTS day_marks (
        user_id INTEGER NOT NULL DEFAULT 1,
        day INTEGER NOT NULL,
        kind TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, day, kind)
    )
    """,
]

#: ``day_marks.kind`` values
MARK_SPEAKING_DONE = "speaking_done"
MARK_SPEAKING_SKIPPED = "speaking_skipped"
#: the day's completion is already in the progress repo (services.progress_sync)
MARK_SYNCED = "synced"


def init_tables(force: bool = False) -> None:
    """Create the curriculum tables if they are missing.

    ``exam_results.level_code`` was added for level exams (phase 5.5); databases
    created before it get the column here, so an existing file keeps working.
    """
    global _initialised
    if _initialised and not force:
        return
    with get_db_connection() as conn:
        cursor = conn.cursor()
        for statement in _SCHEMA:
            cursor.execute(statement)
        columns = {row["name"] for row in cursor.execute("PRAGMA table_info(exam_results)")}
        if "level_code" not in columns:
            cursor.execute("ALTER TABLE exam_results ADD COLUMN level_code TEXT")
        conn.commit()
    _initialised = True


def _encode_answer(answer: Any) -> str:
    if isinstance(answer, str):
        return answer
    try:
        return json.dumps(answer, ensure_ascii=False)
    except (TypeError, ValueError):  # pragma: no cover - exotic payloads
        return str(answer)


def record_attempt(
    *,
    week: int,
    day: int,
    item_id: str,
    item_type: str = "",
    skill: str = "",
    section: str = "",
    answer: Any = "",
    correct: bool = False,
    almost_correct: bool = False,
    user_id: int = 1,
    transaction: sqlite3.Connection | None = None,
) -> int:
    """Store one graded answer and return its ``attempt_id``."""
    if transaction is None:
        init_tables()
    with write_connection(transaction) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO quiz_attempts
                (user_id, week, day, section, item_id, item_type, skill, answer,
                 correct, almost_correct)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                week,
                day,
                section,
                item_id,
                item_type,
                skill,
                _encode_answer(answer),
                1 if correct else 0,
                1 if almost_correct else 0,
            ),
        )
        return int(cursor.lastrowid)


def get_attempts(
    *,
    day: Optional[int] = None,
    item_id: Optional[str] = None,
    user_id: int = 1,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    """Recent attempts, newest first, optionally filtered by day/item."""
    init_tables()
    query = "SELECT * FROM quiz_attempts WHERE user_id = ?"
    params: List[Any] = [user_id]
    if day is not None:
        query += " AND day = ?"
        params.append(day)
    if item_id:
        query += " AND item_id = ?"
        params.append(item_id)
    query += " ORDER BY attempt_id DESC LIMIT ?"
    params.append(max(1, min(int(limit), 1000)))

    with get_db_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def mark_day(day: int, kind: str, user_id: int = 1) -> None:
    """Remember that ``kind`` happened on ``day`` (idempotent)."""
    init_tables()
    with get_db_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO day_marks (user_id, day, kind) VALUES (?, ?, ?)",
            (user_id, int(day), kind),
        )
        conn.commit()


def day_marks(user_id: int = 1) -> Dict[int, set]:
    """``{day: {kind, ...}}`` for every day that has a mark."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT day, kind FROM day_marks WHERE user_id = ?", (user_id,)
        ).fetchall()
    marks: Dict[int, set] = {}
    for row in rows:
        marks.setdefault(int(row["day"]), set()).add(row["kind"])
    return marks


def item_progress(user_id: int = 1) -> Dict[int, Dict[str, Dict[str, int]]]:
    """``{day: {item_id: {"attempts": n, "ever_correct": 0|1}}}``.

    "Ever correct" is what makes progress sticky: repeating a lesson can only
    add to it, never take a completed item back.
    """
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT day, item_id, COUNT(*) AS attempts, MAX(correct) AS ever_correct
            FROM quiz_attempts WHERE user_id = ?
            GROUP BY day, item_id
            """,
            (user_id,),
        ).fetchall()
    progress: Dict[int, Dict[str, Dict[str, int]]] = {}
    for row in rows:
        progress.setdefault(int(row["day"]), {})[row["item_id"]] = {
            "attempts": int(row["attempts"]),
            "ever_correct": int(row["ever_correct"] or 0),
        }
    return progress


def exam_days(user_id: int = 1) -> set:
    """Days whose block exam was submitted at least once.

    Level exams are stored with ``day = 0`` and a ``level_code``; they finish a
    level, never a lesson day, so they are left out here.
    """
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT day FROM exam_results WHERE user_id = ? AND day > 0",
            (user_id,),
        ).fetchall()
    return {int(row["day"]) for row in rows}


def attempt_rows(user_id: int = 1, limit: int = 5000) -> List[Dict[str, Any]]:
    """Newest attempts first, only the columns weakness tracking needs."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT attempt_id, day, section, skill, correct, almost_correct
            FROM quiz_attempts WHERE user_id = ?
            ORDER BY attempt_id DESC LIMIT ?
            """,
            (user_id, max(1, int(limit))),
        ).fetchall()
    return [dict(row) for row in rows]


def studied_days(user_id: int = 1) -> List[int]:
    """Days the learner has attempted at least one item of, ascending."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT day FROM quiz_attempts WHERE user_id = ? ORDER BY day",
            (user_id,),
        ).fetchall()
    return [int(row["day"]) for row in rows]


def day_summary(day: int, user_id: int = 1) -> Dict[str, Any]:
    """Per-item accuracy for one day, plus the day total."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT item_id, section, item_type, skill,
                   COUNT(*) AS attempts,
                   SUM(correct) AS correct,
                   SUM(almost_correct) AS almost
            FROM quiz_attempts
            WHERE user_id = ? AND day = ?
            GROUP BY item_id
            """,
            (user_id, day),
        ).fetchall()

    items: Dict[str, Dict[str, Any]] = {}
    total = 0
    correct_total = 0
    for row in rows:
        entry = dict(row)
        items[entry["item_id"]] = {
            "attempts": entry["attempts"],
            "correct": entry["correct"] or 0,
            "almost": entry["almost"] or 0,
            "section": entry["section"],
            "type": entry["item_type"],
            "skill": entry["skill"],
        }
        total += entry["attempts"]
        correct_total += entry["correct"] or 0

    return {
        "day": day,
        "user_id": user_id,
        "attempts": total,
        "correct": correct_total,
        "accuracy": round(correct_total / total, 3) if total else None,
        "items": items,
    }


def save_exam_result(
    *,
    week: int,
    day: int,
    total_points: float,
    earned_points: float,
    pending_points: float,
    passed: Optional[bool],
    completed: bool,
    section_scores: Dict[str, Any],
    answers: Dict[str, Any],
    user_id: int = 1,
    level_code: Optional[str] = None,
    transaction: sqlite3.Connection | None = None,
) -> int:
    """Persist one exam run (CO/CE auto-graded, PE/PO pending until phase 3).

    A block exam passes its lesson day; a level exam passes ``day=0`` and its
    ``level_code``, so the two never mix in day-based queries.
    """
    if transaction is None:
        init_tables()
    with write_connection(transaction) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO exam_results
                (user_id, week, day, level_code, total_points, earned_points, pending_points,
                 passed, completed, section_scores, answers)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                week,
                day,
                level_code,
                total_points,
                earned_points,
                pending_points,
                None if passed is None else (1 if passed else 0),
                1 if completed else 0,
                json.dumps(section_scores, ensure_ascii=False),
                json.dumps(answers, ensure_ascii=False),
            ),
        )
        return int(cursor.lastrowid)


def latest_level_result(level_code: str, user_id: int = 1) -> Optional[Dict[str, Any]]:
    """Most recent level-exam run (``GET`` review / debugging)."""
    init_tables()
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM exam_results
            WHERE user_id = ? AND level_code = ? AND day = 0
            ORDER BY result_id DESC LIMIT 1
            """,
            (user_id, level_code),
        ).fetchone()
    if row is None:
        return None
    result = dict(row)
    for field in ("section_scores", "answers"):
        try:
            result[field] = json.loads(result[field]) if result[field] else {}
        except (TypeError, ValueError):
            result[field] = {}
    result["passed"] = None if result["passed"] is None else bool(result["passed"])
    result["completed"] = bool(result["completed"])
    return result


def latest_exam_result(day: int, user_id: int = 1) -> Optional[Dict[str, Any]]:
    """Most recent exam run for a day, with JSON fields decoded."""
    init_tables()
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM exam_results
            WHERE user_id = ? AND day = ?
            ORDER BY result_id DESC LIMIT 1
            """,
            (user_id, day),
        ).fetchone()
    if row is None:
        return None
    result = dict(row)
    for field in ("section_scores", "answers"):
        try:
            result[field] = json.loads(result[field]) if result[field] else {}
        except (TypeError, ValueError):
            result[field] = {}
    result["passed"] = None if result["passed"] is None else bool(result["passed"])
    result["completed"] = bool(result["completed"])
    return result
