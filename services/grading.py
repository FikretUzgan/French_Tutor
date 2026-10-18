"""LLM rubric grading for open answers (IS_PLANI.md Faz 3).

Everything here goes through :func:`services.llm.json_call`, so the model can
only answer with schema-validated JSON: a score, per-criterion points, a short
feedback sentence and (optionally) a corrected version.

Callers degrade gracefully:

* :class:`~services.llm.LLMNotConfigured` - no key: keep the item "pending" and
  show the model answer, exactly as the pre-LLM behaviour did;
* :class:`~services.llm.LLMError` - gateway trouble: the endpoint reports 502.

The scoring contract used by the lesson screen (``write_free`` / ``speak_read``)
is the same dict :func:`services.answer_check.check_answer` returns, so wiring a
pending item to the LLM needs no UI change.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Mapping, Optional, Sequence

from services import llm
from services.llm import LLMError, LLMJSONError, LLMNotConfigured  # noqa: F401 (re-exported)

logger = logging.getLogger(__name__)

#: A rubric score at or above this ratio counts as a correct answer.
PASS_RATIO = 0.6

#: Between this ratio and :data:`PASS_RATIO` the answer is "almost correct".
ALMOST_RATIO = 0.4

#: The framework caps corrections at three per exchange.
MAX_CORRECTIONS = 3

#: The two-step fallback scores these two criteria only (small request).
TWO_STEP_CRITERIA = ("task", "grammar")

#: Shared score anchors so the same text gets the same band every time.
ANCHOR_TEXT = (
    "Score anchors (apply them consistently): "
    "0-20 unusable or off-task; 21-40 task only partly met, frequent blocking errors; "
    "41-60 understandable but many errors or thin content; "
    "61-80 good for the level with a few errors; 81-100 excellent, only minor slips. "
)

#: Grading runs without hidden thinking (it shares ``max_tokens`` with the answer
#: and made scores jump between runs). The model reasons in a short, visible
#: ``analysis`` field written before the score instead.
GRADING_REASONING_EFFORT = "none"

#: Token budget of the full grading calls (the answer itself needs ~500).
GRADING_MAX_TOKENS = 2500

ANALYSIS_TEXT = (
    "Fill 'analysis' FIRST: one short sentence each on task, grammar and vocabulary "
    "(max 60 words in total), then decide the score from that analysis. "
)

DEFAULT_WRITING_CRITERIA: Sequence[str] = ("task", "grammar", "vocabulary", "coherence")
DEFAULT_SPEAKING_CRITERIA: Sequence[str] = ("task", "range", "accuracy", "coherence")

#: Level-specific writing guidance for the system prompt.
LEVEL_GUIDANCE: Dict[str, str] = {
    "A1.1": "A1.1 beginner: 4-8 word sentences, present tense, only the most frequent words.",
    "A1.2": "A1.2: simple sentences, present tense plus near future, everyday vocabulary.",
    "A2.1": "A2.1: short connected sentences, passé composé and futur simple, common connectors.",
    "A2.2": "A2.2: 60-80 word texts, imparfait vs passé composé, polite formulas.",
    "B1.1": "B1.1: structured paragraphs, subjonctif introduced, opinion phrases.",
    "B1.2": "B1.2: 120+ words, varied connectors, hypotheses and reported speech.",
    "B2.1": "B2.1: argumentative texts, nuanced connectors, precise register.",
    "B2.2": "B2.2: essay-level texts, abstract topics, idiomatic range.",
    # stage-only labels used by the week front matter (``syllabus_level: A2``)
    "A1": "A1: simple sentences, present tense, everyday vocabulary.",
    "A2": "A2: short connected texts, passé composé and futur simple, common connectors.",
    "B1": "B1: structured paragraphs, opinion phrases, introduced subjonctif.",
    "B2": "B2: argumentative texts, nuanced connectors, precise register.",
}

#: When only a stage is known, grade against its entry point.
STAGE_DEFAULT: Dict[str, str] = {"A1": "A1.1", "A2": "A2.1", "B1": "B1.1", "B2": "B2.1"}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def level_guidance(level: Optional[str]) -> str:
    """Return the CEFR writing hint for ``level`` (falls back to A2)."""
    key = str(level or "").strip().upper()
    if key in LEVEL_GUIDANCE:
        return LEVEL_GUIDANCE[key]
    stage = key.split(".")[0]
    if stage in LEVEL_GUIDANCE:
        return LEVEL_GUIDANCE[stage]
    return LEVEL_GUIDANCE["A2"]


def _clamp(value: Any, low: float, high: float, default: float = 0.0) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    if number != number:  # NaN
        return default
    return max(low, min(high, number))


def _criteria_schema(criteria: Sequence[str], per_criterion_max: float) -> Dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            name: {"type": "number", "minimum": 0, "maximum": per_criterion_max}
            for name in criteria
        },
        "required": list(criteria),
        "additionalProperties": False,
    }


def _normalise_criteria(
    raw: Any, criteria: Sequence[str], per_criterion_max: float
) -> Dict[str, float]:
    source = raw if isinstance(raw, Mapping) else {}
    return {
        name: round(_clamp(source.get(name), 0, per_criterion_max), 1)
        for name in criteria
    }


def _errors_schema() -> Dict[str, Any]:
    return {
        "type": "array",
        "minItems": 0,
        "maxItems": 6,
        "items": {
            "type": "object",
            "properties": {
                "wrong": {"type": "string"},
                "right": {"type": "string"},
                "why": {"type": "string"},
            },
            "required": ["wrong", "right"],
            "additionalProperties": False,
        },
    }


def _with_analysis(schema: Dict[str, Any]) -> Dict[str, Any]:
    """Put an optional ``analysis`` string first so the model reasons before it scores.

    Optional on purpose: a reply that skips it is still a valid verdict (no extra
    retry round trip); the prompt asks for it.
    """
    properties = {"analysis": {"type": "string"}}
    properties.update(schema["properties"])
    return {**schema, "properties": properties}


def _clean_errors(raw: Any) -> List[Dict[str, str]]:
    if not isinstance(raw, (list, tuple)):
        return []
    cleaned: List[Dict[str, str]] = []
    for entry in raw[:6]:
        if not isinstance(entry, Mapping):
            continue
        wrong = str(entry.get("wrong") or "").strip()
        right = str(entry.get("right") or "").strip()
        if not wrong and not right:
            continue
        cleaned.append({"wrong": wrong, "right": right, "why": str(entry.get("why") or "").strip()})
    return cleaned


#: Longer texts are cut before grading so a request stays small.
MAX_GRADED_CHARS = 1500


def _trim_answer(text: str, limit: int = MAX_GRADED_CHARS) -> str:
    """Shrink a long answer to a head+tail excerpt (grading only needs the gist).

    The model behind the gateway loops on long texts when asked for JSON, so the
    request stays small; the learner still sees the full correction.
    """
    value = str(text or "").strip()
    if len(value) <= limit:
        return value
    head = value[: max(1, limit - 60)]
    if " " in head:
        head = head[: head.rfind(" ")]
    tail = value[-50:]
    if " " in tail:
        tail = tail[tail.find(" ") + 1 :]
    return f"{head} […] {tail}"


def _ratio_result(ratio: float) -> Dict[str, Any]:
    return {
        "correct": ratio >= PASS_RATIO,
        "almost_correct": ALMOST_RATIO <= ratio < PASS_RATIO,
        "empty": False,
        "lenient": False,
        "expected": [],
        "feedback": "",
        "pending": False,
        "model_answer": None,
        "rubric": None,
        "details": {},
    }


def _with_ratio(payload: Dict[str, Any], ratio: float) -> Dict[str, Any]:
    """Copy the score booleans from ``ratio`` onto an answer-check style payload."""
    flags = _ratio_result(ratio)
    payload.update(
        {
            "correct": flags["correct"],
            "almost_correct": flags["almost_correct"],
            "empty": False,
            "lenient": False,
        }
    )
    return payload


# ---------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------

def writing_schema(criteria: Sequence[str]) -> Dict[str, Any]:
    per_criterion = round(100.0 / max(1, len(criteria)), 2)
    return _with_analysis({
        "type": "object",
        "properties": {
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "criteria": _criteria_schema(criteria, per_criterion),
            "corrected_text": {"type": "string"},
            "feedback": {"type": "string"},
            "model_answer": {"type": "string"},
            "errors": _errors_schema(),
        },
        "required": ["score", "criteria", "feedback"],
        "additionalProperties": False,
    })


def minimal_writing_schema(criteria: Sequence[str]) -> Dict[str, Any]:
    """The smallest useful writing verdict.

    The gateway/model combination loops when a JSON schema grows, so the fallback
    path asks only for a score, the criteria and one feedback sentence.
    """
    per_criterion = round(100.0 / max(1, len(criteria)), 2)
    return {
        "type": "object",
        "properties": {
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "criteria": _criteria_schema(criteria, per_criterion),
            "feedback": {"type": "string"},
        },
        "required": ["score", "criteria", "feedback"],
        "additionalProperties": False,
    }


def _writing_messages(
    *,
    prompt: str,
    answer: str,
    level: Optional[str],
    criteria: Sequence[str],
    model_answer: Optional[str] = None,
    explanation: str = "",
    part: Optional[tuple] = None,
    analysis: bool = True,
) -> List[Dict[str, str]]:
    """``analysis=False`` for the fallback schemas, which have no analysis field."""
    system = (
        "You are a French teacher grading a written answer. "
        "Be strict but fair, and only judge what the learner wrote. "
        + ANCHOR_TEXT
        + f"{level_guidance(level)} "
        f"Score these criteria separately: {', '.join(criteria)}. "
        "Write the feedback in English (max 3 sentences) and quote French exactly. "
        + (ANALYSIS_TEXT if analysis else "")
        + "Return only the JSON object."
    )
    lines = [
        f"Task: {prompt}",
        f"Learner level: {level or 'A2.1'}",
    ]
    if part and part[1] > 1:
        lines.append(
            f"This is part {part[0]} of {part[1]} of the learner's answer; "
            "judge only this part."
        )
    lines += ["Learner's answer:", '"""', answer, '"""']
    if explanation:
        lines.append(f"Teaching note: {explanation}")
    lines.append(
        "Also give corrected_text (the learner's text with mistakes fixed, same language, "
        "max 200 characters) and errors: at most 3 items with wrong/right/why."
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": "\n".join(lines)}]


def _assess_text(
    *, prompt: str, text: str, level: Optional[str], client: Any = None
) -> str:
    """Plain-text assessment of a whole answer (JSON-free, safe on long input).

    The reasoning model behind the gateway loops when a long text is combined
    with a JSON schema, but answering in prose stays reliable.
    """
    system = (
        "You are a French teacher. Read the learner's answer and reply in at most "
        "three short English sentences: 1) whether the task was done, 2) the main "
        "grammar or vocabulary problems (quote the French), 3) one natural model answer."
    )
    user = (
        f"Task: {prompt}\nLearner level: {level or 'A2.1'}\n\n"
        f"Learner's answer:\n\"\"\"\n{text}\n\"\"\""
    )
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    last_error: Optional[Exception] = None
    for attempt in range(3):
        try:
            return llm.chat(
                messages,
                temperature=0.3,
                max_tokens=1500,
                client=client,
            ).strip()
        except llm.LLMNotConfigured:
            raise
        except llm.LLMError as exc:
            # The model loops on some texts; the next attempt usually gets through.
            last_error = exc
            logger.warning("Assessment attempt %s/3 failed: %s", attempt + 1, exc)
            if attempt < 2 and client is None:
                time.sleep(1.0)
    raise last_error if last_error else RuntimeError("assessment failed")


def grade_writing(
    *,
    prompt: str,
    answer: str,
    level: Optional[str] = None,
    criteria: Optional[Sequence[str]] = None,
    model_answer: Optional[str] = None,
    explanation: str = "",
    client: Any = None,
) -> Dict[str, Any]:
    """Grade a free written answer; returns an answer-check compatible dict."""
    rubric = tuple(criteria or DEFAULT_WRITING_CRITERIA)
    criteria = rubric
    graded_text = _trim_answer(answer, MAX_GRADED_CHARS)
    data: Optional[Dict[str, Any]] = None

    # 1) the good path: the whole text against the full rubric
    messages = _writing_messages(
        prompt=prompt,
        answer=graded_text,
        level=level,
        criteria=criteria,
        model_answer=model_answer,
        explanation=explanation,
    )
    try:
        data = llm.json_call(
            messages,
            schema=writing_schema(criteria),
            temperature=0.2,
            max_tokens=GRADING_MAX_TOKENS,
            retries=2,
            reasoning_effort=GRADING_REASONING_EFFORT,
            client=client,
        )
        logger.debug("Writing analysis: %s", data.get("analysis"))
    except llm.LLMError:
        logger.warning("Writing grade fell back to the two-step path")

    if data is None:
        # 2) prose assessment of the whole text, then a minimal JSON verdict
        criteria = tuple(TWO_STEP_CRITERIA)
        assessment = ""
        try:
            assessment = _assess_text(prompt=prompt, text=answer, level=level, client=client)
        except llm.LLMError:
            logger.warning("Assessment step failed; grading a short excerpt only")

        fallback_messages = _writing_messages(
            prompt=prompt,
            answer=_trim_answer(answer, 250),
            level=level,
            criteria=criteria,
            explanation=(
                f"Independent assessment of the full text: {assessment}" if assessment else explanation
            ),
            analysis=False,
        )
        try:
            data = llm.json_call(
                fallback_messages,
                schema=minimal_writing_schema(criteria),
                temperature=0.2,
                max_tokens=900,
                retries=2,
                client=client,
            )
        except llm.LLMError:
            # 3) last resort: a very short excerpt
            logger.warning("Minimal grade failed; retrying with a 120 character excerpt")
            short_messages = _writing_messages(
                prompt=prompt,
                answer=_trim_answer(answer, 120),
                level=level,
                criteria=criteria,
                analysis=False,
            )
            data = llm.json_call(
                short_messages,
                schema=minimal_writing_schema(criteria),
                temperature=0.2,
                max_tokens=900,
                retries=2,
                client=client,
            )

        if assessment:
            data["feedback"] = " ".join(
                part for part in (str(data.get("feedback") or "").strip(), assessment) if part
            )

    score = _clamp(data.get("score"), 0, 100)
    per_criterion = round(100.0 / max(1, len(criteria)), 2)
    payload = _with_ratio(_ratio_result(score / 100.0), score / 100.0)
    payload.update(
        {
            "explanation": explanation,
            "feedback": str(data.get("feedback") or "").strip(),
            "model_answer": str(data.get("model_answer") or model_answer or "").strip(),
            "rubric": list(rubric),
            "details": {
                "score": round(score, 1),
                "criteria": _normalise_criteria(data.get("criteria"), criteria, per_criterion),
                "corrected_text": str(data.get("corrected_text") or "").strip(),
                "errors": _clean_errors(data.get("errors")),
            },
        }
    )
    return payload


# ---------------------------------------------------------------------------
# Speaking
# ---------------------------------------------------------------------------

def speaking_schema(criteria: Sequence[str]) -> Dict[str, Any]:
    per_criterion = round(100.0 / max(1, len(criteria)), 2)
    return {
        "type": "object",
        "properties": {
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "criteria": _criteria_schema(criteria, per_criterion),
            "feedback": {"type": "string"},
            "model_answer": {"type": "string"},
            "errors": _errors_schema(),
        },
        "required": ["score", "criteria", "feedback"],
        "additionalProperties": False,
    }


def grade_speaking(
    *,
    prompt: str,
    transcript: str,
    level: Optional[str] = None,
    accuracy: Optional[float] = None,
    reference: Optional[str] = None,
    criteria: Optional[Sequence[str]] = None,
    client: Any = None,
) -> Dict[str, Any]:
    """Grade a spoken answer from its transcript (+ STT accuracy when available)."""
    rubric = tuple(criteria or DEFAULT_SPEAKING_CRITERIA)
    criteria = rubric
    schema = speaking_schema(criteria)

    system = (
        "You are a French teacher grading a spoken answer that was transcribed by speech "
        "recognition. Judge the language in the transcript, not the transcription typos; "
        "if a word is clearly a recogniser error, ignore it. "
        + ANCHOR_TEXT
        + f"{level_guidance(level)} "
        f"Score these criteria separately: {', '.join(criteria)}. "
        "Feedback in English, max 3 sentences. Return only the JSON object."
    )
    lines = [f"Speaking task: {prompt}", f"Learner level: {level or 'A2.1'}"]
    if reference:
        lines.append(f"Reference sentence: {reference}")
    if accuracy is not None:
        lines.append(f"Pronunciation accuracy from the audio check: {round(float(accuracy) * 100)}%")
    lines += ["Transcript:", '"""', transcript, '"""']
    lines.append("Give model_answer: one natural reply the learner could have said (max 2 sentences).")

    data = llm.json_call(
        [{"role": "system", "content": system}, {"role": "user", "content": "\n".join(lines)}],
        schema=schema,
        temperature=0.2,
        max_tokens=900,
        client=client,
    )

    score = _clamp(data.get("score"), 0, 100)
    per_criterion = round(100.0 / max(1, len(criteria)), 2)
    payload = _with_ratio(_ratio_result(score / 100.0), score / 100.0)
    payload.update(
        {
            "feedback": str(data.get("feedback") or "").strip(),
            "model_answer": str(data.get("model_answer") or "").strip(),
            "rubric": list(rubric),
            "details": {
                "score": round(score, 1),
                "criteria": _normalise_criteria(data.get("criteria"), criteria, per_criterion),
                "accuracy": accuracy,
                "errors": _clean_errors(data.get("errors")),
            },
        }
    )
    return payload


# ---------------------------------------------------------------------------
# Homework
# ---------------------------------------------------------------------------

def homework_schema() -> Dict[str, Any]:
    return _with_analysis({
        "type": "object",
        "properties": {
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "passed": {"type": "boolean"},
            "grammar_feedback": {"type": "string"},
            "vocabulary_feedback": {"type": "string"},
            "overall_feedback": {"type": "string"},
            "corrections": _errors_schema(),
        },
        "required": ["score", "passed", "overall_feedback"],
        "additionalProperties": False,
    })


def homework_compact_schema() -> Dict[str, Any]:
    """Smallest useful homework verdict (used by the two-step fallback)."""
    return {
        "type": "object",
        "properties": {
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "passed": {"type": "boolean"},
            "overall_feedback": {"type": "string"},
        },
        "required": ["score", "passed", "overall_feedback"],
        "additionalProperties": False,
    }


def review_homework(
    *,
    prompt: str,
    text: str,
    level: Optional[str] = None,
    client: Any = None,
) -> Dict[str, Any]:
    """Grade a homework submission: scores + feedback ready for ``db_homework``."""
    system = (
        "You are a French teacher correcting homework. "
        + ANCHOR_TEXT
        + f"{level_guidance(level)} "
        "Praise one concrete thing, then name at most three errors with the fix. "
        "Feedback in English; quote French exactly. "
        + ANALYSIS_TEXT
        + "Return only the JSON object."
    )
    user = "\n".join(
        [
            f"Homework task: {prompt}" if prompt else "Homework task: free writing practice.",
            f"Learner level: {level or 'A2.1'}",
            "Submission:",
            '"""',
            text,
            '"""',
            "passed = true when the task is fulfilled and the text is understandable for the level.",
        ]
    )
    try:
        data = llm.json_call(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            schema=homework_schema(),
            temperature=0.2,
            max_tokens=GRADING_MAX_TOKENS,
            reasoning_effort=GRADING_REASONING_EFFORT,
            client=client,
        )
        logger.debug("Homework analysis: %s", data.get("analysis"))
    except llm.LLMError:
        # Same two-step path as writing: assess in prose, then a small JSON call.
        logger.warning("Homework review fell back to the two-step path")
        assessment = _assess_text(prompt=prompt, text=text, level=level, client=client)
        fallback_user = "\n".join(
            [
                f"Homework task: {prompt}" if prompt else "Homework task: free writing practice.",
                f"Learner level: {level or 'A2.1'}",
                f"Teaching note from a full read: {assessment}",
                "Submission (excerpt):",
                '"""',
                _trim_answer(text, 250),
                '"""',
                "passed = true when the task is fulfilled and the text is understandable for the level.",
            ]
        )
        data = llm.json_call(
            [
                {"role": "system", "content": system.replace(ANALYSIS_TEXT, "")},
                {"role": "user", "content": fallback_user},
            ],
            schema=homework_compact_schema(),
            temperature=0.2,
            max_tokens=900,
            client=client,
        )
        data.setdefault("grammar_feedback", assessment)

    score = _clamp(data.get("score"), 0, 100)
    passed = bool(data.get("passed"))
    # Keep the model honest: an obviously weak score cannot "pass".
    if score < 50:
        passed = False
    return {
        "text_score": round(score, 1),
        "audio_score": None,
        "passed": passed,
        "grammar_feedback": str(data.get("grammar_feedback") or "").strip(),
        "vocabulary_feedback": str(data.get("vocabulary_feedback") or "").strip(),
        "pronunciation_feedback": None,
        "overall_feedback": str(data.get("overall_feedback") or "").strip(),
        "corrections": _clean_errors(data.get("corrections")),
        "score": round(score, 1),
    }


# ---------------------------------------------------------------------------
# Role-play (tier 2/3 conversation partner)
# ---------------------------------------------------------------------------

def roleplay_reply(
    *,
    scenario: str,
    ai_role: str,
    goals: Sequence[str] = (),
    history: Sequence[Mapping[str, str]] = (),
    message: str,
    level: Optional[str] = None,
    max_tokens: int = 400,
    client: Any = None,
) -> str:
    """Return the AI character's next line in French (plain text, no JSON)."""
    system = (
        f"You are {ai_role or 'a friendly French conversation partner'}. "
        f"Scenario: {scenario} "
        f"Learner level: {level or 'A2.1'} - stay inside the vocabulary and structures of "
        "this level; keep your turns to 1-3 short sentences and end with a question. "
        "Never switch to English and never write the learner's next line. "
        "Do not correct the learner here; corrections come at the end."
    )
    if goals:
        system += " Scenario goals: " + "; ".join(str(goal) for goal in goals) + "."

    messages: List[Dict[str, str]] = [{"role": "system", "content": system}]
    for turn in list(history)[-12:]:
        role = "assistant" if str(turn.get("role")) in {"ai", "assistant"} else "user"
        content = str(turn.get("content") or "").strip()
        if content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": message})

    reply = llm.chat(messages, temperature=0.7, max_tokens=max_tokens, client=client).strip()
    return reply


def roleplay_schema() -> Dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "corrections": _errors_schema(),
            "tip": {"type": "string"},
            "score": {"type": "number", "minimum": 0, "maximum": 100},
        },
        "required": ["summary", "corrections"],
        "additionalProperties": False,
    }


def roleplay_feedback(
    *,
    scenario: str,
    history: Sequence[Mapping[str, str]],
    level: Optional[str] = None,
    client: Any = None,
) -> Dict[str, Any]:
    """After an exchange: a short summary plus at most three corrections."""
    transcript_lines: List[str] = []
    for turn in history:
        role = "AI" if str(turn.get("role")) in {"ai", "assistant"} else "Learner"
        content = str(turn.get("content") or "").strip()
        if content:
            transcript_lines.append(f"{role}: {content}")

    system = (
        "You are a French teacher reviewing a role-play exchange. "
        f"{level_guidance(level)} "
        f"Give a one-sentence summary, at most {MAX_CORRECTIONS} corrections "
        "(wrong/right/why, French quoted exactly) and one tip. "
        "Feedback in English. Return only the JSON object."
    )
    user = "\n".join(
        [
            f"Scenario: {scenario}",
            f"Learner level: {level or 'A2.1'}",
            "Exchange:",
            "\n".join(transcript_lines) or "(empty exchange)",
        ]
    )
    data = llm.json_call(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        schema=roleplay_schema(),
        temperature=0.2,
        max_tokens=900,
        client=client,
    )
    return {
        "summary": str(data.get("summary") or "").strip(),
        "corrections": _clean_errors(data.get("corrections"))[:MAX_CORRECTIONS],
        "tip": str(data.get("tip") or "").strip(),
        "score": round(_clamp(data.get("score"), 0, 100), 1) if data.get("score") is not None else None,
    }
