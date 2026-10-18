#!/usr/bin/env python
"""
One-command session state for the curriculum work (see HANDOFF.md).

Usage:
    python tools/session_status.py            # human summary
    python tools/session_status.py --json     # machine-readable
    python tools/session_status.py --check    # exit 1 when the validator reports errors

It reads the same files the app reads (curriculum/weeks, curriculum/levels.yaml)
and reuses parse_week_file()/validate_week() from validate_curriculum.py, so the
numbers here cannot drift from the validator.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import validate_curriculum as vc  # noqa: E402  (path set above)

TOTAL_WEEKS = 156
DAYS_PER_WEEK = 5
VOCAB_ID = re.compile(r"v(\d{4})")


def _git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
        return out.stdout.strip()
    except OSError:
        return ""


def collect() -> Dict[str, Any]:
    files = vc.collect_paths([str(vc.DEFAULT_DIR)])
    reports = []
    for path in files:
        rep = vc.Report(path)
        vc.parse_week_file(path, rep)
        vc.validate_week(rep)
        reports.append(rep)
    corpus = vc.validate_corpus(reports) if len(reports) > 1 else []

    weeks: List[Dict[str, Any]] = []
    active: List[str] = []
    for rep in reports:
        doc = rep.doc or {}
        front = doc.get("front") or {}
        days = doc.get("days") or []
        for day in days:
            for entry in (day.get("sections") or {}).get("VOCABULARY") or []:
                if isinstance(entry, dict) and entry.get("role") == "active" and entry.get("id"):
                    active.append(str(entry["id"]))
        day_numbers = [int(d["day"]) for d in days if isinstance(d.get("day"), int)]
        weeks.append(
            {
                "week": int(front.get("week") or 0),
                "block": front.get("block"),
                "title": front.get("title", ""),
                "status": front.get("status", ""),
                "first_day": min(day_numbers) if day_numbers else None,
                "last_day": max(day_numbers) if day_numbers else None,
                "errors": rep.errors,
                "warnings": rep.warnings,
            }
        )
    weeks.sort(key=lambda w: w["week"])
    written = {w["week"] for w in weeks if w["week"]}

    ids = sorted({int(m.group(1)) for vid in active for m in [VOCAB_ID.search(vid)] if m})
    next_week = next((w for w in range(1, TOTAL_WEEKS + 1) if w not in written), None)
    # Vocabulary numbers are block-based: block N owns v{(N-1)*100+1}..v{N*100}.
    next_block = ((next_week - 1) // 4 + 1) if next_week else None
    next_vocab = f"v{(next_block - 1) * 100 + 1:04d}" if next_block else None
    if next_block:
        base = (next_block - 1) * 100 + 1
        in_block = [i for i in ids if base <= i < base + 100]
        next_free = f"v{max(in_block) + 1:04d}" if in_block else next_vocab
    else:
        next_free = None
    main_course = sum(1 for i in ids if i < 700)   # pilot weeks 29/32 use v0701+

    levels: List[Dict[str, Any]] = []
    levels_file = ROOT / "curriculum" / "levels.yaml"
    if levels_file.exists():
        data = yaml.safe_load(levels_file.read_text(encoding="utf-8")) or {}
        for entry in data.get("levels") or []:
            first, last = (entry.get("weeks") or [0, 0])[:2]
            total = (int(last) - int(first) + 1) * DAYS_PER_WEEK
            done = sum(
                DAYS_PER_WEEK
                for week in range(int(first), int(last) + 1)
                if week in written
            )
            levels.append(
                {
                    "code": entry.get("code"),
                    "weeks": [int(first), int(last)],
                    "days_written": done,
                    "days_total": total,
                    "exam": entry.get("exam"),
                    "exam_authored": (ROOT / "curriculum" / "exams" / f"{entry.get('exam')}.yaml").exists(),
                }
            )

    errors = sum(r.errors for r in reports) + sum(1 for i in corpus if i.level == "E")
    warnings = sum(r.warnings for r in reports) + sum(1 for i in corpus if i.level == "W")

    return {
        "root": ROOT.as_posix(),
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "head": _git("log", "-1", "--pretty=%h %s"),
        "dirty": len([line for line in _git("status", "--porcelain").splitlines() if line.strip()]),
        "weeks": weeks,
        "coverage": {"written": sorted(written), "total": TOTAL_WEEKS, "next_week": next_week},
        "vocabulary": {
            "active": len(active),
            "main_course": main_course,
            "first_id": f"v{min(ids):04d}" if ids else None,
            "last_id": f"v{max(ids):04d}" if ids else None,
            "next_id": next_vocab,
            "next_free": next_free,
        },
        "levels": levels,
        "validation": {"files": len(reports), "errors": errors, "warnings": warnings},
        "corpus_issues": [
            {"level": i.level, "where": i.where, "message": i.message} for i in corpus
        ],
    }


def _ranges(numbers: List[int]) -> str:
    if not numbers:
        return "none"
    parts, start, prev = [], numbers[0], numbers[0]
    for n in numbers[1:]:
        if n == prev + 1:
            prev = n
            continue
        parts.append(f"{start}" if start == prev else f"{start}–{prev}")
        start = prev = n
    parts.append(f"{start}" if start == prev else f"{start}–{prev}")
    return ", ".join(parts)


def render(state: Dict[str, Any]) -> str:
    cov = state["coverage"]
    vocab = state["vocabulary"]
    val = state["validation"]
    next_week = cov["next_week"]
    lines = [
        "French Tutor — session status",
        "=" * 29,
        f"Repo      : {state['root']}  ({state['branch']})",
        f"HEAD      : {state['head']}",
        f"Working   : {'clean' if state['dirty'] == 0 else str(state['dirty']) + ' changed path(s)'}",
        "",
        f"Weeks     : {len(state['weeks'])} files | {len(cov['written'])} of {cov['total']} weeks written",
        f"Coverage  : {_ranges(cov['written'])}",
    ]
    if next_week:
        block = (next_week - 1) // 4 + 1
        first_day = (next_week - 1) * DAYS_PER_WEEK + 1
        lines.append(f"Next      : week {next_week} (block {block}, days {first_day}–{first_day + 4})")
    else:
        lines.append("Next      : all weeks written")
    lines += [
        f"Vocabulary: {vocab['main_course']} course words + {vocab['active'] - vocab['main_course']} pilot "
        f"({vocab['first_id']}–{vocab['last_id']}), next free {vocab['next_free']}",
        f"Checks    : {val['files']} files, {val['errors']} errors, {val['warnings']} warnings",
        "",
        "Levels",
        "------",
    ]
    for level in state["levels"]:
        exam = "exam authored" if level["exam_authored"] else "exam NOT authored"
        lines.append(
            f"{level['code']:<5} weeks {level['weeks'][0]:>3}–{level['weeks'][1]:<3} "
            f"{level['days_written']:>3}/{level['days_total']:<3} days  {exam}"
        )
    if state["corpus_issues"]:
        lines += ["", "Corpus issues"]
        lines += [f"  {i['level']}  {i['where']}: {i['message']}" for i in state["corpus_issues"]]
    lines += [
        "",
        "Commands  : python tools/validate_curriculum.py",
        "            python -m pytest -q",
        "Handoff   : HANDOFF.md",
        f"Result    : {'OK' if val['errors'] == 0 else 'ERRORS'}",
    ]
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Show the curriculum work state.")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    parser.add_argument("--check", action="store_true", help="exit 1 when the validator reports errors")
    args = parser.parse_args(argv)

    state = collect()
    print(json.dumps(state, ensure_ascii=False, indent=2) if args.json else render(state))
    if args.check and state["validation"]["errors"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
