# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 3. Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in the v3 format: **weeks 1–13 written** (blocks 1–3 complete, block 4 at week 1 of 4) plus pilot weeks 29 and 32.
- Active vocabulary: **325 course words** (`v0001–v0325`); the next free id is **v0326**. Block 4 owns `v0301–v0400`. The pilot block uses `v0701–v0800`.
- Last commit: `git log -1` (this file is committed with the current state).
- Quality gate: `python tools/validate_curriculum.py` → **15 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.

## Paused at

Week 13 (days 61–65, object pronouns) is finished and validated. Weeks 14–16 of block 4 are not written yet; no file is half-written.

## Next work

1. **Week 14 (days 66–70)** — shopping: comparatives with adjectives, *bon / meilleur*, *bien / mieux*, frequency adverbs, clothes and sizes. Vocabulary continues at `v0326`.
2. **Week 15 (days 71–75)** — home and city: prepositions of place, directions, asking for help, invitations.
3. **Week 16 (days 76–80)** — messages (A1 reading/writing tasks) + block review (day 79) + block exam (day 80).
4. `curriculum/exams/Level_A11.yaml` + `data/A1.1/` (A1.1 lessons are complete; the level gate binds automatically once the file exists).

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
