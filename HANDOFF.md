# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 16 (B1 first half). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in the v3 format: **weeks 1–64 written** (blocks 1–16: the whole A2 stage plus the first half of B1).
- Active vocabulary: **1600 course words** (`v0001–v1600`); the next free id is **v1601**. Block 17 owns `v1601–v1700`.
- Last commit: `git log -1` (this file is committed with the current state).
- Quality gate: `python tools/validate_curriculum.py` → **64 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Day payloads for days 1–320 and the 16 block exams (days 20…320) load through `services.curriculum_service` without errors: 100 points, CO/CE/PE/PO 25 each, 12 items, PO `speak_read`, PE `write_free`.
- Level gate: A1.1, A1.2, A2.1, A2.2 lessons complete (A2.1 has an authored exam); **B1.1 is 80/140 days (weeks 49–64)**. Missing exam files: `Level_A11.yaml`, `Level_A12.yaml`, `Level_A22.yaml`, `Level_B11.yaml`, `Level_B12.yaml`, `Level_B21.yaml`, `Level_B22.yaml` (+ their `data/` folders).

## Paused at

Block 16 is complete: week 61 (feelings + subjunctive), week 62 (doubt and opinion, indicative vs subjunctive), week 63 (cause and consequence connectors), week 64 (the 120–160-word opinion essay, block review, **exam on day 320**).

## Next work

1. **Block 17 (weeks 65–68, days 321–340) — tier 3 starts (`speaking_tier: 3`)** — opposition (`mais`, `pourtant`, `cependant`, `alors que`, `tandis que`, `au contraire`); concession (`bien que` + subjunctive, `malgré`, `même si`, `quand même`, `avoir beau`); mise en relief (`c'est… qui/que`, `ce qui… c'est`); integrated friendly debate + block review (day 339) + exam (day 340, still "DELF B1 mini").
2. **Block 18 (weeks 69–72)** — formal register and formal e-mails, complaints and requests, job-interview language, verbs with prepositions (`penser à/de`, `s'intéresser à`, `se souvenir de`, `y/en` with them), at work; exam day 360.
3. **Block 19 (weeks 73–76)** — B1 mid-point: narration review (passé composé / imparfait / plus-que-parfait), mood review, pronouns and relatives incl. `dont`, **B1 mid-check exam on day 380** (framework calls day 380 the "B1 mid-check", and day 520 the "DELF B1 mock").
4. **Block 20 (weeks 77–80)** — passive voice and its alternatives, reported speech in the past (concordance des temps), reporting; exam day 400.
5. Missing level exams: `Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22` (+ `curriculum/exams/data/…`). The gate binds automatically once a file exists.

## Known deviations accepted in review

- **Week 46 (block 12) anticipates `si + imparfait → conditionnel`**, which the framework assigns to block 14 (week 53). Both tenses were already taught, the formula is standard at late A2, and block 14 re-teaches it systematically, so it stays; documented here since block 12.
- **Week 52 day 258 model answer contains "on aurait dit que"** (a fixed conditional-past idiom: "you would have said"). It is a set phrase, not a taught structure; left as is.
- **B1 block exams (13–18) are named "DELF B1 mini"** and use the app's simplified shape (100 points, 12 items), not the real DELF B1 timing.
- **Exam PE prompts in blocks 13–16 ask for 120–180 words** (the real DELF B1 range); the opinion essay in week 64 is 120–160 words.
- Week 64 day 314 was rebuilt after the vocabulary dedupe (its four original words were taken by week 56), so it now teaches "what it costs and where the limits are" instead of a pros-and-cons table.

## Rules that keep continuity

- **5 active words per day**, ids sequential and block-based: block N → `v{(N-1)*100+1}`…`v{N*100}` (the validator enforces the exact ids per day). 1–3 `role: receptive` entries per day are allowed after the active ones.
- **Never reuse** a word that is already active anywhere in the corpus (the validator reports duplicates as warnings). The earlier week always keeps the word; the later week swaps.
- Each lesson day's PRACTICE starts with **2 `recall: true`** items from the previous day.
- Block-end week: days 1–3 `lesson`, day 4 `review` (block review), day 5 `exam`. Weeks 1–3 of a block: 4 `lesson` + `review`.
- **Exam section types:** CO = `listen_mcq`/`listen_write`, CE = `mcq`/`true_false`/`read_answer`, PE = `write_free`, **PO = `speak_read` only**.
- **Do not use grammar before it is taught**: `bien que` / `quoique` + subjunctive, `même si` concession and `c'est… qui/que` mise en relief are block 17 (week 65+); passive voice and past reported speech are block 20 (week 77+).
- Section order is fixed by the validator: DIALOGUE, GRAMMAR, TR NOTE, VOCABULARY, PRACTICE, SPEAKING, QUIZ, HOMEWORK, CULTURE (review days: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE). SPEAKING is required on every lesson and review day; tier 2 and 3 need `goals` + `ai_role`.
- After each block: validator 0/0, `pytest -q`, payload smoke test. Commit every one or two blocks.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # state snapshot (weeks, vocab, levels)
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```
