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

Tarayıcıda `http://127.0.0.1:8000` adresini açın. Anahtar olmadan da dersler açılır; yalnızca AI özellikleri (konuşma geri bildirimi, ödev/sınav puanlama) kapalı kalır.

CPU-only kurulumda açılışı hızlandırmak için `.env` dosyasına `STT_WARMUP=false` yazılabilir.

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

MIT — bkz. `LICENSE`. Üçüncü taraf bağımlılıklar kendi lisanslarına tabidir (`requirements.txt`); dağıtım yapmadan önce `LICENSE` dosyasındaki "Third-party notices" bölümünü okuyun (özellikle `piper-tts` ve `edge-tts`).
