"""Practice on top of the SRS cards: vocabulary words and missed quiz items.

* ``practice_questions`` picks cards for a mode and turns them into questions.
  A question never carries its answer; ``check`` grades on the server.
* Word cards ask English -> French. Multiple choice is offered when the deck has
  enough look-alike words for distractors (same part of speech first); otherwise
  the learner types the word.
* Item cards replay a quiz/exam item the learner got wrong
  (``register_missed_item``); only self-contained types are eligible.
* Typed answers go through ``answer_check`` (accents count: "acheterai" is
  "almost", not correct).
* Only ``daily`` practice reschedules a card; the other modes just count answers.
"""

from __future__ import annotations

import logging
import random
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import db_srs
from services import answer_check, curriculum_service, levels, weakness

logger = logging.getLogger(__name__)

#: UI mode names -> how cards are picked ("review"/"challenge" are API aliases)
MODES = {
    "daily": "daily",
    "review": "daily",
    "weak": "weak",
    "challenge": "weak",
    "all": "all",
}

OPTION_COUNT = 4

#: item types a card can replay without a reading text, audio or drag-and-drop
CARD_ITEM_TYPES = {"mcq", "true_false", "fill_blank", "translate"}
_QUIZ_ITEM_ID = re.compile(r"^d\d+-q\d+$")


def normalize_mode(mode: Optional[str]) -> str:
    return MODES.get((mode or "daily").lower(), "daily")


# ---------------------------------------------------------------------------
# Cards -> content
# ---------------------------------------------------------------------------

def enrich(card: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Merge a card with its curriculum content; ``None`` if that content is gone."""
    if card.get("kind") == db_srs.KIND_ITEM:
        try:
            item = curriculum_service.find_item(card["card_id"])
        except curriculum_service.CurriculumNotFound:
            return None
        return {
            **card,
            "item": item,
            "type": item.get("type"),
            "skill": item.get("skill", ""),
            "prompt": item.get("prompt", ""),
        }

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


def is_card_item(item: Dict[str, Any]) -> bool:
    """Quiz/exam items that can be replayed on their own."""
    return (
        item.get("type") in CARD_ITEM_TYPES
        and bool(_QUIZ_ITEM_ID.match(str(item.get("id", ""))))
        and not item.get("text")
        and not item.get("audio")
    )


def register_missed_item(item: Dict[str, Any], user_id: int = 1,
                         now: Optional[datetime] = None) -> bool:
    """Turn a wrongly answered quiz item into an SRS card (first due tomorrow)."""
    if not is_card_item(item) or item.get("day") is None:
        return False
    return db_srs.add_item_card(str(item["id"]), int(item["day"]), user_id=user_id, now=now)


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


# ---------------------------------------------------------------------------
# Questions
# ---------------------------------------------------------------------------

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


def _question_base(card: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "question_id": card["card_id"],
        "card_id": card["card_id"],
        "srs_id": card["srs_id"],
        "kind": card["kind"],
        "day": card.get("day"),
        "week": card.get("week"),
        "srs_meta": srs_meta(card),
    }


def _item_question(card: Dict[str, Any]) -> Dict[str, Any]:
    item = card["item"]
    if item["type"] == "true_false":
        options = ["vrai", "faux"]
    elif item["type"] == "mcq":
        options = [str(option) for option in item.get("options") or []]
    else:
        options = []
    label = f"Review · {card['skill']}" if card.get("skill") else "Review"
    return {
        **_question_base(card),
        "question": f"{label}: {card['prompt']}",
        "options": options,
        "pos": None,
    }


def build_question(card: Dict[str, Any], pool: List[Dict[str, Any]],
                   rng: Optional[random.Random] = None) -> Dict[str, Any]:
    """One question for a card; ``options`` is empty when typing is needed."""
    if card["kind"] == db_srs.KIND_ITEM:
        return _item_question(card)

    rng = rng or random.Random()
    wrong = _distractors(card, pool, rng, OPTION_COUNT - 1)
    options: List[str] = []
    if len(wrong) == OPTION_COUNT - 1:
        options = wrong + [card["fr"]]
        rng.shuffle(options)

    hint = f" ({card['tr']})" if card.get("tr") else ""
    return {
        **_question_base(card),
        "question": f"How do you say “{card['en']}”{hint} in French?",
        "options": options,
        "pos": card.get("pos"),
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
        cards = _daily_cards(user_id=user_id, limit=limit, now=now)

    pool = _enrich_all(db_srs.get_srs_items(user_id=user_id, kind=db_srs.KIND_WORD))
    questions = [build_question(item, pool, rng) for item in _enrich_all(cards)]
    return {
        "mode": mode,
        "count": len(questions),
        "questions": questions,
        "new_cards": created,
        "deck_size": len(pool),
        "scope": scope_info(user_id),
    }


# ---------------------------------------------------------------------------
# Level scope
# ---------------------------------------------------------------------------

def scope_weeks(user_id: int = 1) -> tuple[int, int]:
    """Week range of the level the learner is actually working in."""
    level = levels.get_level(levels.current_focus(user_id).level)
    return level.first_week, level.last_week


def scope_info(user_id: int = 1) -> Dict[str, Any]:
    """What the Vocabulary tab is currently drawing from (shown in the UI)."""
    focus = levels.current_focus(user_id)
    first_week, last_week = scope_weeks(user_id)
    return {
        "level": focus.level,
        "level_title": focus.level_title,
        "week": focus.week,
        "week_title": focus.week_title,
        "first_week": first_week,
        "last_week": last_week,
    }


def week_days(week: int) -> List[int]:
    return [(week - 1) * 5 + offset for offset in range(1, 6)]


def _in_scope(card: Dict[str, Any], first_week: int, last_week: int) -> bool:
    week = card.get("week")
    return isinstance(week, int) and first_week <= week <= last_week


def _daily_cards(user_id: int = 1, limit: int = 10,
                 now: Optional[datetime] = None) -> List[Dict[str, Any]]:
    """Due cards, with new *words* limited to the learner's level.

    An A1 learner had week-29/32 words in the deck (left over from days that
    were touched while testing), so "daily review" opened with B2 vocabulary.
    Reviews of cards already learned are kept -- losing them would break the
    schedule -- but nothing new is introduced from outside the level.
    """
    first_week, last_week = scope_weeks(user_id)
    due = db_srs.get_srs_due(user_id=user_id, limit=200, now=now)
    scoped = [card for card in due if _in_scope(card, first_week, last_week)]
    if scoped:
        return scoped[:limit]
    # Nothing from this level is due: keep going with the level's own cards.
    upcoming = [
        card for card in db_srs.get_srs_items(user_id=user_id, kind=db_srs.KIND_WORD)
        if _in_scope(card, first_week, last_week)
    ]
    if upcoming:
        return upcoming[:limit]
    # A level with no cards yet: quiz items still work, stray words do not.
    items = [card for card in due if card.get("kind") != db_srs.KIND_WORD]
    if items:
        return items[:limit]
    return due[:limit]


# ---------------------------------------------------------------------------
# Answers
# ---------------------------------------------------------------------------

class UnknownCard(LookupError):
    """The card is not in the learner's deck (or its content left the curriculum)."""


def _grade(item: Dict[str, Any], user_answer: str) -> Dict[str, Any]:
    if item["kind"] == db_srs.KIND_ITEM:
        verdict = answer_check.check_answer(item["item"], user_answer)
        expected = verdict.get("expected") or []
        return {
            "verdict": verdict,
            "correct_answer": str(expected[0]) if expected else "",
            "wrong_feedback": None,
        }
    verdict = answer_check.check_answer(
        {"type": "translate", "answer": accepted_forms(item["fr"])}, user_answer
    )
    return {
        "verdict": verdict,
        "correct_answer": item["fr"],
        "wrong_feedback": f"The answer is: {item['fr']}",
    }


def check(card_id: str, user_answer: str, mode: str = "daily", user_id: int = 1,
          now: Optional[datetime] = None) -> Dict[str, Any]:
    card = db_srs.get_card_by_card_id(card_id, user_id=user_id)
    item = enrich(card) if card else None
    if item is None:
        raise UnknownCard(card_id)

    graded = _grade(item, user_answer)
    verdict = graded["verdict"]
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
    elif graded["wrong_feedback"]:
        feedback = graded["wrong_feedback"]
    else:
        feedback = verdict["feedback"] or "Not quite."
        if graded["correct_answer"]:
            feedback += f" The answer is: {graded['correct_answer']}"

    is_word = item["kind"] == db_srs.KIND_WORD
    return {
        "user_id": user_id,
        "question_id": card_id,
        "kind": item["kind"],
        "correct": correct,
        "is_correct": correct,
        "almost_correct": almost,
        "empty": bool(verdict["empty"]),
        "correct_answer": graded["correct_answer"],
        "user_answer": user_answer,
        "feedback": feedback,
        "explanation": "" if is_word else verdict.get("explanation", ""),
        "ipa": item["ipa"] if is_word else "",
        "en": item["en"] if is_word else "",
        "tr": item["tr"] if is_word else "",
        "example": item["example"] if is_word else "",
        "example_en": item["example_en"] if is_word else "",
        "audio_text": item["fr"] if is_word else "",
        "srs": srs_meta(updated) if updated else None,
    }


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def vocabulary_stats(user_id: int = 1, now: Optional[datetime] = None) -> Dict[str, Any]:
    """Dashboard payload for the Vocabulary tab (words only; items counted apart)."""
    db_srs.sync_studied_days(user_id=user_id, now=now)
    stats = db_srs.get_srs_stats(user_id=user_id, now=now, kind=db_srs.KIND_WORD)
    cards = db_srs.get_srs_items(user_id=user_id, kind=db_srs.KIND_WORD)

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
        for item in _enrich_all(
            db_srs.get_weak_cards(user_id=user_id, limit=5, kind=db_srs.KIND_WORD)
        )
    ]
    weak_topics = [
        {"topic": entry["tag"], "accuracy_percentage": round(entry["accuracy"] * 100, 1),
         "attempts": entry["attempts"], "days": entry["days"]}
        for entry in weakness.review_suggestions(user_id=user_id)
    ]
    return {
        **stats,
        "user_id": user_id,
        "total_vocab": stats["total_items"],
        "review_items": db_srs.get_srs_stats(user_id=user_id, now=now, kind=db_srs.KIND_ITEM)["total_items"],
        "lessons_with_vocab": len(days),
        "vocab_by_level": by_level,
        "vocab_by_week": by_week,
        "average_vocab_per_week": round(len(cards) / len(by_week), 1) if by_week else 0,
        "weak_words": weak_words,
        "weak_topics": weak_topics,
        "scope": scope_info(user_id),
    }
