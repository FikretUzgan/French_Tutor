# French Tutor

Türkçe konuşan yetişkinler için Fransızca öğrenme uygulaması (A1 → B1 çekirdek kurs + isteğe bağlı B2). FastAPI backend + tarayıcı arayüzü; ders içeriği makinece okunabilir haftalık dosyalardan gelir (`curriculum/weeks/Week_NN.md`).

> **Durum notu:** Bu repo geliştirme hâlindedir; public/distro sürümü için hazırlık sürüyor.

## Kurulum (VS Code gerekmez)

Gerekenler: **Python 3.12** ve (konuşma özellikleri için) NVIDIA GPU — CPU'da da çalışır, daha yavaş olur.

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python tools\set_api_key.py     # LLM anahtarını sorar, Windows DPAPI ile şifreli saklar (data/api.key)
python start_server.py          # http://127.0.0.1:8000
```

Tarayıcıda `http://127.0.0.1:8000` adresini açın.

**Masaüstü kısayolu:** `powershell -ExecutionPolicy Bypass -File tools\create_shortcut.ps1` masaüstüne **French Tutor** kısayolunu ekler. Çift tıklayınca uygulama küçültülmüş bir pencerede başlar ve tarayıcıda açılır; zaten açıksa yalnızca tarayıcı açılır. Kapatmak için o pencerede **Ctrl+C**'ye basın (bekleyen bulut kaydı tamamlanır). Sunucu yalnızca bu bilgisayardan erişilebilir (`127.0.0.1`). Anahtar olmadan da dersler açılır; yalnızca AI özellikleri (konuşma geri bildirimi, ödev/sınav puanlama) kapalı kalır.

CPU-only kurulumda açılışı hızlandırmak için `.env` dosyasına `STT_WARMUP=false` yazılabilir.

## Dersler ve seviye sınavları

Uygulama etkin seviyedeki ilk eksik günü açar. `#day=12` gibi bir bağlantı doğrudan o güne gider. Günün kontrol listesi, eksik alıştırmalara ve konuşma bölümüne götürür. Günün tamamlanması için otomatik puanlanan bütün soruları denemek, quiz sorularının en az %70’ini doğru yanıtlamak ve konuşmayı kaydetmek veya atlamak gerekir. Blok sınavı günlerinde sınavın gönderilmesi yeterlidir.

Seviyedeki bütün günler tamamlandığında **Levels** sekmesinden seviye sınavını açın. Yazma ve konuşma puanları beklemedeyse sekmeyi açık tutun. **Retry grading** aynı cevapları tekrar gönderir. Puanlama tamamlanana kadar deneme sayısı artmaz.

API istemcileri `GET /api/levels/{code}/exam` yanıtındaki `attempt` değerini `POST /api/levels/{code}/exam/submit` isteğinde `answers` ile birlikte göndermelidir. Önceki bir deneme için HTTP 409 döner.

## İlerleme yedeği (bulut)

İlerleme `french_tutor.db` içinde durur ve bu repoya girmez. Bir ders günü tamamlandığında, blok sınavı gönderildiğinde ve seviye sınavı puanlandığında uygulama veritabanını metin olarak (`progress.sql`) ayrı bir **özel** repoya commit edip push eder. Her cevapta kayıt yapılmaz. Üstteki durum satırı son kaydı gösterir.

Kurulum (bir kez, ders çalıştığınız PC'de):

1. GitHub'da `French_Tutor_Progress` adlı boş bir **private** repo açın (README eklemeyin). Hesap, bu repo'nun `origin`'iyle aynı olmalı.
2. Sunucu kapalıyken `python tools/progress_sync.py setup`. Repo herkese açıksa (public) kurulum durur.

Yeni bir PC'ye geçiş:

1. Bu repoyu klonlayın ve yukarıdaki kurulumu yapın: `.venv`, `pip install -r requirements.txt`, `python tools/set_api_key.py`. Anahtar makineye bağlı şifrelendiği için yeniden girilir.
2. Sunucu kapalıyken `python tools/progress_sync.py restore` çalıştırın.
3. `python start_server.py`: uygulama kaldığınız günden açılır.

Aynı anda tek PC kullanın. Bulutta daha yeni ilerleme varsa uygulama onun üzerine yazmaz ve durum satırında uyarı gösterir; o PC'de `restore` çalıştırın. Durum için: `python tools/progress_sync.py status`.

## Çevrimdışı testler

Python testleri geçici SQLite dosyaları kullanır. Arayüz testi için Node.js 20 veya üzeri ve jsdom gerekir.

```powershell
python -m pytest tests -q
npm.cmd install --prefix .pytest_tmp/ui-check --no-save --ignore-scripts jsdom@26
$env:NODE_PATH = (Resolve-Path .pytest_tmp/ui-check/node_modules).Path
node tests/ui_flow.cjs
node tests/ui_lesson.cjs
node tests/ui_silent_mic.cjs
node tests/ui_vocab.cjs
node tests/ui_hold_record.cjs
```

## Anahtar yönetimi

| Yol | Açıklama |
|---|---|
| `LLM_API_KEY` (ortam değişkeni) | En yüksek öncelik, dosyaya yazılmaz |
| `data/api.key` | DPAPI ile şifreli, yalnızca bu Windows kullanıcısı çözer (önerilen) |
| `data/api.txt` | Eski düz-metin yedeği; `set_api_key.py` ile taşınıp silinir |

Anahtar loglara, API yanıtlarına veya git'e yazılmaz (`GET /api/llm/status` yalnızca `configured` / `model` / `base_url` / `api_key_source` döner). `data/`, `*.db`, `models/`, `audio_cache/` `.gitignore`'dadır.

## Müfredat

- Çekirdek kurs: **104 hafta / 520 gün** (A1 → B1), 4 haftalık bloklar; her blok sonunda sınav.
- İsteğe bağlı 3. yıl: **105–156. haftalar** (B2).
- Yapı ve yazım kuralları: `Curriculum_Framework.md`; iş planı: `IS_PLANI.md`.
- Ders içerikleri özgündür (kurgusal diyaloglar, uydurma örnekler).

"DELF" ibaresi yalnızca görev biçimini anlatır; proje France Éducation international ile **bağlantılı değildir ve onun tarafından onaylanmamıştır**.

## Lisans
## Ses motorları

Varsayılan akış değişmedi; iki Kyutai motoru **ek** seçenek olarak duruyor.

| Rol | Motor | Nerede | Hız kontrolü |
|-----|-------|--------|--------------|
| Varsayılan TTS | edge-tts (`TTS_ENGINE=edge`) | ağ | evet (`rate`) |
| Yerel TTS | Kyutai Pocket TTS (`TTS_FALLBACK=pocket`, `pocket-fr-*` sesleri) | yerel GPU (`POCKET_DEVICE=auto`), GPU yoksa CPU | hayır — yavaşlık sunucuda sesin içine işlenir (WSOLA, `TTS_SLOW_STRATEGY=bake`), ayrıca her take ev temposuna (`TTS_TEMPO_TARGET=16` harf/sn) çekilir |
| Metin hazırlığı | `services/tts/french_text.py` — markdown/emoji temizliği + sayılar sözcükle (`25` → "vingt-cinq") | — | — |
| Legacy TTS | Piper (`PIPER_ENABLED=false`) | yerel CPU | evet (`length_scale`) |
| Varsayılan STT | Kyutai STT `kyutai/stt-1b-en_fr` (`STT_ENGINE=kyutai`) | yerel GPU | kelime zamanı (olasılık yok) |
| Speaking sekmesi | Günün SPEAKING görevi (senaryo + hedefler + açılış); "başka senaryo" aynı haftanın varyantı | LLM (yoksa yedek) | seviye + hafta + kelime |
| Vocabulary | Günlük tekrar seviyenin haftalarıyla sınırlı (`scope`: A1.2 · hafta 11-20) | yerel SRS | — |
| Sessizlik ayıklama | Silero VAD ONNX (`STT_VAD=true`) — konuşmayı kırpar, konuşma yoksa model yüklenmez | yerel CPU | — |
| Legacy STT | faster-whisper `large-v3-turbo` (`WHISPER_ENABLED=false`) | yerel GPU | kelime olasılığı |

Pocket TTS sesleri (cinsiyet **ölçümle** belirlendi, `tools/probe_voices.py`; sonra
kulakla seçildi) — katalog **4 erkek + 4 kadın**: `pocket-fr-charles` (erkek, ~72 Hz —
varsayılan), `pocket-fr-peter` (87), `pocket-fr-jean` (94), `pocket-fr-george` (109);
`pocket-fr-anna` (kadın, ~203 Hz — varsayılan), `pocket-fr-estelle` (231),
`pocket-fr-eve` (176), `pocket-fr-caro` (166). Ölçülen diğer Fransızca sesler
(michael 93, daan 92, rafael 133, mary 183, fantine 195, azelma 218 Hz) katalogda
değil; birini kullanmak için `POCKET_VOICES` + `POCKET_VOICE_PROMPTS`'a bir satır
eklenir. Varsayılanlar `POCKET_VOICE_F` / `POCKET_VOICE_M` ile değişir.

Kyutai TTS ve Kyutai STT artık **varsayılan yol**: `.env`de `TTS_FALLBACK=pocket`,
`STT_ENGINE=kyutai`. Birini geri almak tek satır: `TTS_ENGINE=edge` /
`WHISPER_ENABLED=true` + `STT_ENGINE=faster-whisper`. Arayüzden `pocket-fr-*` sesini
seçmek de Pocket TTS'i devreye alır.

Kurulum (PyTorch gerekir; pocket için CPU build yeterli, STT'yi GPU'da koşturmak
için CUDA build — ayrıntı `requirements.txt`):

```powershell
.\.venv\Scripts\python.exe -m pip install pocket-tts moshi
.\.venv\Scripts\python.exe tools\verify_kyutai.py     # sentez + çözümleme + hizalama
.\.venv\Scripts\python.exe tools\probe_voices.py      # ses ölçümü (F0)
```

**Hugging Face kapısı:** klonlama ağırlıkları (`kyutai/pocket-tts`) gated'dir ama
uygulamanın kullandığı hazır Fransızca sesler açık aynada
(`kyutai/pocket-tts-without-voice-cloning`) da var — **giriş yapmadan Fransızca
konuşur**. Yalnız kendi wav'ını klonlamak için <https://huggingface.co/kyutai/pocket-tts>
koşullarını kabul edip `huggingface-cli login` gerekir. Ayrıntı ve lisanslar:
`NOTICE.md`; karar gerekçesi: `IS_PLANI.md` §3.2.1 ve §3.3.


**GPL-3.0-or-later** — tam metin: `LICENSE` (kopyası: `COPYING`); üçüncü taraf notları, ses atfı ve marka notu: `NOTICE.md`.

Neden MIT değil: uygulama Piper'ı (`piper-tts`, GPL-3.0-or-later, espeak-ng gömülü) süreç içinde import ediyor; ikisi tek birleşik eser oluşturuyor. Projeyi aynı lisansla yayımlamak bu belirsizliği tamamen kaldırıyor. Bu değişiklikten önceki sürümler MIT idi; o sürümler için verilen izinler geçerliliğini korur.

Ayrıca okuyun:
- **Ses modelleri ses başına lisanslıdır.** Varsayılan `fr_FR-siwis-medium` modeli SIWIS veri setiyle (Edinburgh Üniversitesi) eğitilmiştir, model kartı **CC-BY 4.0** der: kullanım serbest, **atıf zorunlu**. Atıf metni `NOTICE.md` içinde. Bazı sesler CC BY-NC'dir (ticari kullanılamaz).
- `edge-tts` resmî olmayan bir Microsoft ucu kullanır; üretilen sesler Microsoft koşullarına tabi olabilir.
