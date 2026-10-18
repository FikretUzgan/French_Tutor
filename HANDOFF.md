# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 3. Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in the v3 format: **weeks 1–12 written** (blocks 1–3) plus pilot weeks 29 and 32.
- Active vocabulary: **v0001–v0300** for blocks 1–3 (300 words); the pilot block uses v0701–v0800.
- Last commit: `524d7dc` — *curriculum: weeks 9-12 complete block 3*.
- Quality gate: `python tools/validate_curriculum.py` → **14 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.

## Paused at

Block 3 is finished (day 60 exam written and API-checked). Nothing is half-written: every file on disk validates.

## Next work

1. **Block 4 (weeks 13–16, days 61–80)** — start with week 13, vocabulary ids from **v0301**.
2. `curriculum/exams/Level_A11.yaml` + `data/A1.1/` (A1.1 lessons are complete; the level gate binds automatically once the file exists).
3. `Level_A12.yaml` once week 20 is written (level A1.2 = weeks 11–20).

## Rules that keep continuity

- **5 active words per day**, ids sequential and block-based: block N → `v{(N-1)*100+1}`…`v{N*100}`.
- **Never reuse** a word that is already active anywhere in the corpus (the validator reports duplicates as warnings).
- Each lesson day's PRACTICE starts with **2 `recall: true`** items from the previous day.
- Block-end week: days 1–3 `lesson`, day 4 `review` (block review), day 5 `exam` (100 pts, CO/CE/PE/PO, 12 items).
- **Do not use grammar before it is taught**: imparfait, futur simple, object pronouns, comparatives, relative pronouns all belong to later blocks.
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
