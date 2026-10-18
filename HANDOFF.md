# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 20 (B1.1 complete). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in v3 format: **weeks 1–80 written** (blocks 1–20: A1, A2, and all of B1.1).
- Active vocabulary: **2000 course words** (`v0001–v2000`); next free id **v2001**. Block 21 owns `v2001–v2100`.
- Quality gate: `python tools/validate_curriculum.py` → **80 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Day payloads for days 1–400 and all 20 block exams load through `services.curriculum_service`: 100 points, CO/CE/PE/PO 25 each, 12 items, PO `speak_read`, PE `write_free`.
- Level status: A1.1 / A1.2 / A2.1 / A2.2 / **B1.1 lessons complete**; only `Level_A21.yaml` exists as a level exam. Missing: `Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22` (+ their `data/` folders).

## Paused at

Block 20 is complete: week 77 (passive voice), week 78 (alternatives to the passive: `on`, `se faire`, pronominal), week 79 (reported speech in the past: concordance des temps, time shifts, reported questions), week 80 (news brief, three-part report, block review, exam on day 400).

## Next work — batches of four blocks, one agent each

1. **Block 21 (weeks 81–84, days 401–420)** — nominalisation and headlines, *conditionnel journalistique* (receptive); the three si-clause types and conditionnel passé (regret, reproach); mixed conditionals (receptive), `si seulement`, `j'aurais aimé`; news and views + exam day 420.
2. **Block 22 (weeks 85–88)** — gérondif (simultaneity, manner, condition); participe présent and adjectif verbal (receptive); futur antérieur and time clauses (`quand`, `dès que`, `après que` + indicative); project plan + exam day 440.
3. **Block 23 (weeks 89–92)** — subjunctive after `pour que`, `avant que`, `jusqu'à ce que`, `sans que`, `à condition que`, `à moins que` vs infinitive; `lequel / auquel / duquel` (receptive, light productive); indefinites; precise writing + exam day 460.
4. **Block 24 (weeks 93–96)** — spoken French: dropping `ne`, `t'as`, `y a`, intonation questions; discourse markers (`en fait`, `du coup`, `bref`, `d'ailleurs`, `en tout cas`); idioms and register; authentic listening + exam day 480.
5. **Blocks 25–26 (weeks 97–104)** — reading French (passé simple receptive, subjonctif passé receptive, articles, strategies) and the DELF B1 block: CO/CE, writing, speaking, then **the DELF B1 mock on day 520**. Level exam file `Level_B11.yaml` still missing.
6. **Blocks 27–39 (weeks 105–156, B2 stage)** — advanced subjunctive, causative `faire/laisser` + infinitive, advanced connectors (`en revanche`, `néanmoins`, `dans la mesure où`), nominalisation in writing, 250-word argumentative essays, formal letters, summaries and mediation, radio/TV listening, `ne` explétif + literary tenses (receptive), three specialization themes, and the **DELF B2 mock on day 780** (`Level_B22.yaml`).

## Known deviations accepted in review

- **Week 46 anticipates `si + imparfait → conditionnel`** (framework week 53); kept because both tenses were already taught and week 53 re-teaches it systematically.
- **Week 52 contains "on aurait dit que"** (fixed idiom, conditional past) — not a taught structure.
- **Block 19 exam is labelled "B1 mid-check"**, block 26 will be "DELF B1 mock", blocks 27–38 "DELF B2 mini", block 39 "DELF B2 mock"; all use the app's 100-point / 12-item shape, not the real DELF timing.
- **`futur antérieur` appears receptively in week 79** (in the concordance table: *j'aurai fini* → *il a dit qu'il aurait fini*), before block 22 teaches it.
- Week 64 day 314 was rebuilt after dedupe; it teaches "costs and limits" instead of a pros-and-cons table.

## Rules that keep continuity

- **5 active words per day**, ids sequential per block: block N → `v{(N-1)*100+1}`…`v{N*100}`; 1–3 `role: receptive` entries after them.
- **Never reuse** an active word from anywhere in the corpus: the earlier week keeps it, the later week swaps (keep the id and day slot, put the new word into that day's text).
- Lesson days: PRACTICE starts with **2 `recall: true`** items from the previous day. QUIZ: 7 items (lesson) / 8 (review) with **≥2 production items** — production types are `fill_blank`, `translate`, `reorder`, `write_free`, `listen_write`, `dictation`.
- Block-end week: lesson ×3, block review, exam. Other weeks: lesson ×4 + review.
- Section order (validator-enforced): DIALOGUE, GRAMMAR, TR NOTE, VOCABULARY, PRACTICE, SPEAKING, QUIZ, HOMEWORK, CULTURE; review days: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE. Tier 2/3 SPEAKING needs `mode`, `scenario`, `ai_role`, `goals`, `starter`.
- **Exam sections:** CO = `listen_mcq`/`listen_write`, CE = `mcq`/`true_false`/`read_answer`, PE = `write_free`, **PO = `speak_read` only**. 100 points, 12 items `dNNN-q01…q12`.
- Grammar must not run ahead of its week (see the block lists above); after each batch: validator 0/0, `pytest -q`, payload smoke, docs, one commit.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # weeks, vocab, levels, validator summary
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```
