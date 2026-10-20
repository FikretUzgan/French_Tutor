"""Turn written numbers into the French words a TTS engine can actually say.

Pocket TTS tokenises digits as raw bytes (``25`` -> ``<0x32><0x35>``), so a
lesson line containing ``25`` came out as noise instead of "vingt-cinq". Edge
happens to read digits correctly, but normalising once for every engine keeps
the audio identical no matter which engine answered and makes the cache key
stable.

The module is pure (no engine, no I/O) so it is cheap to unit-test:

    >>> prepare_for_speech('❌ "Je suis 25 ans." → ✅ "J\\'ai 25 ans."')
    'Je suis vingt-cinq ans. J\\'ai vingt-cinq ans.'
"""

from __future__ import annotations

import re

__all__ = [
    "number_to_french_words",
    "ordinal_to_french_words",
    "normalize_numbers",
    "strip_speech_noise",
    "prepare_for_speech",
]

_UNITS = (
    "zéro",
    "un",
    "deux",
    "trois",
    "quatre",
    "cinq",
    "six",
    "sept",
    "huit",
    "neuf",
    "dix",
    "onze",
    "douze",
    "treize",
    "quatorze",
    "quinze",
    "seize",
)

_TENS = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}

#: French reads "71" as "soixante et onze" but "81" as "quatre-vingt-un".
_MAX_VALUE = 999_999_999_999


def _below_100(number: int) -> str:
    if number < 17:
        return _UNITS[number]
    if number < 20:
        return "dix-" + _UNITS[number - 10]
    if number < 70:
        tens, unit = divmod(number, 10)
        word = _TENS[tens * 10]
        if unit == 0:
            return word
        if unit == 1:
            return f"{word} et un"
        return f"{word}-{_UNITS[unit]}"
    if number < 80:
        if number == 71:
            return "soixante et onze"
        return "soixante-" + _below_100(number - 60)
    if number == 80:
        return "quatre-vingts"
    return "quatre-vingt-" + _below_100(number - 80)


def _below_1000(number: int) -> str:
    if number < 100:
        return _below_100(number)
    hundreds, rest = divmod(number, 100)
    if hundreds == 1:
        word = "cent"
    else:
        # "deux cents" but "deux cent un"; "cent" itself never takes an s
        word = f"{_UNITS[hundreds]} cent" + ("s" if rest == 0 else "")
    return f"{word} {_below_100(rest)}" if rest else word


def number_to_french_words(value: int) -> str:
    """Spell an integer the way a French speaker reads it."""
    number = int(value)
    if number < 0:
        return "moins " + number_to_french_words(-number)
    if number > _MAX_VALUE:
        return str(number)  # not worth inventing "billions" nobody says
    if number < 1000:
        return _below_1000(number)
    for scale, name in ((10**9, "milliard"), (10**6, "million")):
        if number >= scale:
            head, rest = divmod(number, scale)
            words = f"{number_to_french_words(head)} {name}" + ("s" if head > 1 else "")
            return f"{words} {number_to_french_words(rest)}" if rest else words
    head, rest = divmod(number, 1000)
    words = "mille" if head == 1 else f"{number_to_french_words(head)} mille"
    return f"{words} {number_to_french_words(rest)}" if rest else words


def ordinal_to_french_words(value: int, feminine: bool = False) -> str:
    """``1`` -> premier/première, ``21`` -> vingt et unième, ``80`` -> quatre-vingtième."""
    number = int(value)
    if number == 1:
        return "première" if feminine else "premier"
    base = number_to_french_words(number)
    if base.endswith("quatre-vingts"):
        base = base[: -len("s")]
    elif base.endswith("cents"):
        base = base[: -len("s")]
    if base.endswith("cinq"):
        return base + "uième"
    if base.endswith("neuf"):
        return base[:-1] + "vième"
    return base + "ième"


# -- text normalisation ------------------------------------------------------

_TIME_RE = re.compile(r"(?<!\d)(\d{1,2})\s*h\s*(\d{2})?(?!\d)", re.IGNORECASE)
_PERCENT_RE = re.compile(r"(?<![\w.,])(\d[\d\s ]*)\s*%")
_CURRENCY_RE = re.compile(r"(?<![\w.,])(\d[\d\s ]*)\s*(€|\$|£)")
_ORDINAL_RE = re.compile(r"(?<![\w.,])(\d+)\s*(?:er|re|ème|eme|e)(?![\w])", re.IGNORECASE)
_THOUSANDS_RE = re.compile(r"(?<![\d.,])(\d{1,3}(?:[  ]\d{3})+)(?![\d])")
_DECIMAL_RE = re.compile(r"(?<![\d.,])(\d+)[.,](\d+)(?![\d])")
_INTEGER_RE = re.compile(r"(?<![\w.,])\d+(?![\w])")

#: Symbols that reach the TTS from markdown/lesson markup. They carry no sound.
_NOISE_MAP = {
    "❌": "",
    "✅": "",
    "⚠️": "",
    "⚠": "",
    "🔊": "",
    "🐢": "",
    "→": ", ",
    "←": ", ",
    "↔": ", ",
    "⇒": ", ",
    "≈": " environ ",
    "~": " environ ",
    "&": " et ",
    "%": " pour cent ",
    "€": " euros ",
    "$": " dollars ",
    "£": " livres ",
    '"': "",
    "“": "",
    "”": "",
    "«": "",
    "»": "",
    "„": "",
    "_": " ",
}

_MARKDOWN_RE = re.compile(r"(\*\*|__|\*|`|#{1,6}\s|^\s*[-*•]\s+|^\s*\|\s*|^\s*>\s?)", re.MULTILINE)
_SPACES_RE = re.compile(r"[ \t]+")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"\s+([,.;:!?])")


def _spell_digits(digits: str) -> str:
    """Spell a run of digits that may be split in thousands groups."""
    cleaned = re.sub(r"[^\d]", "", digits)
    if not cleaned:
        return ""
    return number_to_french_words(int(cleaned))


def normalize_numbers(text: str) -> str:
    """Replace the numbers in ``text`` with their French wording."""
    if not text:
        return ""

    out = text

    # 14h30 / 9h -> quatorze heures trente / neuf heures
    def _time(match: re.Match[str]) -> str:
        hours = int(match.group(1))
        minutes = match.group(2)
        words = f"{number_to_french_words(hours)} heure" + ("s" if hours > 1 else "")
        if minutes is None:
            return words
        value = int(minutes)
        if value == 0:
            return words
        if value == 1:
            return words + " et une minute"
        return words + " " + number_to_french_words(value)

    out = _TIME_RE.sub(_time, out)
    out = _PERCENT_RE.sub(lambda m: _spell_digits(m.group(1)) + " pour cent", out)
    out = _CURRENCY_RE.sub(lambda m: _spell_digits(m.group(1)) + _currency_word(m.group(2)), out)
    out = _ORDINAL_RE.sub(
        lambda m: ordinal_to_french_words(int(m.group(1)), feminine=m.group(0).lower().endswith("re")),
        out,
    )
    out = _THOUSANDS_RE.sub(lambda m: _spell_digits(m.group(1)), out)
    out = _DECIMAL_RE.sub(
        lambda m: f"{number_to_french_words(int(m.group(1)))} virgule "
        f"{number_to_french_words(int(m.group(2)))}",
        out,
    )
    out = _INTEGER_RE.sub(lambda m: number_to_french_words(int(m.group(0))), out)
    return out


def _currency_word(symbol: str) -> str:
    return {"€": " euros", "$": " dollars", "£": " livres"}.get(symbol, "")


def strip_speech_noise(text: str) -> str:
    """Drop the markdown/emoji scaffolding that would otherwise be read aloud."""
    if not text:
        return ""
    out = _MARKDOWN_RE.sub(" ", text)
    for symbol, replacement in _NOISE_MAP.items():
        out = out.replace(symbol, replacement)
    out = _SPACES_RE.sub(" ", out)
    out = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", out)
    # an arrow at the end of a sentence leaves "ans.," behind: keep one stop
    out = re.sub(r"\s*([.!?;:])\s*,\s*", r"\1 ", out)
    # a comma created by an arrow at the end of a phrase reads as a pause
    out = re.sub(r"\s*,\s*,+", ",", out)
    out = re.sub(r"^[\s,;]+", "", out)
    return out.strip()


def prepare_for_speech(text: str) -> str:
    """Everything the engines need before synthesis: clean text, numbers as words."""
    cleaned = strip_speech_noise(text)
    if not cleaned:
        return ""
    return normalize_numbers(cleaned).strip()
