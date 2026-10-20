"""Exam grading, shared by the block exam and the level exam (phase 5.5).

Both exams use the same paper shape (``format``, ``total_points``, ``pass`` and
four ``sections`` of ``items``) and the same DELF rule: at least 50 % overall and
at least 5 of 25 in every section. Keeping the loop in one place means a level
exam can never grade differently from a lesson-block exam.

Only the grading lives here. Storing attempts, creating review cards and saving
the aggregate result stay in the routers, which know what the submission is.

PE/PO items are open production: without an LLM they stay *pending*, the paper is
``completed: false`` and the learner cannot pass (a level is never skipped on a
half-graded exam).
"""

from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Mapping, Optional

from services import answer_check, grading, llm

logger = logging.getLogger(__name__)

#: ``grade_open(item, answer, level=...) -> graded dict | None``
GradeOpen = Callable[..., Optional[Dict[str, Any]]]


def grade_open_item(item: Dict[str, Any], answer: Any, *, level: str = "") -> Optional[Dict[str, Any]]:
    """Grade a pending (open) item with the LLM; ``None`` when unavailable."""
    if not llm.is_configured():
        return None

    item_type = str(item.get("type") or "")
    prompt = str(item.get("prompt") or "")
    text = "" if answer is None else str(answer)

    if item_type == "write_free":
        return grading.grade_writing(
            prompt=prompt,
            answer=text,
            level=level,
            criteria=item.get("rubric"),
            model_answer=item.get("model_answer"),
            explanation=str(item.get("explanation") or ""),
        )
    if item_type == "speak_read":
        # The model answer is the reference; ``audio`` may be the examiner's
        # spoken question (production tasks) rather than a text to read aloud.
        answers = answer_check.accepted_values(item.get("answer"))
        return grading.grade_speaking(
            prompt=prompt,
            transcript=text,
            level=level,
            reference=str((answers[0] if answers else "") or item.get("audio") or ""),
            criteria=item.get("rubric"),
        )
    return None


def _wrong(item: Dict[str, Any], problem: str) -> Dict[str, Any]:
    return {
        "correct": False,
        "almost_correct": False,
        "expected": answer_check.accepted_values(item.get("answer")),
        "explanation": item.get("explanation", ""),
        "feedback": problem or "No answer given.",
        "pending": False,
        "model_answer": None,
        "rubric": None,
    }


def grade_exam(
    exam: Mapping[str, Any],
    answers: Mapping[str, Any],
    *,
    level: str = "",
    grade_open: Optional[GradeOpen] = None,
) -> Dict[str, Any]:
    """Grade one exam paper and return section scores, flags and pass state.

    ``exam`` has the shape of ``curriculum_service.exam_payload()`` or of a paper
    built by ``services.exam_items``. Every auto-graded item is checked with
    ``answer_check``; open items are handed to ``grade_open`` and earn
    ``points x score / 100`` when the rubric returns a score.
    """
    pass_rule = exam.get("pass") or {}
    overall_min = float(pass_rule.get("overall", 50) or 0)
    section_min = float(pass_rule.get("per_section_min", 0) or 0)

    sections_out: List[Dict[str, Any]] = []
    earned_total = 0.0
    pending_total = 0.0
    total_points = float(exam.get("total_points") or 0)
    has_pending = False
    grading_error = ""

    for section in exam.get("sections") or []:
        code = section.get("code") or "?"
        section_points = float(section.get("points") or 0)
        section_earned = 0.0
        section_pending = 0.0
        item_results: List[Dict[str, Any]] = []

        for item in section.get("items") or []:
            item_id = str(item.get("id"))
            points = float(item.get("points") or 0)
            item_type = str(item.get("type") or "")

            try:
                checked = answer_check.check_answer(item, answers.get(item_id))
            except answer_check.InvalidAnswer as exc:
                checked = _wrong(item, str(exc))

            if checked.get("pending"):
                # PE/PO: try the LLM rubric before settling for "pending".
                graded = None
                if grade_open is not None:
                    try:
                        graded = grade_open(item, answers.get(item_id), level=level)
                    except grading.LLMError as exc:
                        logger.warning("LLM grading failed for exam item %s: %s", item_id, exc)
                        graded = None
                        if not grading_error:
                            grading_error = str(exc)
                if graded is not None:
                    graded["graded_by"] = "llm"
                    checked = graded

            if checked.get("pending"):
                has_pending = True
                section_pending += points
                item_results.append(
                    {
                        "item_id": item_id,
                        "type": item_type,
                        "points": points,
                        "awarded": None,
                        "status": "pending",
                        "feedback": checked.get("feedback", ""),
                        "model_answer": checked.get("model_answer"),
                        "rubric": checked.get("rubric"),
                    }
                )
                continue

            awarded = points if checked.get("correct") else 0.0
            # Rubric-graded items earn partial credit from their 0-100 score.
            score = (checked.get("details") or {}).get("score")
            if item_type in answer_check.PENDING_TYPES and score is not None:
                awarded = round(points * float(score) / 100.0, 2)
            section_earned += awarded
            item_results.append(
                {
                    "item_id": item_id,
                    "type": item_type,
                    "points": points,
                    "awarded": awarded,
                    "status": "correct" if checked.get("correct") else "wrong",
                    "almost_correct": bool(checked.get("almost_correct")),
                    "feedback": checked.get("feedback", ""),
                    "expected": checked.get("expected", []),
                    "explanation": checked.get("explanation", ""),
                }
            )

        earned_total += section_earned
        pending_total += section_pending
        sections_out.append(
            {
                "code": code,
                "points": section_points,
                "earned": round(section_earned, 2),
                "pending": round(section_pending, 2),
                # only meaningful once the section is fully graded
                "below_minimum": (section_earned < section_min)
                if (section_min and not section_pending)
                else False,
                "items": item_results,
            }
        )

    completed = not has_pending
    passed: Optional[bool] = None
    if completed:
        passed = earned_total >= overall_min and all(
            section["earned"] >= section_min for section in sections_out
        )

    result: Dict[str, Any] = {
        "format": exam.get("format", ""),
        "total_points": total_points,
        "earned_points": round(earned_total, 2),
        "pending_points": round(pending_total, 2),
        "auto_points": round(total_points - pending_total, 2),
        "completed": completed,
        "passed": passed,
        "pass_rule": {"overall": overall_min, "per_section_min": section_min},
        "sections": sections_out,
    }
    if grading_error:
        result["grading_error"] = grading_error
    return result


def graded_items(result: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """Flatten a graded paper for attempt storage / review cards.

    Each entry carries the section code plus the usual item fields; pending
    items are left out because they have no outcome to store yet.
    """
    rows: List[Dict[str, Any]] = []
    for section in result.get("sections") or []:
        for item in section.get("items") or []:
            if item.get("status") == "pending":
                continue
            rows.append({**item, "section": str(section.get("code") or "")})
    return rows
