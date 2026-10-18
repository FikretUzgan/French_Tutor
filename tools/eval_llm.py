"""Live evaluation set for the grading prompts (IS_PLANI.md Faz 3).

The dataset (``tests/data/llm_eval.json``) holds 24 real learner samples with an
expected score band. Each sample goes through the same code path the app uses,
so this is a regression test for the prompts, not for the transport.

Usage::

    python tools/eval_llm.py                 # all 24 cases
    python tools/eval_llm.py --kind writing  # one family
    python tools/eval_llm.py --id w-b11-02   # one case (prints the raw JSON)

Exit code is 0 when at least 80% of the scores land inside their band.
Nothing is stored in the database and no records are created.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from services import grading, llm  # noqa: E402

DATA_FILE = ROOT / "tests" / "data" / "llm_eval.json"

#: A prompt change is acceptable when this share lands inside the expected band.
PASS_SHARE = 0.8


def load_cases() -> list[dict]:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def run_case(case: dict) -> dict:
    """Grade one sample; returns ``{"score": float, "payload": dict}``."""
    kind = case["kind"]
    if kind == "writing":
        payload = grading.grade_writing(
            prompt=case["prompt"],
            answer=case["answer"],
            level=case.get("level"),
        )
    elif kind == "speaking":
        payload = grading.grade_speaking(
            prompt=case["prompt"],
            transcript=case["answer"],
            level=case.get("level"),
            accuracy=case.get("accuracy"),
            reference=case.get("reference"),
        )
    elif kind == "homework":
        payload = grading.review_homework(
            prompt=case["prompt"],
            text=case["answer"],
            level=case.get("level"),
        )
    else:  # pragma: no cover - dataset guard
        raise ValueError(f"unknown case kind: {kind}")

    score = payload.get("details", {}).get("score")
    if score is None:
        score = payload.get("text_score", 0.0)
    return {"score": float(score), "payload": payload}


def main() -> int:
    parser = argparse.ArgumentParser(description="Grade the LLM evaluation set.")
    parser.add_argument("--kind", choices=["writing", "speaking", "homework"], help="only one family")
    parser.add_argument("--id", dest="case_id", help="only one case")
    parser.add_argument("--verbose", action="store_true", help="print the raw payloads")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args()

    if not llm.is_configured():
        print("LLM is not configured (data/api.key missing or LLM_DISABLED=true).")
        return 2

    cases = [
        case
        for case in load_cases()
        if (args.kind is None or case["kind"] == args.kind)
        and (args.case_id is None or case["id"] == args.case_id)
    ]
    if not cases:
        print("No matching cases.")
        return 2

    results = []
    for index, case in enumerate(cases, start=1):
        try:
            outcome = run_case(case)
        except llm.LLMError as exc:
            print(f"[{index}/{len(cases)}] {case['id']}: LLM error - {exc}")
            results.append({"id": case["id"], "in_band": False, "score": None, "error": str(exc)})
            continue

        score = outcome["score"]
        low, high = case["expect"]
        in_band = low <= score <= high
        results.append(
            {
                "id": case["id"],
                "kind": case["kind"],
                "level": case.get("level"),
                "expected": [low, high],
                "score": round(score, 1),
                "in_band": in_band,
                "correct": outcome["payload"].get("correct"),
                "feedback": (outcome["payload"].get("feedback") or outcome["payload"].get("overall_feedback") or "")[:90],
            }
        )
        mark = "ok " if in_band else "OUT"
        print(f"[{index}/{len(cases)}] {mark} {case['id']:<12} score={score:5.1f} expected={low}-{high}")
        if args.verbose:
            print(json.dumps(outcome["payload"], ensure_ascii=False, indent=2))

    in_band = sum(1 for result in results if result["in_band"])
    share = in_band / len(results)
    print(f"\nin band: {in_band}/{len(results)} ({share:.0%}), threshold {PASS_SHARE:.0%}")

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))

    return 0 if share >= PASS_SHARE else 1


if __name__ == "__main__":
    raise SystemExit(main())
