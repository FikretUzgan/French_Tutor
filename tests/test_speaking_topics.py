"""Speaking practice must follow the lesson the learner is on.

The tab used to invent a role-play at a random location (bank, airport) for an
"A1-A2" learner who was working on week 11, so the scene had nothing to do with
the week. These tests pin the task served for the current day, the level-aware
location list, and the constraint put on the LLM when it makes a variant.
"""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import speaking as speaking_module
from services import levels, llm, speaking_topics

FOCUS = levels.Focus(
    level="A1.2",
    level_title="A1 — Everyday life",
    week=11,
    day=51,
    week_title="My weekend",
)


@pytest.fixture()
def a1_learner(monkeypatch):
    monkeypatch.setattr(levels, "current_focus", lambda user_id=1: FOCUS)
    return FOCUS


def client() -> TestClient:
    app = FastAPI()
    app.include_router(speaking_module.router)
    return TestClient(app)


# -- the task comes from the curriculum ------------------------------------

def test_the_current_day_has_a_task_with_goals_and_a_starter():
    task = speaking_topics.curriculum_task(FOCUS)

    assert task is not None
    assert task["source"] == "curriculum"
    assert task["week"] == 11 and task["level"] == "A1.2"
    assert task["tier"] == 1 and task["mode"] == "read_aloud"
    assert task["scenario"]
    assert task["starter"] == "Tu t'es levé tard samedi ?"
    assert len(task["goals"]) == 3
    assert task["reference"][0].startswith("Je me suis levé")


def test_the_location_names_the_week_instead_of_a_random_shop():
    task = speaking_topics.curriculum_task(FOCUS)

    assert task["location"] == "Week 11 · A1.2 · My weekend"


def test_the_task_carries_the_words_of_that_day():
    words = speaking_topics.day_words(51)

    assert [word["fr"] for word in words][:3] == ["s'amuser", "se reposer", "se promener"]
    assert all(word["en"] and word["example"] for word in words[:3])


def test_week_words_are_unique_and_capped():
    words = speaking_topics.week_words(11, limit=6)

    assert 0 < len(words) <= 6
    assert len({word["fr"] for word in words}) == len(words)


def test_a_missing_day_returns_no_task():
    assert speaking_topics.curriculum_task(
        levels.Focus(level="A1.2", level_title="x", week=11, day=99999, week_title="")
    ) is None


# -- the settings a level can handle --------------------------------------

def test_a1_locations_stay_everyday():
    beginnner = speaking_topics.locations_for("A1.1")

    assert "Bank" not in beginnner and "Airport" not in beginnner
    assert "Café" in beginnner


def test_a2_unlocks_places_that_need_a_transaction():
    options = speaking_topics.locations_for("A2.1")

    assert "Train station" in options and "Pharmacy" in options
    assert "Bank" not in options


def test_b1_and_up_get_the_harder_settings():
    assert "Bank" in speaking_topics.locations_for("B1.1")
    assert "Job interview" in speaking_topics.locations_for("B2.1")


# -- what the LLM is allowed to invent ------------------------------------

def test_the_prompt_pins_the_week_its_words_and_the_level():
    prompt = speaking_topics.llm_prompt(FOCUS, speaking_topics.day_words(51, limit=3), "Café")

    assert "week 11" in prompt and "My weekend" in prompt
    assert "A1.2" in prompt
    assert "s'amuser" in prompt
    assert "Do not introduce tenses" in prompt


def test_the_model_answer_is_parsed_into_goals_and_a_starter():
    answer = """**Scenario Title**
Un samedi

**Your Role**
Tu racontes ton week-end.

**Opening Dialogue**
AI: Tu t'es levé tard samedi ?

**Your Goals**
- Use three reflexive verbs
- Say what time you got up
- Add one negative"""

    task = speaking_topics.parse_llm_scenario(answer, FOCUS, [], "Café")

    assert task["source"] == "llm"
    assert task["starter"] == "Tu t'es levé tard samedi ?"
    assert task["goals"] == [
        "Use three reflexive verbs",
        "Say what time you got up",
        "Add one negative",
    ]
    assert task["location"] == "Café · Week 11 · A1.2"


def test_the_offline_fallback_speaks_with_the_weeks_words():
    task = speaking_topics.fallback_task(FOCUS, speaking_topics.day_words(51, limit=2), "Café")

    assert task["source"] == "fallback"
    assert "s'amuser" in task["scenario"]
    assert task["targets"]
    assert "My weekend" in task["starter"]


# -- endpoints -------------------------------------------------------------

def test_the_endpoint_serves_the_week_task(a1_learner):
    payload = client().get("/api/speaking/scenario").json()

    assert payload["success"] is True
    assert payload["source"] == "curriculum"
    assert payload["week"] == 11 and payload["level"] == "A1.2"
    assert payload["targets"]
    assert payload["vocabulary"]


def test_the_variant_stays_on_the_same_week(a1_learner, monkeypatch):
    captured: dict[str, str] = {}

    def fake_chat(messages, **kwargs):
        captured["prompt"] = messages[-1]["content"]
        return "**Opening Dialogue**\nAI: Salut, raconte ton week-end !\n\n**Your Goals**\n- Parler du samedi"

    monkeypatch.setattr(llm, "chat", fake_chat)
    payload = client().get("/api/speaking/random-scenario").json()

    assert payload["source"] == "llm"
    assert payload["location"].endswith("Week 11 · A1.2")
    assert "week 11" in captured["prompt"]
    assert "s'amuser" in captured["prompt"]


def test_a_dead_llm_still_yields_a_task(a1_learner, monkeypatch):
    def boom(*args, **kwargs):
        raise llm.LLMError("gateway down")

    monkeypatch.setattr(llm, "chat", boom)
    payload = client().get("/api/speaking/random-scenario").json()

    assert payload["source"] == "fallback"
    assert payload["targets"]
