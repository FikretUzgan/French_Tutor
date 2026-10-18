# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 4. Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in the v3 format: **weeks 1–16 written** (blocks 1–4 complete) plus pilot weeks 29 and 32.
- Active vocabulary: **400 course words** (`v0001–v0400`); the next free id is **v0401**. Block 5 owns `v0401–v0500`. The pilot block uses `v0701–v0800`.
- Last commit: `git log -1` (this file is committed with the current state).
- Quality gate: `python tools/validate_curriculum.py` → **18 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.

## Paused at

Weeks 15 (home and city) and 16 (messages) are finished and validated; block 4 ends with the day 80 DELF A1 mini exam (100 points, 12 items, loaded by the API without errors). Weeks 17–18 of block 5 are not written yet; no file is half-written.

## Next work

1. **Week 17 (days 81–85)** — present tense review: irregular verbs recap + savoir vs connaître. Vocabulary continues at `v0401`.
2. **Week 18 (days 86–90)** — passé composé and futur proche in short narratives.
3. **Week 19 (days 91–95)** — DELF A1 tasks: pronouns and questions in conversation.
4. **Week 20 (days 96–100)** — integrated review + block review (day 99) + DELF A1 mock (day 100).
5. `curriculum/exams/Level_A11.yaml` + `data/A1.1/` (A1.1 lessons are complete; the level gate binds automatically once the file exists); `Level_A12.yaml` after week 20.

## Rules that keep continuity

- **5 active words per day**, ids sequential and block-based: block N → `v{(N-1)*100+1}`…`v{N*100}`.
- **Never reuse** a word that is already active anywhere in the corpus (the validator reports duplicates as warnings).
- Each lesson day's PRACTICE starts with **2 `recall: true`** items from the previous day.
- Block-end week: days 1–3 `lesson`, day 4 `review` (block review), day 5 `exam` (100 pts, CO/CE/PE/PO, 12 items).
- **Do not use grammar before it is taught**: imparfait, futur simple, relative pronouns, superlatives, `jusqu'à`-style chunks and the conditionnel all belong to later blocks.
- After each week: validator 0/0. Commit every two weeks.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # state snapshot (weeks, vocab, levels)
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```

## Open small items

- Phase 2 blind listening test (§3.2 of IS_PLANI).
- Phase 4 Tier 2/3 speaking feedback.
- Manual Chrome check of the level/entry page.
