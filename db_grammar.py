"""Persist generated grammar questions and their private answer keys."""

from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from core.database import get_db_connection


def init_tables() -> None:
    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS grammar_questions (
                question_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                day INTEGER NOT NULL,
                kind TEXT NOT NULL,
                topic TEXT NOT NULL,
                prompt TEXT NOT NULL,
                prompt_key TEXT NOT NULL,
                answers_json TEXT NOT NULL,
                tokens_json TEXT NOT NULL,
                explanation TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, prompt_key)
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_grammar_questions_user ON grammar_questions(user_id, created_at)")
        conn.commit()


def previous(user_id: int = 1) -> tuple[set[str], list[str]]:
    """All prior keys for deduplication; recent prompts for the generation brief."""
    init_tables()
    with get_db_connection() as conn:
        keys = {row[0] for row in conn.execute(
            "SELECT prompt_key FROM grammar_questions WHERE user_id = ?", (user_id,))}
        prompts = []
        for row in conn.execute(
            "SELECT prompt, kind, answers_json FROM grammar_questions "
            "WHERE user_id = ? ORDER BY rowid DESC LIMIT 20", (user_id,)):
            if row["kind"] == "reorder":
                answer = json.loads(row["answers_json"])[0]
                prompts.append(f"{row['prompt']} {answer}")
            else:
                prompts.append(row["prompt"])
    return keys, prompts


def save(items: list[dict[str, Any]], user_id: int = 1) -> list[dict[str, Any]]:
    """Save an entire set, returning public IDs only after the transaction commits."""
    init_tables()
    saved = []
    with get_db_connection() as conn:
        for item in items:
            question_id = uuid4().hex
            cursor = conn.execute("""
                INSERT OR IGNORE INTO grammar_questions
                    (question_id, user_id, day, kind, topic, prompt, prompt_key,
                     answers_json, tokens_json, explanation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (question_id, user_id, item["day"], item["kind"], item["topic"],
                  item["prompt"], item["prompt_key"],
                  json.dumps(item["answers"], ensure_ascii=False),
                  json.dumps(item["tokens"], ensure_ascii=False), item["explanation"]))
            if cursor.rowcount:
                saved.append({**item, "question_id": question_id})
        conn.commit()
    return saved


def get(question_id: str, user_id: int = 1) -> dict[str, Any] | None:
    init_tables()
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT * FROM grammar_questions WHERE question_id = ? AND user_id = ?",
            (question_id, user_id),
        ).fetchone()
    if row is None:
        return None
    item = dict(row)
    item["answers"] = json.loads(item.pop("answers_json"))
    item["tokens"] = json.loads(item.pop("tokens_json"))
    return item
