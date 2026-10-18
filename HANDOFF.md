# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 24 (weeks 1–96). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing), v3 format: **weeks 1–96 written** (blocks 1–24: all of A1, A2, B1.1 and most of B1.2).
- Active vocabulary: **2400 course words** (`v0001–v2400`); next free id **v2401**. Block 25 owns `v2401–v2500`.
- Quality gate: `python tools/validate_curriculum.py` → **96 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Days 1–480 and all 24 block exams load through `services.curriculum_service`: 100 points, CO/CE/PE/PO 25 each, 12 items, PO `speak_read`, PE `write_free`.
- Level status: A1.1 / A1.2 / A2.1 / A2.2 / B1.1 lessons complete; only `Level_A21.yaml` exists as a level exam. Missing: `Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22` (+ `data/` folders).

## Paused at

Block 24 is complete: week 93 (spoken French: dropped `ne`, `t'as`, `y a`, intonation questions), week 94 (discourse markers `en fait`, `du coup`, `bref`, `d'ailleurs`, `en tout cas`), week 95 (idioms and the three registers), week 96 (authentic listening, block review, exam on day 480).

## Next work — batches of four blocks, one agent each

1. **Block 25 (weeks 97–100, days 481–500)** — reading French: passé simple (receptive), subjonctif passé (receptive, light productive), news and opinion articles, reading strategies + exam day 500.
2. **Block 26 (weeks 101–104)** — DELF B1 preparation: CO/CE strategies, a 160–180-word letter or essay, speaking (monologue, interaction, point of view), then **the DELF B1 mock on day 520** (format label `DELF B1 mock`).
3. **Block 27 (weeks 105–108, B2 stage starts)** — advanced subjunctive: relative clauses after superlatives and `le seul/premier/dernier`, `quoi que / qui que / où que / quel que soit`, `le fait que` + subjunctive; exam day 540 (`DELF B2 mini`).
4. **Block 28 (weeks 109–112)** — causative `faire` + infinitive, `laisser` + infinitive, `se faire` + infinitive, perception verbs + infinitive; "getting things done" + exam day 560.
5. Then blocks 29–39 (weeks 113–156): advanced connectors (`en revanche`, `néanmoins`, `dans la mesure où`), nominalisation in writing, 250-word argumentative essays, formal letters, summaries and mediation, radio/TV listening, `ne` explétif + literary tenses (receptive), three specialization themes, and the **DELF B2 mock on day 780** (`Level_B22.yaml`).

## Known deviations accepted in review

- **Week 46 anticipates `si + imparfait → conditionnel`** (framework week 53); kept because both tenses were already taught and week 53 re-teaches it.
- **Week 52 contains "on aurait dit que"** (fixed idiom) and **week 79 shows `futur antérieur` receptively** before block 22 teaches it.
- Exam formats use the app's 100-point / 12-item shape, not real DELF timing: `DELF B1 mini` (blocks 13–18, 20–25), `B1 mid-check` (380), `DELF B1 mock` (520), `DELF B2 mini` (27–38), `DELF B2 mock` (780).
- Blocks 21–24 accept **conditionnel journalistique, mixed conditionals, participe présent, subjonctif passé** only at recognition level where noted in the week notes.

## Rules that keep continuity

- **5 active words per day**, ids sequential per block: block N → `v{(N-1)*100+1}`…`v{N*100}`; 1–3 `role: receptive` entries after them.
- **Never reuse** an active word from anywhere in the corpus: the earlier week keeps it, the later week swaps (keep the id and day slot, put the new word into that day's text).
- Lesson days: PRACTICE starts with **2 `recall: true`** items from the previous day. QUIZ: 7 (lesson) / 8 (review) with **≥2 production items** (`fill_blank`, `translate`, `reorder`, `write_free`, `listen_write`, `dictation`).
- Block-end week: lesson ×3, block review, exam. Other weeks: lesson ×4 + review.
- Section order (validator-enforced): DIALOGUE, GRAMMAR, TR NOTE, VOCABULARY, PRACTICE, SPEAKING, QUIZ, HOMEWORK, CULTURE; review days: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE. Tier 3 SPEAKING needs `mode`, `scenario`, `ai_role`, `goals`, `starter`.
- **Exam sections:** CO = `listen_mcq`/`listen_write`, CE = `mcq`/`true_false`/`read_answer`, PE = `write_free`, **PO = `speak_read` only**. 100 points, 12 items `dNNN-q01…q12`.
- Grammar must not run ahead of its week. After each batch: validator 0/0, `pytest -q`, payload smoke, HANDOFF + IS_PLANI update, one commit.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # weeks, vocab, levels, validator summary
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```
