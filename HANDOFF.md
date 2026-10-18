# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 8. Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in the v3 format: **weeks 1–32 written** (blocks 1–8 complete, including the former pilot weeks 29 and 32).
- Active vocabulary: **800 course words** (`v0001–v0800`); the next free id is **v0801**. Block 9 owns `v0801–v0900`.
- Last commit: `git log -1` (this file is committed with the current state).
- Quality gate: `python tools/validate_curriculum.py` → **32 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Day payloads for days 81–160 and the exams on days 100 / 120 / 140 load through `services.curriculum_service` without errors (100 points, CO/CE/PE/PO, 12 items each).

## Paused at

Block 8 is complete: week 30 (futur simple vs futur proche, quand/dès que + futur, si + présent → futur) and week 31 (conditionnel présent, polite requests, advice, wishes) fill the gap between the pilot weeks 29 and 32; the block exam is on day 160. No file is half-written.

## Next work

1. **Block 9 (weeks 33–36, days 161–180)** — pronouns *y* and *en*; at the doctor's (*il faut / avoir besoin de*, time markers, body and health); relationships (reflexive and reciprocal verbs, pronoun placement); appointments (integrated skills) + block review (day 179) + exam (day 180).
2. **Block 10 (weeks 37–40)** — indirect speech, opinions (`je pense que`, cause), everyday speech (`on = nous`, `ça`, `tout`), a forum post + review/exam.
3. `curriculum/exams/Level_A11.yaml` + `data/A1.1/` and **`Level_A12.yaml` + `data/A1.2/`** — both A1 levels now have all their lessons; the level gate binds automatically once the exam files exist.
4. Small open items: Phase 2 blind listening test (§3.2 of IS_PLANI), Phase 4 Tier 2/3 speaking feedback, manual Chrome check of the level/entry page.

## Rules that keep continuity

- **5 active words per day**, ids sequential and block-based: block N → `v{(N-1)*100+1}`…`v{N*100}` (the validator enforces the exact ids per day).
- **Never reuse** a word that is already active anywhere in the corpus (the validator reports duplicates as warnings). The earlier week always keeps the word; the later week swaps.
- Each lesson day's PRACTICE starts with **2 `recall: true`** items from the previous day.
- Block-end week: days 1–3 `lesson`, day 4 `review` (block review), day 5 `exam` (100 pts, CO/CE/PE/PO, 12 items).
- **Do not use grammar before it is taught**: imparfait from week 21, superlatives and relative pronouns from week 25/26, futur simple from week 29, conditionnel from week 31, plus-que-parfait/dont/ce qui from block 13, subjunctive and opinion clauses later.
- After each block: validator 0/0, `pytest -q`, payload smoke test. Commit every one or two blocks.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # state snapshot (weeks, vocab, levels)
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```
