"""Data model for speech-to-text results and reference alignment."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SpokenWord:
    word: str
    start: float | None = None
    end: float | None = None
    probability: float | None = None

    def as_dict(self) -> dict:
        return {
            "word": self.word,
            "start": self.start,
            "end": self.end,
            "probability": self.probability,
        }


@dataclass
class Transcription:
    text: str
    language: str
    language_probability: float | None
    duration: float | None
    words: list[SpokenWord] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "text": self.text,
            "language": self.language,
            "language_probability": self.language_probability,
            "duration": self.duration,
            "words": [w.as_dict() for w in self.words],
        }


@dataclass(frozen=True)
class TokenFeedback:
    """One reference token compared with what the model heard."""

    index: int
    reference: str
    heard: str | None
    status: str  # correct | uncertain | different | missing
    probability: float | None = None

    @property
    def is_ok(self) -> bool:
        return self.status in {"correct", "uncertain"}

    def as_dict(self) -> dict:
        return {
            "index": self.index,
            "reference": self.reference,
            "heard": self.heard,
            "status": self.status,
            "probability": self.probability,
        }


@dataclass
class AlignmentResult:
    reference: str
    transcript: str
    tokens: list[TokenFeedback]
    extras: list[str] = field(default_factory=list)
    low_confidence_threshold: float = 0.8

    @property
    def counts(self) -> dict[str, int]:
        counts = {"correct": 0, "uncertain": 0, "different": 0, "missing": 0}
        for token in self.tokens:
            counts[token.status] = counts.get(token.status, 0) + 1
        counts["extra"] = len(self.extras)
        return counts

    @property
    def accuracy(self) -> float:
        if not self.tokens:
            return 0.0
        ok = sum(1 for t in self.tokens if t.is_ok)
        return round(ok / len(self.tokens), 3)

    def as_dict(self) -> dict:
        return {
            "reference": self.reference,
            "transcript": self.transcript,
            "accuracy": self.accuracy,
            "counts": self.counts,
            "tokens": [t.as_dict() for t in self.tokens],
            "extras": list(self.extras),
            "low_confidence_threshold": self.low_confidence_threshold,
        }
