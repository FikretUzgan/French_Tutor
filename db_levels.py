"""Level progress: which level exams were taken and passed.

Only the exam outcome is stored here. How far the learner is through a level
(completed lesson days) is computed from the attempts, never stored, so it can
not drift or be set by the client.
"""

from __future__ import annotations

import sqlite3
from typing import Any, Dict, Optional

from core.database import get_db_connection, write_connection

_SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS level_progress (
        user_id INTEGER NOT NULL DEFAULT 1,
        level_code TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0,
        best_score REAL,
        passed INTEGER NOT NULL DEFAULT 0,
        passed_at TIMESTAMP,
        last_result_id INTEGER,
        PRIMARY KEY (user_id, level_code)
    )
    """,
]


def init_tables(force: bool = False) -> None:
    """Create the table if it is missing.

    Runs on every access (``IF NOT EXISTS`` is cheap) instead of once per
    process, so a database that is swapped or created later is always ready.
    ``force`` is accepted for symmetry with the other db modules.
    """
    with get_db_connection() as conn:
        for statement in _SCHEMA:
            conn.execute(statement)
        conn.commit()


def get_all(user_id: int = 1) -> Dict[str, Dict[str, Any]]:
    """``{level_code: row}`` for every level with an exam attempt."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM level_progress WHERE user_id = ?", (user_id,)
        ).fetchall()
    return {row["level_code"]: dict(row) for row in rows}


def is_passed(level_code: str, user_id: int = 1) -> bool:
    return bool(get_all(user_id).get(level_code, {}).get("passed"))


def record_exam(level_code: str, score: float, passed: bool,
                result_id: Optional[int] = None, user_id: int = 1,
                *, transaction: sqlite3.Connection | None = None) -> Dict[str, Any]:
    """Count one level-exam attempt. A pass is permanent; a later fail never undoes it."""
    if transaction is None:
        init_tables()
    with write_connection(transaction) as conn:
        conn.execute(
            """
            INSERT INTO level_progress (user_id, level_code, attempts, best_score, passed,
                                        passed_at, last_result_id)
            VALUES (?, ?, 1, ?, ?, CASE WHEN ? THEN CURRENT_TIMESTAMP END, ?)
            ON CONFLICT (user_id, level_code) DO UPDATE SET
                attempts = attempts + 1,
                best_score = MAX(COALESCE(best_score, 0), excluded.best_score),
                passed = MAX(passed, excluded.passed),
                passed_at = CASE
                    WHEN passed = 0 AND excluded.passed = 1 THEN CURRENT_TIMESTAMP
                    ELSE passed_at END,
                last_result_id = excluded.last_result_id
            """,
            (user_id, level_code, float(score), 1 if passed else 0, 1 if passed else 0, result_id),
        )
        row = conn.execute(
            "SELECT * FROM level_progress WHERE user_id = ? AND level_code = ?",
            (user_id, level_code),
        ).fetchone()
        return dict(row)
