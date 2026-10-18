"""The parametric exam item pipeline (plan phase 5.6, part 1).

Generated items are checked the way the exam will be graded: an item is only
valid if ``answer_check`` accepts its own key, the quota can be met from data,
and the same seed rebuilds the same paper.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
import yaml

from services import answer_check, exam_items

EXAMS = Path(__file__).resolve().parent.parent / "curriculum" / "exams"
A21 = EXAMS / "Level_A21.yaml"
A21_DATA = (EXAMS / "data" / "A2.1").as_posix()


def definition(**overrides) -> Dict:
    spec = {
        "level": "A2.1",
        "format": "test",
        "total_points": 20,
        "pass": {"overall": 10, "per_section_min": 2},
        "data": A21_DATA,
        "sections": [
            {"code": "CO", "points": 10,
             "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5}]},
            {"code": "CE", "points": 10,
             "pools": [{"family": "reading", "type": "read_answer", "count": 2, "points": 5}]},
        ],
    }
    spec.update(overrides)
    return spec


def write_definition(tmp_path: Path, spec: Dict) -> Path:
    path = tmp_path / "Level_T1.yaml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
    exam_items.clear_cache()
    return path


def build(tmp_path: Path, spec: Dict, attempt: int = 1, exclude=()) -> Dict:
    path = write_definition(tmp_path, spec)
    return exam_items.build_exam("A2.1", attempt, exam_path=path, exclude=exclude)


def items_of(paper: Dict) -> List[Dict]:
    return [item for section in paper["sections"] for item in section["items"]]


def answer_for(item: Dict):
    value = item.get("answer")
    return value[0] if isinstance(value, list) else value


# -- determinism and anti-repeat ----------------------------------------------

def test_the_same_seed_rebuilds_the_same_paper(tmp_path):
    assert build(tmp_path, definition()) == build(tmp_path, definition())


def test_a_different_attempt_asks_different_items(tmp_path):
    first = build(tmp_path, definition(), attempt=1)
    second = build(tmp_path, definition(), attempt=2,
                   exclude=first["fingerprints"].values())
    assert not set(first["fingerprints"].values()) & set(second["fingerprints"].values())


def test_five_attempts_do_not_repeat_the_last_three(tmp_path):
    spec = definition(sections=[
        {"code": "CO", "points": 25,
         "pools": [
             {"family": "listening", "type": "listen_mcq", "count": 3, "points": 5},
             {"family": "listening", "type": "listen_write", "count": 1, "points": 5},
             {"family": "listening", "type": "dictation", "count": 1, "points": 5},
         ]},
        {"code": "CE", "points": 25,
         "pools": [{"family": "reading", "type": "read_answer", "count": 5, "points": 5}]},
        {"code": "PE", "points": 25, "items": [
            {"type": "write_free", "skill": "writing", "points": 25,
             "prompt": "Écrivez un message.", "rubric": ["task"], "model_answer": "Bonjour."},
        ]},
        {"code": "PO", "points": 25, "items": [
            {"type": "write_free", "skill": "speaking", "points": 25,
             "prompt": "Parlez de vos projets.", "rubric": ["task"], "model_answer": "Je partirai."},
        ]},
    ], total_points=100)
    spec["pass"] = {"overall": 50, "per_section_min": 5}

    history: List[set] = []
    for attempt in range(1, 6):
        banned = set().union(*history[-3:]) if history else set()
        paper = build(tmp_path, spec, attempt=attempt, exclude=banned)
        fingerprints = set(paper["fingerprints"].values())
        assert not fingerprints & banned, f"attempt {attempt} repeated a recent item"
        assert paper["reused"] == 0
        history.append(fingerprints)


# -- validation and independent checking --------------------------------------

FAMILIES = ["conjugation", "agreement", "article", "tense_choice", "word_order",
            "listening", "translations", "reading", "vocabulary"]


def submitted_answer(item: Dict):
    if item["type"] == "match":
        return item["answer"]
    value = item.get("answer")
    return value[0] if isinstance(value, list) else value


def test_every_generated_item_is_valid_and_answerable():
    data = exam_items.load_data(exam_items.load_definition(A21), A21)
    checked = 0
    for family in FAMILIES:
        valid = 0
        for seed in ("A2.1:1", "A2.1:2", "A2.1:3"):
            for item in exam_items.candidates(family, None, data, seed):
                if exam_items.validate_item(item):
                    continue          # the generator drops these (e.g. answer in the hint)
                if item["type"] in answer_check.PENDING_TYPES:
                    continue
                result = answer_check.check_answer(item, submitted_answer(item))
                assert result["correct"], (family, item.get("prompt"), item.get("answer"))
                valid += 1
        assert valid >= 8, f"{family} produced only {valid} items"
        checked += valid
    assert checked >= 200


def test_validator_rejects_the_classic_mistakes():
    def mcq(**overrides) -> Dict:
        item = {"type": "mcq", "prompt": "Choisissez.", "options": ["a", "b", "c"], "answer": "a"}
        item.update(overrides)
        return item

    cases = [
        (mcq(answer=None), "missing answer"),
        (mcq(prompt="Choisissez a."), "visible in the prompt"),
        (mcq(options=["a", "a", "b"]), "options repeat"),
        (mcq(options=["a", "b"]), "3-4 options"),
        (mcq(answer=["a", "b"]), "exactly one option"),
        ({"type": "fill_blank", "prompt": "Je suis.", "answer": "suis"}, "no ____"),
        ({"type": "fill_blank", "prompt": "Je ____ {reste}.", "answer": "suis"}, "placeholder"),
        ({"type": "reorder", "prompt": "Ordre.", "tokens": ["a", "b"], "answer": "a b"}, "three tokens"),
        ({"type": "reorder", "prompt": "Ordre.", "tokens": ["je", "partirai", "demain"],
          "answer": "je partirai demain"}, "already in the correct order"),
        ({"type": "match", "prompt": "Associez.", "pairs": [["a", "1"], ["b", "1"], ["c", "3"]],
          "answer": [["a", "1"], ["b", "1"], ["c", "3"]]}, "repeat a side"),
        ({"type": "write_free", "prompt": "Écrivez.", "model_answer": ""}, "model_answer"),
        ({"type": "dictation", "prompt": "Écoutez.", "answer": "Bonjour."}, "audio"),
    ]
    for item, expected in cases:
        problems = " | ".join(exam_items.validate_item(item))
        assert expected in problems, (expected, problems)


def test_the_real_level_definition_is_a_complete_delf_paper():
    definition = exam_items.load_definition(A21)
    assert definition["level"] == "A2.1"
    assert definition["pass"] == {"overall": 50, "per_section_min": 5}
    assert [section["code"] for section in definition["sections"]] == ["CO", "CE", "PE", "PO"]

    paper = exam_items.build_exam("A2.1", 1, exam_path=A21)
    assert paper["total_points"] == 100
    assert [section["points"] for section in paper["sections"]] == [25, 25, 25, 25]

    items = items_of(paper)
    assert all(not exam_items.validate_item(item) for item in items)
    assert {item["type"] for item in items} >= {
        "listen_mcq", "listen_write", "dictation", "read_answer", "write_free"
    }
    assert all(item.get("audio") for item in items if item["type"].startswith("listen"))


def test_translate_match_word_order_and_grammar_families_build(tmp_path):
    spec = definition(sections=[
        {"code": "GR", "points": 20,
         "pools": [{"family": "conjugation", "type": "fill_blank", "count": 2, "points": 5},
                   {"family": "agreement", "type": "fill_blank", "count": 1, "points": 5},
                   {"family": "tense_choice", "type": "mcq", "count": 1, "points": 5}]},
        {"code": "OR", "points": 10,
         "pools": [{"family": "word_order", "type": "reorder", "count": 2, "points": 5}]},
        {"code": "TR", "points": 10,
         "pools": [{"family": "translations", "type": "translate", "count": 2, "points": 5}]},
        {"code": "VO", "points": 10,
         "pools": [{"family": "vocabulary", "type": "match", "count": 2, "points": 5}]},
    ], total_points=50)
    spec["pass"] = {"overall": 25, "per_section_min": 2}

    paper = build(tmp_path, spec)
    items = items_of(paper)

    assert [section["code"] for section in paper["sections"]] == ["GR", "OR", "TR", "VO"]
    assert {item["type"] for item in items} == {"fill_blank", "mcq", "reorder", "translate", "match"}
    assert all(not exam_items.validate_item(item) for item in items)
    match_items = [item for item in items if item["type"] == "match"]
    assert all(len(item["pairs"]) == 4 for item in match_items)


def test_reading_answers_follow_their_own_passage(tmp_path):
    paper = build(tmp_path, definition(sections=[
        {"code": "CE", "points": 25,
         "pools": [{"family": "reading", "type": "read_answer", "count": 5, "points": 5}]},
    ], total_points=25))
    reading = [item for item in items_of(paper) if item["type"] == "read_answer"]
    assert len(reading) == 5
    for item in reading:
        text = answer_check.normalize(item["text"])
        variants = answer_check.accepted_values(item["answer"])
        assert any(answer_check.normalize(value) in text for value in variants), item


def test_points_that_do_not_add_up_are_refused(tmp_path):
    spec = definition(sections=[
        {"code": "CO", "points": 10,
         "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5},
                   {"family": "conjugation", "type": "fill_blank", "count": 1, "points": 5}]},
    ], total_points=10)
    with pytest.raises(exam_items.DefinitionInvalid):
        build(tmp_path, spec)


def test_a_quota_the_data_cannot_fill_raises(tmp_path):
    spec = definition(sections=[
        {"code": "CO", "points": 20,
         "pools": [{"family": "listening", "type": "true_false", "count": 4, "points": 5}]},
    ], total_points=20)
    with pytest.raises(exam_items.QuotaNotMet) as error:
        build(tmp_path, spec)
    assert error.value.family == "listening" and error.value.found == 0


def test_public_paper_hides_the_answer_key(tmp_path):
    paper = build(tmp_path, definition())
    public = exam_items.public_paper(paper)

    assert "fingerprints" not in public and "reused" not in public
    for item in items_of(public):
        assert "answer" not in item and "model_answer" not in item
        assert "explanation" not in item
    assert exam_items.paper_answers(paper)  # the server keeps its own key


def test_unknown_family_is_a_definition_error(tmp_path):
    spec = definition(sections=[
        {"code": "CO", "points": 5,
         "pools": [{"family": "nope", "count": 1, "points": 5}]},
    ], total_points=5)
    with pytest.raises(exam_items.ExamPipelineError):
        build(tmp_path, spec)
