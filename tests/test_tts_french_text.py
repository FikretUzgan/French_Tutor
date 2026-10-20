"""Unit tests for the French text preparation that runs before synthesis."""

import pytest

from services.tts.french_text import (
    normalize_numbers,
    number_to_french_words,
    ordinal_to_french_words,
    prepare_for_speech,
    strip_speech_noise,
)


@pytest.mark.parametrize(
    "value,expected",
    [
        (0, "zéro"),
        (1, "un"),
        (7, "sept"),
        (16, "seize"),
        (17, "dix-sept"),
        (21, "vingt et un"),
        (22, "vingt-deux"),
        (25, "vingt-cinq"),
        (31, "trente et un"),
        (70, "soixante-dix"),
        (71, "soixante et onze"),
        (72, "soixante-douze"),
        (80, "quatre-vingts"),
        (81, "quatre-vingt-un"),
        (90, "quatre-vingt-dix"),
        (91, "quatre-vingt-onze"),
        (99, "quatre-vingt-dix-neuf"),
        (100, "cent"),
        (101, "cent un"),
        (200, "deux cents"),
        (201, "deux cent un"),
        (1000, "mille"),
        (1001, "mille un"),
        (2000, "deux mille"),
        (1990, "mille neuf cent quatre-vingt-dix"),
        (1000000, "un million"),
        (2000000, "deux millions"),
        (1000000000, "un milliard"),
        (-5, "moins cinq"),
    ],
)
def test_number_to_french_words(value, expected):
    assert number_to_french_words(value) == expected


@pytest.mark.parametrize(
    "value,feminine,expected",
    [
        (1, False, "premier"),
        (1, True, "première"),
        (2, False, "deuxième"),
        (5, False, "cinquième"),
        (9, False, "neuvième"),
        (21, False, "vingt et unième"),
        (80, False, "quatre-vingtième"),
        (100, False, "centième"),
    ],
)
def test_ordinal_to_french_words(value, feminine, expected):
    assert ordinal_to_french_words(value, feminine=feminine) == expected


@pytest.mark.parametrize(
    "text,expected",
    [
        ("25", "vingt-cinq"),
        ("Il a 25 ans.", "Il a vingt-cinq ans."),
        ("Elle a 31 ans.", "Elle a trente et un ans."),
        ("14h30", "quatorze heures trente"),
        ("9h", "neuf heures"),
        ("8h05", "huit heures cinq"),
        ("25 %", "vingt-cinq pour cent"),
        ("3,5", "trois virgule cinq"),
        ("1 500", "mille cinq cents"),
        ("1 000 000", "un million"),
        ("25 €", "vingt-cinq euros"),
        ("le 1er jour", "le premier jour"),
        ("la 1re fois", "la première fois"),
        ("le 2e étage", "le deuxième étage"),
        ("le 80e", "le quatre-vingtième"),
        # identifiers and level codes must survive untouched
        ("A1", "A1"),
        ("niveau B2", "niveau B2"),
        ("v0001", "v0001"),
        ("d001-p01", "d001-p01"),
        ("Bonjour !", "Bonjour !"),
    ],
)
def test_normalize_numbers(text, expected):
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize(
    "text,expected",
    [
        ("**Bonjour**", "Bonjour"),
        ("*Bonjour*", "Bonjour"),
        ("`Bonjour`", "Bonjour"),
        ("## Bonjour", "Bonjour"),
        ("- Bonjour", "Bonjour"),
        ("| Bonjour |", "Bonjour |"),
        ('❌ "Je suis" → ✅ "J\'ai"', "Je suis, J'ai"),
        ("≈ 3 personnes", "environ 3 personnes"),
        ("A & B", "A et B"),
    ],
)
def test_strip_speech_noise(text, expected):
    assert strip_speech_noise(text) == expected


def test_prepare_for_speech_on_a_lesson_line():
    line = '❌ "Je suis 25 ans." → ✅ "J\'ai 25 ans." (Age uses *avoir*, not *être*.)'
    assert prepare_for_speech(line) == "Je suis vingt-cinq ans. J'ai vingt-cinq ans. (Age uses avoir, not être.)"


def test_prepare_for_speech_is_stable_when_applied_twice():
    text = '❌ "Il a 25 ans." → ✅ "Il a vingt-cinq ans."'
    once = prepare_for_speech(text)
    assert prepare_for_speech(once) == once


def test_prepare_for_speech_returns_empty_for_markup_only():
    assert prepare_for_speech("❌ ✅ ** →") == ""
    assert prepare_for_speech("") == ""
