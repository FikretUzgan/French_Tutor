# Yeni Müfredat (v3) Test Kılavuzu

Bu kılavuz **v3 formatını** (`curriculum/weeks/Week_NN.md`, bkz. `Curriculum_Framework.md` §7) ve Faz 1'de eklenen ders ekranını test eder. Eski v1/v2 formatı ve AI üretim yolu Faz 6'da kaldırılacak; o zamana kadar `Research/NEW_CURRICULUM_REDESIGNED/` haftaları eski yoldan açılmaya devam eder.

## 1. Sunucuyu başlat

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Tarayıcı: <http://127.0.0.1:8000> → **Lessons** sekmesi (açılışta aktif).

## 2. Hızlı kontroller

| Kontrol | Komut | Beklenen |
|---|---|---|
| Format doğrulayıcı | `python tools/validate_curriculum.py` | `0 errors, 0 warnings` |
| Testler | `python -m pytest tests -q` | tümü yeşil |
| Hafta listesi | `GET /api/curriculum/weeks` | `weeks: 29, 32`, `valid: true` |
| Gün içeriği | `GET /api/curriculum/day/141` | 9 bölüm, 17 madde |
| Sınav | `GET /api/curriculum/exam/160` | CO/CE/PE/PO, 100 puan |

## 3. Arayüz testi

### Test 1 — Hafta 29 / Gün 141 (lesson)
1. **Week** listesinden `Week 29 — Plans for the future (A2)` seçin.
2. **Day 141** düğmesine tıklayın.

Beklenen:
- 💬 **Dialogue**: 9 satır, her satırda 🔊 ve 🐢 (yavaş) düğmesi; kadın/erkek ses ayrı.
  Bölümün başında **▶️ Play whole dialogue** (sırayla okur, okunan satırı vurgular) ve **🐢 Slow** düğmeleri var; oynatma sırasında ana düğme **⏹ Stop** olur.
- 📖 **Grammar**: markdown başlıkları, çekim tablosu, Fransızca örneklerde 🔊.
- 🇹🇷 **Turkish note**: ayrı sarı kutu.
- 🔤 **Vocabulary**: 5 aktif + 2 tanıma kartı; IPA, EN, TR, örnek cümle + 🔊.
- ✍️ **Practice**: 10 madde (`fill_blank`, `translate`, `mcq`, `match`, `reorder`, `listen_write`).
- 🎤 **Speaking**: tier 2 rol yapma senaryosu, hedefler, açılış repliği + kayıt.
- 🧠 **Quiz**: 7 madde, "Checked 0/7 · correct 0" sayacı.
- 📝 **Homework**, 🌍 **Culture**.

### Test 2 — Cevap kontrolü (kabul testleri)
- `d141-q03` (QUIZ) → `achèterai` **doğru**; `acheterai` → **"Almost correct — an accent is missing"**.
- `d141-p07` (match) → altı çiftin tümü doğruysa yeşil; tek çift yanlışsa kırmızı ve eksik çiftler sayılır.
- `d141-p08` (reorder) → kelimelere sırayla tıklayın; doğru sıra yeşil.
- `d141-p09` (listen_write) → metin ekranda görünmez, yalnız ses.
- `d145-p10` (review günü) → "Viendras-tu chez moi samedi ?" kabul edilir.

### Test 3 — Telaffuz (gün 158)
1. **Week 32** → **Day 158**.
2. 🎤 **Speaking** altındaki bir referans cümlede **🎤 Record** → cümlenin bir kelimesini yanlış okuyun.
3. Beklenen: kelime kelime renklendirme (yeşil / sarı belirsiz / kırmızı farklı veya eksik), doğruluk yüzdesi ve duyulan transkript.

### Test 4 — Blok sınavı (gün 160)
1. **Week 32** → **Day 160**.
2. CO ve CE maddelerini yanıtlayın, **Submit exam**.
3. Beklenen:
   - CO + CE otomatik puanlanır (en fazla 50 puan).
   - PE/PO "pending" görünür: 50 puan beklemede.
   - Geçme kuralı yazar: toplam ≥ 50/100 ve her bölüm ≥ 5.
   - `GET /api/curriculum/attempts?day=160` kayıtları gösterir; `exam_results` tablosuna bir satır düşer.

### Test 5 — Eski hafta geçişi
**Week 1** → **Day 1**: v3 dosyası olmadığı için `/api/lessons/load` eski parser'a düşer ve ders açılır (konsolda `falling back to the legacy curriculum`). Bu yol Faz 6'da silinecek.

## 4. API özeti

| Uç nokta | Açıklama |
|---|---|
| `GET /api/curriculum/weeks` | Yazılmış v3 haftalar + doğrulama durumu |
| `GET /api/curriculum/week/{week}` | Hafta + beş günün başlıkları |
| `GET /api/curriculum/day/{day}` | Ders ekranının tüm verisi (bölümler sırayla) |
| `GET /api/curriculum/exam/{day}` | EXAM bloğu, maddeler düzleştirilmiş |
| `POST /api/curriculum/check` | `{item_id, answer}` → `{correct, almost_correct, expected, explanation}` |
| `POST /api/curriculum/exam/submit` | `{day, answers}` → bölüm bazlı puan + beklemede |
| `GET /api/curriculum/attempts?day=` | Denemeler ve gün doğruluğu |
| `GET /api/llm/status` | LLM anahtarı/modeli hazır mı (anahtar değeri dönmez) |

## 5. LLM yapılandırması

- Base URL: `https://api.cline.bot/api/v1`, model: `deepseek/deepseek-v4.1-flash-1017`, yöntem: OpenAI `chat.completions`.
- Anahtar `data/api.key`'de **DPAPI ile şifreli** (git dışı, yalnızca bu Windows kullanıcısı çözebilir); `GET /api/llm/status` yalnızca `configured` / `model` / `base_url` / `api_key_source` döner.
- Anahtarı kurmak/taşımak için: `python tools/set_api_key.py` (ya da `--from-file`, `--status`, `--delete`).
- Gateway yanıtı `{"success": true, "data": {…choices…}}` sarmalındadır; `services/llm.unwrap()` açar.
- `python -m pytest tests/test_llm_config.py -q` çevrimdışı; canlı kontrol için `RUN_LLM_TESTS=1`.

### Test 6 — LLM puanlama (Faz 3)

Anahtar kurulu olmalı (`python tools/set_api_key.py --status`).

1. **Açık uçlu soru:** Gün 145 dersini aç, `write_free` sorusuna gelecek zamanda üç cümle yaz ve **Check**'e bas.
   - Beklenen: "Show answer" düğmesi **"Hide answer"** olur, altında rubrik puanı (`Task 34/50 · Grammar 42/50` gibi) ve İngilizce geri bildirim görünür.
2. **Ödev:** Homework sekmesinde `v3-d141` seçiliyken gelecek zamanla 5-6 cümle yaz, gönder.
   - Beklenen: puan + "praise → hata → düzeltme" biçiminde geri bildirim; 50'nin altındaki puan "passed" olamaz.
3. **Sınav:** Gün 160 sınavını doldur, PE/PO bölümlerine 60-80 kelimelik e-posta yaz.
   - Beklenen: PE/PO **kısmi puan** alır (`puan × score/100`), `completed: true`, `passed` hesaplanır.
4. **Rol yapma:** Gün 145'te rol yapma sekmesinde bir cümle yaz.
   - Beklenen: Fransızca, seviyeye uygun, sonu soruyla biten tek-üç cümlelik yanıt (<3 sn).
5. **Anahtar yokken:** `python tools/set_api_key.py --delete` sonrası aynı adımlar.
   - Beklenen: madde `pending` kalır + model cevap gösterilir; sınav "yarım" kalır (seviye atlanmaz); hiçbir istek 500 ile patlamaz.

### Test 7 — Değerlendirme seti (isteğe bağlı, canlı)

```
python tools/eval_llm.py            # 24 örnek, ~3-5 dk
python tools/eval_llm.py --kind writing --verbose
```

Beklenen: bant içi oran **%80 civarı** (ölçümler: %79–%92, modelin o anki düşünme davranışına göre değişir).
Bant dışı kalanlar çoğunlukla uzun (B1-B2) metinlerdir: model JSON isteğinde düşünme döngüsüne girdiğinde
uygulama kademeli olarak kısa bir alıntıyla puanlar, bu da puanı bir miktar düşürür.

## 6. Bilinen sınırlar (Faz 3 ve sonrası)

- **Reasoning modeli tuzağı:** gateway'deki model bir reasoning modeli. Uzun metin + JSON şeması istendiğinde
  düşünme tokenları `max_tokens` bütçesini tüketiyor (`finish_reason=length`, görünür cevap yok) ve gateway bunu
  `500 empty response content` olarak döndürüyor. Önlemler: streaming, `reasoning_effort="low"`, küçük şemalar,
  kademeli geri düşüş (tam puanlama → düz yazı değerlendirme + minimal JSON → kısa alıntı). Ayrıntı: plan §6 riskler.
- Uzun (B1-B2) metinlerde puan bazen gerçek seviyenin altında kalır; iki aşamalı yol alıntıyla puanladığı için
  "task" kriteri temkinli davranır.
- Eski Gemini anahtarı 2026-10-18'de silindi; tüm AI uçları artık `services/llm` + `services/grading` kullanıyor.
- `si il → s'il` normalizasyonu metin düzeyinde yakalanamaz (bkz. plan §3.3); bu durumda düşük kelime olasılığı "belirsiz" işaretlenir.
- Hafta 30–31 henüz yazılmadı; Hafta 32 onları biliniyor varsayar.
