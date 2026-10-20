"""Word-level alignment between a reference sentence and a verbatim transcript.

Pure functions only (no model, no I/O) so the behaviour that matters for
pronunciation feedback can be tested without a GPU.
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher

#: Pure text helper (no engine, no torch): one shared implementation of French
#: number wording, so "25" and "vingt-cinq" compare equal on both sides.
from services.tts.french_text import prepare_for_speech

from .models import AlignmentResult, SpokenWord, TokenFeedback

APOSTROPHES = {"\u2019": "'", "\u2018": "'", "\u02bc": "'", "`": "'"}

# Punctuation that faster-whisper may attach to the start or end of a word.
EDGE_PUNCTUATION = ",.;:!?\"'\u00ab\u00bb()[]{}<>\u2026\u2013\u2014\u00bf\u00a1\u201c\u201d"

TOKEN_RE = re.compile(
    r"[0-9A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF\u0152\u0153\u00C6\u00E6]+"
    r"(?:['\u2019-][0-9A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF\u0152\u0153\u00C6\u00E6]+)*"
)


def normalize_text(text: str) -> str:
    for bad, good in APOSTROPHES.items():
        text = text.replace(bad, good)
    return text


def tokenize(text: str) -> list[str]:
    """Split a sentence into word tokens, keeping inner apostrophes/hyphens."""
    return TOKEN_RE.findall(normalize_text(text or ""))


def compare_key(token: str) -> str:
    """Case-insensitive, punctuation-insensitive comparison key (accents kept)."""
    key = normalize_text(token).casefold().replace("\u00a0", " ").strip()
    # faster-whisper attaches punctuation to words ("Bonjour," / "soir.")
    key = key.strip(EDGE_PUNCTUATION).strip()
    # Apostrophes are not comparable across tokenisations: "s'il" == "s il".
    return key.replace("'", "")


ELIDING_PREFIXES = {"c", "j", "l", "d", "n", "m", "t", "s", "qu", "jusqu", "lorsqu", "puisqu", "quoiqu"}

_DIGITS_RE = re.compile(r"\d")


def expand_numbers(words: list[SpokenWord]) -> list[SpokenWord]:
    """Spell digit tokens out so they can be compared with written French.

    Both engines write numbers as digits ("J'ai 25 ans.", "14h30") while the
    curriculum writes them as words ("vingt-cinq", "quatorze heures trente").
    Without this, a perfectly read sentence was scored 0.57 because the number
    never matched. One spoken token can expand to several ("14h30" -> three
    words), so the pieces keep the original timestamps.
    """
    expanded: list[SpokenWord] = []
    for word in words:
        if not _DIGITS_RE.search(word.word or ""):
            expanded.append(word)
            continue
        pieces = tokenize(prepare_for_speech(word.word or ""))
        if not pieces:
            expanded.append(word)
            continue
        for piece in pieces:
            expanded.append(
                SpokenWord(
                    word=piece,
                    start=word.start,
                    end=word.end,
                    probability=word.probability,
                )
            )
    return expanded


def expand_reference(tokens: list[str]) -> list[str]:
    """Same expansion for the reference side (``"25 ans"`` vs ``"vingt-cinq ans"``)."""
    expanded: list[str] = []
    for token in tokens:
        if not _DIGITS_RE.search(token):
            expanded.append(token)
            continue
        expanded.extend(tokenize(prepare_for_speech(token)) or [token])
    return expanded


def merge_elisions(spoken_words: list[SpokenWord]) -> list[SpokenWord]:
    """Join split elisions: ["J'", "ai"] -> ["J'ai"].

    Whisper sometimes returns the apostrophe as its own token; without this the
    reference "J'ai" would look wrong even when the learner said it correctly.
    """
    merged: list[SpokenWord] = []
    index = 0
    while index < len(spoken_words):
        word = spoken_words[index]
        token = normalize_text(word.word or "")
        following = spoken_words[index + 1] if index + 1 < len(spoken_words) else None
        splits_elision = token.endswith("'") or token.casefold() in ELIDING_PREFIXES
        if splits_elision and following is not None:
            probabilities = [p for p in (word.probability, following.probability) if p is not None]
            tail = (following.word or "").lstrip()
            joiner = "" if token.endswith("'") or tail.startswith("'") else "'"
            merged.append(
                SpokenWord(
                    word=token + joiner + tail,
                    start=word.start,
                    end=following.end,
                    probability=min(probabilities) if probabilities else None,
                )
            )
            index += 2
            continue
        merged.append(word)
        index += 1
    return merged
def align_reference(
    reference: str,
    spoken_words: list[SpokenWord],
    low_confidence: float = 0.8,
) -> AlignmentResult:
    """Align ``spoken_words`` against ``reference`` word by word.

    Statuses:
      * ``correct``   – heard as written
      * ``uncertain`` – matched, but the model's probability is below
                        ``low_confidence`` (pronunciation worth checking)
      * ``different`` – a word was heard, but not the reference word
      * ``missing``   – the reference word was not heard at all
    Extra words the learner added are reported in ``extras``.
    """
    spoken_words = merge_elisions(list(spoken_words))
    spoken_words = expand_numbers(spoken_words)
    ref_tokens = expand_reference(tokenize(reference))
    ref_keys = [compare_key(t) for t in ref_tokens]
    hyp_keys = [compare_key(w.word) for w in spoken_words]

    tokens: list[TokenFeedback] = []
    extras: list[str] = []

    matcher = SequenceMatcher(a=ref_keys, b=hyp_keys, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for offset in range(i2 - i1):
                word = spoken_words[j1 + offset]
                status = "correct"
                if word.probability is not None and word.probability < low_confidence:
                    status = "uncertain"
                tokens.append(
                    TokenFeedback(
                        index=i1 + offset,
                        reference=ref_tokens[i1 + offset],
                        heard=word.word,
                        status=status,
                        probability=word.probability,
                    )
                )
        elif tag == "replace":
            paired = min(i2 - i1, j2 - j1)
            for offset in range(paired):
                word = spoken_words[j1 + offset]
                status = "different"
                if word.probability is not None and word.probability < low_confidence:
                    status = "uncertain"
                tokens.append(
                    TokenFeedback(
                        index=i1 + offset,
                        reference=ref_tokens[i1 + offset],
                        heard=word.word,
                        status=status,
                        probability=word.probability,
                    )
                )
            for offset in range(paired, i2 - i1):
                tokens.append(
                    TokenFeedback(
                        index=i1 + offset,
                        reference=ref_tokens[i1 + offset],
                        heard=None,
                        status="missing",
                    )
                )
            for offset in range(paired, j2 - j1):
                extras.append(spoken_words[j1 + offset].word)
        elif tag == "delete":
            for offset in range(i2 - i1):
                tokens.append(
                    TokenFeedback(
                        index=i1 + offset,
                        reference=ref_tokens[i1 + offset],
                        heard=None,
                        status="missing",
                    )
                )
        elif tag == "insert":
            for offset in range(j2 - j1):
                extras.append(spoken_words[j1 + offset].word)

    return AlignmentResult(
        reference=reference,
        transcript=" ".join(w.word for w in spoken_words).strip(),
        tokens=tokens,
        extras=extras,
        low_confidence_threshold=low_confidence,
    )
