"""Unit tests for the Kyutai STT word-timestamp conversion (no torch, no model)."""

from __future__ import annotations

import pytest

from core.config import settings
from services.stt.align import align_reference
from services.stt.engine import FasterWhisperEngine
from services.stt.kyutai_engine import (
    KyutaiSTTEngine,
    TimedText,
    attach_punctuation,
    fit_word_timings,
    words_from_tokens,
)
from services.stt.models import SpokenWord
from services.stt.service import build_engine

FRAME_RATE = 12.5

# Fake sentencepiece vocabulary: ids <= 3 are specials, everything above is text.
PIECES = {10: "bonjour", 11: "le", 12: "monde", 20: "au revoir", 30: "s'il"}
WORD_TO_ID = {piece: token for token, piece in PIECES.items()}

EOS = 2
END_OF_PADDING = 0
PADDING = 3


def decode(ids) -> str:
    return " ".join(PIECES.get(int(token), "?") for token in ids if int(token) in PIECES)


def encode(word: str):
    return [WORD_TO_ID[word]] if word in WORD_TO_ID else [99]


def build(token_ids, *, offset=0.0, frame_rate=FRAME_RATE, with_encode=True):
    return words_from_tokens(
        token_ids,
        decode,
        frame_rate=frame_rate,
        offset_seconds=offset,
        eos_id=EOS,
        encode=encode if with_encode else None,
        end_of_padding_id=END_OF_PADDING,
        padding_token_id=PADDING,
    )


def test_two_words_with_boundaries():
    words = build([10, END_OF_PADDING, 11, END_OF_PADDING, 12, END_OF_PADDING, EOS])
    assert [w.text for w in words] == ["le", "monde"]
    assert words[0].start == pytest.approx(2 / FRAME_RATE)
    assert words[0].end == pytest.approx(3 / FRAME_RATE)
    assert words[1].start == pytest.approx(4 / FRAME_RATE)


def test_last_word_without_a_closing_boundary_or_eos():
    words = build([10, END_OF_PADDING, 11, END_OF_PADDING, 12])
    assert [w.text for w in words] == ["le", "monde"]
    assert words[-1].end == pytest.approx(5 / FRAME_RATE)


def test_offset_seconds_shifts_and_clamps_at_zero():
    shifted = build([10, END_OF_PADDING, 11, END_OF_PADDING, 12], offset=0.5)
    assert all(w.start >= 0.0 and w.end >= 0.0 for w in shifted)

    clamped = build([10, END_OF_PADDING, 11], offset=10.0)
    assert clamped[0].start == 0.0 and clamped[0].end == 0.0


def test_a_segment_holding_two_words_is_split_by_token_count():
    words = build([10, END_OF_PADDING, 20, END_OF_PADDING, EOS])
    assert [w.text for w in words] == ["au", "revoir"]
    assert words[0].start == pytest.approx(2 / FRAME_RATE)
    assert words[0].end == pytest.approx(3 / FRAME_RATE)
    assert words[1].start == pytest.approx(3 / FRAME_RATE)


def test_split_without_a_tokenizer_still_terminates():
    words = build([10, END_OF_PADDING, 20, END_OF_PADDING, EOS], with_encode=False)
    assert [w.text for w in words] == ["au", "revoir"]


def test_no_boundaries_means_no_words():
    assert build([10, 11, 12, EOS]) == []


def test_padding_tokens_are_filtered_out():
    words = build([10, END_OF_PADDING, PADDING, 11, END_OF_PADDING, EOS])
    assert [w.text for w in words] == ["le"]


def test_attach_punctuation_glues_marks_onto_the_previous_word():
    merged = attach_punctuation(
        [TimedText("bonjour", 0.0, 0.4), TimedText(",", 0.4, 0.4), TimedText("le", 0.5, 0.6)]
    )
    assert [w.text for w in merged] == ["bonjour,", "le"]
    assert merged[0].end == pytest.approx(0.4)


def test_attach_punctuation_drops_a_leading_mark():
    merged = attach_punctuation([TimedText("«", 0.0, 0.0), TimedText("bonjour", 0.1, 0.4)])
    assert [w.text for w in merged] == ["bonjour"]


def test_fit_word_timings_leaves_a_timeline_that_fits_untouched():
    words = [TimedText("bonjour", 0.2, 0.6), TimedText("le", 0.7, 1.0)]
    assert fit_word_timings(words, 1.2) == words


def test_fit_word_timings_rescales_a_timeline_that_overflows():
    # the decoder keeps emitting while the tail silence streams in: the last
    # word of a 2 s recording lands at 3 s without the correction
    words = [TimedText("bonjour", 0.5, 1.0), TimedText("monde", 2.0, 3.0)]
    fitted = fit_word_timings(words, 2.0)

    assert [w.text for w in fitted] == ["bonjour", "monde"]
    assert fitted[-1].end == pytest.approx(2.0)
    assert fitted[0].start < fitted[0].end < fitted[1].start
    assert fitted[0].start == pytest.approx(1 / 3, abs=1e-6)


def test_fit_word_timings_handles_an_empty_transcript():
    assert fit_word_timings([], 1.0) == []


def test_alignment_without_probabilities_never_reports_uncertain():
    result = align_reference(
        "Bonjour le monde",
        [SpokenWord("Bonjour"), SpokenWord("le"), SpokenWord("monde")],
    )
    assert result.accuracy == 1.0
    assert {token.status for token in result.tokens} == {"correct"}
    assert all(token.probability is None for token in result.tokens)


def test_alignment_still_catches_a_wrong_word():
    result = align_reference("Bonjour le monde", [SpokenWord("Bonjour"), SpokenWord("la")])
    statuses = {token.reference: token.status for token in result.tokens}
    assert statuses["le"] == "different"
    assert statuses["monde"] == "missing"


# -- engine selection --------------------------------------------------------

def test_kyutai_is_the_default_stt_engine():
    engine = build_engine(None)
    assert isinstance(engine, KyutaiSTTEngine)
    assert engine.model_name == settings.KYUTAI_MODEL


def test_whisper_request_falls_back_to_kyutai_when_it_is_disabled(monkeypatch):
    monkeypatch.setattr(settings, "WHISPER_ENABLED", False)
    assert isinstance(build_engine("faster-whisper"), KyutaiSTTEngine)


def test_whisper_is_only_built_when_it_is_enabled(monkeypatch):
    monkeypatch.setattr(settings, "WHISPER_ENABLED", True)
    assert isinstance(build_engine("faster-whisper"), FasterWhisperEngine)


def test_unknown_engine_names_still_end_up_on_kyutai():
    assert isinstance(build_engine("nonsense-engine"), KyutaiSTTEngine)
    assert isinstance(build_engine(""), KyutaiSTTEngine)
    assert isinstance(build_engine("auto"), KyutaiSTTEngine)
