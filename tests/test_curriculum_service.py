"""Tests for the v3 curriculum loader (services/curriculum_service.py)."""

from __future__ import annotations

import pytest

from services import curriculum_service as cs

PILOT_DAYS = [141, 142, 143, 144, 145, 156, 157, 158, 159, 160]

REQUIRED_SECTIONS = {
    "lesson": {"DIALOGUE", "GRAMMAR", "TR NOTE", "VOCABULARY", "PRACTICE", "SPEAKING", "QUIZ"},
    "review": {"REVIEW", "VOCABULARY", "PRACTICE", "SPEAKING", "QUIZ"},
    "exam": {"EXAM", "VOCABULARY"},
}


@pytest.fixture(autouse=True)
def _fresh_cache():
    cs.clear_cache()
    yield
    cs.clear_cache()


def test_pilot_weeks_are_listed_and_valid():
    weeks = cs.available_weeks()
    numbers = [week["week"] for week in weeks]
    assert {1, 29, 32} <= set(numbers)
    assert numbers == sorted(numbers)
    for week in weeks:
        assert week["valid"] is True
        assert week["days"] == list(range((week["week"] - 1) * 5 + 1, week["week"] * 5 + 1))
        assert week["block"] == (week["week"] - 1) // 4 + 1


def test_week_detail_lists_five_days_with_sections():
    detail = cs.week_detail(29)
    assert detail["title"] == "Plans for the future"
    assert [d["day"] for d in detail["days_detail"]] == [141, 142, 143, 144, 145]
    assert detail["days_detail"][0]["type"] == "lesson"
    assert detail["days_detail"][-1]["type"] == "review"
    assert "GRAMMAR" in detail["days_detail"][0]["sections"]


@pytest.mark.parametrize("day", PILOT_DAYS)
def test_every_pilot_day_has_its_required_sections(day):
    payload = cs.day_payload(day)
    assert payload["day"] == day
    assert payload["title"]
    names = {section["name"] for section in payload["sections"]}
    assert REQUIRED_SECTIONS[payload["type"]] <= names
    # no raw markdown leaks into the API payload
    assert "raw" not in payload
    assert all("raw" not in section for section in payload["sections"])


def test_day_payload_keeps_teaching_order():
    payload = cs.day_payload(141)
    assert [section["name"] for section in payload["sections"]] == [
        "DIALOGUE", "GRAMMAR", "TR NOTE", "VOCABULARY", "PRACTICE", "SPEAKING",
        "QUIZ", "HOMEWORK", "CULTURE",
    ]
    dialogue = payload["sections"][0]["data"]
    assert len(dialogue["lines"]) == 8
    assert {line["voice"] for line in dialogue["lines"]} == {"f", "m"}


def test_day_payload_exposes_voice_settings():
    voices = cs.day_payload(141)["voices"]
    assert voices["f"] and voices["m"] and voices["default"]


def test_find_item_locates_practice_quiz_and_exam_items():
    practice = cs.find_item("d141-p03")
    assert practice["section"] == "PRACTICE"
    assert practice["day"] == 141
    assert practice["type"] == "fill_blank"

    quiz = cs.find_item("d141-q03")
    assert quiz["section"] == "QUIZ"

    exam = cs.find_item("d160-q01")
    assert exam["section"] == "EXAM:CO"
    assert exam["points"] == 5


def test_exam_payload_has_four_sections_and_100_points():
    exam = cs.exam_payload(160)
    assert [section["code"] for section in exam["sections"]] == ["CO", "CE", "PE", "PO"]
    assert exam["total_points"] == 100
    assert sum(section["points"] for section in exam["sections"]) == 100
    assert exam["pass"] == {"overall": 50, "per_section_min": 5}
    assert sum(len(section["items"]) for section in exam["sections"]) == 13


def test_unknown_day_and_week_raise():
    with pytest.raises(cs.CurriculumNotFound):
        cs.day_payload(999)
    with pytest.raises(cs.CurriculumNotFound):
        cs.week_detail(999)
    with pytest.raises(cs.CurriculumNotFound):
        cs.find_item("d141-p99")


def test_all_pilot_items_are_unique_and_typed():
    seen = set()
    for day in PILOT_DAYS:
        _doc, day_doc = cs.find_day(day)
        for item in cs.collect_items(day_doc):
            item_id = item["id"]
            assert item_id not in seen
            seen.add(item_id)
            assert item.get("type")
            assert item.get("skill")
    assert len(seen) >= 100  # PRACTICE (8-12) + QUIZ (5-8) for ten days
