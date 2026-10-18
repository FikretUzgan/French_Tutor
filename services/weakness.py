"""Weakness tracking, derived from the learner's quiz attempts.

Nothing is stored twice: every graded answer already sits in ``quiz_attempts``,
so accuracy per topic is computed from it on demand. That also means attempts
made before this module existed count, and a topic drops off the list as soon as
the recent answers improve.

* topic  = the first of the day's ``tags`` that is not a day-type marker
  (``review`` / ``exam`` lead the tags of review and exam days);
  exam answers are left out of topics (an exam spans several topics, one day
  tag cannot describe it) but still count for skills
* skill  = the item's ``skill`` (grammar, vocabulary, listening, ...)
* only the latest ``WINDOW`` answers of a topic count, and a topic needs
  ``MIN_ATTEMPTS`` answers before it is judged (one slip is not a weakness)
* below ``THRESHOLD`` (the 70 % daily-quiz pass mark) a topic is "weak"
"""

from __future__ import annotations

from typing import Any, Dict, List

import db_curriculum
from services import curriculum_service

WINDOW = 20
MIN_ATTEMPTS = 3
THRESHOLD = 0.7
MAX_DAYS = 3

#: tags that describe the kind of day, not a topic
GENERIC_TAGS = {"review", "exam"}


def _accuracy(correct: int, attempts: int) -> float:
    return round(correct / attempts, 3) if attempts else 0.0


def _recent(buckets: Dict[str, List[Dict[str, Any]]], key: str, row: Dict[str, Any]) -> None:
    bucket = buckets.setdefault(key, [])
    if len(bucket) < WINDOW:  # rows arrive newest first
        bucket.append(row)


def weaknesses(user_id: int = 1) -> Dict[str, Any]:
    """Topic and skill accuracy over the recent window, weakest first."""
    rows = db_curriculum.attempt_rows(user_id=user_id)
    by_tag: Dict[str, List[Dict[str, Any]]] = {}
    by_skill: Dict[str, List[Dict[str, Any]]] = {}
    tag_of_day: Dict[int, str] = {}

    for row in rows:
        day = int(row["day"])
        if day not in tag_of_day:
            topics = [t for t in curriculum_service.day_tags(day) if t not in GENERIC_TAGS]
            tag_of_day[day] = topics[0] if topics else ""
        if tag_of_day[day] and not str(row.get("section") or "").startswith("EXAM"):
            _recent(by_tag, tag_of_day[day], row)
        if row.get("skill"):
            _recent(by_skill, row["skill"], row)

    tags = []
    for tag, bucket in by_tag.items():
        if len(bucket) < MIN_ATTEMPTS:
            continue
        correct = sum(1 for r in bucket if r["correct"])
        per_day: Dict[int, List[int]] = {}
        for r in bucket:
            per_day.setdefault(int(r["day"]), []).append(1 if r["correct"] else 0)
        days = sorted(per_day, key=lambda d: (sum(per_day[d]) / len(per_day[d]), d))
        accuracy = _accuracy(correct, len(bucket))
        tags.append(
            {
                "tag": tag,
                "attempts": len(bucket),
                "correct": correct,
                "accuracy": accuracy,
                "weak": accuracy < THRESHOLD,
                "days": days[:MAX_DAYS],
            }
        )
    tags.sort(key=lambda t: (t["accuracy"], -t["attempts"], t["tag"]))

    skills = []
    for skill, bucket in by_skill.items():
        if len(bucket) < MIN_ATTEMPTS:
            continue
        correct = sum(1 for r in bucket if r["correct"])
        accuracy = _accuracy(correct, len(bucket))
        skills.append(
            {
                "skill": skill,
                "attempts": len(bucket),
                "correct": correct,
                "accuracy": accuracy,
                "weak": accuracy < THRESHOLD,
            }
        )
    skills.sort(key=lambda s: (s["accuracy"], -s["attempts"], s["skill"]))

    return {"tags": tags, "skills": skills, "threshold": THRESHOLD, "window": WINDOW}


def review_suggestions(user_id: int = 1, limit: int = 5) -> List[Dict[str, Any]]:
    """Weak topics with the days worth repeating (a failed exam proposes these)."""
    return [t for t in weaknesses(user_id)["tags"] if t["weak"]][: max(1, int(limit))]
