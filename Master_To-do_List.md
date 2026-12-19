# French Tutor — Master To-Do List (tek takip dokümanı)

**Sürüm:** 1.4 · **Tarih:** 2026-10-30
**Durum:** AKTİF — projenin **tek** takip dokümanı.
**Repo:** `C:\Users\fikre\Documents\VS_Code_Projects\French_Tutor` · branch `master` · HEAD `8f2eb57`
**Kapsam:** 156 hafta / 780 gün müfredat · FastAPI uygulaması · TTS/STT hattı · dağıtım hazırlığı

> Bu dosya, `IS_PLANI.md` (iş planı + teknoloji kararları), `HANDOFF.md` (21 Ekim durum anlık
> görüntüsü) ve `CRITIQUE_FIX_PROGRESS.md` (öğretmen eleştirisi düzeltme ilerlemesi) içindeki
> **tüm açık işleri** tek yerde toplar; hiçbir madde düşürülmemiştir. `IS_PLANI.md` ve
> `HANDOFF.md` **silinmedi, kısaltılmadı, değiştirilmedi**. `CRITIQUE_FIX_PROGRESS.md`'nin
> içeriği (yöntem, yardımcı betikler, açık işler, ertelenenler) §3.1, §3.2 ve §5'e taşındı;
> dosya 2026-10-22'de **silindi** (git'te hiç izlenmemişti). Bu tarihten sonra durum takibi yalnız burada
> yapılır (bkz. §12). İş kalemlerinin dayanağı, bölüm başlarındaki "Kaynak" satırlarında ve
> "Kabul / kanıt" kolonundadır.

---

## 0. Bu doküman nasıl kullanılır

1. **Okuma sırası:** bu dosya → (müfredat işi ise) `Curriculum_Framework.md` §7–§9 →
   (uygulama işi ise) `IS_PLANI.md` ilgili bölüm → kaynak doküman.
2. **Tek takip:** yeni iş, karar veya engel **yalnız buraya** yazılır. Eski üç doküman
   tarihsel/bilgi kaynağıdır; oraya yeni durum satırı eklenmez (bkz. DEC-03).
3. **Durum kodları:** `[ ]` TODO · `[~]` DOING · `[!]` BLOCKED · `[x]` DONE · `[>]` DEFERRED · `[×]` REJECTED
4. **Öncelik:** `P0` şimdi (başka iş açmadan) · `P1` bu hafta · `P2` sıradaki · `P3` fırsat bulunca
5. **Kanıt kuralı:** bir madde `[x]` olurken **komut + çıktı** yazılır ("çalışıyor", "düzeltildi"
   yeterli değildir). Kabul ölçütü olmayan madde açılmaz.
6. **Commit kuralı:** kullanıcı açıkça istemeden commit/push yok. Hafta dosyaları kendi
   commit'ine, uygulama kodu ayrı commit'e. `.artifacts/`, `audio_cache/`, `data/`, `models/`,
   `*.db` ve kullanıcının düzenlediği haftalar **stage edilmez**.
7. **Gizlilik:** `data/api.key` / `data/api.txt` değeri hiçbir log satırına, commit'e veya API
   yanıtına yazılmaz (`GET /api/llm/status` yalnız `configured`/`model`/`base_url`/`source`).
8. **Güncelleme:** madde kapandığında durumu değiştir ve §13 değişiklik günlüğüne **bir satır** ekle.

---

## 1. Şu anki durum (2026-10-22'de ölçüldü)

> Sayılar ölçüm gününe aittir. İşe başlamadan önce `tools/session_status.py` +
> `tools/validate_curriculum.py` ile tazeleyin; sapma varsa bu bölümü güncelleyin.

### 1.1 Tek bakışta

| Alan | Durum | Kanıt |
|---|---|---|
| Müfredat kapsamı | **156 hafta / 780 gün / 39 blok sınavı**, kesintisiz (W1–W156) | `curriculum/weeks/Week_*.md` = 156 dosya; `tools/session_status.py` |
| Aktif kelime | **3900** (`v0001–v3900`), blok başına 100, sonraki boş `v3901` | `HANDOFF.md`; hafta dosyaları |
| Seviyeler | **8/8** tanımlı ve sınav kâğıdı yazılmış (A1.1…B2.2) | `curriculum/levels.yaml`, `curriculum/exams/Level_*.yaml` |
| Seviye kapısı | Canlı: günler bitmeden sınav yok; sınav geçilmeden üst seviye kilitli | `services/levels.py`, `tests/test_levels.py` |
| Test taban çizgisi | **503 passed, 4 skipped** (84,75 s) | `.artifacts/_pytest.txt` (2026-10-22 00:30) |
| Müfredat doğrulayıcı | **156 dosya, 0 hata, 45 uyarı** | bu oturumda çalıştırıldı (`tools/validate_curriculum.py`) |
| Ses hattı | TTS: edge (varsayılan) + Pocket (yerel, yedek); yavaşlık sesin içinde (`bake`); tempo 16 harf/sn'ye çekiliyor. STT: **Kyutai** varsayılan + Silero VAD; whisper kapalı | `.env.example`, `README.md`, `IS_PLANI.md` §3.2.2/§3.3.1 |
| Çalışma ağacı | **53 dosya değişmiş** (52 hafta + `IS_PLANI.md`), 3 izlenmeyen doküman | `git status --short` |
| Müfredat metni | 12,08 MB (156 hafta) | dosya boyutları toplamı |
| Ses önbelleği | 762 dosya / 26,6 MB (kısmi) | `audio_cache/` |
| Eski müfredat | `New_Curriculum/` 52 dosya (v1) · `Research/NEW_CURRICULUM_REDESIGNED/` 23 dosya (v2, salt okunur kaynak) | klasör sayımı |

### 1.2 Doğrulayıcının 45 uyarısı (dağılım)

| Tür | Adet | Yer | Sınıf |
|---|---|---|---|
| HOMEWORK `model_answer` sözcük bandı dışında | **39** | gün 461–497, 601–638, 771–778 | Bilinen sapma (§7); en büyük aşım **+%30** (gün 611) |
| Emre `voice: f` (erkek karakter) | **4** | W123 D612–614, W124 D618 | **Gerçek kusur** → CUR-03 |
| Sınav PO maddesi rubriksiz / `audio` = model cevap | **1** | D640 `d640-q12` | **Gerçek kusur** → CUR-03 |
| ❌ doğru cümleyi işaretliyor | **1** | D692 | **Gerçek kusur** → CUR-04 |

> Not: 45 uyarının 39'u kabul edilmiş sapmadır; 6'sı düzeltilecek kusurdur. Bunların 5'i
> **hiç dokunulmamış** haftalarda (W121–128), 1'i yarım kalmış blokta (W139). Yani uyarı dağılımı
> eleştiri turunun nerede durduğunu doğruluyor.

### 1.3 Müfredat eleştiri turu — blok kapsaması (kanıt: `git status` + validator)

| Bloklar | Haftalar | Kaynak dokümandaki durum | Çalışma ağacı | Eksik hafta | Bu dokümandaki durum |
|---|---|---|---|---|---|
| 1–12 | 1–48 | bitti (`18e8ec4`) | temiz | — | `[x]` |
| 13–19 | 49–76 | bitti (`31ba95a`) | temiz | — | `[x]` |
| 20–23 | 77–92 | bitti (`310f2b1`) | temiz | — | `[x]` |
| **24** | **93–96** | "sıradaki" | **4/4 değişmiş** | — | `[x]` `bc978a0` |
| 25–26 | 97–104 | "bekliyor (kısmen)" | 8/8 değişmiş | — | `[x]` `342f25d` |
| 27–29 | 105–116 | "bekliyor" | 12/12 değişmiş | — | `[x]` `cc20b3b` |
| 30 | 117–120 | "bekliyor" | 3/4 değişmiş | **W119** | `[x]` `6d0bc15` |
| 31–32 | 121–128 | "bekliyor" | **0/8** | **W121–128 (8)** | `[x]` `6d0bc15` |
| 33–36 | 129–144 | "bekliyor (D713!)" | 16/16 değişmiş | — | `[x]` `839f2b2` |
| 37 | 145–148 | "bekliyor" | 1/4 değişmiş | **W145–147 (3)** | `[x]` `2296abe` |
| 38–39 | 149–156 | "bekliyor" | 8/8 değişmiş | — | `[x]` `2296abe` |

**Yorum:** Eleştiri düzeltmeleri blok 23'ten sonra da fiilen uygulanmış (52 hafta), ama
- hiçbir blok raporu yazılmamış,
- hiçbiri commit edilmemiş,
- 12 hafta hiç dokunulmamış (W119, W121–128, W145–147),
- yarım kalan haftalarda 6 gerçek uyarı duruyor.

`CRITIQUE_FIX_PROGRESS.md` "sıradaki: blok 24" diyor; dosya sistemi ise blok 24'ü çoktan geçmiş.
**Takip dokümanı çalışma ağacının gerisinde kalmış.** Bu yüzden bu dosyadaki durum, belgeye değil
`git status` + doğrulayıcı çıktısına göre yazılmıştır.

### 1.4 Bilinen doküman kusurları (düzeltme işi olarak §3.7'de)

| Doküman | Kusur |
|---|---|
| `README.md` | Satır 42'de boş `## Lisans` başlığı; lisans paragrafı (satır 90) yanlış bölümün altında. Satır 45 "varsayılan akış değişmedi" derken satır 68 "Kyutai artık varsayılan yol" diyor → çelişki |
| `TEST_NEW_CURRICULUM.md` | v1/v2 döneminden: yalnız hafta 29/32, "0 hata 0 uyarı" hedefi, "Faz 6'da kaldırılacak" ifadeleri; bugünkü 156 haftalık korpusla uyuşmuyor |
| `French_Tutor_SRS.md` | Şubat 2026, v2.0, "52 hafta" planı — yürürlükteki 156 haftalık yapı tarafından geçersiz kılındı |
| `DATABASE_QUICK_REFERENCE.md` | `level_progress`, `exam_item_history`, `day_marks` tabloları yok (0 eşleşme); `vocab_cards`/`quiz_attempts`/`exam_results` var |
| `tools/session_status.py` | Kelime özeti yanıltıcı: "699 course words + 3201 pilot … next free None" (blok→id formülü ve "pilot" ayrımı yanlış; 3900 kelimenin tamamı ders kelimesi) |
| `IS_PLANI.md` | Faz 5.5/6'daki `[ ]` maddeleri (sınav içeriği, seviye verisi, Chrome doğrulaması) gerçekte tamam; işaretler güncellenmemiş (bilerek dokunulmadı) |

### 1.5 Bu oturumun inceleme bulguları (kaynak dokümanlarla karşılaştırma)

| ID | Bulgu | Kanıt | Sonuç |
|---|---|---|---|
| BUL-1 | `CRITIQUE_FIX_PROGRESS.md` çalışma ağacının gerisinde: "sıradaki: blok 24" diyor, oysa W93–116 çoktan düzenlenmiş | `git status` + tablo §1.3 | Takip belgeye değil ölçüme göre yapılmalı (bu doküman öyle yapıyor) |
| BUL-2 | 12 hafta hiç dokunulmamış: W119, W121–128, W145–147 | `git status` | CUR-02/03/05 |
| BUL-3 | 6 gerçek doğrulayıcı uyarısı tam olarak işin durduğu yerlerde: W123/124 (voice), D640 (PO), D692 (❌) | doğrulayıcı çıktısı | Eleştiri turu blok 31–32'ye hiç uğramamış; blok 35 yarım; blok 37 de boşluklu |
| BUL-4 | Blok 24–39 için **blok raporu yok** → 52 haftalık düzenleme doğrulanmamış | dokümanda `FIXED/REJECTED` listesi yok | Commit'ten önce doğrulama zorunlu (DEC-01(a)) |
| BUL-5 | **D713 futur kuralı çalışma ağacında zaten düzeltilmiş** (W143 tablo, ❌ örnekleri, alıştırma anahtarı, `ai_role`); W137:1312 ve W139:50 kuralı zaten doğru kullanıyor. Ama düzeltme commit edilmemiş, korpus taraması yapılmamış | `git diff Week_143` + W137/W139 okundu | CUR-08 (doğrula + commit) |
| BUL-6 | 39 ödev bandı uyarısının tamamı +%30 içinde (en büyük gün 611); 2 tanesi sınırda | ayrı hesaplandı | DEC-04: kabul + 2 sınır vakası |
| BUL-7 | `README.md`'de boş lisans başlığı ve birbiriyle çelişen iki varsayılan anlatımı | README:42, 45, 68, 90 | DIST-05 |
| BUL-8 | `session_status.py` kelime özeti yanlış ("pilot" ayrımı, `next free None`) | araç çıktısı | APP-08 |
| BUL-9 | `DATABASE_QUICK_REFERENCE.md` 3 tabloyu hiç bilmiyor; `French_Tutor_SRS.md` ve `TEST_NEW_CURRICULUM.md` eski sistemi anlatıyor | grep + başlıklar | DIST-06 |
| BUL-10 | `start_server.py` `--reload` + `0.0.0.0`; `main.py` CORS `*` + credentials | dosya okundu | DIST-03/07 |
| BUL-11 | Eleştiri (253 KB) ve özet (228 KB) **izlenmiyor** (untracked) → kaybolma riski | `git status` | DEC-08 |
| BUL-12 | Ses önbelleği 762 dosya; 52 hafta metni değişti → sesler bayat | `audio_cache/` sayımı | CUR-10 |
| BUL-13 | "+" → "plus" artığı sanılandan çok yaygın: **1.866 satır / 94 hafta** (geniş kalıp; çekirdek `" plus the "` 620). "Bitti" denilen bloklarda bile var (W89 81, W59 69, W147 67…) | `grep " plus (the )?(subjunctive|…)"` | CUR-07, DEC-13 |

---

## 2. Sıradaki işler (bu sırayla)

> **Müfredat durumu (2026-12-19)** Öğretmen eleştirisi ve READ-01 ikinci okuma turu 156. haftaya kadar tamamlandı. Son dört blok çalışma ağacında. Son kontroller ve READ-02 kararları §3.2'de kayıtlı.

Müfredatın ikinci okuma kapanışı §3.2'de. **AUD-01** tarayıcıda tempo/yavaş mod onayı olarak açık.

---

## 3. İş kalemleri

### 3.1 Müfredat — öğretmen eleştirisi düzeltmeleri (CUR)

Kaynak: `CRITIQUE_FIX_PROGRESS.md` (silindi; içeriği burada), `curriculum_weeks_critique.md`, `.artifacts/critique_fix/FIX_POLICY.md`.
Yöntem: alt ajan yok; 4 haftalık blok; her bulgu dosyada doğrulanır; katılınan düzeltilir;
doğrulayıcı 0 hata; blok sonunda kısa rapor.

**Blok kabul ölçütü (her blok için aynı):**
1. `python .artifacts/critique_fix/blockcheck.py İLK SON` → TR NOTE dili, başlık dili (W49+ Fransızca),
   tekrar günü ilk 2 `recall: true`, sınav PO'su "READ" değil "task", PE model sözcük sayısı makul.
2. `python tools/validate_curriculum.py curriculum/weeks/Week_XX.md …` → **0 hata**; uyarı yalnız
   §7'deki kabul edilmiş sapma ise geçer.
3. **Artık taraması:** o bloğun dosyalarında ` plus (the )?(subjunctive|infinitive|indicative|participle|conditional|noun|verb|adjective|past|present|imperfect|future|passive|-ant|agent|receptive)` kalıbı **0** olmalı; gerçek *plus* kullanımları beyaz listede (CUR-07).
4. **Eleştirinin ilgili dilimi** (§6/§7/§11) okunur; her bulgu dosyada doğrulanır; katılınmayan
   "REJECTED" gerekçesiyle yazılır.
5. Diff yalnız o bloğun hafta dosyalarına dokunur.
6. Blok raporu: `FIXED / REJECTED / DEFERRED` + son doğrulayıcı satırı (≤70 satır).
7. Commit: `curriculum: apply the teacher critique to <aşama> (blocks N-M)`.

**Düzeltme kuralları ve yardımcı betikler (eski `CRITIQUE_FIX_PROGRESS.md`'den):**
- Düzeltilecekler: Fransızca/kural hatası, ❌/✅, cevap anahtarı, sınav PO'su (**2 parça**;
  `audio` = sınav görevlisinin sözü, `answer` = model, `rubric`), PE bandı = bloğun çalıştığı
  band, model yanıt bandın içinde, resmî görevlerde `register`.
- Ödev bandı geriliyorsa (B1'de 70–90'a düşüş) modeli kırpmak yerine **bandı yükselt**:
  `python .artifacts/critique_fix/setband.py HAFTA GÜN MIN MAX`.
- PO maddeleri için `.artifacts/critique_fix/po.py` (`item`, `replace_po`, `sub`): tırnak
  hatalarını önler. **Dikkat:** `replace_po` id'nin **ilk** geçtiği satırı değiştirir; yeni madde
  eklerken id çakışmasın.
- Altyapı commit'i `7b3698a`: çerçeve v3.1, doğrulayıcı kontrolleri, PO puanlama referansı.

**Eleştiri dilimi eşlemesi (blok → `curriculum_weeks_critique.md` §6 başlığı):**

| Blok | Hafta | §6 dilimi |
|---|---|---|
| 24 | 93–96 | Hafta 85–96 (sonu) |
| 25–26 | 97–104 | Hafta 97–108 |
| 27 | 105–108 | Hafta 97–108 (sonu) |
| 28–29 | 109–116 | Hafta 109–120 |
| 30 | 117–120 | Hafta 109–120 (sonu) |
| 31–33 | 121–132 | Hafta 121–132 |
| 34–36 | 133–144 | Hafta 133–144 |
| 37–39 | 145–156 | Hafta 145–156 |

| ID | İş | Durum | Öncelik | Kabul / kanıt |
|---|---|---|---|---|
| **CUR-01** | Blok 24–29 (W93–116) doğrulanmış say: 24 hafta çalışma ağacında değişmiş, rapor ve commit yok. Blok blok `blockcheck` + validator + eleştiri dilimi karşılaştırması yap; eksik bulguyu düzelt; her 4 haftayı ayrı commit et. | `[x]` | P0 | 6 blok raporu + 6 commit + her blokta 0 hata · **Kanıt:** bloklar 24–29: `bc978a0`, `342f25d`, `cc20b3b`; her blok validator 0/0 (2026-10-30) |
| **CUR-02** | Blok 30 (W117–120): W119 hiç değişmemiş → eleştiri dilimini uygula; W117/118/120'yi doğrula. | `[x]` | P0 | W119 diff'i + 0 hata + rapor · **Kanıt:** `6d0bc15` (blok 30–32 tek commit); W119 dahil 0/0 |
| **CUR-03** | Blok 31–32 (W121–128): **hiç başlanmamış**. 8 haftayı sıfırdan işle. Bu blokta 4 voice uyarısı (D612–614, D618) ve D640 PO uyarısı var → önce onları düzelt. | `[x]` | P0 | 8 hafta diff + validator 0 hata; kalan uyarı yalnız kabul edilmiş sözcük bandı ise geçer · **Kanıt:** `6d0bc15`: D620/D640 PO iki parçalı göreve çevrildi, Emre voice m (10 satır), bantlar; 0/0 |
| **CUR-04** | Blok 33–36 (W129–144): 16 hafta değişmiş; doğrula + **D692 ❌ işareti** düzelt. **D713 futur kuralı** (CUR-08) bu blokta. | `[x]` | P0 | 4 blok raporu + 0 hata · **Kanıt:** `839f2b2`: D692 ❌→⚠️; 0/0 |
| **CUR-05** | Blok 37 (W145–148): W145–147 değişmemiş, W148 değişmiş → eksik 3 haftayı uygula, W148'i doğrula. | `[x]` | P0 | 4 hafta diff + rapor · **Kanıt:** `2296abe` (blok 37–39 tek commit); 0/0 |
| **CUR-06** | Blok 38–39 (W149–156): 8 hafta değişmiş; doğrula. Gün 771–778'de 5 HOMEWORK bandı uyarısı var → bant mı model mi yanlış, karar ver (FIX_POLICY §2.7). | `[x]` | P1 | 2 blok raporu + 0 hata · **Kanıt:** `2296abe`: 771–778 bantları modele göre yükseltildi (140–180); 0/0 |
| **CUR-07** | **"+" → "plus" artığı (ölçüldü: geniş kalıp **1.866 satır / 94 hafta**; çekirdek `" plus the "` 620):** bir betik formüllerdeki "+"yı "plus" yapmış — "pour que and afin que plus the subjunctive", "de plus un nom", "*après avoir* plus infinitive", "le seul qui plus the subjunctive sache". En çok: `subjunctive` 268, `infinitive` 50, `indicative` 48. Blok 1–23'te yalnız W55/W90/W91 **kısmen** düzeltildi; W90'da bile hem "de + thing" hem "de plus thing" duruyor. Görev (DEC-13 kararı, 2026-10-22): İngilizce sembol kelimeleri sembole döner (*plus* → `+`, *minus* → `-`, *equals* → `=`, *arrow* → `→`). Ajan **her satırı bağlamıyla okur**: Fransızca *plus* (*de plus / en plus / ne…plus / plus que / plus-que-parfait*) ve sembole çevrilince anlamı bozulan gerçek İngilizce kullanım ("plus one mini task") **olduğu gibi kalır**. Kör `sed` yok; betik yalnız aday satırları listeler, karar ajanındır. Satır başına düşen `+ ` / `- ` Markdown listesi olarak işlenir; bu durumda cümle yeniden kurulur. `plus_x` + ekran ön işlemi **seçilmedi** (DEC-13): sembol bir satırda sorun çıkarırsa o satırda İngilizce cümle yeniden kurulur ("takes the subjunctive"). *minus/equals/arrow* sayıları (23/4/5) ham sayımdır; artık oldukları doğrulanmadı. | `[x]` | P0 | geniş kalıp grep'i 0 (veya beyaz listedeki gerçek *plus* satırları listelenmiş); her blokta diff gözden geçirilmiş; validator 0 hata · **Kanıt:** `bc978a0`…`727fa76` (+ `3f3c816`, `3a742ae`, `2b6ff9d` geri alma); geniş kalıp Fransızca metin dışında **0**; betikler `.artifacts/critique_fix/plusfix.py` + `plusfix2.py` |
| **CUR-08** | **D713 futur kuralı — doğrulama:** W143'te kural **zaten doğru biçime çevrilmiş** (dès que/tant que/une fois que/quand + futur; yasak yalnız *si*); `ai_role` de düzeltilmiş. W137:1312 (« quand il aura fini ») ve W139:50 aynı kuralı zaten kullanıyor. Görev: (1) W143 düzeltmesini blok 33–36 commit'ine dahil et; (2) korpusta yanlış iddiayı tara (`no future after dès que/quand/tant que/une fois que`, `gelecek zaman kullanılmaz`); (3) TR NOTE'larda aynı ifade var mı bak. | `[x]` | P0 | grep temiz; W143/W137/W139 tutarlı; düzeltme commit'te · **Kanıt:** W143 D713 tablosu doğru (dès que/tant que/une fois que + futur, yasak yalnız *si*); korpus grep'i temiz; `839f2b2` |
| **CUR-09** | **Kapanış:** tam `pytest -q` (≥503 passed / 4 skipped), tüm korpus doğrulayıcı **0 hata**, `curriculum_weeks_critique.md` sonuna "uygulanan düzeltmeler / reddedilenler / ertelenenler" eki. | `[x]` | P0 | pytest + validator çıktısı + ek bölümü · **Durum 2026-10-30:** pytest 503 passed/4 skipped, validator 156 dosya 0/0; eleştiri dosyasına §13 eki yazıldı (dosya izlenmiyor, commit edilmedi; DEC-08) |
| **CUR-10** | **Ses önb-retimi:** Fransızca metinler değişti; sesler bayat. `python tools/prerender_audio.py curriculum/weeks/Week_NN.md` (değişen haftalar; normal + yavaş). | `[×]` | P1 | değişen haftaların klipleri önbellekte; `--dry-run` ile sayım · **Karar 2026-10-30 (kullanıcı):** gerekmiyor; TTS anlık üretiyor ve önbelleğe yazıyor, gecikme hissedilmiyor. Değişen metin yeni hash alır, eski ses çalınmaz |
| **CUR-11** | ~~Eleştiri turu bittiğinde `CRITIQUE_FIX_PROGRESS.md` durum tablosunu tek satırla kapat.~~ Geçersiz: dosya 2026-10-22'de silindi, içeriği bu dokümana taşındı. | `[×]` | — | dosya yok; durum yalnız §1.3 |
| **CUR-12** | Selim'in ad ve yaş tutarlılığı (D080, D360, W125). | `[x]` | P2 | D080 ve W125'te Yılmaz, D360'ta 22 yaş ve lojistik stajı. W43'teki M. Kaya ayrı kişi. A1.1 çeviri maddesinin kimliği `nom_selim` oldu. |
| **CUR-13** | **Kanon çelişkileri (READ-01 blok 9–11 bulguları, karar bekliyor):** (a) kız kardeş: W4'te Paris'te okul çağında, W35'te Bordeaux'da evli ve iki çocuklu, D173'te iki yeğen + bir yeğen kız; (b) Selim'in işi: W42 tam zamanlı çalışan (« depuis un an », ofis), D207 İstanbul'da 2 yıl otel işi — öğrenci kanonuyla gergin; (c) Léa ile Selim aynı evde mi (D216/D218 ima ediyor, D207/D217 çelişiyor); (d) en iyi arkadaş: D171 Mehmet, D173 kuzen. | `[×]` | — | **Karar 2026-12-06 (kullanıcı):** senaryo tutarlılığı önemsiz — "roman yazmıyoruz, Fransızca öğreniyoruz". Büyük süpürme yapılmaz; yalnız aynı gün/diyalog içinde anlamı bozan çelişki (soru–cevap uyuşmazlığı gibi) düzeltilir. CUR-12 (b) W72 profili de bu kapsamda |

> **Blok 33–39 notu (kaynaktan):** "ajan kısmen çalıştı; **D713 futur kuralı kontrol edilecek**."
> Bu yüzden CUR-08, CUR-04'ten önce veya onunla birlikte yapılmalı.
>
> **Sıra uyarısı (CUR-07):** artık süpürmesi 94 haftaya dokunur. Blok commit'leri (CUR-01…06)
> bitmeden çalıştırılırsa 52 haftalık mevcut değişiklikle iç içe girer ve blok blok commit
> imkânsızlaşır. Sıra: **bloklar → artık süpürmesi (ayrı commit'ler) → CUR-09 kapanış.**

### 3.2 Müfredat — satır satır ikinci okuma (READ) · Faz 6.1

Kaynak: `IS_PLANI.md` §Faz 6.1; eski `CRITIQUE_FIX_PROGRESS.md` "Blok 1 ikinci okuma" (silindi; içeriği aşağıda).

**Neden:** Eleştiri düzeltmeleri yalnız kuzenin eleştirisindeki bulguları uyguladı, haftaları satır
satır okumadı. Blok 1'in ikinci okuması (`a625814`) eleştiride **olmayan** gerçek hatalar buldu:
iki kadın için *contents*, *liaison* sanılan elision, yanlış TR NOTE (*drôle*), öğretilmeden sınavda
ölçülen yer edatları, Lyon gişesinde Lyon'a bilet, karakter/fiyat çelişkileri.

| ID | İş | Durum | Öncelik | Kabul / kanıt |
|---|---|---|---|---|
| **READ-01** | Hafta **5–156** (blok 2–39) satır satır okunur: 4 haftalık bloklar, alt ajan yok, blok başına kısa rapor. Blok 1 (W1–4) bitti. | `[x]` | P1 (CUR bitince) | Blok raporları, biçim doğrulaması ve ders yükleyici kontrolü · **İlerleme:** blok 2 `46e8617` (W5–8), blok 3 `2416af3` (W9–12), blok 4 `ca71c0d` (W13–16), blok 5 `d2df72b` (W17–20: 46 düzeltme + kimlik kanonu 22 yaş · 2004 · étudiant), blok 6 `78b91eb` (W21–24: 57), blok 7 `ccf9b13` (W25–28: 58), blok 8 `1104d28` (W29–32: 43), blok 9 `fa74837` (W33–36: 151), blok 10 `57fdb9b` (W37–40: 67), blok 11 `0534469` (W41–44: 97), blok 12 `4f7d7a2` (W45–48: 65), blok 13 `be00bba` (W49–52: 123), blok 14 `d2d795b` (W53–56), blok 15 `ceeff67` (W57–60), blok 16 `0bbefc6` (W61–64), blok 17 `2b2f0df` (W65–68: 142), blok 18 `dae959e` (W69–72), blok 19 `013b309` (W73–76), blok 20 `86e08ec` (W77–80), blok 21 `bdd45e4` (W81–84), blok 22 `fc134ed` (W85–88), blok 23 `2bdb65f` (W89–92), blok 24 `0421943` (W93–96), blok 25 `7ac3c2e` (W97–100), blok 26 `692a204` (W101–104), blok 27 `07ef877` (W105–108), blok 28 `4e4029e` (W109–112), blok 29 `84da3d8` (W113–116), blok 30 `59af146` (W117–120), blok 31 `c564aae` (W121–124), blok 32 `7896e75` (W125–128), blok 33 `b616e1a` (W129–132), blok 34 `a858607` (W133–136), blok 35 `9720c06` (W137–140), blok 36–39 (W141–156, çalışma ağacında). Türetilmiş kanon (blok 6): Selim Lyon'a **3 septembre 2023'te, 19 yaşında** geldi; evli değil. Blok notları ve READ-02 adayları: `.artifacts/critique_fix/read_bNN.md`; okuma aracı `readview.py HAFTA [GÜN]` |
| **READ-02** | Blok 1'de **ertelenen** bulgular: sözcüğün sözlükten önce kullanılması (enchanté, aussi, très, frère, gün adları…), *étudier*'in sözlükte olmaması, Gün 20'de yeni sözcük, günde birden çok yapı, *c'est / il est* ayrımının üç kez işlenmesi, iki aynı blok özeti, ödev modellerinde öğretilmemiş sözcükler. Karar: düzeltilecek / kapsam dışı. | `[x]` | P2 | her madde için karar + gerekçe (READ-01 raporlarında) |
| **READ-03** | **Kapanış:** çevrimdışı tam pytest, korpus doğrulayıcı ve tüm derslerin yükleyici kontrolü. Ses üretimi CUR-10 kararı gereği istek üzerine. | `[x]` | P1 | Validator 156/0/0. Yükleyici 780 gün, 3.900 etkin sözcük ve 39 blok sınavı. Sekiz seviye için 24 kâğıt üretildi. Geçici veritabanıyla çevrimdışı `pytest tests -q`: 501 geçti, 6 atlandı. |

**Blok 29 (W113–116, D561–580)**

- Karşıtlık ve gerekçe derslerinde *or* sonrasındaki virgül, *par contre*'un yazıdaki kullanımı, *d'autant moins que* ile gerekçe kurma ve *pour autant que* örnekleri düzeltildi. [OQLF, or ile virgül](https://vitrinelinguistique.oqlf.gouv.qc.ca/23451/la-ponctuation/virgule/la-virgule-avec-la-conjonction-or) · [OQLF, par contre](https://vitrinelinguistique.oqlf.gouv.qc.ca/24258/la-grammaire/ladverbe/ladverbe-par-contre) · [Académie française, autant](https://www.dictionnaire-academie.fr/article/A9A3201)
- *Voire* ile vurgunun, *de sorte que* ile gerçekleşen sonucun ve *tout compte fait* ile değerlendirme sonrası varılan kararın nasıl ifade edildiği netleştirildi. Alıştırma anahtarları açıklamalarla uyumlu hâle getirildi. [Larousse, voire](https://www.larousse.fr/dictionnaires/francais/voire/82394) · [OQLF, de sorte que ile kip seçimi](https://vitrinelinguistique.oqlf.gouv.qc.ca/24238/la-grammaire/le-verbe/modes/subjonctif/subjonctif-ou-indicatif-apres-les-subordonnants-composes) · [Académie française, tout](https://www.dictionnaire-academie.fr/article/A9T1677)
- D577 sıralama sorusuna eksik iki sözcük eklendi. D580 okuma sorusunda cevabı veren açıklama yerine metin alıntısı gösteriliyor. Yazma görevi blok boyunca çalışılmış bağlaçları ölçüyor. Model yanıt 144 kelime. D580'in beş aktif ifadesi D579 tablosunda tekrar ediliyor.
- Korpus doğrulayıcısı 156 dosyada 0 hata ve 0 uyarı verdi. D561–D580, 100 sıralı aktif sözcük kimliği ve dört bölümde 13 sorulu, 100 puanlık sınav yükleyicide doğrulandı.

**Blok 30 (W117–120, D581–600)**

- *Allègement* ve *allégement* yazımları kabul ediliyor. Ölçüm değerinden önce *un pic à* ve *un pic de* kullanımları örneklendi. Üç boşluk doldurma maddesi tek cevap alanına uyarlandı. Rapor sınavında okuma sorusunun kapsamı ve model raporun iş takvimi netleştirildi. [Larousse, allégement ve allègement](https://www.larousse.fr/dictionnaires/francais/all%C3%A9gement/2333)

**Blok 31 (W121–124, D601–620)**

- Tez, karşı sav ve sonuç açıklamaları düzeltildi. 45 dakikalık alıştırma süresi, resmî DELF B2 yazma süresi ile karışmayacak şekilde belirtildi. Resmî süre bir saat, alt sınır 250 kelime. D620 yazma modeli 258 kelime. [France Éducation international, DELF B2 tout public](https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-b2)

**Blok 32 (W125–128, D621–640)**

- *Ci-joint* uyumu, gönderim ve teslim kanıtı, ihtar, cayma ve gizli ayıp örnekleri düzeltildi. D640 yazma modelinde telefonla verilen iade sözü ile talep edilen yazılı teyit birbiriyle uyumlu. Model yanıt 226 kelime. [OQLF, ci-joint uyumu](https://vitrinelinguistique.oqlf.gouv.qc.ca/21484/la-grammaire/le-verbe/accord-du-participe-passe/sans-auxiliaire/emploi-de-ci-joint-ci-inclus-et-ci-annexe-comme-adjectifs-et-adverbes) · [Légifrance, Code civil 1344](https://www.legifrance.gouv.fr/codes/id/LEGISCTA000032035269/) · [Service Public, cayma hakkı](https://www.service-public.gouv.fr/particuliers/vosdroits/F10485) · [Service Public, gizli ayıp](https://www.service-public.gouv.fr/particuliers/vosdroits/F11007)

D581–D640 ve 300 sıralı aktif kelime kimliği yükleyicide doğrulandı. D600, D620 ve D640 sınavlarının her biri dört bölüm, 13 soru ve 100 puan içeriyor. Korpus doğrulayıcısı 156 dosyada 0 hata ve 0 uyarı verdi.

**Blok 33 (W129–132, D641–660)**

- Dolaylı anlatımda zaman kayması, *suggérer* kullanımı ve kaynak belirtme örnekleri düzeltildi. D660 sentez sorusunda iki kurgusal kaynak öğrenciye gösteriliyor. Model yanıt 221 kelime ve yalnızca verilen bilgilere dayanıyor. DALF C1 esinli görev 200–240 kelime istiyor. [OQLF, conditionnel ve dolaylı anlatım](https://vitrinelinguistique.oqlf.gouv.qc.ca/24138/la-grammaire/le-verbe/temps-grammaticaux/conditionnel/valeur-temporelle-du-conditionnel) · [France Éducation international, DALF C1 sentez yönergesi](https://www.france-education-international.fr/document/dalf-c1-peexercice-1-con#page=1)

**Blok 34 (W133–136, D661–680)**

- Radyo ve belgesel alıştırmalarında tek cevap alanı, sayı yazımları ve dinlemede hangi bilgilerin isteneceği düzeltildi. Akreditasyon ile görüntüyü yayımlama izni açıklandı. D680, ekran okuyucunun işlevini yayın altyazısından ayırıyor. Yazma modeli 232 kelime. [Service Public, droit à l'image](https://www.service-public.gouv.fr/particuliers/vosdroits/F32103)

**Blok 35 (W137–140, D681–700)**

- *Ne explétif* ile gerçek olumsuzluk arasındaki ayrım, edebî zamanların tanınması ve güncel karşılıklarıyla ilgili kurallar ve cevap anahtarları düzeltildi. D700'ün 212 kelimelik model yorumu metinde bulunmayan tarih ve görsel ayrıntıları çıkardı. [OQLF, ne explétif](https://vitrinelinguistique.oqlf.gouv.qc.ca/22467/la-syntaxe/la-negation-et-la-restriction/constructions-avec-un-ne-expletif) · [Académie française, imparfait du subjonctif](https://www.academie-francaise.fr/limparfait-du-subjonctif)

D641–D700 ve 300 sıralı aktif kelime kimliği yükleyicide doğrulandı. D660, D680 ve D700 sınavlarının her biri dört bölüm, 13 soru ve 100 puan içeriyor.

**Blok 36 (W141–144, D701–720)**

- *Postuler* ve *concerter* fiillerinin kullanımı, işe alım örnekleri, elektronik posta teslim ve okuma bildirimleri, ilgi zamirlerinin işlevleri ve alıştırma anahtarları düzeltildi. [Larousse, postuler](https://www.larousse.fr/dictionnaires/college/postuler/31789) · [Larousse, concerter](https://www.larousse.fr/dictionnaires/college/concerter/8850) · [Microsoft, teslim ve okuma bildirimleri](https://support.microsoft.com/fr-fr/outlook/add-and-request-read-receipts-and-delivery-notifications-in-outlook)
- Deneme süresi, eşitlik endeksi, mesleki gelişim görüşmesi ve işsizlik ödeneği açıklamaları güncellendi. D713'te ilk hak ediş günü 22 Mayıs, banka ödemesi ise aylık bildirimin ardından. [Service Public, deneme süresi](https://www.service-public.gouv.fr/particuliers/vosdroits/F1643) · [Çalışma Bakanlığı, eşitlik endeksi](https://travail-emploi.gouv.fr/index-de-legalite-professionnelle-calcul-et-questionsreponses) · [Service Public, mesleki gelişim görüşmesi](https://www.service-public.gouv.fr/particuliers/vosdroits/F32040) · [France Travail, ARE](https://www.francetravail.fr/candidat/mes-droits-aux-aides-et-allocati/lessentiel-a-savoir-sur-lallocat/ARE-7-Questions.html)
- D719'da yatırımın geri ödeme süresi ve projenin sürdürülebilirliği tutarlı biçimde ayrıldı. D720 yazma görevi için ihale bilgileri soru ekranına eklendi. 215 kelimelik model, dosyadaki gizlilik ve takip denetimi şartlarını karşılıyor. Sınavın beş etkin terimi D719'da açıklanıyor.
- `tools/validate_curriculum.py` 156 dosyada 0 hata ve 0 uyarı verdi. D701–D720, 100 sıralı etkin kelime kimliği, sıralama anahtarları ve 13 sorulu, 100 puanlık sınav yükleyicide doğrulandı. `pytest tests/test_curriculum_service.py tests/test_answer_check.py` ile 39 test geçti. Geçici veritabanında çevrimdışı `pytest tests -q` koşusu 501 geçti, 6 atlandı. Devam blokları aşağıda.

**Blok 37 (W145–148, D721–740)**

- İklim alıştırmalarındaki sayılar kurgusal veri olarak belirtildi. Geri dönüşüm ve karbon nötrlüğü, sağlık sistemi, tıbbi dosyaya erişim, konut ve ayrımcılıkla ilgili açıklamalar gözden geçirildi. Valtone örneğinde çekilme tarihi 2015, fonun kuruluşu 2017 olarak hizalandı. [Ekolojik Geçiş Bakanlığı, karbon nötrlüğü beyanı](https://www.ecologie.gouv.fr/presse/energie-climat-ce-qui-change-1er-janvier-2023) · [Ameli, parcours de soins](https://www.ameli.fr/assure/remboursements/etre-bien-rembourse/medecin-traitant-parcours-soins-coordonnes) · [Service Public, tıbbi dosya](https://www.service-public.gouv.fr/particuliers/vosdroits/F12210)
- *Se voir + infinitif*, hipotez ve atıf açıklamaları ile hatalı sıralama dizileri düzeltildi. D740'ın yazma sorusunda üç kurgusal kaynak verisi gösteriliyor. Model 207 kelime ve istenen sonuç bağlacıyla bitiyor.

**Blok 38 (W149–152, D741–760)**

- OIF'nin 2026 tahmini ve Académie française sözlüğünün dokuzuncu baskısının tamamlanma tarihi güncellendi. Dolaylı anlatım, *il semble que*, geçmiş mastar ve karşılaştırma kalıpları düzeltildi. D760'ın 209 kelimelik model metni iki örnek, iki failli edilgen ve ihtiyat bildiren bir conditionnel içeriyor. [OIF, 2026 raporu](https://www.francophonie.org/lancement-du-rapport-la-langue-francaise-dans-le-monde-2026-8426) · [Académie française, dokuzuncu baskı](https://www.academie-francaise.fr/sites/academie-francaise.fr/files/dossier_de_presse_9e.pdf#page=2) · [OQLF, il semble que](https://vitrinelinguistique.oqlf.gouv.qc.ca/21695/la-syntaxe/le-sujet-dans-la-phrase/emplois-du-verbe-sembler-a-la-forme-impersonnelle)

**Blok 39 (W153–156, D761–780)**

- Zaman göstergeleri, *si* kalıpları, subjonctif ve dolaylı anlatımdaki aşırı kesin kurallar düzeltildi. Sınav stratejisindeki sabit puan kaybı iddiaları çıkarıldı. D780'de salon, gün ve yoklama bilgileri hizalandı. Yazma maddesinin kaynak özeti ekranda gösteriliyor. 270 kelimelik model, gerekçeleri bu özete dayanan resmî bir mektup. [France Éducation international, DELF B2](https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-b2)

**READ-02 kararları**

- Tanışma ve günlük konuşma kalıplarında sözlükten önce bağlam içinde karşılaşılan sözcükler korundu. *Étudier*, ilk kullanıldığı D006'nın alıcı sözlüğüne eklendi.
- D020'nin beş etkin sözcüğü, sınavdan önce D019'da anlamlarıyla gösteriliyor. D020'de yinelenen tablo yerine kısa bir hatırlama çalışması var.
- Bir günde birden fazla yapı, *c'est / il est* tekrarları ve ödev modellerinde etkin liste dışındaki sözcükler için yeni bir kapsam değişikliği yapılmadı. Yoğunluk ve yeniden sıralama STR başlığında izleniyor. Anlaşılabilir bağlam içindeki alıcı sözcükler öğretim malzemesinde kullanılabilir.
- CUR-12 kapsamında D080 ve W125'te Selim'in soyadı Yılmaz oldu. D360 modelinde 22 yaşındaki öğrenci, lojistik deneyimini staj üzerinden anlatıyor. W43'teki M. Kaya ayrı bir kişi. A1.1 çeviri maddesinin teknik kimliği `nom_selim` olarak güncellendi. Sekiz seviye için ilk üç denemede toplam 24 kâğıt üretildi.

**Her blokta bakılacak beş şey (değişmez kontrol listesi):**
1. **Fransızca:** uyum, cinsiyet, elision/liaison, büyük harf, çeviri, kural ifadeleri, TR NOTE doğruluğu.
2. **Öğretilmeden kullanılan/ölçülen:** sözcük sözlüğe girmeden kullanılıyor mu; quiz/sınav
   öğretilmemiş yapıyı ölçüyor mu; düzey üstü madde var mı.
3. **Sahne ve karakter tutarlılığı:** kim nerede, fiyat/saat sınav bölümleri arasında tutuyor mu,
   sahne diyalogla uyuşuyor mu.
4. **Cevap anahtarı ve öz-kontrol soruları** öğretilen kuralla çelişiyor mu.
5. **Tasarım ve yoğunluk** (günde birden çok yeni yapı, tekrarlanan özetler): **kaydedilir, düzeltilmez**
   (STR-01/02/09 kapsamı).

**Sıra kuralı:** Faz 6.1 açıkça "önce mevcut iş biter (blok 24–39), sonra ikinci okuma" diyor.
Bu yüzden READ-01, CUR-09 bitmeden başlamaz — blok 2'den başlanacaksa bile önce CUR kapanmalı.

### 3.3 Müfredat — yapısal backlog: öğretmen eleştirisi §9 (STR)

Kaynak: `curriculum_weeks_critique.md` §9 (14 maddelik eylem planı) + §10 (sağlık panosu).
`CRITIQUE_FIX_PROGRESS.md` bunları **"bilerek ertelenenler"** olarak listeliyor: içerik yeniden
yazımı gerektirdikleri için eleştiri turu kapsamı dışında bırakıldı. Hepsi **dalga 2**'dir:
ikinci okuma (READ) bitmeden başlamaz.

| ID | Eleştiri maddesi | Durum | Öncelik | Not / kabul |
|---|---|---|---|---|
| **STR-01** | Günlük bütçeyi 40 dk ilan et **veya** alıştırmayı 8'e, quiz'i 6'ya indir (585 gün) | `[~]` | P2 | Çerçeve v3.1 gün süresini "~40–45 dk" yazdı; kalan: madde sayısını bütçeye uydurma kararı |
| **STR-02** | A1'de (W1–20) gün konusunu tek yapıya indir (75 gün) | `[>]` | P3 | Yeniden sıralama; SRS ID'lerine dokunmadan |
| **STR-03** | ❌/✅ lint + `voice` tutarlılık + YAML 1.2 yükleme | `[~]` | P1 | ❌ / voice / boolean uyarıları **doğrulayıcıda var** (`7b3698a`); YAML 1.2 yükleyici yok (`yaml.safe_load` = 1.1) |
| **STR-04** | Tekrar günlerinden yeni sözcükleri çıkar / 2'ye indir (156 gün) | `[>]` | P3 | SRS/kelime dağıtımı kararı ile birlikte |
| **STR-05** | Blok sonu "geri getirme listesi" (20–30 sözcük) tanımla ve metne zorunlu kıl (39 blok) | `[>]` | P3 | B2'de %26 görünmeme oranını düşürür |
| **STR-06** | Deneme günlerini gerçek süreyle ayır; şemaya `duration_min`, `min_words`, `max_words` ekle (39 sınav) | `[>]` | P2 | Çerçeve v3.1 DELF sürelerini yazdı; kalan: şema alanları + blok 24–39'da çelişki taraması |
| **STR-07** | PE'yi iki göreve, PO'yu monolog + etkileşime böl; `speak_read` yalnız A1'de kalsın (39 sınav) | `[>]` | P2 | 975 puanlık sesli okuma payı kalkar |
| **STR-08** | Quiz'e haftada bir sözlü madde; ödev döngüsüne 5'te 1 konuşma (156 hafta) | `[>]` | P3 | Uygulama tarafında yeni madde tipi gerekir |
| **STR-09** | B1–B2 diyaloglarını 10 satıra indir; açıklamayı *What & why*'ye taşı (~300 gün) | `[>]` | P3 | En pahalı madde; B1–B2 kalitesini belirler |
| **STR-10** | Meta veriyi tek kaynağa bağla: seviye, sınav adı, `status`, başlık dili, TR NOTE dili (156 dosya) | `[>]` | P2 | Otomatik kontrollerin güvenilirliği |
| **STR-11** | `recycles` etiket sözlüğünü normalize et; eşleşmeyenleri uyarı yap (887 etiket) | `[>]` | P3 | Zayıflık takibi + sarmal denetimi |
| **STR-12** | Cinsiyet ve artikel için ayrı TR NOTE serisi (en az 30 hafta) | `[>]` | P3 | Türkçe konuşanın 1 numaralı hatası |
| **STR-13** | **Cevap anahtarı ve rubrik denetimi:** her maddeyi ikinci okuma, 3 ölçütlü rubrik, model yanıt sözcük sayımı (5.555 quiz + 39 sınav) | `[>]` | P2 | İkinci okumanın (READ) bir parçası olarak yapılabilir |
| **STR-14** | **Kural denetimi:** her gramer iddiasını bağımsız listeyle doğrula ("asla/always/her zaman" diyenler önce); `ai_role` metinleri de listede (585 gün) | `[>]` | P2 | D713 tipi hataların sistematik önlemi |
| **STR-15** | **Sağlık panosu:** eleştiri §10'daki 8 göstergeyi CI eşiğine bağla (gün başına görev ≤18, 8+ satır diyalog ≤%10, A1'de ≥3 yapı = 0, tekrar günü yeni sözcük 0–2, 8 haftada görünmeyen sözcük ≤%10, eşleşmeyen `recycles` ≤10, haftada 1 sözlü quiz maddesi, `❌ … is correct` = 0) | `[ ]` | P2 | Betik + eşik + rapor; `.artifacts/summary_build/` çıkarıcısı temel alınır |

### 3.4 Ses hattı — TTS / STT (AUD)

Kaynak: `IS_PLANI.md` §1.1, §3.2.1, §3.2.2, §3.3.1; `HANDOFF.md` §"Remaining work" ve son bölüm.

| ID | İş | Durum | Öncelik | Kabul / kanıt |
|---|---|---|---|---|
| **AUD-01** | **Kullanıcı doğrulaması:** tarayıcıda `#day=51`; başlıkta `build <n>` damgası, durum satırı ("Normal playback" / "🐢 Slow playback (0.75×)"), 🔊 ve 🐢 butonları. | `[!]` | P0 | kullanıcı "tamam" diyor (bu madde kullanıcıya bağlı, ajan kapatamaz) |
| **AUD-02** | Hâlâ satır arası fark duyulursa: `TTS_TEMPO_MIN_FACTOR/MAX_FACTOR` 0.80–1.35 **veya** `TTS_TEMPO_TARGET=14` (tek env satırı, kod yok). | `[ ]` | P1 | yeni ölçüm: satırlar arası harf/sn aralığı daralır |
| **AUD-03** | **Önbellek hijyeni:** yeni `n2-` anahtarları eski kayıtları kullanmaz; `audio_cache/` eski girdileri temizlenebilir; ısıtma `tools/prerender_audio.py`. | `[ ]` | P1 | cache boyutu + isabet süresi ölçümü |
| **AUD-04** | ~~Emre → Jérôme~~ → **Emre → Selim** (kullanıcı kararı 2026-10-30: Fransızca seslendirmede *Emre* 'Emr' gibi yutuluyor; Türk adı kalsın, Selim daha kolay okunuyor). Hafta dosyaları, sınav verisi, çerçeve, testler ve `tools/verify_*.py` güncellendi; *d'Emre / qu'Emre* → *de / que Selim*. `.artifacts/` ve eleştiri/özet dosyaları tarihî kayıt olarak bırakıldı. | `[x]` | — | `b8b97fb`: 126 dosya, 2.457 değişiklik; validator 156/0/0; pytest 503/4 |
| **AUD-05** | **Kyutai iki dilli sınır:** Fransızcaya zorlanamıyor; kısa/belirsiz klipte İngilizceye kayma ölçüldü (14 TTS klibinde 2). Gerçek mikrofon kaydında sorun çıkarsa `WHISPER_ENABLED=true` + `STT_ENGINE=faster-whisper`. | `[>]` | P2 | karar DEC-04b; mikrofonla 20 cümle denemesi |
| **AUD-06** | **Kör dinleme testi** (Faz 2'den kalan `[ ]`): edge Denise/Henri, edge Vivienne/Remy, Pocket anna/charles, Piper. | `[ ]` | P3 | 20 satırlık test + seçim notu |
| **AUD-07** | **Piper'ı emekliye ayır:** `PIPER_ENABLED=false`; motor kodu ve `requirements.txt` satırı kalsın mı? Karar + uygulama. | `[ ]` | P2 | karar DEC-06 |
| **AUD-08** | TTS/STT doküman tutarlılığı: `README.md` ses motorları tablosu, `.env.example`, `IS_PLANI.md` §3.2 özeti aynı varsayılanları söylemeli. | `[ ]` | P2 | üç dosyada aynı varsayılan listesi |

### 3.5 Uygulama güvenliği ve temizlik (APP)

Kaynak: `IS_PLANI.md` §11.3–§11.6 (2026-10-22 denetimi; satır numaraları bugünkü `app.js` ile doğrulandı).

| ID | İş | Durum | Öncelik | Kabul / kanıt |
|---|---|---|---|---|
| **APP-01** | `static/app.js:1090` — konuşma geri bildirimi: `${transcription}` (STT) ve `${feedback}` (LLM) `innerHTML`'e kaçırılmadan giriyor. `textContent` + `createElement`'e çevir. | `[ ]` | P1 | aynı ekran iki yoldan da güvenli; XSS testi geçer |
| **APP-02** | `static/app.js:1185` — ödev sonucu `${result.message}` (LLM `overall_feedback`) → `textContent`. | `[ ]` | P1 | test |
| **APP-03** | `static/app.js:2452–2465` — quiz sonucu `${result.question}`, `${result.studentAnswer}`, `${result.correctAnswer}` → `textContent` (öğrenci girdisi de burada!). | `[ ]` | P1 | test |
| **APP-04** | `static/app.js:1748` — ders başlığı `${lesson.title}` → kaçır veya `textContent`. | `[ ]` | P1 | test |
| **APP-05** | **XSS regresyon testi:** Python statik analiz (sink sayımı + bu dört blokta kaçış zorunluluğu). Node/jsdom gerekmez (mevcut konvansiyon). | `[ ]` | P1 | `tests/test_frontend_xss.py`; kasıtlı payload'larla kırmızı→yeşil |
| **APP-06** | **Ölü modülleri sil** (yalnız doğrulandıktan sonra): `quiz_parser.py`, `answer_validator.py`, `api_helpers.py`, `api_models.py`, `db_exams.py`; `static/ui-enhancements.js` + `templates/index.html:238` include'u (ayrı karar). | `[ ]` | P2 | import taraması temiz; pytest 503+ |
| **APP-07** | **Korunacaklar** (yanlışlıkla silinmemeli): `services/ai_service.py`, `services/audio_service.py`, `services/prompt_manager.py`, `core/prompts.py`, `curriculum_loader.py`, `curriculum_parser.py`. | — | — | silme sonrası `lessons/load` + `lessons/generate` smoke |
| **APP-08** | `tools/session_status.py` kelime özetini düzelt: blok→id formülü (`v{(N-1)*100+1}`), "pilot" ayrımını kaldır, "next free" hesabı (şu an `None`). | `[ ]` | P2 | çıktı: "3900 words (v0001–v3900), next free v3901" |
| **APP-09** | **Repo kökü temizliği:** `pip-build-tracker-*`, `pip-download-*`, `pip-ephem-wheel-cache-*`, `pip-install-*`, `tmptrko8vj2/`, `torchinductor_fikre/`, `__pycache__/`, `.pytest_cache/`, `.pytest_tmp/`. `.gitignore`'a ekle. | `[ ]` | P2 | karar DEC-07 (silme onayı) |
| **APP-10** | `audit_curriculum.py`'nin **34 bilgilendirici kapsam notu** (hata değil; bayat çerçeve beklentileri). | `[ ]` | P3 | not listesi gözden geçirilir, ya çerçeve ya denetim güncellenir |
| **APP-11** | `.clinerules`: "önce `Master_To-do_List.md` §0, sonra `IS_PLANI.md`/`Curriculum_Framework.md`". | `[ ]` | P3 | dosya eklendi (Faz 0'dan kalan opsiyonel) |
| **APP-12** | `Curriculum_Framework.md` faz tablolarının son hâlinin gözden geçirilmesi (HANDOFF "remaining work" #3). | `[ ]` | P3 | tablolar 156 hafta ile tutarlı |

### 3.6 Dağıtım / public hazırlık (DIST)

Kaynak: `IS_PLANI.md` §1 (public repo denetimi), §Faz 0; `README.md`.

| ID | İş | Durum | Öncelik | Kabul / kanıt |
|---|---|---|---|---|
| **DIST-01** | **Ayarlar ekranından anahtar girişi:** `POST /api/settings/api-key` → doğrula + DPAPI ile şifrele + `data/api.key`'e yaz + settings'i tazele; yanıtta yalnız `configured/model`. | `[ ]` | P2 | anahtar hiçbir log/yanıtta görünmez (test) |
| **DIST-02** | **Windows dışı gizli saklama:** DPAPI yok; `keyring` veya ortam değişkeni + doküman. | `[ ]` | P3 | Linux/macOS notu + kod yolu |
| **DIST-03** | **Prod başlatıcı:** `start_server.py` şu an `--reload` + `--host 0.0.0.0`. `--prod` (reload kapalı, `127.0.0.1`) ve `--dev` ayrımı. | `[ ]` | P2 | iki profil; CORS prod'da localhost |
| **DIST-04** | **CPU `requirements` profili:** torch CPU build; `STT_WARMUP=false` notu; GPU'suz kurulum README'de. | `[ ]` | P2 | temiz venv'de kurulum denemesi |
| **DIST-05** | **README düzelt:** boş `## Lisans` başlığı, lisans paragrafının yeri, "varsayılan akış değişmedi" ↔ "Kyutai artık varsayılan" çelişkisi. | `[ ]` | P1 | başlık yapısı doğru; tek doğru varsayılan tablosu |
| **DIST-06** | `TEST_NEW_CURRICULUM.md` yeniden yaz veya arşivle; `French_Tutor_SRS.md` "geçersiz kılındı" notu; `DATABASE_QUICK_REFERENCE.md`'ye eksik 3 tablo. | `[ ]` | P2 | üç doküman bugünkü sistemle uyumlu |
| **DIST-07** | CORS `allow_origins=["*"]` + `allow_credentials=True` (main.py:60–66) ve `0.0.0.0` → prod profili için daralt. | `[ ]` | P2 | DIST-03 ile birlikte |
| **DIST-08** | Git geçmişi secret taraması: `git filter-repo` sonrası DB ve ses kayıtları temizlendi; `api.txt`/`.env` hiç commit'lenmemiş. **Yeniden doğrula** ve sonucu yaz. | `[ ]` | P2 | `git rev-list --objects --all` çıktısında yasak yol yok |

### 3.7 Doküman ve repo hijyeni (DOC)

| ID | İş | Durum | Öncelik | Kabul / kanıt |
|---|---|---|---|---|
| **DOC-01** | Bu dosya tek takip dokümanı: bundan sonra durum yalnız burada. | `[x]` | — | bu dosya |
| **DOC-02** | Eski üç dokümanın **başına tek satır** işaretçi ekle: "Durum takibi: `Master_To-do_List.md`. Bu dosya tarihsel kayıttır." **Kullanıcı izni gerekiyor** (bu görevde hiçbir eski dosya değiştirilmedi). | `[ ]` | P2 | üç dosyada 1 satır; içerik değişmedi |
| **DOC-03** | İzlenmeyen iki dokümanı (`curriculum_weeks_critique.md`, `curriculum_weeks_summary.md`) commit et veya `docs/`'a taşı; `.gitignore` kararı. (`CRITIQUE_FIX_PROGRESS.md` silindi.) | `[x]` | P2 | karar DEC-08 · **2026-10-30:** kullanıcı kararıyla iki dosya **silindi** (eleştiri turu bitti; içeriği commit'lere ve CUR maddelerine işlendi) |
| **DOC-05** | **Müfredat dışında DEC-13:** kod ve dokümanlardaki İngilizce "plus" (~25 yer: docstring'ler, `Curriculum_Framework.md`, `curriculum/_TEMPLATE_WEEK.md`, `curriculum/LEGACY_QA.md`…) → `+`. Anlamı bozulacaksa kelime kalır. Fransızca *plus* (*plus-que-parfait*, *ne…plus*, sınav metinleri) korunur. TTS dosyalarına başka ajan dokunuyorsa sırayı bekle. | `[ ]` | P3 | `grep -rnw plus` çıktısında yalnız Fransızca kullanım + gerekçeli istisnalar; pytest taban çizgisi |
| **DOC-04** | `IS_PLANI.md` §11.6 ve Faz 5.5/6 kutucuklarını gerçek duruma göre güncelle (şu an bilerek dokunulmadı; DOC-02 izniyle birlikte). | `[ ]` | P3 | `[x]`/`[ ]` gerçeği yansıtır |
| **DOC-06** | **§8 kural metinlerindeki iki yanlış ifade** (READ-01 blok 5 bulgusu, kaydedildi/düzeltilmedi): **§8.3** CULTURE'ü blok sonu tekrar günlerinin bölümü gibi listeliyor — oysa `Curriculum_Framework.md:266` onu `optional` sayıyor ve tekrar/sınav günlerinin hiçbirinde yok (ayrıca W11 D54, W14 D67, W14 D69, W19 D94, W20 D98 gibi ders günlerinde de yok); **§8.4** "W1–48 gün başlıkları İngilizce" diyor — gerçekte başlıklar Fransızca (İngilizce yalnız tekrar/sınav günlerinde). | `[ ]` | P3 | §8.3/§8.4 gerçeği yansıtır |

### 3.8 Opsiyonel — Faz 7 (OPT)

| ID | İş | Durum | Öncelik | Not |
|---|---|---|---|---|
| **OPT-01** | Gerçek zamanlı sesli sohbet (§3.4): bas-konuş zinciri yeterli; LLM görevi basit konuşma | `[>]` | P3 | Önce STT gecikmesi kabul edilebilir mi ölçülür |
| **OPT-02** | "Daha fazla açıkla" butonu: aynı konuyu DeepSeek ile başka örneklerle açar (önbellekli, sabit içeriği değiştirmez) | `[>]` | P3 | |
| **OPT-03** | Haftalık dinleme/okuma önerileri (TV5Monde, RFI *Journal en français facile*) | `[>]` | P3 | |
| **OPT-04** | Mobil uyumlu arayüz + LLM çıktısı için güvenli markdown render (`innerHTML` yerine) | `[>]` | P3 | APP-01…05 ile aynı iş |

---

## 4. Kararlar bekleyen (DEC)

Bu tablo, ajanın tek başına veremeyeceği kararları ve **önerilen varsayılanı** taşır. Karar
verilene kadar önerilen varsayılanla ilerlenir; karar gelince satır güncellenir.

| ID | Karar | Seçenekler | Öneri | Etki |
|---|---|---|---|---|
| **DEC-01** | Çalışma ağacındaki **52 haftalık değişiklik** ne olacak? | (a) doğrula + bitir + commit · (b) olduğu gibi commit · (c) geri al, yöntemle yeniden yap | **(a)** — değişiklikler `FIX_POLICY` ile tutarlı (rubrik `register`, ⚠️ sınıflandırması, `"on"` tırnakları); geri almak iş kaybı | CUR-01…06'nın tamamı |
| **DEC-02** | **Eski müfredat** ("eskiden kalan") ne yapılmalı? | (a) `New_Curriculum/` (v1, 52 dosya) sil · `Research/NEW_CURRICULUM_REDESIGNED/` (v2, 23 dosya) salt okunur kaynak olarak koru · eski kod yolunu (`curriculum_parser.py`, `/api/lessons/generate`, `ai_service.py`) DIST öncesi kaldır · (b) v1+v2'yi de sil, kodu hemen kaldır · (c) hepsini olduğu gibi bırak | **(a)** — v1 zaten terk edildi; v2 yeni hafta üretiminde kaynak; kod yolu `/api/lessons/generate` kaldırılmadan silinemez | Repo boyutu, bakım yükü, dağıtım |
| **DEC-03** | Takip dokümanı yönetişimi | (a) eski üç dosya dondurulur, başlarına işaretçi · (b) eski dosyalar silinir · (c) paralel yaşamaya devam | **(a)** — içerik korunur, tek kaynak olur | DOC-02 |
| **DEC-04** | 39 HOMEWORK sözcük bandı uyarısı | (a) bilinen sapma olarak kabul et · (b) hepsini banda çek · (c) yalnız +%25 üstünü düzelt | **(a) + sınırda olan 2 taneyi (gün 611 +%30, 616 +%26) banda çek** | CUR-06, CUR-09 |
| **DEC-04b** | Kyutai'nin İngilizceye kayması | (a) kabul et, mikrofon testinde sorun çıkarsa whisper'a dön · (b) hemen whisper'a dön · (c) hibrit (kısa klipte whisper) | **(a)** | AUD-05 |
| **DEC-05** | Karakterin yeniden adlandırılması | (a) en sonda yap · (b) iptal · (c) şimdi yap | **(c), ad Selim** (2026-10-30): çalışma ağacı temizken yapıldı; Jérôme yerine Türk adı Selim | AUD-04 |
| **DEC-06** | Piper motoru | (a) kodda kalsın, varsayılan kapalı · (b) tamamen sil | **(a)** — ağsız makinede son çare | AUD-07 |
| **DEC-07** | Repo kökündeki pip/torch artıkları | (a) sil + `.gitignore` · (b) bırak | **(a)** | APP-09 |
| **DEC-08** | İzlenmeyen üç inceleme dokümanı | (a) commit et · (b) `docs/`'a taşı · (c) `.gitignore` | **(a)** — proje kaydı; 253 KB eleştiri dosyası kaybolmamalı | DOC-03 · **Karar 2026-10-30: silindi** (kullanıcı) |
| **DEC-09** | Yerleştirme (placement) sınavı | (a) yok (mevcut) · (b) aynı altyapıyla ekle | **(a)** — K10 açık kalır | — |
| **DEC-10** | Sınav süresi/sözcük bandı şemaya girsin mi? | (a) evet (`duration_min` vb., STR-06) · (b) hayır, yalnız metinde | **(a)** — 35/45/60/108 çelişkisi ancak şemayla kapanır | STR-06 |
| **DEC-11** | Dalga 2 (STR-01…15) ne zaman? | (a) READ bitince · (b) hiç · (c) yalnız STR-03/13/14/15 | **(c)** — en yüksek getirili dördü | §3.3 |
| **DEC-12** | Ses önbelleği politikası | (a) istek üzerine + blok bitince ön-üretim · (b) tüm korpusu peşin üret | **(a)** — 12 MB metin ≈ GB'larca ses; cache git dışı | CUR-10, AUD-03 |
| **DEC-13** | "+" → "plus" artığının yerine ne yazılsın? | (a) simge geri: `pour que + subjunctive` · (b) sözcük: "pour que takes the subjunctive" · (c) karışık | **KARAR (kullanıcı, 2026-10-22): (a)**. Aynı kural *minus/equals/arrow* için de geçerli. Anlamı bozulacaksa İngilizce kelime kalır; bağlama ajan karar verir. Müfredatta `_x` **yok**. `plus_x` + ekran ön işlemi değerlendirildi ve reddedildi: her gösterim yoluna (curriculum.js, app.js, sınav ekranı, LLM istemleri, doğrulayıcı) ön işlem gerekir ve kaçak riski taşır; ayrıca ekranda yine "plus" görünür, öğrenci "lequel de plus a plural noun" satırını Fransızca *de plus* (= üstelik) diye okur. `+` kodsuz, taranabilir ve öğrenci için anlamı açık | CUR-07 |

---

## 5. Bilerek ertelenenler (DEF) — "şimdi yapılmayacak"

Kaynak: `CRITIQUE_FIX_PROGRESS.md` "Bilerek ertelenenler" + `FIX_POLICY.md` §3. Bunlar kusur
değil, **kapsam kararıdır**; yeniden açmak için yeni bir gerekçe gerekir.

| ID | Ertelenen iş | Neden |
|---|---|---|
| DEF-01 | Quiz/alıştırma madde sayısını azaltmak | Yapısal; STR-01 |
| DEF-02 | Diyalogları kısaltmak | Yeniden yazım; eleştiri F9 / STR-09 |
| DEF-03 | Tekrar günlerinden yeni sözcükleri kaldırmak | SRS dağıtımı; STR-04 |
| DEF-04 | Okuma metinlerini uzatmak | Planlı değil; format kararı gerekir |
| DEF-05 | Quiz'e sözlü madde eklemek | Uygulama tarafı yeni tip ister; STR-08 |
| DEF-06 | `recycles` normalizasyonu | STR-11 |
| DEF-07 | Konuları günler/haftalar arasında yeniden sıralamak | SRS ID + sınav eşleşmeleri; STR-02 |
| DEF-08 | Aktif sözcük değiştirmek | SRS ID kararlılığı |
| DEF-09 | `status: draft` alanını değiştirmek | Format sözleşmesi |
| DEF-10 | Sözlüğe girdi eklemek / sözcüğü öne almak | SRS ID'leri (Faz 6.1 kapsam dışı) |
| DEF-11 | `STR-01…STR-15` tablosunun tamamı | Dalga 2 (DEC-11) |
| DEF-12 | `OPT-01…OPT-04` | Faz 7 |
| ~~DEF-13~~ | ~~Emre → Jérôme~~ — yapıldı (Selim), AUD-04 | DEC-05 |

---

## 6. Reddedilenler (REJ) — yeniden açılmaz

| ID | Reddedilen | Gerekçe |
|---|---|---|
| REJ-01 | "Gün 20 PO talimatı Fransızca olmasın" | DELF geleneği; A1 sınavlarının tamamında aynı. (Blok 1 ikinci okuma) |
| REJ-02 | Eleştiri §11-F'deki üç şüphe | Doğrulama sırasında geçersiz çıktı: W43 *à la poste / par la poste* ayrımı doğru; W58 zaten "rare but correct" diyor; W84 aynı formlar bilinçli öğretim noktası |
| REJ-03 | "plus" → "+" dönüşümünü **kör/otomatik** yapmak (`sed`, toplu değiştirme) | Karşılaştırma bildiren gerçek *plus* ile karışıyor (W126, W137, W147, W149). Betik yalnız aday satırları bulur, her satıra ajan bağlamla karar verir (CUR-07) |
| REJ-04 | Kyutai'de `uncertain` etiketi beklemek | Model kelime olasılığı üretmiyor (`temp=0`); hizalama `correct/different/missing` üçlüsüne indi — bilinçli kabul, testle sabit |
| REJ-05 | Yavaş modu yalnız `playbackRate` ile yapmak | Tarayıcı eski bundle'ı çalıştırınca sessizce 1.0'a düşüyordu; yavaşlık artık ses dosyasının içinde (`bake`) |
| REJ-06 | "WSOLA telaffuzu bozar, eklenmesin" (2026-10-20 kararı) | 2026-10-21'de tersine döndü: kök neden WSOLA değil, Pocket'ın her take'i farklı tempoda üretmesiydi; tempo normalizasyonu + 1.33× germe ölçümle doğrulandı (perde 440→437,6 Hz). Karar geçmişi burada kayıtlı ki yeniden tartışılmasın |
| REJ-07 | `standart dışı` sesleri (estelle, jean, michael…) katalogda tutmak | Kulakla seçim yapıldı; 8 ses (4+4) kaldı, biri tek satırla geri eklenir |

---

## 7. Bilinen sapmalar — "kusur değil, düzeltme"

Kaynak: `HANDOFF.md` "Known deviations accepted". Bunlar **bilerek** böyle; düzeltmeye kalkışmak
yeni bir karar gerektirir.

| # | Sapma | Neden kabul |
|---|---|---|
| DEV-01 | Hafta 46 `si + imparfait → conditionnel` yapısını önce öğretiyor; W53 yeniden öğretiyor | Her iki zaman önceki bloklarda öğretildi, haftaya yayıldı |
| DEV-02 | Hafta 52 "on aurait dit que" | Deyimsel, düzeyde kullanılabilir |
| DEV-03 | Hafta 79 `futur antérieur` yalnız tanıma düzeyinde | Blok 22'den önce, üretim istenmiyor |
| DEV-04 | Hafta 108 karşıtlık bağlaçlarını önceden tanıtıyor (`certes / néanmoins / toutefois / or`) | Blok 29 tam seti W113'te kuruyor |
| DEV-05 | Sözcükler dersinden önce tesadüfen kullanılabilir | Yalnız *öğretim noktaları* kapsam denetiminden geçer |
| DEV-06 | Edebî zamanlar (W138–139) ve imparfait du subjonctif yalnız tanıma | Hiçbir sınav üretimde istemiyor |
| DEV-07 | 110–130 sözcüklük ödev modelleri %10–30 uzun | 39 validator uyarısı; en büyük +%30 (gün 611). DEC-04 |
| DEV-08 | Sınav biçimi uygulamanın 100 puan / 12 maddelik yapısına uyar, gerçek DELF sürelerine değil | Uygulama sözleşmesi; STR-06 bunu değiştirecek karar |
| DEV-09 | Kyutai kısa/belirsiz klipte İngilizceye kayabiliyor (14 klipte 2) | Gerçek mikrofon testinde sorun çıkarsa whisper'a dönüş var. DEC-04b |
| DEV-10 | Kyutai kelime olasılığı vermez → "şüpheli kelime" işareti yok | Model sınırı; hizalama diğer sinyalleri koruyor |
| DEV-11 | Doğrulayıcıda 39 sözcük bandı uyarısı kalıcı | DEV-07 ile aynı karar |

---

## 8. Değişmez kurallar (bir haftaya dokunmadan önce oku)

1. **5 aktif kelime/gün**, id'ler blok başına sıralı: blok N → `v{(N-1)*100+1}` … `v{N*100}`;
   sonrasında 1–3 `role: receptive`. Aktif kelime asla yeniden kullanılmaz: erken hafta korur,
   sonraki hafta değiştirir (id ve slot aynı kalır, günün metninde yeni kelime kullanılır).
2. **Ders günü:** PRACTICE ilk 2 madde `recall: true`; QUIZ 7 madde (ders) / 8 (tekrar),
   en az 2 üretim maddesi. Blok sonu haftası: ders ×3, blok tekrarı, sınav.
3. **Bölüm sırası:** DIALOGUE, GRAMMAR, TR NOTE (Türkçe, 1–4 cümle), VOCABULARY, PRACTICE,
   SPEAKING (tier 3: `mode`, `scenario`, `ai_role`, `goals`, `starter`), QUIZ, HOMEWORK, CULTURE;
   tekrar günleri: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE.
4. **TR NOTE dili Türkçe** (W1–32 çevrildi); **gün başlıkları W49+ Fransızca**, W1–48 İngilizce.
5. **Selim erkek** (eski adı Emre) → her Selim satırında `voice: m`.
6. **❌ yalnız yanlış cümlenin önüne**; "❌ X doğrudur" yazılmaz (⚠️ kullan).
7. **Sınav PO'su sesli okuma değil**, görev: `audio` = sınav görevlisinin sözü, `answer` = model,
   `rubric` zorunlu; puan 25'e tamamlanır.
8. **Ödev/PE model yanıtı** `[min_words, max_words]` bandında olmalı (DELF sayımı: `j'ai`,
   `c'est-à-dire`, sayılar = 1 kelime).
9. **Sınav süreleri** DELF tout public: A1 CO ~20/CE 30/PE 30/PO 5–7 dk (+10 haz.);
   A2 25/30/45/6–8 (+10); B1 25/35/45/~15 (+10); B2 30/60/60/20 (+30 haz.).
10. **Yazma bantları:** A1 40–60, A2 60–80, B1 sonu 160–180, B2 deneme/mektup 250.
11. **Değişiklikten sonra:** validator 0 hata → `pytest -q` → payload smoke → tek commit.
12. **Dokunma:** `.artifacts/`, `audio_cache/`, kullanıcının düzenlediği haftalar, `data/api.key`.
13. **Sembol kelimeleri (DEC-13):** müfredatta İngilizce açıklamalarda *plus/minus/equals/arrow*
    yazılmaz; yerine `+ - = →` kullanılır. Çıplak *plus* yalnız Fransızca anlamıyla geçer. Anlamı
    bozulacaksa İngilizce kelime kalır. Müfredatta `_x` eki yok; sembol sorun çıkarırsa cümle yeniden kurulur.

---

## 9. Kalite kapıları ve komutlar

```powershell
# Durum (hafta kapsamı, seviyeler, kelime, doğrulayıcı özeti)
.\.venv\Scripts\python.exe tools\session_status.py

# Format doğrulayıcı — tüm korpus (kapı: 0 hata)
.\.venv\Scripts\python.exe tools\validate_curriculum.py

# Tek blok / tek dosya
.\.venv\Scripts\python.exe tools\validate_curriculum.py curriculum/weeks/Week_93.md curriculum/weeks/Week_96.md

# Blok mekanik kontrolü (TR NOTE dili, başlık dili, recall, PO/PE)
.\.venv\Scripts\python.exe .artifacts\critique_fix\blockcheck.py 93 96

# Testler (taban çizgisi: 503 passed, 4 skipped)
.\.venv\Scripts\python.exe -m pytest -q

# Ses ön-üretimi (değişen haftalar; --dry-run ile say)
.\.venv\Scripts\python.exe tools\prerender_audio.py curriculum/weeks/Week_93.md

# Ses hattı doğrulama
.\.venv\Scripts\python.exe tools\verify_kyutai.py
.\.venv\Scripts\python.exe tools\probe_voices.py

# Sunucu (geliştirme)
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
# → http://127.0.0.1:8000  (#day=51 ile gün açılır)
```

**Kapı tanımları**
- **G1 Format:** `0 errors`; uyarılar yalnız §7'deki kabul edilmiş olanlar.
- **G2 Test:** `503 passed, 4 skipped` taban çizgisinin altına düşmez; yeni davranış yeni test ister.
- **G3 Müfredat içeriği:** eleştiri/ikinci okuma bulgusu dosyada doğrulanmış; "REJECTED" gerekçeli.
- **G4 Ses:** değişen Fransızca metnin klibi önbellekte; yavaş ve normal sürüm var.
- **G5 Sızıntı:** hiçbir commit/log/yanıtta anahtar yok; `python -m pytest tests/test_config_secrets.py tests/test_secrets_dpapi.py`.
- **G6 Commit hijyeni:** yalnız ilgili yollar stage edilmiş (hafta işi = yalnız `curriculum/weeks/`).

---

## 10. Kilometre taşları

| # | Kilometre taşı | Tanım (bitti sayılır) |
|---|---|---|
| **M1** | Eleştiri turu kapandı | Blok 24–39 doğrulandı/commit edildi; W119, W121–128, W145–147 tamam; D713 doğrulandı ve commit'te; **"+"→"plus" artığı korpusta temiz (geniş kalıp 0, gerçek *plus* beyaz listede)**; validator 0 hata (6 gerçek uyarı kapandı); §1.3 tablosunun tamamı `[x]` |
| **M2** | İkinci okuma kapandı | W5–156 satır satır okundu; 38 blok raporu; bulgular düzeltildi; 0 hata; ses ön-üretimi yapıldı |
| **M3** | Ses hattı doğrulandı | Kullanıcı tarayıcıda onayladı (AUD-01); tempo bandı kararı; cache hijyeni; README/`.env.example`/`IS_PLANI` aynı varsayılanı söylüyor |
| **M4** | Uygulama güvenliği | 4 XSS sink kapatıldı; regresyon testi var; ölü modüller silindi; `session_status` doğru; pytest ≥503 |
| **M5** | Dağıtım hazır | Anahtar girişi ekranı; Windows dışı yol; prod başlatıcı; CPU profili; README/SRS/TEST/DB referansları güncel |
| **M6** | (Opsiyonel) Dalga 2 | DEC-11'de seçilen STR maddeleri + sağlık panosu |

---

## 11. Riskler

| Risk | Etki | Önlem |
|---|---|---|
| Artık temizliğinde kör değiştirme Fransızca *de plus / en plus / ne…plus / plus que* yapılarını bozar | Orta | Yalnız ` plus ` + İngilizce dilbilgisi terimi kalıbını değiştir; blok blok diff incele; gerçek *plus* satırlarını beyaz listeye al |
| Çalışma ağacındaki 52 haftalık değişiklik raporlanmadan commit edilirse yanlış kural korpusa girer | Yüksek | DEC-01(a): blok blok doğrula, rapor yaz, sonra commit |
| Birden çok ajanın aynı hafta dosyalarına dokunması | Orta | Tek blok sahibi; commit almadan önce `git status`; yalnız kendi yollarını stage et |
| Cline gateway aralıklı 500 (`failed to invoke model`) | Orta | `json_object`, 0.8 s throttle, 3 deneme, `LLMError`, `pending` düşüşü; yedek: resmî DeepSeek API (`LLM_BASE_URL` tek satır) |
| Kyutai'nin İngilizceye kayması / kelime olasılığı olmaması | Orta | DEC-04b; mikrofonla 20 cümle testi; gerekirse whisper |
| 4 GB VRAM paylaşımı (Pocket + STT) | Orta | `POCKET_DEVICE=auto`; aynı anda tek STT motoru; OOM'da CPU'ya düşüş |
| Model yanlış Fransızca üretebilir | Yüksek | Doğrulayıcı + ikinci okuma + farklı aileden denetçi + `LEGACY_QA.md` |
| Doküman çürümesi (dört ayrı "durum" anlatısı) | Orta | Bu dosya tek kaynak (DOC-01/02); eski üç dosya dondurulur |
| PowerShell çıktısı bozuluyor (`$`, `-c`, UTF-8) | Düşük | Geçici `.artifacts/*.py` dosyası yazıp çalıştır; `read`/`grep` araçlarını kullan |
| 12 MB hafta metni + ses önbelleği disk/commit şişmesi | Düşük | `audio_cache/` git dışı; ön-üretim blok bitince (DEC-12) |

---

## 12. Kaynak doküman haritası

| Doküman | Ne işe yarar | Durum |
|---|---|---|
| **`Master_To-do_List.md`** (bu dosya) | **Tek takip dokümanı**: durum, backlog, kararlar, kapılar | AKTİF |
| `IS_PLANI.md` (1162 satır) | İş planı + teknoloji kararları + faz geçmişi + §11 denetimi | Donmuş bilgi kaynağı (DOC-02) |
| `HANDOFF.md` (94 satır) | 21 Ekim durum anlık görüntüsü, kurallar, kabul edilen sapmalar | Donmuş bilgi kaynağı (DOC-02) |
| `CRITIQUE_FIX_PROGRESS.md` (58 satır) | Eleştiri düzeltme ilerlemesi + açık işler + ertelenenler | **Silindi** (2026-10-22); içeriği §3.1, §3.2, §5'te |
| `curriculum_weeks_critique.md` (253 KB) | Öğretmen eleştirisi: §4 F1–F10, §5 aşamalar, §6 dilim notları, §7 hafta tablosu, §9 eylem planı, §11 doğrulanmış kusurlar | Kaynak (izlenmiyor → DEC-08) |
| `curriculum_weeks_summary.md` (228 KB) | Hafta bazlı özet (eleştirinin ölçüm tabanı) | Kaynak (DEC-08) |
| `Curriculum_Framework.md` (45 KB) | v3 yapı, yazım kuralları, kalite kapıları | Yürürlükte |
| `curriculum/_TEMPLATE_WEEK.md` | Hafta şablonu | Yürürlükte |
| `curriculum/LEGACY_QA.md` | Eski haftalardaki kesin hatalar (satır numaralı) | Tarihsel; yeni haftalarda referans |
| `README.md` | Kurulum, anahtar yönetimi, ses motorları | Güncel değil (DIST-05) |
| `French_Tutor_SRS.md` | Şubat 2026 gereksinimler (52 hafta) | Geçersiz kılındı (DIST-06) |
| `TEST_NEW_CURRICULUM.md` | v3 test kılavuzu (pilot dönemi) | Güncel değil (DIST-06) |
| `DATABASE_QUICK_REFERENCE.md` | DB fonksiyon haritası | Eksik tablolar (DIST-06) |
| `NOTICE.md`, `LICENSE`, `COPYING` | GPL-3.0 + üçüncü taraf atıfları | Tamam |
| `.artifacts/critique_fix/FIX_POLICY.md` | Eleştiri düzeltmelerinin kapsam/kabul politikası | Yürürlükte (CUR işleri) |
| `.artifacts/_val_now.txt`, `_pytest.txt` | Bu oturumun ölçüm çıktıları | Kanıt |

---

## 13. Değişiklik günlüğü

| Tarih | Sürüm | Değişiklik |
|---|---|---|
| 2026-10-22 | 1.0 | Bu doküman oluşturuldu: 156 haftalık müfredat, eleştiri turu (blok 1–23 bitti / 24–39 yarım), Faz 6.1 ikinci okuma, TTS/STT hattı, XSS denetimi, dağıtım hazırlığı tek takip altında toplandı. Durum `git status` + doğrulayıcı + pytest çıktısıyla ölçüldü; D713'ün çalışma ağacında zaten düzeltildiği ve "+"→"plus" artığının 1.866 satırda (94 hafta) durduğu tespit edildi. Hiçbir eski doküman değiştirilmedi. Açık kararlar DEC-01…DEC-13. |
| 2026-10-22 | 1.1 | `CRITIQUE_FIX_PROGRESS.md` ile karşılaştırıldı; eksik kalan düzeltme kuralları ve yardımcı betikler (`setband.py`, `po.py`/`replace_po` uyarısı, PO 2 parça, `register`, `7b3698a`) §3.1'e taşındı; dosya silindi. CUR-11 `[×]`, DOC-03 / M1 / §12 güncellendi. |
| 2026-10-22 | 1.2 | DEC-13 kapandı (kullanıcı kararı): müfredatta İngilizce *plus/minus/equals/arrow* → `+ - = →`, bağlama göre; anlam bozulursa kelime kalır; `_x` yalnız yedek. CUR-07, REJ-03 (CUR-07 ile çelişmesi giderildi), §8 kural 13 güncellendi. |
| 2026-10-22 | 1.3 | DEC-13 kesinleşti: `+` (ve `- = →`). `plus_x` + ekran ön işlemi reddedildi; sembol sorun çıkarırsa cümle yeniden kurulur. Kural kod ve dokümanlara da uygulanır (DOC-05); `plus_x` hiçbir yerde yok. |

| 2026-10-30 | 1.4 | CUR-01…08 kapandı: blok 24–39 doğrulandı/tamamlandı ve blok blok commit edildi; D620/D640 PO göreve çevrildi; İngilizce *plus* → `+` tüm korpusta (geniş kalıp 0); süpürme betiğinin `` hatasıyla bozulan 9 Fransızca *ne… plus* satırı geri alındı (`2b6ff9d`). Validator 156/0/0, pytest 503/4. |
| 2026-10-30 | 1.4 | CUR-09 kapandı: `curriculum_weeks_critique.md` sonuna §13 "eleştiriye verilen yanıt" eki (uygulanan / reddedilen / ertelenen). |
| 2026-10-30 | 1.4 | CUR-10 `[×]`: ses ön-üretimi gerekmiyor (anlık TTS + içerik-hash önbelleği). READ-01 başladı (blok 2). |
| 2026-10-30 | 1.4 | READ-01 blok 2 (W5–8) okundu: dilbilgisi hatası yok; 16 tutarlılık/doğallık düzeltmesi (`46e8617`). |
| 2026-10-30 | 1.4 | READ-01 blok 3 (W9–12): dilbilgisi hatası yok; ~20 tutarlılık düzeltmesi (le dimanche kuralı, Emre Lyon'da, tarih/süre çelişkileri). |
| 2026-10-30 | 1.4 | READ-01 blok 4 (W13–16) okundu (`ca71c0d`). AUD-04/DEC-05: karakter **Emre → Selim** (seslendirme gerekçesiyle; Jérôme planı bırakıldı). |
| 2026-10-30 | 1.4 | DOC-03/DEC-08: `curriculum_weeks_critique.md` ve `curriculum_weeks_summary.md` kullanıcı kararıyla silindi (git'te hiç izlenmemişti). Bu dokümandaki eski referanslar tarihî kayıttır. |
| 2026-10-30 | 1.4 | READ-01 blok 5 (W17–20) okundu (`d2df72b`): 46 doğruluk/doğallık düzeltmesi (öğretilmemiş *se trouver*, Sophie tutarsızlığı, *demain* mutlak kuralı, çift tablo hücresi, DELF A1 süreleri, mock günü kronolojisi) + kimlik kanonu **22 yaş · 2004 · étudiant** W19/W20'de uygulandı. Yeni maddeler: CUR-12 (soyadı/profil süpürmesi), DOC-06 (§8.3/§8.4 ifadeleri). Validator 156/0/0, pytest 503/4. |
| 2026-12-06 | 1.4 | READ-01 blok 6–8 (W21–32) okundu: 3 Sonnet alt ajanı paralel, diff'ler ana oturumda incelendi; 157 düzeltme (`78b91eb`, `ccf9b13`, `1104d28`), 3'ü inceleyici tarafından geri alındı/ayarlandı (W22 İzmir yazımı, D158 *quand* ❌, *en tout cas* TR). Kanon eki: varış 2023/19 yaş. Validator 156/0/0, pytest 503/4 (.venv). Raporlar `read_b06–08.md`. |
| 2026-12-06 | 1.4 | READ-01 blok 9–11 (W33–44) okundu: 3 Sonnet alt ajanı paralel, diff'ler ana oturumda incelendi; 315 düzeltme (`fa74837`, `57fdb9b`, `0534469`); inceleyici eki: D167 *il faut* + çekimli fiil ❌ maddesi geri eklendi. W43 « Selim Durand » → Yılmaz. Yeni madde CUR-13 (kanon çelişkileri). Validator 156/0/0, pytest 503/4. |
| 2026-12-06 | 1.4 | CUR-13 `[×]` (kullanıcı kararı): karakter/senaryo tutarlılığı için korpus süpürmesi yapılmaz; READ-01'de yalnız yerel, anlamı bozan çelişkiler düzeltilir. |
| 2026-12-06 | 1.4 | READ-01 blok 12–13 (W45–52) okundu: 2 Sonnet alt ajanı, hafta hafta (kesilirse yarım iş kaybolmasın diye); 188 düzeltme (`4f7d7a2`, `be00bba`). İnceleme bulgusu: düzeltme betiği şablonundaki idempotent kontrol `old ⊂ new` durumunda metni yeniden ekliyordu (W49'da bir cümle 9×) → temizlendi, b06/b10/b12/b13 betikleri düzeltildi, blok 6–12 tarandı (hasar yok). Validator 156/0/0, pytest 503/4. |
| 2026-12-16 | 1.4 | READ-01 blok 14 (W53–56) okundu. Koşul kalıpları, işaret ve iyelik zamirleri, cevap anahtarları ve model metinleri düzeltildi. Validator 156/0/0, ders yükleyicisi D261–280 ve D280 sınavı başarılı. Müfredat ve cevap kontrolü testleri 39 geçti. Tam test koşusu `_ctypes` DLL yükleme hatasında durdu. |
| 2026-12-16 | 1.4 | READ-01 blok 15 (W57–60) okundu. Subjonctif kökleri, mastar seçimi, resmî rica kalıpları, alıştırmalar ve model cevaplar düzeltildi. Validator 156/0/0, D281–300 ve D300 sınavı yükleyicide başarılı. Müfredat ve cevap kontrolü testleri 39 geçti. Tam koşu `_ctypes` DLL hatası nedeniyle doğrulanamadı. |
| 2026-12-16 | 1.4 | READ-01 blok 16 (W61–64) okundu. Duygu, görüş ve kuşku yapıları, neden-sonuç bağlaçları, yazma modelleri ve D320 sınavı düzeltildi. Validator 156/0/0, D301–320 ve D320 sınavı yükleyicide başarılı. Müfredat ve cevap kontrolü testleri 39 geçti. Tam koşu `_ctypes` DLL hatası nedeniyle doğrulanamadı. |
| 2026-12-16 | 1.4 | READ-01 blok 17 (W65–68) okundu: 2 Sonnet alt ajanı (119 düzeltme), diff'ler ana oturumda satır satır incelendi, 23 inceleyici düzeltmesi (D328 *même si* kuralı, D321/D328 çift doğru seçenekler, D337 modeli, D340 sözlüsünde *vous*). Validator 156/0/0. Tam pytest 503/4: proje `.venv`'iyle koşuldu, blok 14–16'daki `_ctypes` hatası burada çıkmadı; bu koşu W53–68'in tamamını kapsar. |
| 2026-12-18 | 1.4 | READ-01 blok 18 (W69–72) okundu (`dae959e`). Resmî yazışma, mülakat, fiil–edat kuralları, model cevaplar ve D360 sınav anahtarları düzeltildi. Validator 156/0/0, D341–D360 yükleyici kontrolü başarılı, tam pytest 503 geçti ve 4 atlandı. |
| 2026-12-18 | 1.4 | READ-01 blok 19 (W73–76) okundu (`013b309`). Anlatı zamanları, kip seçimi, ilgi zamirleri ve D380 ara sınavı gözden geçirildi. Validator 156/0/0. D361–D380 uygulamada yüklendi ve 14 soru 100 puanla doğrulandı. |
| 2026-12-18 | 1.4 | READ-01 blok 20 (W77–80) okundu (`86e08ec`). Edilgen çatı, dolaylı anlatım ve D400 haber temalı sınavı gözden geçirildi. Validator 156/0/0. D381–D400 uygulamada yüklendi ve 13 soru 100 puanla doğrulandı. |
| 2026-12-18 | 1.4 | READ-01 blok 21 (W81–84) okundu (`bdd45e4`). Başlık dili, haber conditionnel’i, geçmiş koşul ve pişmanlık kalıpları gözden geçirildi. Validator 156/0/0. D401–D420 ve 13 sorulu, 100 puanlık sınav yüklendi. |
| 2026-12-18 | 1.4 | READ-01 blok 22 (W85–88) okundu (`fc134ed`). Gérondif, participe présent, adjectif verbal ve futur antérieur örnekleri düzeltildi. Validator 156/0/0. D421–D440 ve 13 sorulu, 100 puanlık sınav yüklendi. |
| 2026-12-18 | 1.4 | READ-01 blok 23 (W89–92) okundu (`2bdb65f`). Amaç ve koşul kalıpları, ilgi zamirleri, miktar uyumu ve D460 sınavı gözden geçirildi. Validator 156/0/0. D441–D460 ve 13 sorulu, 100 puanlık sınav yüklendi. Tam çevrimdışı pytest 503 geçti ve 4 atlandı. |
| 2026-12-18 | 1.4 | READ-01 blok 24 (W93–96) okundu (`0421943`). Konuşma dilindeki olumsuzluk, ses düşmeleri, konuşma belirteçleri ve standart Fransızcaya aktarma yönergeleri gözden geçirildi. D461–D480 yüklendi. |
| 2026-12-18 | 1.4 | READ-01 blok 25 (W97–100) okundu (`7ac3c2e`). Passé simple, subjonctif passé, okuma ve haber dili örnekleri gözden geçirildi. D481–D500 yüklendi. |
| 2026-12-18 | 1.4 | READ-01 blok 26 (W101–104) okundu (`692a204`). DELF B1 tout public süreleri ve puanlama açıklamaları resmî kaynaklarla hizalandı. Model mektup ve sözlü yanıtlar düzeltildi. D501–D520 ve B1 denemesi yüklendi. |
| 2026-12-18 | 1.4 | READ-01 blok 27 (W105–108) okundu (`07ef877`). Üstünlük ve sınırlama yapıları, belirsiz ödün, le fait que ailesi ve karşı sav örnekleri düzeltildi. D521–D540 yüklendi. Dört sınavın her biri 13 soru ve 100 puan. Validator 156/0/0, tam çevrimdışı pytest 503 geçti ve 4 atlandı. |
| 2026-12-19 | 1.4 | READ-01 blok 28 (W109–112) okundu (`4e4029e`). Faire ve laisser ile mastar, algı fiillerinde participe passé uyumu ve D560 sınavı gözden geçirildi. Validator 156/0/0. D541–D560 ve 13 sorulu, 100 puanlık sınav yüklendi. Tam çevrimdışı pytest 503 geçti ve 4 atlandı. |
| 2026-12-19 | 1.4 | LLM sağlayıcısı değişti: Cline aboneliği bitti → Deploy (`https://api.deploy.com/api/v1`, `deepseek-ai/deepseek-v4.1-flash-1214`, kullandıkça öde). Anahtar opencode `deploy` kaydından DPAPI ile `data/api.key`'e yazıldı (eski Cline anahtarı `.artifacts/api.key.cline-old`). Canlı: chat 2,2 sn, `reasoning_effort: none`, JSON modu çalışıyor; pytest 503/4. `IS_PLANI.md`/`French_Tutor_SRS.md` içindeki Cline anlatımı tarihsel, güncellenmedi. |
| 2026-12-19 | 1.4 | READ-01 blok 29 (W113–116) okundu. Bağlaçların kullanım kuralları, alıştırma anahtarları ve D580 sınavı düzeltildi. Validator 156/0/0. D561–D580 ve 13 sorulu, 100 puanlık sınav yüklendi. Çevrimdışı pytest 501 geçti, 6 atlandı. Test koşusunda yerel API anahtarı devre dışı bırakıldı. |
| 2026-12-19 | 1.4 | READ-01 blok 30 (W117–120) okundu. Nominalisation, sayı anlatımı, tek alanlı alıştırmalar ve D600 rapor sınavı düzeltildi. |
| 2026-12-19 | 1.4 | READ-01 blok 31 (W121–124) okundu. Tez, karşı sav, sonuç ve DELF B2 yazma süresi ile kelime alt sınırı netleştirildi. D620 yazma modeli gözden geçirildi. |
| 2026-12-19 | 1.4 | READ-01 blok 32 (W125–128) okundu. Resmî yazışma, cayma ve gizli ayıp örnekleri ile D640 geri ödeme mektubu düzeltildi. 501 test geçti, 6 test atlandı. Validator 156/0/0 ve D581–D640 yükleyici kontrolü başarılı. |
| 2026-12-19 | 1.4 | READ-01 blok 33 (W129–132) okundu. Dolaylı anlatım, özet ve sentez yönergeleri gözden geçirildi. D660'ın iki kaynak metni ve model sentezi eşleştirildi. |
| 2026-12-19 | 1.4 | READ-01 blok 34 (W133–136) okundu. Dinleme anahtarları, sayı ve birim yazımları, akreditasyon ve D680 erişilebilirlik sınavı düzeltildi. |
| 2026-12-19 | 1.4 | READ-01 blok 35 (W137–140) okundu. Ne explétif, edebî zamanların tanınması ve D700 model yorumu düzeltildi. D641–D700 ile 13'er sorulu üç sınav yükleyicide doğrulandı. Validator 156/0/0. Çevrimdışı testlerde 501 geçti, 6 atlandı. |
| 2026-12-19 | 1.4 | READ-01 blok 36 (W141–144) gözden geçirildi. İşe alım, işyeri iletişimi, işsizlik ödeneği, proje bütçesi ve D720 ihale yazma görevi düzeltildi. Validator 156/0/0. D701–D720 ve 13 sorulu sınav yüklendi. Çevrimdışı pytest 501 geçti, 6 atlandı. |
| 2026-12-19 | 1.4 | READ-01 blok 37–39 (W145–156) ve D780 final denemesi gözden geçirildi. READ-02 kararları kaydedildi. Validator 156/0/0, yükleyici 780 gün, 3.900 etkin kelime ve 39 sınavı doğruladı. Çevrimdışı pytest 501 geçti, 6 atlandı. |
<!--
Şablon — yeni satır:
| YYYY-MM-DD | 1.x | Ne değişti (ID: CUR-xx / AUD-xx / …) |
-->
