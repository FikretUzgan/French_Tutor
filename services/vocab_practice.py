"""Vocabulary practice on top of the SRS cards (English prompt -> French word).

* ``practice_questions`` picks cards for a mode and turns them into questions.
  A question never carries its answer; ``check`` grades on the server.
* Multiple choice is offered when the deck has enough look-alike words for
  distractors (same part of speech first); otherwise the learner types the word.
* Typed answers go through ``answer_check`` (accents count: "acheterai" is
  "almost", not correct).
* Only ``daily`` practice reschedules a card; the other modes just count answers.
"""

from __future__ import annotations

import random
import re
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional

import db_srs
import db_utils
from services import answer_check, curriculum_service

#: UI mode names -> how cards are picked ("review"/"challenge" are API aliases)
MODES = {
    "daily": "daily",
    "review": "daily",
    "weak": "weak",
    "challenge": "weak",
    "all": "all",
}

OPTION_COUNT = 4


def normalize_mode(mode: Optional[str]) -> str:
    return MODES.get((mode or "daily").lower(), "daily")


def enrich(card: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Merge a card with its curriculum entry; ``None`` if the word was removed."""
    entry = curriculum_service.vocab_entry(card["card_id"])
    if entry is None:
        return None
    return {
        **card,
        "fr": entry.get("fr", ""),
        "en": entry.get("en", ""),
        "tr": entry.get("tr", ""),
        "ipa": entry.get("ipa", ""),
        "pos": entry.get("pos", ""),
        "gender": entry.get("gender"),
        "example": entry.get("example", ""),
        "example_en": entry.get("example_en", ""),
    }


def _enrich_all(cards: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [item for item in (enrich(card) for card in cards) if item is not None]


def accepted_forms(fr: str) -> List[str]:
    """``"le client, la cliente"`` accepts either form as well as the full text."""
    parts = [part.strip() for part in re.split(r"[,/]", fr) if part.strip()]
    forms = [fr]
    forms += [part for part in parts if part != fr]
    return forms


def srs_meta(card: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "next_review_date": card["next_review_date"],
        "interval_days": card["interval_days"],
        "ease_factor": card["ease_factor"],
        "repetitions": card["repetitions"],
        "status": card["status"],
    }


def _distractors(card: Dict[str, Any], pool: List[Dict[str, Any]], rng: random.Random,
                 count: int) -> List[str]:
    others = [c for c in pool if c["card_id"] != card["card_id"] and c["fr"] != card["fr"]]
    same_pos = [c for c in others if c.get("pos") == card.get("pos")]
    rest = [c for c in others if c.get("pos") != card.get("pos")]
    rng.shuffle(same_pos)
    rng.shuffle(rest)
    picked: List[str] = []
    for candidate in same_pos + rest:
        if candidate["fr"] not in picked:
            picked.append(candidate["fr"])
        if len(picked) == count:
            break
    return picked


def build_question(card: Dict[str, Any], pool: List[Dict[str, Any]],
                   rng: Optional[random.Random] = None) -> Dict[str, Any]:
    """One English -> French question; ``options`` is empty when typing is needed."""
    rng = rng or random.Random()
    wrong = _distractors(card, pool, rng, OPTION_COUNT - 1)
    options: List[str] = []
    if len(wrong) == OPTION_COUNT - 1:
        options = wrong + [card["fr"]]
        rng.shuffle(options)

    hint = f" ({card['tr']})" if card.get("tr") else ""
    return {
        "question_id": card["card_id"],
        "card_id": card["card_id"],
        "srs_id": card["srs_id"],
        "question": f"How do you say “{card['en']}”{hint} in French?",
        "options": options,
        "pos": card.get("pos"),
        "day": card.get("day"),
        "week": card.get("week"),
        "srs_meta": srs_meta(card),
    }


def practice_questions(mode: str = "daily", limit: int = 10, user_id: int = 1,
                       now: Optional[datetime] = None,
                       rng: Optional[random.Random] = None) -> Dict[str, Any]:
    mode = normalize_mode(mode)
    limit = max(1, min(int(limit), 50))
    created = db_srs.sync_studied_days(user_id=user_id, now=now)

    if mode == "weak":
        cards = db_srs.get_weak_cards(user_id=user_id, limit=limit)
    elif mode == "all":
        cards = db_srs.get_all_cards(user_id=user_id, limit=limit)
    else:
        cards = db_srs.get_srs_due(user_id=user_id, limit=limit, now=now)

    pool = _enrich_all(db_srs.get_srs_items(user_id=user_id))
    questions = [build_question(item, pool, rng) for item in _enrich_all(cards)]
    return {
        "mode": mode,
        "count": len(questions),
        "questions": questions,
        "new_cards": created,
        "deck_size": len(pool),
    }


class UnknownCard(LookupError):
    """The card is not in the learner's deck (or its word left the curriculum)."""


def check(card_id: str, user_answer: str, mode: str = "daily", user_id: int = 1,
          now: Optional[datetime] = None) -> Dict[str, Any]:
    card = db_srs.get_card_by_card_id(card_id, user_id=user_id)
    item = enrich(card) if card else None
    if item is None:
        raise UnknownCard(card_id)

    verdict = answer_check.check_answer(
        {"type": "translate", "answer": accepted_forms(item["fr"])}, user_answer
    )
    correct = bool(verdict["correct"])
    almost = bool(verdict["almost_correct"])

    updated = None
    if normalize_mode(mode) == "daily":
        quality = (
            db_srs.QUALITY_CORRECT if correct
            else db_srs.QUALITY_ALMOST if almost
            else db_srs.QUALITY_WRONG
        )
        updated = db_srs.review_card(item["srs_id"], quality, user_id=user_id, now=now)
    else:
        db_srs.record_answer(item["srs_id"], correct, user_id=user_id)

    if correct:
        feedback = "Correct!"
    elif almost:
        feedback = verdict["feedback"]
    else:
        feedback = f"The answer is: {item['fr']}"

    return {
        "user_id": user_id,
        "question_id": card_id,
        "correct": correct,
        "is_correct": correct,
        "almost_correct": almost,
        "empty": bool(verdict["empty"]),
        "correct_answer": item["fr"],
        "user_answer": user_answer,
        "feedback": feedback,
        "ipa": item["ipa"],
        "en": item["en"],
        "tr": item["tr"],
        "example": item["example"],
        "example_en": item["example_en"],
        "audio_text": item["fr"],
        "srs": srs_meta(updated) if updated else None,
    }


def vocabulary_stats(user_id: int = 1, now: Optional[datetime] = None) -> Dict[str, Any]:
    """Dashboard payload for the Vocabulary tab."""
    db_srs.sync_studied_days(user_id=user_id, now=now)
    stats = db_srs.get_srs_stats(user_id=user_id, now=now)
    cards = db_srs.get_srs_items(user_id=user_id)

    by_week: Dict[int, int] = {}
    by_level: Dict[str, int] = {}
    days = set()
    levels: Dict[int, str] = {}
    for card in cards:
        week = card["week"]
        by_week[week] = by_week.get(week, 0) + 1
        days.add(card["day"])
        if week not in levels:
            try:
                levels[week] = str(curriculum_service.week_detail(week).get("syllabus_level") or "?")
            except curriculum_service.CurriculumNotFound:
                levels[week] = "?"
        by_level[levels[week]] = by_level.get(levels[week], 0) + 1

    weak_words = [
        {"card_id": item["card_id"], "fr": item["fr"], "en": item["en"],
         "wrong": item["wrong_count"], "correct": item["correct_count"]}
        for item in _enrich_all(db_srs.get_weak_cards(user_id=user_id, limit=5))
    ]
    try:
        weak_topics = db_utils.get_user_weaknesses(user_id=user_id, limit=5)
    except sqlite3.OperationalError:  # table lives in db_core's schema only
        weak_topics = []
    return {
        **stats,
        "user_id": user_id,
        "total_vocab": stats["total_items"],
        "lessons_with_vocab": len(days),
        "vocab_by_level": by_level,
        "vocab_by_week": by_week,
        "average_vocab_per_week": round(len(cards) / len(by_week), 1) if by_week else 0,
        "weak_words": weak_words,
        "weak_topics": weak_topics,
    }
