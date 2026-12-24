"""Fresh grammar drills constrained by the learner's studied curriculum."""

from __future__ import annotations

import json
import random
from collections import Counter
from typing import Any

import db_curriculum
import db_grammar
from services import answer_check, curriculum_service, levels, llm


class UnknownQuestion(LookupError):
    pass


class GenerationError(RuntimeError):
    pass


QUESTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "questions": {
            "type": "array", "minItems": 1, "maxItems": 30,
            "items": {
                "type": "object",
                "properties": {
                    "day": {"type": "integer"},
                    "kind": {"type": "string", "enum": ["fill_blank", "translate", "reorder"]},
                    "prompt": {"type": "string"},
                    "answers": {"type": "array", "minItems": 1, "maxItems": 5,
                                "items": {"type": "string"}},
                    "tokens": {"type": "array", "maxItems": 16,
                               "items": {"type": "string"}},
                    "explanation": {"type": "string"},
                },
                "required": ["day", "kind", "prompt", "answers", "tokens", "explanation"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["questions"],
    "additionalProperties": False,
}

ALTERNATIVE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "correct": {"type": "boolean"},
        "feedback": {"type": "string"},
    },
    "required": ["correct", "feedback"],
    "additionalProperties": False,
}


def _studied_context(user_id: int) -> tuple[list[dict[str, Any]], set[str]]:
    level = levels.get_level(levels.current_focus(user_id).level)
    contexts: list[dict[str, Any]] = []
    authored_keys: set[str] = set()
    for day in db_curriculum.studied_days(user_id):
        if day > level.last_day:
            continue
        try:
            _, document = curriculum_service.find_day(day)
        except curriculum_service.CurriculumNotFound:
            continue
        meta = document.get("meta") or {}
        grammar_notes = (document.get("sections") or {}).get("GRAMMAR")
        if meta.get("type") == "exam" or not grammar_notes:
            continue
        topic = str(meta.get("grammar_topic") or document.get("title") or "Grammar")
        words = curriculum_service.vocabulary_for_day(day)
        contexts.append({
            "day": day,
            "topic": topic,
            "grammar_notes": str(grammar_notes)[:1100],
            "vocabulary": [{"fr": str(word.get("fr") or ""),
                            "en": str(word.get("en") or "")}
                           for word in words[:8]],
        })
        for item in curriculum_service.collect_items(document):
            if item.get("type") == "reorder":
                answers = answer_check.accepted_values(item.get("answer"))
                if answers:
                    authored_keys.add(answer_check.normalize(answers[0]))
            elif item.get("type") in {"fill_blank", "translate"}:
                authored_keys.add(answer_check.normalize(item.get("prompt")))
    return contexts, authored_keys


def scope(user_id: int = 1) -> dict[str, Any]:
    contexts, _ = _studied_context(user_id)
    return {"studied_days": [entry["day"] for entry in contexts],
            "topics": [entry["topic"] for entry in contexts],
            "can_generate": bool(contexts) and llm.is_configured()}


def _key(kind: str, prompt: str, answers: list[str]) -> str:
    return answer_check.normalize(answers[0] if kind == "reorder" else prompt)


def _validate(raw: dict[str, Any], allowed: dict[int, dict[str, Any]],
              used_keys: set[str]) -> dict[str, Any] | None:
    day = raw["day"]
    kind = raw["kind"]
    if day not in allowed:
        return None
    prompt = raw["prompt"].strip()
    answers = [value.strip() for value in raw["answers"] if value.strip()]
    tokens = [value.strip() for value in raw["tokens"] if value.strip()]
    explanation = raw["explanation"].strip()
    if not prompt or not answers or not explanation or len(prompt) > 350:
        return None
    if kind == "fill_blank":
        if prompt.count("____") != 1 or tokens or any(len(answer.split()) > 3 for answer in answers):
            return None
    elif kind == "translate":
        if tokens or any(len(answer.split()) < 2 for answer in answers):
            return None
    elif kind == "reorder":
        if len(tokens) < 3 or len(answers) != 1:
            return None
        given_words = Counter(answer_check.normalize(" ".join(tokens)).split())
        answer_words = Counter(answer_check.normalize(answers[0]).split())
        if given_words != answer_words:
            return None
    else:
        return None
    prompt_key = _key(kind, prompt, answers)
    if not prompt_key or prompt_key in used_keys:
        return None
    return {"day": day, "kind": kind, "topic": allowed[day]["topic"],
            "prompt": prompt, "prompt_key": prompt_key,
            "answers": answers, "tokens": tokens, "explanation": explanation}


def _public_question(item: dict[str, Any], rng: random.Random) -> dict[str, Any]:
    question = {"question_id": item["question_id"], "day": item["day"],
                "topic": item["topic"], "kind": item["kind"],
                "question": item["prompt"]}
    if item["kind"] == "reorder":
        tokens = list(item["tokens"])
        rng.shuffle(tokens)
        if tokens == item["tokens"] and len(tokens) > 1:
            tokens.reverse()
        question["tokens"] = tokens
    return question


def questions(user_id: int = 1, limit: int = 10, rng: random.Random | None = None,
              client: Any = None) -> dict[str, Any]:
    """Ask the model for a new set, reject repeats, then store answers privately."""
    rng = rng or random.Random()
    limit = max(1, min(int(limit), 20))
    contexts, authored_keys = _studied_context(user_id)
    if not contexts:
        return {"count": 0, "studied_days": [], "questions": []}
    if client is None and not llm.is_configured():
        raise GenerationError("AI question generation is unavailable. Configure the LLM key first.")

    # Use the most recently studied lessons; mix one older day for spaced recall.
    chosen = contexts[-4:]
    older = contexts[:-4]
    if older:
        chosen = [rng.choice(older)] + chosen
    allowed = {entry["day"]: entry for entry in chosen}
    used_keys, recent_prompts = db_grammar.previous(user_id)
    used_keys |= authored_keys
    prepared: list[dict[str, Any]] = []
    quotas = {"fill_blank": (limit + 2) // 3,
              "translate": (limit + 1) // 3,
              "reorder": limit // 3}
    for attempt in range(2):
        remaining = limit - len(prepared)
        if remaining <= 0:
            break
        brief = {
            "level": levels.current_focus(user_id).level,
            "studied_lessons": chosen,
            "avoid_repeating": recent_prompts[-20:] + [item["prompt"] for item in prepared],
            "question_count": remaining,
            "required_types": {kind: count - sum(item["kind"] == kind for item in prepared)
                               for kind, count in quotas.items()},
            "variation_seed": rng.randrange(1_000_000_000),
        }
        messages = [
            {"role": "system", "content": (
                "You are a French grammar tutor. Create ORIGINAL, varied practice questions, "
                "never copy a curriculum example or a previous question. Stay strictly within "
                "the listed studied tenses, structures, verbs and vocabulary. Use a mix of "
                "fill_blank (one French blank for a verb form or word), translate (English cue "
                "requiring a complete French sentence), and reorder (French word tiles). "
                "For each item give its studied day, every natural accepted answer when possible, "
                "and a short explanation. For reorder, tokens must contain exactly the words of "
                "the single correct answer, including repeated words. For other kinds tokens is []. "
                "Do not reveal a fill_blank answer in its prompt. Answer with JSON only."
            )},
            {"role": "user", "content": json.dumps(brief, ensure_ascii=False)},
        ]
        try:
            result = llm.json_call(messages, schema=QUESTION_SCHEMA, temperature=0.85,
                                   max_tokens=max(1600, remaining * 420), retries=2,
                                   client=client)
        except llm.LLMError as exc:
            raise GenerationError("AI could not create grammar questions. Please retry.") from exc
        for raw in result["questions"]:
            item = _validate(raw, allowed, used_keys)
            if item is None:
                continue
            if sum(existing["kind"] == item["kind"] for existing in prepared) >= quotas[item["kind"]]:
                continue
            used_keys.add(item["prompt_key"])
            prepared.append(item)
            if len(prepared) == limit:
                break
    if not prepared:
        raise GenerationError("AI returned no new valid questions. Please retry.")
    saved = db_grammar.save(prepared, user_id)
    if not saved:
        raise GenerationError("AI repeated earlier questions. Please retry.")
    return {"count": len(saved),
            "studied_days": [entry["day"] for entry in contexts],
            "questions": [_public_question(item, rng) for item in saved]}


def check(question_id: str, user_answer: str, user_id: int = 1,
          client: Any = None) -> dict[str, Any]:
    item = db_grammar.get(question_id, user_id)
    if item is None:
        raise UnknownQuestion(question_id)
    verdict = answer_check.check_answer(
        {"type": item["kind"], "answer": item["answers"],
         "explanation": item["explanation"]}, user_answer)
    if item["kind"] == "translate" and not any(
        verdict[key] for key in ("correct", "almost_correct", "empty")
    ):
        try:
            alternative = llm.json_call([
                {"role": "system", "content": (
                    "Judge whether this learner's French sentence correctly expresses the English cue "
                    "and uses the studied grammar topic. Accept natural equivalent wording, "
                    "but reject wrong subject, tense, meaning or grammar. Return brief feedback in English."
                )},
                {"role": "user", "content": json.dumps({
                    "english_cue": item["prompt"], "grammar_topic": item["topic"],
                    "reference_answers": item["answers"], "learner_answer": user_answer,
                }, ensure_ascii=False)},
            ], schema=ALTERNATIVE_SCHEMA, temperature=0, max_tokens=450,
                retries=2, client=client)
        except llm.LLMError as exc:
            raise GenerationError("AI could not verify this sentence. Please retry.") from exc
        if alternative["correct"]:
            verdict["correct"] = True
            verdict["feedback"] = alternative["feedback"].strip() or "Correct alternative sentence."
        elif alternative["feedback"].strip():
            verdict["feedback"] = alternative["feedback"].strip()
    if not verdict["empty"]:
        db_curriculum.record_attempt(
            week=curriculum_service.day_to_week(item["day"]), day=item["day"],
            item_id=f"grammar:{question_id}", item_type=item["kind"], skill="grammar",
            section="GRAMMAR_DRILL", answer=user_answer,
            correct=verdict["correct"], almost_correct=verdict["almost_correct"],
            user_id=user_id,
        )
    return {"correct": verdict["correct"], "almost_correct": verdict["almost_correct"],
            "empty": verdict["empty"], "feedback": verdict["feedback"],
            "correct_answer": (verdict["expected"] or [""])[0],
            "explanation": verdict["explanation"]}
