# Handoff — French Tutor curriculum

_Last updated: 2026-10-18 — **the 156-week curriculum is complete** (blocks 1–39, days 1–780). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing), v3 format: **all 156 weeks written** — A1 (1–20), A2 (21–48), B1 (49–104), B2 (105–156).
- 39 block exams at every 4th week (days 20, 40, … 780): 100 points, CO/CE/PE/PO 25 each, 12 items `dNNN-q01…q12`, PO `speak_read`, PE `write_free`. Milestones: `DELF A1 mini` (blocks 1–4), `DELF A2 mini` (6–11), `DELF B1 mini` (13–18, 20–25), `B1 mid-check` (day 380), **`DELF B1 mock` (day 520)**, `DELF B2 mini` (27–38), **`DELF B2 mock` (day 780)**.
- Active vocabulary: **3900 course words** (`v0001–v3900`), 5 per day with sequential ids per block; next free id **v3901**.
- Quality gate: `python tools/validate_curriculum.py` → **156 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**; every day 1–780 and all 39 exams load through `services.curriculum_service`; `.artifacts/dedupe_plan.py` → "no duplicates"; `.artifacts/audit_curriculum.py` → 0 errors.
- Last day: week 156 (days 776–780). Day 779's review carries the end-of-course address to the learner; day 780 is the final mock.

## Remaining work

0. **IN PROGRESS — voice tempo + slow mode (details: `IS_PLANI.md` §1.1).** Pocket TTS samples every take, so the same sentence comes back at 13–20 letters/second and the learner hears "this line is always slow, that one always fast"; a 25% slowdown on a fast take also sounded normal. Code is written but **not committed**: `services/tts/stretch.py` (WSOLA), `services/tts/tempo.py` (letters/second + clamp), one-pass shaping in `services/tts/service.py`, `TTS_SLOW_STRATEGY=bake` (the slowdown is inside the WAV now, so no browser can ignore it), `X-TTS-Stretch` header, `build <n>` stamp in the page. Measured on day 51: normal 13.4–16.0 letters/s, slow 11.6–13.5. `pytest -q` → 503 passed / 4 skipped; validator → 156 files, 0 errors, 89 warnings. Docs are updated (`.env.example`, `README.md`, this file). Next: commit, restart the server, verify day 51 in the browser.
1. **All eight level exams now exist** (`curriculum/exams/Level_A11|A12|A21|A22|B11|B12|B21|B22.yaml`, each with `curriculum/exams/data/<level>/` holding frames, passages, translations, verbs and vocab). Every level builds a 100-point, 12-item paper on attempts 1–3 (`services.exam_items.build_exam`), and the papers differ between attempts.
2. Consequence to remember: because every level now has an authored paper, the **progression gate is live** — a level blocks the next one until its exam is passed (`services/levels.blocking_level`). Test fixtures that fetch later-level days set `starting_level = "B2.2"` to bypass it; real learners unlock level by level.
3. Optional polish: `audit_curriculum.py` still reports 34 informational scope notes (no errors) — stale framework expectations, not defects.
4. **Deferred to the very end:** rename the male persona `Emre` → `Jérôme` (touches ~110 `curriculum/weeks/*.md`, `static/curriculum.js`, `Curriculum_Framework.md`, `tests/test_grading.py`, `tests/data/llm_eval.json`, `tools/verify_*.py`). Never touch `.artifacts/` or the user's in-progress week edits.

## Course map (for context when touching a week)

| Levels | Weeks | Blocks | Closing exam |
|---|---|---|---|
| A1.1–A1.2 | 1–20 | 1–5 | day 100 `DELF A1 mini` |
| A2.1–A2.2 | 21–48 | 6–12 | day 240 `DELF A2 mini` |
| B1.1 | 49–76 | 13–19 | day 380 `B1 mid-check` |
| B1.2 | 77–104 | 20–26 | day 520 `DELF B1 mock` |
| B2.1 | 105–130 | 27–32 | — |
| B2.2 | 131–156 | 33–39 | day 780 `DELF B2 mock` |

## Known deviations accepted in review

- **Week 46 anticipates `si + imparfait → conditionnel`**; week 53 re-teaches it. **Week 52** keeps "on aurait dit que". **Week 79** shows `futur antérieur` receptively before block 22.
- **Week 108 previews contrast connectors** (`certes / néanmoins / toutefois / or`); block 29 installs the full set at week 113.
- **Words used incidentally before their lesson** are allowed; only *teaching points* are scope-checked. `en revanche` was replaced by `par contre` in weeks 106–107 for that reason.
- Literary tenses (weeks 138–139) and the imperfect subjunctive are **recognition only**, and no exam requires them in production.
- Model answers for 110–130-word tasks sometimes run 10–30% long; the 250-word essays and all B2 exam models sit inside range.
- Exam formats follow the app's 100-point / 12-item shape, not real DELF timing.

## Rules that keep continuity (if a week is ever edited)

- **5 active words per day**, ids sequential per block: block N → `v{(N-1)*100+1}`…`v{N*100}`; 1–3 `role: receptive` after them. Never reuse an active word: the earlier week keeps it, the later week swaps (keep id and slot, use the new word in that day's text).
- Lesson days: PRACTICE starts with **2 `recall: true`** items; QUIZ 7 (lesson) / 8 (review) with **≥2 production items**. Block-end week: lesson ×3, block review, exam.
- Section order: DIALOGUE, GRAMMAR, TR NOTE (Turkish, ≤700 chars), VOCABULARY, PRACTICE, SPEAKING (tier 3 needs `mode`, `scenario`, `ai_role`, `goals`, `starter`), QUIZ, HOMEWORK, CULTURE; review days: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE.
- After any change: validator 0/0, `pytest -q`, payload smoke, then one commit.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # weeks, vocab, levels, validator summary
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```

## Ses motorları: Kyutai eklemeleri (2026-10-20, commit `8fa7aa2`)

- **Pocket TTS** ve **Kyutai STT** eklendi; ikisi de **opt-in** — `TTS_ENGINE=edge`, `TTS_FALLBACK=piper`,
  `STT_ENGINE=faster-whisper` varsayılanları değişmedi. Karar gerekçesi ve ölçümler: `IS_PLANI.md`
  §3.2.1 (TTS) ve §3.3.1 (STT).
- **Yavaş okuma (2026-10-20):** `TTS_SLOW_STRATEGY=playback` — Pocket normal hızda sentezler,
  yanıt `X-TTS-Playback-Rate: 0.750` döner, tarayıcı `playbackRate` ile yavaşlatır (perde korunur,
  ağ yok). Önbellek isabeti 0,04 s. Eski yol `TTS_SLOW_STRATEGY=engine` olarak duruyor.
- **faster-whisper emekli (2026-10-20):** `STT_ENGINE=kyutai` varsayılan, `WHISPER_ENABLED=false`
  → uygulama whisper'ı hiç yüklemiyor (testler/araçlar `FasterWhisperEngine`'i doğrudan kurar).
  Kyutai kelime zaman damgası verir, kelime olasılığı vermez → okuma kontrolünde `uncertain`
  durumu oluşmaz; eşleşme correct / different / missing üçlüsüne iner.
- **Sekmeler derse bağlı:** Speaking günün SPEAKING bölümünü servis eder
  (`services/speaking_topics.py`), "başka senaryo" aynı haftanın varyantıdır; Vocabulary günlük
  tekrarı seviyenin haftalarıyla sınırlar (`levels.current_focus`). Seviye/hafta değişince ikisi de
  kendiliğinden değişir; ayrı bir ayar yok.
- **Silero VAD önde:** Kyutai'de VAD olmadığı için `services/stt/vad.py` konuşmayı bulup
  kırpıyor (sessizlikte 0,01 s, model yüklenmez). Başlangıcı kesmemek için 250 ms pad var;
  `STT_VAD=false` ile kapatılır.
- **Kyutai STT sınırı:** iki dilli model (`stt-1b-en_fr`), Fransızca'ya zorlanamıyor (dil
  koşullama girişi yok, `-fr` sürümü yayınlanmadı). Kısa/belirsiz klipte İngilizce'ye kayabilir
  (ölçüm: 14 TTS klibinde 2). Sessizlikte 0 kelime döner. Gerekirse `WHISPER_ENABLED=true` +
  `STT_ENGINE=faster-whisper` ile geri dönülür.
- **Piper emekli:** `PIPER_ENABLED=false`, varsayılan yedek `TTS_FALLBACK=pocket`. Katalog
  4 erkek (charles 72, peter 87, jean 94, george 109 Hz) + 4 kadın (caro 166, eve 176,
  anna 203, estelle 231 Hz). `TTS_WARMUP=true` → ilk tık 1,0 s (önce 6,6 s).
- **Sesler (ölçüm + kulak, 2026-10-20):** katalog iki ses — `pocket-fr-anna` (kadın, 203 Hz) ve
  `pocket-fr-charles` (erkek, 72 Hz). Diğer ölçülen sesler (estelle 231, jean 94, michael 93,
  george 109, rafael 133 Hz) katalogdan çıkarıldı; bir satırla geri eklenir. Örnekler: `models/voices_probe/*.wav` (27 sesin tamamı ölçülmüş hâlde).
- **Model seçimi:** 18.2M "flagship" modeller **yalnız İngilizce**; Fransızca için `french`
  (RTF 0,48× ≈ gerçek zamandan 2× hızlı) veya `french_24l` (RTF 1,42×, daha kaliteli) — `POCKET_LANGUAGE`.
- **Cihaz (`POCKET_DEVICE=auto`, 2026-10-20):** GPU varsa model CUDA'ya taşınıyor — sıcak sentez
  2,5× → **4,1× gerçek zaman**, ~450 MB VRAM, faster-whisper yanındayken kartta 776 MB boş
  kalıyor. Taşıma başarısızsa uyarı basıp CPU'ya döner. STT zaten `STT_DEVICE=cuda`.
- **Doğrulama araçları:** `tools/verify_kyutai.py` (sentez → çözümleme → hizalama),
  `tools/probe_voices.py` (F0 ölçümü). Kurulum notu: torch gerekir, CPU build TTS için yeterli;
  STT'yi GPU'da koşturmak için CUDA build (`requirements.txt` yorumları).
- **Bilinen durum:** `moshi`/`pocket-tts` `--no-deps` ile kuruldu (numpy 2.4.2 / hf-hub 2.2.0 korundu);
  Kyutai STT kelime olasılığı üretmediği için hizalama `uncertain` etiketi vermez.