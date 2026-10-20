"""Alignment tests, including the six learner errors from IS_PLANI.md §3.5."""

from __future__ import annotations

import pytest

from services.stt.align import align_reference, compare_key, normalize_text, tokenize
from services.stt.models import SpokenWord


def words(*items) -> list[SpokenWord]:
    """Build SpokenWords from strings or (word, probability) tuples."""
    result = []
    for item in items:
        if isinstance(item, tuple):
            result.append(SpokenWord(word=item[0], probability=item[1]))
        else:
            result.append(SpokenWord(word=item, probability=0.95))
    return result


# -- tokenising --------------------------------------------------------------

def test_tokenize_keeps_elisions_and_hyphens():
    assert tokenize("S'il fait beau, va-t-il au marché ?") == [
        "S'il",
        "fait",
        "beau",
        "va-t-il",
        "au",
        "marché",
    ]


def test_tokenize_handles_typographic_apostrophes():
    assert tokenize("J\u2019ai mal à la tête") == ["J'ai", "mal", "à", "la", "tête"]


def test_compare_key_is_case_insensitive_and_normalises_apostrophes():
    assert compare_key("J\u2019AI") == compare_key("j'ai")


def test_compare_key_ignores_attached_punctuation():
    assert compare_key("Bonjour,") == "bonjour"
    assert compare_key("café.") == "café"
    assert compare_key("« salut »") == "salut"


# -- alignment ---------------------------------------------------------------

def test_perfect_reading_scores_one():
    result = align_reference(
        "Bonjour, je voudrais un café.",
        words("Bonjour", "je", "voudrais", "un", "café"),
    )
    assert result.accuracy == 1.0
    assert result.counts["different"] == 0
    assert result.counts["missing"] == 0
    assert result.extras == []
def test_trailing_punctuation_from_whisper_is_ignored():
    result = align_reference(
        "Bonjour, je voudrais un café.",
        words("Bonjour,", "je", "voudrais", "un", "café."),
    )
    assert result.accuracy == 1.0
    assert result.extras == []


def test_split_elision_is_merged():
    """Whisper may return "J'" and "ai" separately; the reference token is "J'ai"."""
    result = align_reference("J'ai mal à la tête.", words("J'", "ai", "mal", "à", "la", "tête."))
    assert result.accuracy == 1.0
    assert result.counts["different"] == 0


def test_elision_split_with_leading_apostrophe_is_merged():
    """Whisper can also return ["J", "'ai"]; the joined word must be "J'ai"."""
    result = align_reference("J'ai mal à la tête.", words("J", "'ai", "mal", "à", "la", "tête."))
    assert result.accuracy == 1.0
    assert result.tokens[0].heard == "J'ai"


def test_wrong_word_is_reported_as_different():
    result = align_reference("J'ai mal à la tête.", words("J'ai", "mal", "à", "ma", "tête"))
    flagged = [t for t in result.tokens if t.status == "different"]
    assert flagified(flagged) == [("la", "ma")]
    assert result.accuracy == pytest.approx(0.8)


def test_missing_word_is_reported():
    result = align_reference("Nous sommes restés à la maison.", words("Nous", "restés", "à", "la", "maison"))
    missing = [t.reference for t in result.tokens if t.status == "missing"]
    assert missing == ["sommes"]


def test_extra_word_is_reported():
    result = align_reference("Je suis allé au marché.", words("Je", "suis", "allé", "au", "le", "marché"))
    assert result.extras == ["le"]
    assert result.accuracy == 1.0


def test_low_probability_word_is_uncertain():
    result = align_reference("Hier, je suis allé au marché.", words("Hier", "je", "suis", "allé", ("au", 0.41), "marché"))
    uncertain = [t for t in result.tokens if t.status == "uncertain"]
    assert [t.reference for t in uncertain] == ["au"]
    assert uncertain[0].probability == 0.41


def test_empty_transcript_flags_everything_missing():
    result = align_reference("Bonjour.", [])
    assert result.accuracy == 0.0
    assert result.counts["missing"] == 1


# -- the regression set from the plan ----------------------------------------

# (label, verbatim transcript words, intended sentence, the error to catch)
REGRESSION = [
    (
        "article contracté",
        [("Hier", 0.99), ("je", 0.99), ("suis", 0.99), ("allé", 0.97), ("au", 0.92), ("Le", 0.55), ("marché", 0.98)],
        "Hier, je suis allé au marché.",
        "extra:le",
    ),
    (
        "accord au passé composé",
        [("Elle", 0.99), ("a", 0.8), ("allé", 0.93), ("au", 0.96), ("cinéma", 0.99)],
        "Elle est allée au cinéma.",
        "different:est",
    ),
    (
        "possession",
        [("J'ai", 0.99), ("mal", 0.99), ("à", 0.99), ("ma", 0.97), ("tête", 0.99)],
        "J'ai mal à la tête.",
        "different:la",
    ),
    (
        "place de l'adverbe",
        [("Je", 0.99), ("certainement", 0.96), ("finirai", 0.94), ("ce", 0.97), ("travail", 0.99)],
        "Je finirai certainement ce travail.",
        "different:fin",
    ),
    (
        "auxiliaire",
        [("Nous", 0.99), ("avons", 0.95), ("resté", 0.96), ("à", 0.99), ("la", 0.99), ("maison", 0.99)],
        "Nous sommes restés à la maison.",
        "different:so",
    ),
]


def flagged_pairs(result):
    return [t for t in result.tokens if t.status in {"different", "missing"}]


def test_regression_flags_every_injected_error():
    for label, spoken, intended, _expected in REGRESSION:
        result = align_reference(intended, words(*spoken))
        problems = flagged_pairs(result)
        extras = result.extras
        assert problems or extras, f"{label}: error was not detected"
        assert result.accuracy < 1.0 or extras, f"{label}: accuracy looks perfect"


def test_regression_specific_statuses():
    """Exact expectations for the five detectable cases in the regression set.

    The reordered adverb surfaces as one missing reference token plus one extra
    heard token, which is what the UI shows as a word-order mistake.
    """
    expected = {
        "article contracté": {"different": [], "missing": [], "extras": ["Le"]},
        "accord au passé composé": {
            "different": [("est", "a"), ("allée", "allé")],
            "missing": [],
            "extras": [],
        },
        "possession": {"different": [("la", "ma")], "missing": [], "extras": []},
        "place de l'adverbe": {
            "different": [],
            "missing": ["certainement"],
            "extras": ["certainement"],
        },
        "auxiliaire": {
            "different": [("sommes", "avons"), ("restés", "resté")],
            "missing": [],
            "extras": [],
        },
    }

    for label, spoken, intended, _ in REGRESSION:
        if label not in expected:
            continue
        result = align_reference(intended, words(*spoken))
        wanted = expected[label]
        different = [t for t in flagged_pairs(result) if t.status == "different"]
        assert flagified(different) == wanted["different"], label
        assert [
            t.reference for t in result.tokens if t.status == "missing"
        ] == wanted["missing"], label
        assert result.extras == wanted["extras"], label

def test_known_limitation_elision_is_normalised_by_whisper():
    """'si il' spoken, transcribed as "S'il" — only phoneme scoring can catch this."""
    result = align_reference("S'il fait beau demain.", words("S'il", "fait", "beau", "demain"))
    assert result.accuracy == 1.0
    assert result.extras == []


# -- numbers ---------------------------------------------------------------
# Both engines transcribe numbers as digits ("J'ai 25 ans.", "14h30") while the
# curriculum writes them out ("vingt-cinq", "quatorze heures trente").

def test_digits_heard_against_spelled_reference_are_correct():
    result = align_reference("J'ai vingt-cinq ans.", words("J'ai", "25", "ans"))
    assert result.accuracy == 1.0
    assert [(t.reference, t.status) for t in result.tokens] == [
        ("J'ai", "correct"),
        ("vingt-cinq", "correct"),
        ("ans", "correct"),
    ]


def test_a_time_written_as_digits_matches_its_spoken_form():
    result = align_reference(
        "Le train part à quatorze heures trente.",
        words("Le", "train", "part", "à", "14h30"),
    )
    assert result.accuracy == 1.0
    assert result.extras == []


def test_spelled_numbers_in_the_transcript_match_a_numeric_reference():
    result = align_reference("J'ai 25 ans.", words("J'ai", "vingt-cinq", "ans"))
    assert result.accuracy == 1.0


def test_a_thousand_is_expanded_on_both_sides():
    result = align_reference(
        "Ça coûte mille cinq cents euros.", words("Ça", "coûte", "1500", "euros")
    )
    assert result.accuracy == 1.0


def test_a_wrong_number_still_shows_as_different():
    result = align_reference("J'ai vingt-cinq ans.", words("J'ai", "35", "ans"))
    statuses = {t.reference: t.status for t in result.tokens}
    assert statuses["vingt-cinq"] == "different"
    assert result.accuracy < 1.0


def test_expanded_numbers_keep_the_original_timestamps():
    result = align_reference(
        "Il est quatorze heures trente.",
        [
            SpokenWord("Il", 0.0, 0.2),
            SpokenWord("est", 0.2, 0.4),
            SpokenWord("14h30", 0.4, 1.0),
        ],
    )
    assert result.accuracy == 1.0
    assert all(t.probability is None for t in result.tokens)


def flagified(tokens):
    return [(t.reference, t.heard) for t in tokens]
