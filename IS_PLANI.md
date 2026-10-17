# French Tutor — İş Planı

**Tarih:** 2026-10-17
**Durum:** Aktif. Projenin **tek** iş planı budur; eski planlar silindi (liste: §10).
**Bağlantılı dosyalar:** `Curriculum_Framework.md` (müfredat yapısı, v3) · `curriculum/_TEMPLATE_WEEK.md` (hafta şablonu) · `curriculum/LEGACY_QA.md` (eski haftalardaki hatalar) · `tools/validate_curriculum.py` (format doğrulayıcı)

---

## 0. Her oturumun başında (insan ve AI ajanları için)

1. Bu dosyayı ve `Curriculum_Framework.md`'yi oku. Müfredat yazılacaksa ayrıca §8–§9'u (yazım kuralları, kalite kapıları) oku.
2. Git: branch `master`, SSH. Kullanıcı açıkça istemeden **commit/push yapma**.
3. Bir görev bitince bu dosyada `[ ]` → `[x]` yap ve §9'daki değişiklik günlüğüne bir satır ekle.
4. Uygulama kodunda değişiklikten önce teşhisi kullanıcıya özetle (çok dosyaya dokunan işlerde).
5. Yeni yükleyici gelene kadar `static/app.js` içindeki `addTTSButtonsToExamples()` iyileştirmelerini geri alma.

## 1. Özet

- **Uygulama:** 8 aydır durmuş. Şu an çalışan tek akış ders içeriğini okumak. Quiz aktif değil; ödev, sınav, kelime pratiği ve SRS uç noktaları tanımsız fonksiyonlar yüzünden hata veriyor; 🔊 (TTS) butonu çalışma anında hata veriyor; Python ortamı (`.venv`) bozuk.
- **Müfredat:** Asıl sorun tempo. 23 haftada (~58 saat) "B1.2" etiketine gelinmiş; B1 için yaygın kabul gören süre ~350–400 saat. A1'in temel konuları (pouvoir/vouloir/devoir, 70–99 sayıları, nesne zamirleri…) hiç öğretilmemiş. Dört inceleme ~250 kesin Fransızca hata buldu (24'ü kritik).
- **Yeni yapı:** Çekirdek kurs **104 hafta (2 yıl) A1 → B1**; isteğe bağlı 3. yıl B2. Makinece okunabilir yeni format + doğrulayıcı. **Pilot: Blok 8 (Hafta 29–32, A2)** yeni formatta hazır.
- **Teknoloji kararları** (kullanıcı kararı: **ek ücretli servis yok**):
  - **LLM:** DeepSeek V4.1 Flash, zaten ödenen ClinePass anahtarıyla.
  - **TTS:** edge-tts + ses önbelleği; çevrimdışı yedek Piper.
  - **STT ve telaffuz kontrolü:** Bu bilgisayarın GPU'sunda yerel faster-whisper `large-v3-turbo`. Transkript referans cümleyle kelime kelime hizalanır.
  - Bu oturumdaki uygulamalı test sonuçları: §3.5.
- **İlk iş:** Faz 0 (ortam) + Faz 1 (yeni müfredat yükleyici + çalışan quiz).

## 2. Mevcut durum tespiti (2026-10-17)

### 2.1 Ortam

- `.venv`, artık kurulu olmayan Python 3.13.7'ye bağlı (sistemde 3.12.10 var) ve eski proje yolundan (`Documents\PlatformIO\Projects\French_Tutor`) oluşturulmuş → yeniden kurulmalı.
- `requirements.txt`: `edge-tts`, `google-genai`, `openai-whisper`, `kokoro-onnx` sürüm sabitlenmemiş; `soundfile` iki kez; `openai-whisper` ~2,5 GB torch çekiyor.
- `.env.example` güncel değil: Kokoro değişkenleri, kullanılmayan `WHISPER_MODEL_PATH` (ggml), `DATABASE_PATH=./data/student.db` (gerçek DB: `french_tutor.db`).
- Kökte ~15 deneme scripti, iki test .wav (aslında MP3) ve 326 MB'lık `models/` (Kokoro) duruyor.
- `french_tutor.db`, `.gitignore`'da olduğu halde git'te izleniyor.
- **Bu oturumda giderildi (2026-10-17):** `.venv` Python 3.12 ile yeniden kuruldu, `requirements.txt` sabitlendi, Kokoro (venv paketleri, 325 MB `models/`, 12 script, 2 test sesi) ve artık kullanılmayan `openai-whisper` kaldırıldı, `.env.example` yenilendi, `french_tutor.db` takipten çıkarıldı (`tools/backup_db.py` eklendi), debug log blokları silindi.

### 2.2 Backend

| Bulgu | Etki | Kanıt |
|-------|------|-------|
| Router'lar **15 tanımsız fonksiyonu** çağırıyor (refactor kalıntısı) | Ödev, sınav, kelime pratiği, SRS review uç noktaları hata verir | `routers/homework.py:36–43, 66, 97, 117–121, 167–176`; `routers/exams.py:36, 71`; `routers/vocabulary.py`; `routers/srs.py` |
| `get_homework_feedback(homework_text=…, lesson_id=…)` imzası yanlış | Ödev gönderimi 500 döner | `routers/homework.py:43` vs `db_homework.py:89` |
| TTS: `async` uç nokta içinde `asyncio.run()` | `RuntimeError: asyncio.run() cannot be called from a running event loop` (yeniden üretildi) | `services/tts_service.py:55`, `routers/speaking.py:137` |
| TTS: MP3 içerik `audio/wav` olarak dönüyor; geçici dosyalar silinmiyor | Yanlış MIME, disk sızıntısı | `routers/speaking.py:141–148` |
| Quiz: parser "Exercise 1…10" placeholder üretiyor; `### QUIZ` hiç okunmuyor | Quiz fiilen yok | `curriculum_parser.py:212–223` |
| `WEEK_LEVELS` 22. haftada bitiyor | Hafta 23 açılamıyor | `curriculum_parser.py:16–22` |
| Tekrar/sınav günlerinde gramer, örnek ve quiz boş geliyor; Hafta 3+ kelime çevirileri "** The car" gibi bozuk | İçerik eksik görünüyor | parser testi (bu oturum) |
| `GET /api/lessons/{lesson_id}`, `/available-weeks`, `/selection-ui`, `/history` yollarını gölgeliyor | Bu üç uç nokta 500 döner | `routers/lessons.py:195` vs `218, 245, 275` |
| `.cursor/debug.log`'a yazan "agent log" blokları | Gereksiz dosya yazımı | `curriculum_parser.py:117–128`, `routers/lessons.py:57–69` |
| `gemini-2.5-flash` beş yerde sabit kodlu | Model değişince her yerde kırılır | `services/ai_service.py:220, 246`; `routers/speaking.py:72`; `api_helpers.py:210, 233` |
| ~%60 "bozuk JSON" sorununun kök nedeni: yanıt doğrudan `json.loads` ile okunuyor; kod çiti temizlenmiyor; JSON modu/şema yok | Puanlama güvenilmez | `api_helpers.py:217–222`, `services/ai_service.py:271–291` |
| **STT öğrenci hatasını gizliyor:** hedef cümle Whisper prompt'una veriliyor ve transkript %70 benzerse hedef cümle döndürülüyor; kelime sınırı gözetmeyen düzeltme sözlüğü; model `base` | Konuşma geri bildirimi anlamsız | `services/audio_service.py:20–47, 64–68, 95–101` |
| Ölü kod: `quiz_parser.py`, `api_helpers.py`, `api_models.py`, `answer_validator.py`; `curriculum_loader.py` ve `/api/lessons/generate` yalnızca eski AI-üretim yolunda; `/api/curriculum/plan` olmayan bir dosyayı okuyor | Bakım yükü | import haritası (bu oturum) |
| Testler yalnızca import kontrolü | Refactor hataları fark edilmemiş | `tests/verify_phase2.py` |
| DB: `srs_schedule` 0 satır, `exams` 0, ödev 2 kayıt | Bu özellikler hiç kullanılmamış | `french_tutor.db` |
| CORS `*`, `0.0.0.0`, LLM çıktısı `innerHTML` ile basılıyor | Tek kullanıcılı yerel uygulamada düşük öncelik | `main.py:42–48, 106`; `static/app.js` |

### 2.3 Müfredat

- **Kapsam:** 23 hafta / 115 gün yazılmış (~1,1 MB); 24. haftada yarım kalmış.
- **Tempo ve seviye:** ~58 saatte "B1.2". 17–23. haftalar B1'in neredeyse tamamını ve bazı B2 konularını ~17 saate sıkıştırıyor; günde 50 örnek cümle 30 dakikaya sığmıyor.
- **Eksik temel konular:** pouvoir/vouloir/devoir/prendre şimdiki zaman, 70–99 sayıları, nesne zamirleri (le/la/lui/leur), au/du, partitif (yalnızca değinilmiş).
- **Kelime:** 575 iddia ediliyor, ~474 tekil kelime var (97 tekrar).
- **Fransızca hatalar** (tam liste: `curriculum/LEGACY_QA.md`). Örnekler:
  - "Nous sommes content"
  - "Est-ce qu'vous"
  - "J'ai mal à ma tête" doğru diye öğretiliyor
  - "hava/yaş/saat HER ZAMAN imparfait"
  - "Si il" (yalnız 23. haftada 21 kez)
  - "celui rouge"
  - subjonctif nous/vous kökü yanlış kural
- **Format:** dört farklı format; ~64 "(40 more examples in database…)" placeholder'ı; öğrenciye görünen geliştirici notları; quiz'lerin çoğu "kuralı söyle" tipi ve bazı çoktan seçmeliler iki doğru cevaplı.
- **Pedagoji:** Türkçe'ye özgü not yok; sesletim İngilizce harf okunuşuyla verilmiş ("oo" = Fransızca u, oysa Türkçe "ü" birebir); 10–23. haftalarda diyalog, dinleme ve okuma metni yok.

### 2.4 Yapılanlar (bu oturum)

- `Curriculum_Framework.md` v3 olarak yeniden yazıldı: 104 haftalık ana hatlar, gerçekçi seviye hedefleri, kanonik format, yazım kuralları, Türkçe tuzaklar tablosu, Türkçe-dostu telaffuz rehberi.
- `curriculum/_TEMPLATE_WEEK.md`, `tools/validate_curriculum.py` (format doğrulayıcı + referans parser), `curriculum/LEGACY_QA.md` oluşturuldu.
- **Pilot:** `curriculum/weeks/Week_29.md` … `Week_32.md` (A2, futur simple + conditionnel + davet/duyuru + blok sınavı).
- Eski planlar silindi; `French_Tutor_SRS.md` §7'deki eski yol haritası bu plana yönlendirildi.

## 3. Teknoloji kararları

Fiyat ve ürün bilgileri 2026-10-17'de resmî kaynaklardan doğrulandı (§7). Bu alan hızlı değiştiği için tüm motorlar `.env` ile değiştirilebilir olmalı.

### 3.1 LLM — DeepSeek V4.1 Flash

- **Görevler:** kısa konuşma geri bildirimi, role-play partneri, ödev/sınav puanlama (JSON).
- **Varsayılan erişim (ek ücret yok):** ClinePass anahtarı.
  - `base_url=https://api.cline.bot/api/v1`, model `cline-pass/deepseek-v4.1-flash`, OpenAI SDK uyumlu. Anahtar app.cline.bot → Settings → API Keys'ten alınır.
  - Kişisel kullanım için resmî olarak serbest. Kota kodlamayla ortak; ama bu uygulamanın hacmi (ayda birkaç yüz kısa çağrı) küçük.
  - JSON modunun (`response_format`) bu yoldan geçtiği belgelenmemiş. Bu yüzden puanlama "prompt'ta JSON iste + Pydantic ile doğrula + 1 yeniden deneme" ile yapılır; Faz 3'ün ilk işi bunu denemek.
- **Yedek erişim (yalnız gerekirse):** DeepSeek resmî API.
  - Model `deepseek-flash` (= V4.1-Flash-1017), `base_url=https://api.deepseek.com`.
  - `/beta` + strict tool calling ile JSON şeması garantili.
  - Ücretli ama çok ucuz: ayda ~400 çağrı ≈ $0,3–0,5.
- **Kullanım ayarları:** Role-play'de "thinking" kapalı. Resmî API'de `thinking: {"type": "disabled"}`; ClinePass'te bu parametrenin geçip geçmediği Faz 3'te denenecek.
- **Notlar:**
  - `deepseek-chat` / `deepseek-reasoner` adları 2026-07-24'te kapatıldı.
  - DeepSeek verileri Çin'de tutuyor; transkript ve ödevler gizli bilgi sayılmamalı.

### 3.2 TTS (metinden sese)

| Rol | Seçim | Neden |
|-----|-------|-------|
| **Varsayılan (ön-üretim + çalışma anı)** | **edge-tts ≥ 7.3.1 — fr-FR Denise / Henri** (+ Vivienne/Remy Multilingual) | Ücretsiz, anahtar istemiyor. Microsoft'un nöral sesleri, Azure'daki aynı ses ve kalite. Hız ayarı (`rate`), kelime zamanlaması var. Bu makinede test edildi: ~180 karakter ~1,7 sn (§3.5) |
| **Çevrimdışı yedek (otomatik)** | Piper 1.8 — `fr_FR-siwis-medium` / `fr_FR-upmc-medium` | İnternetsiz, CPU'da çalışıyor (test: ~4,5 sn, model yükleme dahil). Ses belirgin şekilde yapay; yalnızca edge-tts erişilemezken kullanılır |
| Ücretsiz kalite yükseltme (opsiyonel) | Gemini Flash TTS, Gemini API ücretsiz katmanı (eski kurulumdaki ücretsiz `GEMINI_API_KEY` yeterli; kredi kartı yok) | İngilizce kalite sıralamasında edge/Azure seslerinin üstünde; 2 konuşmacılı diyalog modu. Ücretsiz katman kotası doğrulanmadı ve verileri ürün geliştirmede kullanılabiliyor (müfredat metni için sorun değil). Kısa tek kelimelerde dil algılama riski |
| Daha iyi çevrimdışı aday | Kyutai Pocket TTS (CPU, ~100M) | Piper'dan doğal, ama ağırlıklar Hugging Face'te onay gerektiriyor; Faz 7'de denenebilir |

- **edge-tts riski ve önlemi:** Resmî olmayan bir uç nokta kullanıyor. Microsoft 2025–2026'da protokolü üç kez değiştirdi, 10–13 Ekim 2026'da dünya çapında kesinti oldu. Çıktısı yalnızca MP3.
  - Önlem 1: Sabit müfredatın tüm sesi **önceden üretilip önbelleğe** alınır. Kesinti olsa da dersler sesli kalır; kesinti sadece yeni üretimi etkiler.
  - Önlem 2: Hata olursa otomatik olarak Piper'a geçilir.
  - Önlem 3: `edge-tts` sürümü düzenli güncellenir.
- **Azure kapsam dışı (kullanıcı kararı):** F0 kotası aylık olsa da Azure hesabı kredi kartı ve deneme sonrası kullandıkça-öde aboneliği istiyor.

- **Elenenler:**
  - **Kokoro:** tek Fransızca sesi var (`ff_siwis`). Denemede kullanılan `af_bella/af_nicole/af_sarah` Amerikan İngilizcesi sesler, kullanılan v0.19 modeli de yalnızca İngilizce; "berbat" sonucunun nedeni bu.
  - **gTTS:** yapay ses.
  - **XTTS-v2:** eskimiş.
  - **Voxtral TTS:** 16 GB GPU gerektiriyor, ticari olmayan lisans.
  - **Chatterbox:** 4 GB VRAM'de sınırda.
- **Mimari kararı:**
  - Müfredat sabit olduğu için ses **bir kez üretilip önbelleğe** alınır (anahtar: motor + ses + hız + metin). Bir haftanın Fransızca metni ~15–20 bin karakter.
  - Çalışma anında yalnızca dinamik geri bildirim sentezlenir.
  - Her ses için normal ve yavaş (%−15) sürüm üretilir.
- **Karar adımı:** Faz 2'de 20 satırlık kör dinleme testi (edge Denise/Henri, edge Vivienne/Remy, Gemini Flash TTS ücretsiz katman, Piper). Bu oturumda üretilen örnekler §3.5'te.

### 3.3 STT (sesten metne) ve telaffuz

- **Temel sorun:** Whisper tipi modeller öğrencinin hatalı söylediğini akıcı/doğru metne çevirebiliyor (literatürde belgelenmiş). Mevcut kod buna bir de "hedefe yaslama" ekliyor. Bu oturumdaki testte 6 kasıtlı hatanın **6'sı da gizlendi** (§3.5).
- **Motor (ücretsiz, yerel):** faster-whisper 1.2.1, model `large-v3-turbo`, `device="cuda"`, `compute_type="int8_float16"`.
  - Ölçüm (bu makine): 1,2 GB VRAM, 3–4 sn'lik cümle ~0,43 sn.
  - Ayarlar: `language="fr"`, `word_timestamps=True`, `condition_on_previous_text=False`, **prompt yok**.
- **Okuma görevleri** (Tier 1, `speak_read`, `reference` cümleleri) — referansla hizalama:
  1. Verbatim transkripti referans cümleyle kelime kelime hizala (difflib): yanlış, atlanan, eklenen ve sırası değişen kelimeler.
  2. Olasılığı düşük kelimeleri (<~0,8) "belirsiz / telaffuzu kontrol et" diye işaretle.
  3. Farkları DeepSeek kısa İngilizce açıklamaya çevirsin (en fazla 3 nokta).
  - Testte bu yöntem 6 hatanın 5'ini gösterdi. Yakalayamadığı "si il → S'il" normalleştirmesi ancak fonem düzeyinde yakalanır.
  - Fonem düzeyi (opsiyonel, Faz 7): wav2vec2 fonem tanıyıcı (`facebook/wav2vec2-xlsr-53-espeak-cv-ft`) + espeak-ng referans fonemleri.
- **Serbest konuşma** (Tier 2/3): aynı motor, prompt yok. Kelime olasılıklarıyla birlikte DeepSeek'e "transkript normalize edilmiş olabilir, düşük güvenli kelimeler belirsiz" notuyla gönderilir.
- **Kurulum notları** (bu oturumda doğrulandı):
  - CUDA kütüphaneleri pip ile kurulur: `nvidia-cublas-cu12`, `nvidia-cudnn-cu12==9.*`. Windows'ta DLL klasörleri uygulama başında `os.add_dll_directory()` ile eklenmeli.
  - **PyAV 19 ile faster-whisper 1.2.1 uyumsuz** (`av.open(... metadata_errors)` hatası) → `av<16` sabitle.
- **Kaçınılacaklar:**
  - Hedef cümleyi Whisper prompt'una vermek ve benzerliğe göre yaslamak.
  - Whisper `base`.
  - NVIDIA Parakeet v3: serbest Fransızcada İngilizce kelime karışması raporlanmış.
  - OpenAI `whisper-1` / `gpt-4o-transcribe`: 2026-08-26'da kullanımdan kaldırıldı.
- **Ücretli alternatifler (kapsam dışı, bilgi için):** Azure Pronunciation Assessment (fr-FR), ElevenLabs Scribe v2 (verbatim, ~$0,22/saat), Deepgram Nova-3.

### 3.4 Gerçek zamanlı sesli sohbet (opsiyonel, Faz 7)

- **Önce:** "Bas-konuş" zinciri (yerel STT → DeepSeek → edge-tts) yeterli; LLM'in görevi basit konuşma. Ölçülen STT süresiyle tur başına birkaç saniye beklenir.
- **İleride ücretsiz seçenek:** Gemini 3.8 Live (ücretsiz katman).
- **Uyarı:** Konuşmadan konuşmaya modeller öğrencinin ne demek istediğini anlayıp hatayı gizler; oturum kaydı sonradan yerel STT ile değerlendirilmeli.

### 3.5 Bu oturumdaki uygulamalı testler (2026-10-17, bu makine)

Test ortamı ve dosyalar geçicidir; ses örnekleri `C:\Users\fikre\Documents\Claude_Output\French_Tutor_TTS_samples\` klasörüne kopyalandı.

**TTS** (aynı ~180 karakterlik metin):

| Motor / ses | Süre | Not |
|-------------|------|-----|
| edge-tts Denise / Henri (normal, %−15) | 1,6–1,8 sn | Çalışıyor (7.3.1); MP3 24 kHz |
| edge-tts Vivienne / Remy Multilingual | 4,6–13 sn | Daha yavaş üretim |
| Piper fr_FR-siwis-medium / upmc-medium | 4,3–4,8 sn (model yükleme dahil) | Çevrimdışı; yapay ses |

**STT** — faster-whisper large-v3-turbo, RTX 3050 Ti, int8_float16:

- Model yükleme 4,7 sn, VRAM 1.179 MiB / 4.096 MiB, cümle başına 0,42–0,46 sn.
- Altı hatalı cümle edge-tts ile seslendirildi. Okunuş doğal; hata dil bilgisinde.

| Söylenen (hatalı) | Düz transkript | Mevcut uygulama mantığı (hedef prompt + %70 yaslama) |
|-------------------|----------------|------------------------------------------------------|
| Hier, je suis allé **au le** marché… | hata korundu ("au Le Marché", "Le" olasılığı 0,55) | hedef cümle gösterildi → **hata gizlendi** |
| Elle **a allé** au cinéma… | hata korundu ("a" 0,8) | prompt yüzünden "est allée" yazıldı → **gizlendi** |
| J'ai mal à **ma** tête… | hata korundu | %97 benzerlik → hedef gösterildi → **gizlendi** |
| **Si il** fait beau demain… | "S'il" diye normalize edildi ("S" 0,7) | **gizlendi** |
| Je **certainement finirai**… | hata korundu | %82 benzerlik → **gizlendi** |
| Nous **avons resté**… | hata korundu | %91 benzerlik → **gizlendi** |

**Sonuç:**

- Düz transkript + referans hizalaması 6 hatanın 5'ini gösteriyor; mevcut mantık hiçbirini göstermiyor.
- Kelime olasılığı tek başına yetmiyor (üç hata yüksek güvenle yazıldı); hizalamanın yanında ek ipucu olarak kullanılmalı.
- Gerçek öğrenci sesinde (aksan, duraksama) sonuçlar farklı olabilir; Faz 4'te kendi kayıtlarınla tekrarlanmalı.

### 3.6 Kurulum doğrulaması (2026-10-17, bu makine)

Kurulan servisler uçtan uca çalıştırıldı (`python tools/verify_audio_stack.py`, `uvicorn`, `pytest`).

| Kontrol | Sonuç |
|---------|-------|
| edge-tts Denise/Henri | 1,0–1,2 sn/istek; MP3; önbellekten 0,01 sn |
| Piper `fr_FR-siwis-medium` (yedek) | Ses indirme + model yükleme dahil 7,4 sn; sonra 0,01 sn |
| faster-whisper `large-v3-turbo` CUDA | Yükleme ~5 sn (uygulama açılışında), cümle başına 0,41–0,46 sn, VRAM ~1,2 GB |
| Puanlama (hizalama) | 6 kasıtlı hatanın 6'sı da gösterildi (3 farklı kelime, 1 eksik, 1 ekstra, 1 sıra); temiz okuma 1,00 |
| WebM/Opus tarayıcı kaydı | PyAV (`av==15.1.0`) ile doğrudan okunuyor |
| API | `/api/audio/tts` `audio/mpeg` + `X-TTS-*` başlıkları; `/api/speaking/reading-check` kelime bazlı durum; `/api/audio/voices` 12 ses |
| Testler | 48 pytest yeşil (`tests/test_tts_unit.py`, `test_stt_alignment.py`, `test_api_audio.py`) |

Notlar:
- Whisper'a hedef cümle prompt'u verilmiyor; `targets` alanı geriye dönük uyumluluk için kabul edilip yok sayılıyor.
- Kelime karşılaştırması noktalama ve kesme işaretine duyarsız; Whisper'ın böldüğü elisionlar (`J'` + `ai`, `s` + `il`) birleştiriliyor.
- `si il → S'il` normalizasyonu hâlâ yakalanamıyor (plan §3.3); bu durumda düşük kelime olasılığı (ör. 0,54) "belirsiz" olarak işaretleniyor.

## 4. Fazlar

### Faz 0 — Ortam ve temizlik (~½ gün)

- [x] `.venv`'i Python 3.12 ile yeniden oluştur. `requirements.txt`'yi sürüm sabitleyerek yeniden yaz:
  - **Çekirdek:** `fastapi`, `uvicorn[standard]`, `python-multipart`, `pydantic`, `python-dotenv`, `PyYAML`, `openai` (DeepSeek/ClinePass için).
  - **Ses:** `edge-tts>=7.3.1`, `piper-tts==1.8.0` (yedek), `faster-whisper==1.2.1`, `av<16`, `nvidia-cublas-cu12`, `nvidia-cudnn-cu12==9.*`, `soundfile`.
  - **Test:** `pytest`, `httpx`.
  - **Kaldır:** `kokoro-onnx`, `openai-whisper` (torch ~2,5 GB), `google-genai` (Faz 3 sonunda; Gemini TTS denenecekse kalabilir).
  - Bu sürüm kombinasyonu bu oturumda geçici bir ortamda çalıştırıldı (§3.5).
- [x] `.env.example`'ı yeniden yaz: `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`, `TTS_ENGINE=edge`, `TTS_FALLBACK=piper`, `PIPER_VOICE`, `STT_MODEL=large-v3-turbo`, `STT_DEVICE=cuda`, `STT_COMPUTE=int8_float16`, `GEMINI_API_KEY` (opsiyonel, yalnızca Gemini TTS denemesi için), `DEV_MODE`.
- [x] Kokoro/Piper kalıntılarını sil:
  - **Scriptler:** `check_espeak.py`, `check_voices_json.py`, `convert_voices.py`, `download_kokoro.py`, `download_voices_bin.py`, `list_kokoro_voices.py`, `list_voices.py`, `list_models.py`, `test_all_voices.py`, `test_french_tts.py`, `test_improved_tts.py`, `test_kokoro.py`.
  - **Diğer dosyalar:** `test_denise.wav`, `test_henri.wav`, `models/`.
- [x] Debug log bloklarını kaldır. `.cursor/` ve `.dirac-cache/` klasörlerini `.gitignore`'a ekle.
- [x] `french_tutor.db`'yi git takibinden çıkar (`git rm --cached`) ve basit bir yedek scripti ekle.
- [ ] (Opsiyonel) Cline için proje kökünde `.clinerules`: "önce `IS_PLANI.md` §0 ve `Curriculum_Framework.md`".
- **Kabul:** `uvicorn main:app` hatasız başlar; `python tools/validate_curriculum.py` pilotu 0 hata ile geçer.

### Faz 1 — Çekirdek döngü: yeni müfredat yükleyici + quiz (~2–3 gün)

- [ ] `services/curriculum_service.py`: `tools/validate_curriculum.py` içindeki `parse_week_file()`'ı kullanan yükleyici; `curriculum/weeks/Week_NN.md` → gün JSON'u (tüm bölümler yapılandırılmış).
- [ ] `/api/lessons/load` yeni yükleyiciyi kullansın. Geçiş süresince v3 dosyası olmayan haftalar için eski klasöre düşsün. Sabit 22/52 hafta sınırlarını kaldır (aralık 1–156).
- [ ] Yol sırasını düzelt (sabit yollar `{lesson_id}`'den önce).
- [ ] Frontend: diyalog (satır satır, f/m ses), gramer (markdown), alıştırma/quiz için tip bazlı bileşenler:
  - `mcq`, `true_false`, `fill_blank`, `translate`, `reorder`, `match`
  - `listen_mcq`, `listen_write`, `dictation`
  - `read_answer`, `write_free`, `speak_read`
- [ ] Cevap kontrolü: normalize et (boşluk, büyük/küçük harf, tipografik tırnak/kesme), kabul edilen varyantlar listesi; yanlış cevaplarda `explanation` göster.
- [ ] Sonuç kaydı: yeni `quiz_attempts` tablosu (gün, madde id, doğru/yanlış, cevap, zaman); etiket bazlı zayıflık takibine girdi.
- [ ] Testler (pytest): parser (pilot dosyaları), cevap kontrolü, `/api/lessons/load` (FastAPI TestClient).
- **Kabul:** Pilot (Hafta 29–32) her gün arayüzde açılıyor; quiz çalışıyor ve kaydediliyor; doğrulayıcı ve pytest yeşil.

### Faz 2 — Ses: TTS önbelleği ve ön-üretim (~2 gün)

- [x] `services/tts/`: motor arayüzü (`synthesize(text, voice, rate) → bytes`). (edge + piper; ücretsiz Gemini motoru eklenmedi)
  - Motorlar: `edge` (varsayılan), `piper` (otomatik yedek), opsiyonel `gemini` (ücretsiz katmanla ön-üretim).
  - edge hata verirse (bağlantı, 403, "No audio was received") 2 deneme sonrası Piper'a geç ve logla.
- [x] İçerik-hash önbelleği (`audio_cache/<hash>.mp3`): `/api/audio/tts` önce önbelleğe bakar; doğru MIME (`audio/mpeg`); geçici dosya yok; tamamen `async` (`await communicate.save()`, `asyncio.run` yok).
- [x] `tools/prerender_audio.py Week_NN.md`:
  - Neyi üretir: diyalog satırları (f/m sesler), örnekler, kelime + örnek cümle, `audio` alanları; normal + yavaş.
  - Nasıl üretir: nazik bir hız sınırıyla sıralı istekler.
  - Doğrulama (opsiyonel): her klip yerel STT ile kaynak metne karşı kontrol edilir; atlanan kelime varsa yeniden üretilir.
- [x] Doğrulama (2026-10-17): edge 1,0–1,2 sn/istek, önbellekten 0,01 sn; Piper (ses indirme + model yükleme dahil) 7,4 sn; `prerender_audio.py` örnek haftada 8 metin × 2 hız = 16 klibi üretti.
- [ ] Frontend 🔊 butonları yapısal alanlardan gelsin; regex ile "Fransızca algılama" yalnızca gramer metni için kalsın.
- [ ] Kör dinleme testi (§3.2) → karar ve bu plana not.
- **Kabul:** Pilotun tüm sesleri önbellekte; butonlar anında çalıyor.

### Faz 3 — LLM katmanı: DeepSeek (~1 gün)

- [ ] `services/llm.py`: OpenAI SDK, `base_url`/`model`/`api_key` `.env`'den; `chat()` ve `json_call(schema)` (strict tool calling ya da `json_object` + Pydantic + retry).
- [ ] `ai_service`, speaking, homework, exam çağrılarını `llm.py`'ye taşı; `gemini-2.5-flash` sabitlerini ve `google-genai`'yi kaldır.
- [ ] Prompt'lar: role-play (tier'a göre, en fazla 3 düzeltme), konuşma geri bildirimi, yazma puanlaması (rubric → JSON şeması), sınav PE/PO puanlaması.
- [ ] 20–30 gerçek örnekle küçük bir değerlendirme seti (transkript + ödev + beklenen puan aralığı).
- **Kabul:** JSON hatası ≈ 0; role-play yanıtı < 3 sn.

### Faz 4 — Konuşma: STT + telaffuz değerlendirme (~2–3 gün)

- [x] `services/stt/`: motor arayüzü; varsayılan `faster_whisper` (yerel, GPU).
  - Model uygulama başında bir kez yüklenir (~5 sn); CUDA DLL klasörleri `os.add_dll_directory()` ile eklenir.
  - GPU yoksa CPU int8'e düşer.
- [x] `audio_service.py`'deki hedefe yaslama mantığını, hedef cümle prompt'unu ve düzeltme sözlüğünü kaldır; `openai-whisper`'ı kaldır.
- [x] Tier 1 (okuma): verbatim transkript ↔ `reference` kelime hizalaması → kelime bazlı renklendirme (doğru / farklı / atlanan / eklenen / düşük güven) + DeepSeek'ten 1–2 ipucu. (API hazır; arayüz renklendirmesi Faz 1 frontend işiyle)
- [ ] Tier 2/3: verbatim transkript + kelime olasılıkları → DeepSeek geri bildirimi (en fazla 3 düzeltme).
- [x] Tarayıcı kaydı (webm/opus) PyAV ile doğrudan okunur (`av<16`) ya da ffmpeg ile 16 kHz mono WAV'a çevrilir (ffmpeg mevcut: `C:\Windows\System32\ffmpeg.exe`).
- [x] Bu oturumdaki 6 cümlelik testi (§3.5) pytest'e regresyon testi olarak ekle; sonra kendi sesinle 10 cümle kaydedip tekrarla. (sesli regresyon: `tools/verify_audio_stack.py`)
- **Kabul:** Kasıtlı hatalı okumalar ("au le marché", "elle a allé", "à ma tête"…) düzeltilmeden raporlanıyor; 10 sn kayıt için uçtan uca < 3 sn.

### Faz 5 — Ödev, sınav, SRS, zayıflık takibi (~3–4 gün)

- [ ] 15 tanımsız fonksiyonun her biri için karar: yaz ya da uç noktayı kaldır.
- [ ] Ödev: `HOMEWORK` bloğundan; DeepSeek rubric puanlaması (JSON); "ödev engelleme" ayarı korunur.
- [ ] Blok sınavı:
  - `EXAM` bloğundan dört bölüm. CO önbellekli sesle, CE metinle, PE LLM rubriğiyle değerlendirilir. PO'da kayıt alınır, STT ve telaffuz değerlendirmesinden geçer, LLM rubriğiyle puanlanır.
  - DELF kuralı: toplam ≥ 50/100 ve her bölümde ≥ 5/25.
  - Kalınırsa ders kilitlenmez: zayıf etiketler tekrar olarak önerilir.
- [ ] SRS: `VOCABULARY` bloklarından kartlar + yanlış quiz maddeleri; FSRS (`py-fsrs`) ya da mevcut SM-2.
- [ ] Zayıflık takibi: etiket bazında doğruluk; tekrar günlerinde öneri.

### Faz 6 — Müfredat yazımı (sürekli; hafta sonları)

**Sıra önerisi:** Hafta 1–20 (A1; eski 1–8 + yeni temel konular) → 21–28 → 33–48 (A2'nin geri kalanı) → B1 (49–104).

Haftalık iş akışı (Cline):

1. `Curriculum_Framework.md` §5'teki hafta satırını, kaynak eski günleri ve `curriculum/LEGACY_QA.md`'deki ilgili maddeleri hazırla.
2. **Yazar model:** Qwen3.7-Max / Qwen3.8-Max (Fransızca/çok dilli sonuç yayımlayan tek aile). Alternatif: DeepSeek V4 Pro.
3. `python tools/validate_curriculum.py curriculum/weeks/Week_NN.md` → 0 hata.
4. **Denetçi model** farklı bir aileden olmalı (Kimi K3 ya da DeepSeek V4 Pro). Yapılandırılmış hata listesi ister, sonra düzeltilir. İki model anlaşamazsa Le Robert / Larousse / Bescherelle esas alınır; iki modelin aynı şeyi söylemesi kanıt değildir.
5. Ses ön-üretimi (Faz 2) → `status: ready` → çerçevedeki "Ready" satırını güncelle.

Yazar prompt'u (kopyala-yapıştır):

```text
Write curriculum/weeks/Week_NN.md for the French Tutor project.
Read first: Curriculum_Framework.md (sections 2-14), curriculum/_TEMPLATE_WEEK.md,
and curriculum/weeks/Week_29.md as an example of a finished week.
Week row from section 5: <paste the row>.
Legacy source days to adapt: <file and days>.
Known errors to fix (from curriculum/LEGACY_QA.md): <paste the items>.
Vocabulary ids: day d uses v(5d-4)..v(5d). Do not repeat active words of earlier weeks.
Run: python tools/validate_curriculum.py curriculum/weeks/Week_NN.md and fix until 0 errors.
Keep status: draft. Report every French point you are unsure about.
```

Denetçi prompt'u:

```text
You are a French linguistics reviewer. Review curriculum/weeks/Week_NN.md for definite errors:
conjugation, agreement, gender, articles, elision, register, translations, IPA, wrong rule statements,
and multiple-choice items with more than one correct option. Output a table:
line | wrong text | correction | why | severity (critical/major/minor). Separate "debatable" items. Do not rewrite the file.
```

**Tempo:** Haftada 5 gün çalışırken haftada 1 hafta içerik yazmak yeterli. Pilotla birlikte kısa bir tampon var; A1 haftaları (1–20) yazıldıkça kurs baştan başlatılabilir.

### Faz 7 — Opsiyonel

- [ ] Gerçek zamanlı sesli sohbet modu (§3.4).
- [ ] "Daha fazla açıkla" butonu: aynı konuyu DeepSeek ile başka örneklerle açıklar (önbellekli, sabit içeriği değiştirmez).
- [ ] Haftalık dinleme/okuma önerileri (TV5Monde, RFI *Journal en français facile*).
- [ ] Mobil uyumlu arayüz; LLM çıktısı için güvenli markdown render (innerHTML yerine).

## 5. Açık kararlar

| # | Karar | Öneri |
|---|-------|-------|
| K1 | Çekirdek süre 104 hafta (A1 → B1), B2 isteğe bağlı 3. yıl | Uygulandı ("gerekirse uzatalım" talimatına göre) — onayla |
| K2 | Uzmanlaşma yolları (iş, edebiyat, kültür, sohbet) 3. yıla ertelendi | Onayla |
| K3 | Backend LLM erişimi | **Karar verildi:** ClinePass anahtarı (ek ücret yok); JSON sorun çıkarırsa DeepSeek resmî API |
| K4 | TTS | **Karar verildi:** edge-tts + önbellek, yedek Piper; ücretsiz Gemini TTS kör testte daha iyi çıkarsa ön-üretim için kullanılabilir (Faz 2) |
| K5 | STT ve telaffuz | **Karar verildi:** yerel faster-whisper turbo (GPU) + referans hizalaması; ücretli bulut servisleri yok |
| K6 | Kursa hangi haftadan başlanacak | Başlangıç seviyesi seçimi uygulamada var; A1 haftaları yazılınca 1. haftadan |

## 6. Riskler

- **Ürün adları ve fiyatlar** çok hızlı değişiyor (bu yıl Gemini, OpenAI STT ve DeepSeek adları değişti). Önlem: motor soyutlaması + `.env`; bu planın §7'sindeki tarihler.
- **edge-tts resmî değil** ve zaman zaman kırılıyor. Önlem: sabit içeriğin sesi önceden üretilip önbelleğe alınır; Piper otomatik yedek; sürüm güncel tutulur.
- **Yerel STT kurulum kırılganlığı** (CUDA DLL'leri, PyAV sürümü). Önlem: §3.3'teki sabit sürümler; GPU yoksa CPU'ya düşüş; regresyon testi.
- **Model hatalı Fransızca yazabilir.** Önlem: doğrulayıcı + farklı aileden denetçi + `LEGACY_QA.md` + ses ön-üretiminde transkript kontrolü.
- **ClinePass kotası** kodlama ile ortak. Önlem: kısa prompt'lar, önbellek; gerekirse DeepSeek resmî API.
- **DeepSeek veri konumu (Çin).** Önlem: gizli veri gönderme.
- **Kapsam kayması.** Önlem: faz sırası; Faz 1 bitmeden yeni özellik yok.

## 7. Kaynaklar (2026-10-17'de kontrol edildi)

- **DeepSeek:**
  - fiyatlar ve modeller: https://api-docs.deepseek.com/quick_start/pricing
  - güncellemeler: https://api-docs.deepseek.com/updates
  - tool calling / strict: https://api-docs.deepseek.com/guides/tool_calls
- **ClinePass:** https://docs.cline.bot/getting-started/clinepass · kullanım şartları: https://cline.bot/tos
- **edge-tts:** https://pypi.org/project/edge-tts/ (7.3.1, 2026-10-13) · sorunlar: https://github.com/rany2/edge-tts/issues
- **Piper:** https://github.com/OHF-Voice/piper1-gpl · sesler: https://huggingface.co/rhasspy/piper-voices
- **faster-whisper:** https://github.com/SYSTRAN/faster-whisper · model: https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo
- **Gemini TTS (opsiyonel):** https://ai.google.dev/gemini-api/docs/speech-generation · fiyat ve ücretsiz katman: https://ai.google.dev/gemini-api/docs/pricing
- **Kapsam dışı (ücretli) referanslar:**
  - Azure dil desteği: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support
  - ElevenLabs STT: https://elevenlabs.io/docs/capabilities/speech-to-text
- **Kokoro sesleri:** https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
- **Öğrenci konuşmasının "düzeltilmesi":** LearnerVoice (arXiv 2407.04280), Cambridge (arXiv 2307.09378)

## 8. Dosya haritası

| Dosya / klasör | Rol |
|----------------|-----|
| `IS_PLANI.md` | Bu plan (tek iş planı) |
| `Curriculum_Framework.md` | Müfredat yapısı ve yazım kuralları (v3) |
| `curriculum/_TEMPLATE_WEEK.md` | Hafta şablonu |
| `curriculum/weeks/Week_NN.md` | Yeni formattaki haftalar (şu an 29–32) |
| `curriculum/LEGACY_QA.md` | Eski haftalardaki kesin hatalar (satır numaralı) |
| `tools/validate_curriculum.py` | Format doğrulayıcı + referans parser |
| `Research/NEW_CURRICULUM_REDESIGNED/` | Eski (v2) haftalar — salt okunur kaynak |
| `New_Curriculum/` | v1 taslakları — eskimiş; eski AI-üretim yoluyla birlikte kaldırılacak |
| `French_Tutor_SRS.md` | Gereksinimler (teknoloji bölümleri Faz 3–4 sonrası güncellenecek) |
| `DATABASE_QUICK_REFERENCE.md`, `TEST_NEW_CURRICULUM.md`, `Research/*.md` | Referans dokümanlar (TEST kılavuzu Faz 1 sonrası güncellenecek) |

## 9. Değişiklik günlüğü

| Tarih | Değişiklik |
|-------|------------|
| 2026-10-17 | Proje incelemesi; plan oluşturuldu; eski planlar silindi; çerçeve v3; pilot Blok 8 |
| 2026-10-17 | Kokoro sistemden kaldırıldı; ortam Python 3.12'de yeniden kuruldu; `services/tts` (edge-tts + Piper yedeği + içerik-hash önbelleği) ve `services/stt` (faster-whisper large-v3-turbo + referans hizalaması) kuruldu; 48 pytest yeşil |

## 10. Silinen eski planlar (2026-10-17)

Hepsi Geri Dönüşüm Kutusu'na gönderildi; izlenen dosyalar ayrıca git geçmişinden geri getirilebilir.

- `NEXT_SESSION.md` — oturum yapılacaklar listesi (içindeki hâlâ geçerli kurallar §0'a ve çerçeveye taşındı)
- `Implementation_Plan.md` — 12 aylık uygulama yol haritası
- `KOKORO_MIGRATION.md` — Piper → Kokoro geçiş planı (git'te yoktu)
- `Research/Curriculum_Implementation_Plan.md` — müfredat yeniden tasarım planı
- `Research/Phase_2_Detailed_12Month_Plan.md` — 12 aylık müfredat planı (geçerli yönergeleri çerçeveye taşındı)
- `Research/plan.md` — boş dosya
- `French_Tutor_SRS.md` §7 — eski yol haritası bölümü (yerine bu plana bağlantı)
