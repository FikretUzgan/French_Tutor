"""Tests for server-side answer checking (services/answer_check.py)."""

from __future__ import annotations

import pytest

from services import answer_check as ac
from services import curriculum_service as cs


def _item(item_id: str) -> dict:
    return cs.find_item(item_id)


# -- normalisation -----------------------------------------------------------

@pytest.mark.parametrize(
    "left,right",
    [
        ("  Bonjour  ", "bonjour"),
        ("Bonjour !", "bonjour"),
        ("J’ai 20 ans.", "J'ai 20 ans"),
        ("« Merci »", "merci"),
        ("Il   fait   beau", "il fait beau"),
        ("20 h 30", "20 h 30"),
    ],
)
def test_normalisation_ignores_case_space_and_punctuation(left, right):
    assert ac.normalize(left) == ac.normalize(right)


def test_normalisation_keeps_accents_and_elisions():
    assert ac.normalize("achèterai") != ac.normalize("acheterai")
    assert ac.normalize("s'il") != ac.normalize("si il")


def test_accent_fold_only_used_for_hints():
    assert ac.fold_accents("achèterai") == "acheterai"


# -- acceptance criteria from IS_PLANI.md §4.0 -------------------------------

def test_d141_q03_accepts_accented_answer():
    result = ac.check_answer(_item("d141-q03"), "achèterai")
    assert result["correct"] is True
    assert result["almost_correct"] is False


def test_d141_q03_flags_missing_accent_as_almost():
    result = ac.check_answer(_item("d141-q03"), "acheterai")
    assert result["correct"] is False
    assert result["almost_correct"] is True
    assert "accent" in result["feedback"].lower()
    assert "achèterai" in result["feedback"]


def test_d145_p10_accepts_accepted_variant():
    result = ac.check_answer(_item("d145-p10"), "Viendras-tu chez moi samedi ?")
    assert result["correct"] is True


def test_d141_p07_match_needs_every_pair():
    item = _item("d141-p07")
    pairs = {left: right for left, right in item["pairs"]}

    assert ac.check_answer(item, pairs)["correct"] is True

    pairs["je"], pairs["tu"] = pairs["tu"], pairs["je"]
    wrong = ac.check_answer(item, pairs)
    assert wrong["correct"] is False
    assert wrong["details"]["wrong_pairs"]
    assert len(wrong["expected"]) == len(item["pairs"])


def test_d141_p07_match_accepts_pair_lists():
    item = _item("d141-p07")
    assert ac.check_answer(item, item["pairs"])["correct"] is True


def test_d141_p08_reorder_accepts_tokens_in_order():
    item = _item("d141-p08")
    ordered = ["En septembre,", "nous", "déménagerons", "à Lyon."]
    assert ac.check_answer(item, ordered)["correct"] is True

    shuffled = ["nous", "déménagerons", "En septembre,", "à Lyon."]
    assert ac.check_answer(item, shuffled)["correct"] is False


def test_reorder_also_accepts_the_sentence():
    item = _item("d141-p08")
    assert ac.check_answer(item, "En septembre, nous déménagerons à Lyon.")["correct"] is True


# -- item types --------------------------------------------------------------

def test_mcq_and_true_false():
    mcq = _item("d141-q01")
    assert ac.check_answer(mcq, "prendrons")["correct"] is True
    assert ac.check_answer(mcq, "prenderons")["correct"] is False

    true_false = _item("d141-q06")
    assert ac.check_answer(true_false, "vrai")["correct"] is True
    assert ac.check_answer(true_false, "true")["correct"] is True
    assert ac.check_answer(true_false, "faux")["correct"] is False


def test_fill_blank_and_translate_are_exact():
    assert ac.check_answer(_item("d141-p03"), "travaillerai")["correct"] is True
    assert ac.check_answer(_item("d141-p03"), "travaillerai à Bordeaux")["correct"] is False

    translate = _item("d141-p10")
    assert ac.check_answer(translate, "Un jour, j'habiterai à l'étranger.")["correct"] is True
    assert ac.check_answer(translate, "j'habiterai à l'étranger")["correct"] is False


def test_read_answer_accepts_short_answer_inside_a_sentence():
    item = _item("d160-q06")  # accepts "30 ans"
    assert ac.check_answer(item, "30 ans")["correct"] is True
    assert ac.check_answer(item, "Elle aura 30 ans.")["correct"] is True
    assert ac.check_answer(item, "40 ans")["correct"] is False


def test_write_free_is_pending_with_model_answer():
    item = _item("d160-q11")
    result = ac.check_answer(item, "anything the learner writes")
    assert result["pending"] is True
    assert result["correct"] is False
    assert result["model_answer"]
    assert result["rubric"]


def test_empty_answer_is_reported_not_raised():
    result = ac.check_answer(_item("d141-q02"), "")
    assert result["empty"] is True
    assert result["correct"] is False
    assert result["expected"] == ["finirez"]


def test_wrong_answer_explains_the_first_difference():
    result = ac.check_answer(_item("d141-p04"), "choisirons pas")
    assert result["correct"] is False
    assert result["explanation"] == "Infinitive + -ons."
    assert "extra word" in result["feedback"].lower()
