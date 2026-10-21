"""Speaking practice that follows the lesson the learner is actually on.

The Speaking tab used to invent a role-play at a random location (bank,
airport, travel agency) for an "A1-A2" learner, so the scene had no relation to
the week being studied. The curriculum already writes a speaking task for every
day, with goals and a starter line; this module serves that task and, when the
learner asks for another scenario, keeps the LLM inside the same week.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from services import curriculum_service, levels

logger = logging.getLogger(__name__)

#: Tiers from the week files: 1 read-aloud, 2 guided role-play, 3 free role-play.
TIER_MODES = {
    1: "read_aloud",
    2: "guided_roleplay",
    3: "free_roleplay",
}

#: Locations that make sense for a beginner; harder settings unlock with level.
BEGINNER_LOCATIONS = ["Greeting a friend", "Café", "Classroom", "Shop", "Market", "Home"]
INTERMEDIATE_LOCATIONS = ["Ticket office", "Restaurant", "Hotel", "Train station", "Pharmacy"]
ADVANCED_LOCATIONS = ["Bank", "Airport", "Travel agency", "Debate club", "Job interview"]


def locations_for(level_code: str) -> List[str]:
    """Settings a level can handle: A1 stays at home/street level."""
    if level_code.startswith("A1"):
        return BEGINNER_LOCATIONS
    if level_code.startswith("A2"):
        return BEGINNER_LOCATIONS + INTERMEDIATE_LOCATIONS
    return BEGINNER_LOCATIONS + INTERMEDIATE_LOCATIONS + ADVANCED_LOCATIONS


def _day_speaking(day: int) -> Dict[str, Any] | None:
    """The day's SPEAKING payload (``sections`` is a list of {name, kind, data})."""
    try:
        payload = curriculum_service.day_payload(day)
    except curriculum_service.CurriculumNotFound:
        return None
    sections = payload.get("sections") or {}
    if isinstance(sections, list):
        sections = {str(item.get("name") or ""): item for item in sections}
    section = sections.get("SPEAKING")
    if not isinstance(section, dict):
        return None
    data = section.get("data", section)
    return data if isinstance(data, dict) and data else None


def day_words(day: int, limit: int = 8) -> List[Dict[str, Any]]:
    """The vocabulary that day teaches (already level-appropriate)."""
    try:
        entries = curriculum_service.vocabulary_for_day(day) or []
    except curriculum_service.CurriculumNotFound:
        return []
    words = []
    for entry in entries[:limit]:
        words.append(
            {
                "fr": entry.get("fr") or "",
                "en": entry.get("en") or entry.get("tr") or "",
                "example": entry.get("example") or "",
            }
        )
    return [word for word in words if word["fr"]]


def week_words(week: int, limit: int = 10) -> List[Dict[str, Any]]:
    """Vocabulary of the whole week, in lesson order."""
    try:
        detail = curriculum_service.week_detail(week)
    except curriculum_service.CurriculumNotFound:
        return []
    words: List[Dict[str, Any]] = []
    for day in detail.get("days") or []:
        for word in day_words(int(day), limit=4):
            if len(words) >= limit:
                return words
            if word["fr"] not in {existing["fr"] for existing in words}:
                words.append(word)
    return words


def curriculum_task(focus: levels.Focus, **kwargs) -> Dict[str, Any] | None:
    """The speaking task written for the learner's current day, if there is one."""
    section = _day_speaking(focus.day)
    if not section:
        return None
    tier = int(section.get("tier") or 1)
    goals = [str(goal) for goal in section.get("goals") or []]
    reference = [str(line) for line in section.get("reference") or []]
    scenario = str(section.get("scenario") or "").strip()
    starter = str(section.get("starter") or "").strip()
    mode = str(section.get("mode") or TIER_MODES.get(tier, "read_aloud"))

    lines = [scenario] if scenario else []
    if starter:
        lines.append(f"AI: {starter}")
    if reference:
        lines.append("")
        lines.extend(reference)
    return {
        "source": "curriculum",
        "location": f"Week {focus.week} · {focus.level} · {focus.week_title}".strip(" ·"),
        "scenario": "\n".join(lines).strip(),
        "targets": goals,
        "starter": starter,
        "reference": reference,
        "goals": goals,
        "tier": tier,
        "mode": mode,
        "vocabulary": day_words(focus.day, **kwargs),
        **focus.as_dict(),
    }


def llm_prompt(focus: levels.Focus, words: List[Dict[str, Any]], location: str) -> str:
    """Prompt for a *variant* of the week's task, not an unrelated role-play."""
    vocabulary = ", ".join(f"{word['fr']} ({word['en']})" for word in words) or "—"
    return f"""Create one short French role-play for a learner who is on week {focus.week}
("{focus.week_title}") of level {focus.level}.

Place: {location}
Level: {focus.level} — {focus.level_title}
Vocabulary to reuse: {vocabulary}

Rules:
- Stay on this week's theme and grammar. Do not introduce tenses or structures
  the level has not taught yet.
- Sentences must be short (6-10 words) and use only the vocabulary above plus
  everyday words from earlier weeks.
- The learner speaks first if the task is a read-aloud, otherwise the AI opens.

Answer exactly in this shape:

**Scenario Title** (2-3 words)
[Name of the roleplay]

**Your Role**
[Learner role, one line]

**AI Character's Role**
[Character, one line]

**Opening Dialogue**
AI: [Opening sentence in French]

**Your Goals**
- [Goal 1]
- [Goal 2]
- [Goal 3]"""


def parse_llm_scenario(text: str, focus: levels.Focus, words: List[Dict[str, Any]],
                       location: str) -> Dict[str, Any]:
    """Turn the model's markdown into the payload the tab renders.

    The goals are read back out so the UI can show them as chips; anything the
    model forgot keeps the curriculum's own goals, which are the safe default.
    """
    goals: List[str] = []
    for line in (text or "").splitlines():
        stripped = line.strip()
        if stripped.startswith(("- ", "* ")) and len(goals) < 4:
            goals.append(stripped[2:].strip())
    starter = ""
    for line in (text or "").splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("ai:"):
            starter = stripped[3:].strip()
            break
    return {
        "source": "llm",
        "location": f"{location} · Week {focus.week} · {focus.level}",
        "scenario": (text or "").strip(),
        "targets": goals,
        "starter": starter,
        "reference": [],
        "goals": goals,
        "tier": 2 if focus.level.startswith(("A1", "A2")) else 3,
        "mode": "guided_roleplay",
        "vocabulary": words,
        **focus.as_dict(),
    }


def fallback_task(focus: levels.Focus, words: List[Dict[str, Any]], location: str) -> Dict[str, Any]:
    """Deterministic variant used when the LLM is unavailable.

    Built from the week's own words, so the tab keeps working offline instead of
    failing (an unconfigured LLM used to leave the button dead).
    """
    lines: List[str] = []
    if words:
        lines.append(f"Use this week's words: {', '.join(word['fr'] for word in words[:6])}.")
        examples = [word["example"] for word in words if word.get("example")][:3]
        lines.extend(examples)
    goals = [f"Use « {word['fr']} »" for word in words[:3]] or ["Speak three short sentences"]
    return {
        "source": "fallback",
        "location": f"{location} · Week {focus.week} · {focus.level}",
        "scenario": "\n".join(lines) or f"Talk about: {focus.week_title}",
        "targets": goals,
        "starter": f"Bonjour ! On parle de « {focus.week_title} » ?" if focus.week_title else "",
        "reference": [],
        "goals": goals,
        "tier": 2,
        "mode": "guided_roleplay",
        "vocabulary": words,
        **focus.as_dict(),
    }
