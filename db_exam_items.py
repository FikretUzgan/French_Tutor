"""Anti-repeat memory for level exams (plan phase 5.6, part 1).

``exam_item_history`` remembers which generated items a learner has already seen,
per level and attempt. The generator excludes the fingerprints of the last
``MAX_REUSE_ATTEMPTS`` attempts, so a retake asks different questions while
still covering the same tags.

Only a *completed* submission writes history: a half-graded paper (no LLM for
PE/PO yet) is served again on the retry, because its attempt number does not
move and the learner finishes the same paper.
"""

from __future__ import annotations

import sqlite3
from typing import Dict, Iterable, List, Set

from core.database import get_db_connection, write_connection

_SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS exam_item_history (
        user_id INTEGER NOT NULL DEFAULT 1,
        level_code TEXT NOT NULL,
        attempt_no INTEGER NOT NULL,
        fingerprint TEXT NOT NULL,
        used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, level_code, attempt_no, fingerprint)
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_exam_item_history_level
        ON exam_item_history (user_id, level_code, attempt_no)
    """,
]


def init_tables(force: bool = False) -> None:
    """Create the table if it is missing (safe to call on every access)."""
    with get_db_connection() as conn:
        for statement in _SCHEMA:
            conn.execute(statement)
        conn.commit()


def record_use(level_code: str, attempt_no: int, fingerprints: Iterable[str],
               user_id: int = 1,
                *, transaction: sqlite3.Connection | None = None) -> int:
    """Remember the items of one finished attempt; returns the rows written."""
    keys = [str(value) for value in fingerprints if value]
    if not keys:
        return 0
    if transaction is None:
        init_tables()
    with write_connection(transaction) as conn:
        cursor = conn.executemany(
            """
            INSERT OR IGNORE INTO exam_item_history
                (user_id, level_code, attempt_no, fingerprint)
            VALUES (?, ?, ?, ?)
            """,
            [(user_id, level_code, int(attempt_no), key) for key in keys],
        )
        return int(cursor.rowcount or 0)


def attempt_numbers(level_code: str, user_id: int = 1) -> List[int]:
    """Attempt numbers already stored, newest first."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT DISTINCT attempt_no FROM exam_item_history
            WHERE user_id = ? AND level_code = ?
            ORDER BY attempt_no DESC
            """,
            (user_id, level_code),
        ).fetchall()
    return [int(row["attempt_no"]) for row in rows]


def recent_fingerprints(level_code: str, user_id: int = 1, attempts: int = 3) -> Set[str]:
    """Fingerprints used in the last ``attempts`` finished attempts."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT attempt_no, fingerprint FROM exam_item_history
            WHERE user_id = ? AND level_code = ?
            ORDER BY attempt_no DESC
            """,
            (user_id, level_code),
        ).fetchall()

    seen: Set[int] = set()
    fingerprints: Set[str] = set()
    for row in rows:
        attempt = int(row["attempt_no"])
        if attempt not in seen:
            if len(seen) >= max(1, int(attempts)):
                break
            seen.add(attempt)
        fingerprints.add(str(row["fingerprint"]))
    return fingerprints


def history(level_code: str, user_id: int = 1) -> Dict[int, List[str]]:
    """``{attempt_no: [fingerprint, ...]}`` - inspection helper."""
    init_tables()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT attempt_no, fingerprint FROM exam_item_history
            WHERE user_id = ? AND level_code = ?
            ORDER BY attempt_no, fingerprint
            """,
            (user_id, level_code),
        ).fetchall()
    result: Dict[int, List[str]] = {}
    for row in rows:
        result.setdefault(int(row["attempt_no"]), []).append(str(row["fingerprint"]))
    return result
