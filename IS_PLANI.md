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
6. **API anahtarı:** `data/api.key` — Windows DPAPI ile şifreli, yalnızca bu kullanıcı/cihaz çözebilir (`python tools/set_api_key.py`). Düz metin `data/api.txt` yalnız geçiş için okunur. Anahtarı hiçbir izlenen dosyaya, log satırına veya API yanıtına yazma; `settings` yazdırıldığında maskelenir. Her iki dosya `.gitignore`'da, `tests/test_config_secrets.py` + `tests/test_secrets_dpapi.py` bunu doğrular.

## 1. Özet

- **Uygulama:** 8 aydır durmuş. Şu an çalışan tek akış ders içeriğini okumak. Quiz aktif değil; ödev, sınav, kelime pratiği ve SRS uç noktaları tanımsız fonksiyonlar yüzünden hata veriyor; 🔊 (TTS) butonu çalışma anında hata veriyor; Python ortamı (`.venv`) bozuk.
- **Müfredat:** Asıl sorun tempo. 23 haftada (~58 saat) "B1.2" etiketine gelinmiş; B1 için yaygın kabul gören süre ~350–400 saat. A1'in temel konuları (pouvoir/vouloir/devoir, 70–99 sayıları, nesne zamirleri…) hiç öğretilmemiş. Dört inceleme ~250 kesin Fransızca hata buldu (24'ü kritik).
- **Yeni yapı:** Çekirdek kurs **104 hafta (2 yıl) A1 → B1**; isteğe bağlı 3. yıl B2. Makinece okunabilir yeni format + doğrulayıcı. **Pilot: Blok 8 (Hafta 29–32, A2)** yeni formatta hazır.
- **Teknoloji kararları** (kullanıcı kararı: **ek ücretli servis yok**):
  - **LLM:** DeepSeek V4.1 Flash, zaten ödenen Cline anahtarıyla: `POST https://api.cline.bot/api/v1/chat/completions` (OpenAI chat completions), model `deepseek/deepseek-v4.1-flash-1017`; anahtar `data/api.txt`'de (git dışı).
  - **TTS:** edge-tts + ses önbelleği; çevrimdışı yedek Piper.
  - **STT ve telaffuz kontrolü:** Bu bilgisayarın GPU'sunda yerel faster-whisper `large-v3-turbo`. Transkript referans cümleyle kelime kelime hizalanır.
  - Bu oturumdaki uygulamalı test sonuçları: §3.5.
- **İlerleme (2026-10-18):** Faz 0 ve ses altyapısının backend kısmı (Faz 2 + Faz 4) tamamlandı (commit `66f3428`). Pilot dersler hazır: Hafta 29 ve Hafta 32 (sınav dahil), doğrulanmış ve sesleri önceden üretilmiş.
- **İlerleme (2026-10-18, ikinci oturum):** **Faz 1 tamamlandı.** v3 yükleyici, hafta/gün API'leri, sunucu tarafı cevap kontrolü, `quiz_attempts`/`exam_results` tabloları, sınav puanlaması ve yeni ders ekranı (tüm bölüm ve madde tipleri) çalışıyor. Pilotun on günü arayüzde açılıyor; 107 pytest yeşil.
- **İlerleme (2026-10-18, üçüncü oturum):** Faz 3 tamamlandı (LLM katmanı). **Faz 5 büyük ölçüde tamam:** 15 tanımsız fonksiyon temizlendi, SRS ve kelime pratiği v3 kartları üzerine kuruldu (SM-2), yanlış quiz maddeleri karta dönüşüyor, zayıflık takibi denemelerden türetiliyor, sınav sonucu zayıf konuları öneriyor; 239 pytest yeşil.
- **İlerleme (2026-10-18, dördüncü oturum):** Faz 5 tamam. **Faz 5.5'in ilk yarısı bitti:** seviye haritası (`curriculum/levels.yaml`), K13 gün tamamlama, seviye durumu ve kilidi (sunucu tarafında 403), sınav açılma kuralı (K8), `/api/levels*`, seviye ekranı (Levels sekmesi, gün tamamlanma işaretleri, konuşma atlama); 274 pytest yeşil. Tasarım ilkesi: **ilerleme ders sırasına bağlı, takvime değil** (K15).
- **İlerleme (2026-10-18, beşinci oturum):** **Faz 5.5 tamam:** seviye sınavı gönderimi (`POST /api/levels/{code}/exam/submit`), ortak puanlama çekirdeği (`services/exam_grading.py`), `exam_results.level_code` + migration, geçince `current_level` bir üste (asla geri gitmez), yarım sınav deneme saymaz. **Faz 5.6'nın ilk parçası bitti:** deterministik parametrik üreteç + doğrulayıcı (`services/exam_items.py`), anti-repeat geçmişi (`db_exam_items.py`), A2.1 sınav tanımı ve verisi (`curriculum/exams/Level_A21.yaml`, `curriculum/exams/data/A2.1/`); 296 pytest yeşil.
- **İlerleme (2026-10-18, sekizinci oturum):** **Faz 6: Block 3 tamamlandı (hafta 9–12, toplam 300 aktif kelime).** Hafta 9 "Yesterday" (avoir ile passé composé, düzenli -é/-i/-u ortaçları, iki irregüler grup, geçmiş zaman belirteçleri), Hafta 10 "A trip" (être ile passé composé ve ortaç uyumu, geçmişte olumsuzlama/soru, *il y a* ile *depuis*), Hafta 11 "My weekend" (geçmişte dönüşlü fiiller, işaret sıfatları, şehir/ülke edatları, bütünleşik beceriler), Hafta 12 "Plans" (futur proche, *ne…plus/jamais/rien/personne*) + gün 59 blok tekrarı + gün 60 **DELF A2 mini sınavı** (4×25, 12 madde). Ayrıca seviye kapısı düzeltildi: sınavı **yazılmamış** bir seviye artık sonraki seviyeyi kilitlemiyor (A1.1 dersleri bitti ama `Level_A11.yaml` henüz yok; aksi hâlde A1.2/A2.1 dead-end oluyordu). Doğrulayıcı **14 dosya, 0 hata, 0 uyarı**; gün 60 sınavı API'de 100 puan/4 bölüm; **300 pytest** yeşil.
- **Oturum sürekliliği (2026-10-18):** Uzun oturumlarda context sıkıştırması (auto-compact) kaçınılmaz; Cline eşiği modelin penceresine göre kendisi seçer ve **kullanıcı tanımlı token eşiği yok** (600K'da kes ayarı mevcut değil; ilgili özellik talebi kapatıldı). Bu yüzden durum sohbete değil repoya yazıldı: **`HANDOFF.md`** (aktif blok, son commit, sıradaki işler, kurallar) + **`python tools/session_status.py`** (yazılan haftalar, kapsam, sıradaki hafta, aktif kelime aralığı ve sonraki id, seviye durumları, doğrulayıcı özeti). Yeni oturum/compact sonrası ilk komut: `session_status.py`; ilk okunacak dosya: `HANDOFF.md`.
- **İlerleme (2026-10-18, dokuzuncu oturum):** **Faz 6: Block 4 tamamlandı (hafta 13–16, toplam 400 aktif kelime).** Hafta 15 "Home and city" (yer edatları: *à côté de / en face de / entre / devant / derrière*; *dans / sur / sous* + ev odaları; yön tarifi + yardım isteme; davet kabul etme/reddetme), Hafta 16 "Messages" (tabela ve kısa ilanları okuma, komşuya kısa not yazma, 40–60 kelimelik mesaj) + gün 79 blok tekrarı + gün 80 **DELF A1 mini sınavı** (4×25, 12 madde). Yön kelimeleri (*à droite, à gauche, tout droit, tourner*) hafta 4'te öğretildiği için yeni kelime olarak yazılmadı, spiral tekrar olarak kullanıldı; üç kelime çakışması (`une sortie`, `le quartier`, `surtout` vb.) doğrulayıcının korpus kontrolüyle değiştirildi. Doğrulayıcı **18 dosya, 0 hata, 0 uyarı**; gün 71–80 `day_payload()` ile hatasız yüklendi; gün 80 sınavı 100 puan / 12 madde; **300 pytest** yeşil.
- **İlerleme (2026-10-18, onuncu oturum):** **Faz 6: Block 5–8 paralel yazıldı (hafta 17–28 ve 30–31, toplam 800 aktif kelime).** Dört alt ajan bloğu eşzamanlı yazdı: Block 5 "A1 pekiştirme" (şimdiki zaman tekrarı, savoir/connaître, kısa anlatıda passé composé + futur proche, DELF A1 görevleri, gün 100 DELF A1 denemesi), Block 6 "When I was a child" (imparfait sıfırdan, passé composé–imparfait karşıtlığı, anlatı bağlaçları, geçmişte nesne zamirleri, gün 120 DELF A2 mini), Block 7 "Comparing and describing" (isim/fiil karşılaştırma, superlativ, qui/que/où, -ment zarfları, seyahat, eleştiri yazma, gün 140 DELF A2 mini), Block 8 "Plans and wishes" (futur simple vs futur proche, quand/dès que + futur, si + présent → futur, conditionnel présent, nezaket/dilek; pilot hafta 29 ve 32'nin arası dolduruldu). Paralel yazımın kelime çakışmaları merkezi denetimle çözüldü (erken hafta kelimeyi korur, sonraki hafta değiştirir; korpus 0 uyarı). İçerik denetiminde 4 gerçek hata bulunup düzeltildi: hafta 20 PO maddesi `write_free` yerine `speak_read` (sözlü bölümde yazma kutusu çıkıyordu), hafta 24'te erken superlativ, hafta 28'de erken futur simple, hafta 23'te belirsiz konuşma hedefi. Doğrulayıcı **32 dosya, 0 hata, 0 uyarı**; gün 81–160 payload'ları ve gün 100/120/140 sınavları API'de 100 puan/4 bölüm; **300 pytest** yeşil; hafta 30 artık yazıldığı için "bilinmeyen hafta" testleri hafta 999'a taşındı.
- **İlerleme (2026-10-18, on birinci oturum):** **Faz 6: Block 9–12 paralel yazıldı (hafta 33–48, toplam 1200 aktif kelime) — A2 aşaması tamam.** Block 9 "Yerler, miktarlar, ihtiyaçlar" (*y* / *en* zamirleri, doktorda *il faut / avoir besoin de*, karşılıklı fiiller ve iki zamir, randevu/form, gün 180 sınavı), Block 10 "Söylemek ve düşünmek" (dolaylı anlatım, görüş + neden bağlaçları, *on = nous* / *ça* / *tout* / miktar sözcükleri, forum yazısı, gün 200 sınavı), Block 11 "Günlük durumlar" (fiil + *à/de* + mastar, *ne…que*, devrik soru, iş/başvuru, telefon-banka-posta-eczane, gün 220 sınavı), Block 12 "A2 pekiştirme + DELF" (zaman/kip/zamir tekrarı, dört DELF A2 kâğıdı, gün 240 DELF A2 denemesi). Paralel yazımda 15+15+16 kelime çakışması "erken hafta korur" kuralıyla ajanların kendi düzeltmeleriyle kapandı. Denetimde: hafta 33/34'te erken dolaylı anlatım, "je pense que" ve subjonktif örnekleri düzeltildi; tüm PO (sözlü) sınav maddeleri `write_free` → `speak_read` yapıldı (hafta 4/8/12/16/32 dahil, artık korpusta tek tip); hafta 37'de bir hafta erken "je pense que" kaldırıldı. Bilinen ve kabul edilen sapma: hafta 46 `si + imparfait → conditionnel` yapısını (müfredatta hafta 53) öğretiyor; her iki zaman da önceki bloklarda öğretildiği ve haftanın tamamına yayıldığı için korundu, HANDOFF'ta belgelendi. Doğrulayıcı **48 dosya, 0 hata, 0 uyarı**; gün 1–240 payload'ları ve 12 sınav API'de yükleniyor; **300 pytest** yeşil; "yazılmamış hafta" testleri artık dosya sisteminden dinamik seçiliyor.
- **İlerleme (2026-10-18, on ikinci oturum):** **Faz 6: Block 13–16 paralel yazıldı (hafta 49–64, toplam 1600 aktif kelime) — B1'in ilk yarısı tamam.** Block 13 "Hikâye anlatmak" (plus-que-parfait, anlatı bağlaçları, *dont* / *ce qui / ce que*, gün 260 DELF B1 mini), Block 14 "Varsayım ve zamirler" (*si + imparfait → conditionnel*, hayal kurma, işaret ve iyelik zamirleri, gün 280), Block 15 "Subjonctif 1" (subjonctif présent kuruluşu, düzensizler, *il faut que* / *il est important que*, *vouloir / souhaiter / préférer que*, gün 300), Block 16 "Subjonctif 2 ve görüşler" (duygu tetikleyicileri, *je ne pense pas que* + subjonctif, neden-sonuç bağlaçları, 120–160 kelimelik görüş yazısı, gün 320). Bu turda dört bloğun dördü de kelime çakışmalarını kendi dosyalarında değiştirerek kapattı (toplam 35 kelime, "erken hafta korur" kuralı); korpus 0 uyarı. Denetimde: hafta 50'de bir hafta erken *dont* düzeltildi; hafta 55/56'da `donc`, geçmiş koşul (conditionnel passé / si + plus-que-parfait) kalıntıları temizlendi; blok 15–16 subjonktif sınırları (duygu/görüş tetikleyicileri blok 16'da) korundu. Doğrulayıcı **64 dosya, 0 hata, 0 uyarı**; gün 241–320 payload'ları ve gün 260/280/300/320 sınavları API'de 100 puan, 12 madde, PO `speak_read`; **300 pytest** yeşil. Denetim aracına bu aşama için "subjonctif 57, dont/ce qui 51, si + imparfait 53" sınırları eklendi (koşul eşleşmesi yakındaki conditionnel ile filtrelenir).
- **İlerleme (2026-10-18, on üçüncü oturum):** **Faz 6: Block 17–20 paralel yazıldı (hafta 65–80, toplam 2000 aktif kelime) — B1.1 tamam.** Block 17 "Karşıtlık ve vurgu" (karşıtlık ve ödün bağlaçları, *bien que* + subjonctif, *avoir beau*, *c'est… qui / que*, gün 340), Block 18 "İş ve resmî Fransızca" (resmî e-posta, şikâyet, iş görüşmesi, edat alan fiiller, gün 360), Block 19 "B1 orta noktası" (anlatı/kip/zamir tekrarı, gün 380 B1 ara sınavı), Block 20 "Olgular ve haberler" (edilgen çatı, edilgenin alternatifleri, geçmişte dolaylı anlatım ve zaman uyumu, gün 400). Bu turda kelime çakışmaları büyüktü (blok 18: 1, blok 19: 8, blok 20: 20; toplam 29) ve hepsi sonraki hafta kuralıyla kapandı. Denetimde: edilgen çatı 65–76'da hiç kalmamış (blok 17 ajanı ~20 yapıyı aktif sese çevirmiş), *en revanche / néanmoins / dans la mesure où* gibi B2 bağlaçları yok, `futur antérieur` yalnızca hafta 79'da zaman uyumu tablosunda tanıma düzeyinde. Doğrulayıcı **80 dosya, 0 hata, 0 uyarı**; gün 321–400 payload'ları ve dört sınav (340/360/380/400) API'de 100 puan, 12 madde, PO `speak_read`; **300 pytest** yeşil.
- **İlerleme (2026-10-18, on sekizinci oturum — MÜFREDAT BİTTİ):** **Faz 6 tamamlandı: 39 blok, 156 hafta, 780 gün, 3900 aktif kelime.** Block 37 (çevre/sağlık/eşitsizlik + kamusal tartışma, gün 740), Block 38 (dil, edebiyat ve sanat eleştirisi, gün 760), Block 39 (iki pekiştirme haftası + sınav stratejisi + **gün 780 DELF B2 mock** ve kurs kapanışı). Kapanış konuşması gün 779'un REVIEW bölümünde. Hafta 152'de *une table ronde* çakışması *un colloque* ile değiştirildi. Doğrulayıcı **156 dosya, 0 hata, 0 uyarı**; gün 1–780 ve 39 sınavın tamamı API'de hatasız; **300 pytest** yeşil; dedupe planı temiz; audit 0 hata.
- **İlerleme (2026-10-18, on yedinci oturum):** **Faz 6: Block 33–36 paralel yazıldı (hafta 129–144, toplam 3600 aktif kelime).** Block 33 (özet ve aracılık: özet, B2'de dolaylı anlatım, mediation, iki kaynaktan sentez, gün 660), Block 34 (radyo-TV: haber bülteni, tartışma programı, belgesel, not alma, gün 680), Block 35 (*ne* explétif üretimde; imparfait du subjonctif ve edebî zamanlar yalnızca tanıma, gün 700), Block 36 (uzmanlık teması 1 — iş hayatı: işe alım, toplantı/çatışma, kariyer değişikliği, proje sunumu, gün 720). 2+2+3+3 = 10 kelime çakışması sonraki haftalarda değiştirildi. Doğrulayıcı **144 dosya, 0 hata, 0 uyarı**; gün 641–720 ve dört sınav API'de hatasız; **300 pytest** yeşil.
- **İlerleme (2026-10-18, on altıncı oturum):** **Faz 6: Block 29–32 paralel yazıldı (hafta 113–128, toplam 3200 aktif kelime).** Block 29 (ileri bağlaçlar: *en revanche / or / il n'empêche que*, *dans la mesure où / sous prétexte que*, *par ailleurs / en outre / quant à*, gün 580), Block 30 (nominalisation ve rapor üslubu, gün 600), Block 31 (250 kelimelik tartışma yazısı: tez/karşı tez/sentez, gün 620), Block 32 (resmî mektuplar: şikâyet, ihtar, motivasyon mektubu, gün 640). 4+8+15+10 = 37 kelime çakışması sonraki haftalarda değiştirildi. Doğrulayıcı **128 dosya, 0 hata, 0 uyarı**; gün 561–640 ve dört sınav API'de hatasız; **300 pytest** yeşil.
- **İlerleme (2026-10-18, on beşinci oturum):** **Faz 6: Block 25–28 paralel yazıldı (hafta 97–112, toplam 2800 aktif kelime) — B2 başladı.** Block 25 (okuma Fransızcası: passé simple ve subjonctif passé tanıma, makale okuma, gün 500), Block 26 (DELF B1 hazırlığı: CO/CE, 160–180 kelimelik yazı, konuşma, **gün 520 DELF B1 denemesi**), Block 27 (ileri subjonctif: üstünlük/restriktif relatiflerde, *quoi que / qui que / où que / quel que soit*, *le fait que*, gün 540), Block 28 (ettirgen *faire / laisser / se faire* + mastar, algı fiilleri, gün 560). Kelime çakışmaları (3+2+çok sayıda) sonraki haftalarda değiştirildi; *en revanche* üç yerde *par contre* yapıldı (blok 29'un konusu). Bilinen örtüşme: hafta 108'de *certes / néanmoins / toutefois / or* argüman bağlacı olarak önceden tanıtılıyor, hafta 113'te tam set olarak öğretiliyor. Doğrulayıcı **112 dosya, 0 hata, 0 uyarı**; gün 481–560 ve dört sınav API'de hatasız; **300 pytest** yeşil.
- **İlerleme (2026-10-18, on dördüncü oturum):** **Faz 6: Block 21–24 paralel yazıldı (hafta 81–96, toplam 2400 aktif kelime).** Block 21 (nominalisation, üç *si* tipi + conditionnel passé, gün 420), Block 22 (gérondif, participe présent, futur antérieur ve zaman cümleleri, gün 440), Block 23 (*pour que / avant que / jusqu'à ce que / sans que*, *lequel / auquel*, belgisizler, gün 460), Block 24 (konuşma Fransızcası, söylem belirteçleri, deyimler/register, otantik dinleme, gün 480). 9+4 = 13 kelime çakışması sonraki haftalarda değiştirildi; en revanche gibi B2 bağlaçları 81–96'da hiç yok; gérondif 81–84'te, futur antérieur 81–86'da, *pour que* 81–88'de, *lequel* 81–89'da görünmüyor. Doğrulayıcı **96 dosya, 0 hata, 0 uyarı**; gün 401–480 ve dört sınav API'de hatasız; **300 pytest** yeşil.
- **Sıradaki iş:** Müfredat ve seviye sınavları tamam. Kalan isteğe bağlı işler: (1) udit_curriculum.py'nin 34 bilgilendirici kapsam notunu temizlemek, (2) Curriculum_Framework.md faz tablolarının son hâlinin gözden geçirilmesi. Yeni bir oturumda önce HANDOFF.md okunmalı.
- **Yeni gereksinim (2026-10-18):** Uygulamanın başına **seviye seçme/giriş sayfası**; her üst seviyeden önce o seviyeye uygun **geçiş sınavı**; sınav geçilmeden üst seviyeye geçiş yok. Ayrıntı: Faz 5.5.
- **İnceleme (2026-10-18, on altıncı oturum):** **Public repo + distro hazırlık denetimi (önce salt okunur, sonra onaylı 3 iş yapıldı; dağıtım kararı verilmedi).** Bulgular: repoda **LICENSE ve README yoktu** → `LICENSE` (MIT + üçüncü taraf notları: piper-tts GPL teyidi, edge-tts unofficial uç, `models/` repo dışı; DELF bağlantısızlık notu) ve `README.md` (VS Code'suz kurulum, anahtar yönetimi, müfredat özeti) eklendi; kodda gömülü gerçek anahtar yok, `data/api.key` / `data/api.txt` / `french_tutor.db` / `models/` / `audio_cache/` `.gitignore`'da; **git geçmişinde secret taraması şart** (`french_tutor.db` ve düz metin `data/api.txt` bir dönem izlendi, eski commit'lerde kalıntı olabilir); müfredat özgün (kurgusal diyaloglar, uydurma başlıklar; Balzac/Hugo ad düzeyinde); frontend'de CDN/font/görsel bağımlılığı yok. `static/app.js`'teki localhost telemetri kalıntıları (`#region agent log`, 3 blok) **temizlendi** (`addTTSButtonsToExamples()` korundu). Distro tarafı: proje VS Code'a bağımlı değil (`.vscode/` task/launch yok); DPAPI şifreleme + `tools/set_api_key.py` + sızdırmaz log mevcut (`core/secrets.py`, `core/config.py`, `GET /api/llm/status`); **açık işler (planda kaldı, kodlanmadı):** tarayıcıdan anahtar girişi (Settings ekranı + şifreleyip `data/api.key`'e yazan POST ucu), Windows-dışı şifreleme, `start_server.py` prod profili (`--reload` kapalı, `127.0.0.1`), CPU `requirements` profili.

### 1.1 DEVAM EDEN İŞ — ses temposu + yavaş mod (2026-10-21)

> **Oturum kapatıldı, devam edilecek yer burası.** Kod `f61b8eb` ile commit edildi; açık kalan tek şey kullanıcının tarayıcıda dinleyip onaylaması (aşağıdaki 4–5. maddeler). Yeni oturumda önce: `python start_server.py` (veya `.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000`), `.env`’de `TTS_ENGINE=pocket`, `TTS_VOICE_F=pocket-fr-anna`, `TTS_VOICE_M=pocket-fr-charles`; sonra `#day=51`.

**Şikâyet (kullanıcı, gün 51):** “Tu t'es levé tard samedi ? hep yavaş — Et samedi soir ? hep hızlı; ikisini de Léa okuyor.” Yani satır bazında hız tutarsızlığı, ses/buton bazında değil.

**Teşhis (ölçümle):**
1. `playbackRate` yolu sağlamdı (temiz Chromium: 🔊 1.00, 🐢 0.75; satır satır doğrulandı) ama tarayıcı eski `app.js`’i çalıştırınca başlık yok sayılıyordu → `/static` `no-cache` + `?v=<mtime>` + başlıkta **build damgası** (commit `2b393ca`, `5cb3815`).
2. Asıl neden: **pocket her istekte farklı “take” üretiyor** ve sesler farklı tempoda. Silero + enerji kapısıyla ölçüm (harf/sn, sessizlik hariç): aynı gün içinde **13.1–20.3 harf/sn**, kadın ses 13–16, erkek ses 17–20. 2.96 s’lik bir take’in yavaş hâli (×1.333 = 3.95 s) kadın sesin normal hızına denk geliyor → “yavaş hiç yavaş değil” algısı.
3. Ayrıca 0.85 (eski `-15%`) kulağa fark ettirmiyordu; `-25%` yapıldı.

**Yazılan kod (commit edilmedi):**
- `services/tts/stretch.py` — WSOLA zaman germe (perde korunur; 16-bit PCM WAV; faktör 1.333 için 2.00 s → 2.67 s, perde 440 Hz → 437.6 Hz ölçüldü).
- `services/tts/tempo.py` — `count_letters`, `speech_seconds` (Silero ile enerji kapısının **küçüğü**), `letters_per_second`, `tempo_factor` (kırpma 0.85–1.25), `POLICY_VERSION="2"`.
- `services/tts/service.py` — tek geçişte **tempo normalizasyonu + yavaş germe**; önbellek anahtarı `n2-16:<rate>` (tempo politikası anahtarda, eski kayıtlar karışmaz); `TTS_SLOW_STRATEGY=bake` varsayılan, `playback` ve `engine` hâlâ seçilebilir.
- `core/config.py` — `TTS_SLOW_STRATEGY` varsayılanı `bake`; yeni `TTS_TEMPO_NORMALIZE`, `TTS_TEMPO_TARGET=16.0`, `TTS_TEMPO_MIN_FACTOR=0.85`, `TTS_TEMPO_MAX_FACTOR=1.25`.
- `services/tts/base.py` — `SynthesisResult.stretch`; `routers/speaking.py` — `X-TTS-Stretch` başlığı.
- `static/curriculum.js` — durum satırı hangi hızın çaldığını yazar (“🐢 Slow playback (0.75×)”); `static/app.js` + `templates/index.html` + `static/style.css` — `build <n>` damgası.
- Testler: `tests/test_tts_stretch.py` (10), `tests/test_tts_tempo.py` (13), `tests/test_pocket_tts.py` güncellendi (autouse: tempo kapalı).

**Ölçülen sonuç (canlı API, gün 51 diyaloğu):** normal **13.4–16.0** harf/sn (hedef 16), yavaş **11.6–13.5**; her satırda yavaş, kendi normalinden %20–25 daha uzun. /api/audio/tts TTS testleri: **70 geçti**.

**KALDIĞIM YER — sıradaki adımlar (sırayla):**
1. [x] **Tam test koşusu:** `python -m pytest -q` → **503 passed, 4 skipped**; `python tools/validate_curriculum.py` → **156 dosya, 0 hata, 89 uyarı** (uyarılar önceden beri var, ses/rol uyuşmazlıkları).
2. [x] **Dokümantasyon:** `.env.example` (`TTS_SLOW_STRATEGY=bake`, `TTS_TEMPO_*`), `README.md` (motor tablosu), `HANDOFF.md` (Remaining work §0), §9 değişiklik günlüğü.
3. [x] **Commit:** `f61b8eb` — “tts: keep one tempo per lesson and put the slowdown inside the audio” (kod + testler + doküman). Çalışma ağacında yalnızca kullanıcının kendi hafta düzenlemeleri kaldı, onlara dokunulmadı.
4. [x] **Sunucu yeni kodla çalışıyor** (`TTS_ENGINE=pocket`, `TTS_VOICE_F=pocket-fr-anna`, `TTS_VOICE_M=pocket-fr-charles`); gün 51 API ölçümü yukarıdaki gibi. Kalan: **tarayıcıda kullanıcı doğrulaması** (build damgası + durum satırı + iki buton).
5. [ ] **Kullanıcı geri bildirimi:** hâlâ satır arası fark duyulursa `TTS_TEMPO_MIN_FACTOR/MAX_FACTOR` aralığını 0.80–1.35’e aç veya `TTS_TEMPO_TARGET`’ı 14’e düşür (tek env satırı, kod değişikliği yok).
6. [ ] **Önbellek hijyeni (opsiyonel):** yeni `n2-` anahtarları eski kayıtları kullanmaz; `audio_cache/` eski girdileri temizlenebilir. Isıtma için `tools/prerender_audio.py`.
7. [ ] **ERTELENEN (en son):** `Emre` → `Jérôme`. Dokunulacaklar: `curriculum/weeks/*.md` (~110 dosya), `static/curriculum.js` (14 yer), `Curriculum_Framework.md`, `tests/test_grading.py`, `tests/data/llm_eval.json`, `tools/verify_*.py`. **Dokunma:** `.artifacts/` ve kullanıcının hâlâ düzenlediği ~150 hafta dosyası.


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
- **Pilot (deneme dersleri):**
  - `curriculum/weeks/Week_29.md`: futur simple (düzenli fiiller, düzensiz kökler ×2, tahmin ve söz) + haftalık tekrar.
  - `curriculum/weeks/Week_32.md`: -rai/-rais, davet e-postası, anons ve sesli mesaj, blok tekrarı + **blok sınavı (DELF A2 mini: CO/CE/PE/PO)**.
  - İkisi de doğrulayıcıdan 0 hata / 0 uyarıyla geçti; tüm gün tipleri (lesson, review, exam) ve tüm madde tipleri temsil ediliyor.
  - Hafta 30–31 henüz yazılmadı (Faz 6). Hafta 32 onların konularını (quand/si + futur, conditionnel) biliniyor varsayıyor.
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
| Ücretsiz kalite yükseltme (opsiyonel) | Gemini Flash TTS, Gemini API ücretsiz katmanı (eski kurulumdaki ücretsiz Gemini anahtarı yeterliydi; **anahtar 2026-10-18'de öldü, silindi — bu seçenek kullanılmadı**) | İngilizce kalite sıralamasında edge/Azure seslerinin üstünde; 2 konuşmacılı diyalog modu. Ücretsiz katman kotası doğrulanmadı ve verileri ürün geliştirmede kullanılabiliyor (müfredat metni için sorun değil). Kısa tek kelimelerde dil algılama riski |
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

### 3.2.1 Kyutai Pocket TTS (2026-10-20 eklendi — deneysel, varsayılan değil)

**Ne:** [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) — ~100M sınıfı, **CPU'da**
çalışan, çevrimdışı, ses klonlayabilen akışkan TTS. Uygulamaya `services/tts/pocket_engine.py`
ile üçüncü motor olarak eklendi (`edge` varsayılan, `piper` yedek olarak **değişmedi**).

**Neden deneniyor:** edge-tts resmî olmayan bir uç (2026-10-13 kesintisi yaşandı), Piper ise
belirgin yapay. Pocket hem çevrimdışı hem de GPU'yu STT'ye bırakıyor: sentez CPU'da koşuyor,
faster-whisper'ın 4 GB VRAM'i ile yarışmıyor.

**Belirleyici sınır — hız kontrolü yok.** Model API'sinde `rate` / `length_scale` / `tempo`
gibi bir parametre **yok** (API referansı ile doğrulandı). Uygulamanın 🐢 "yavaş dinle" düğmesi
`TTS_SLOW_RATE=-15%` gönderiyor; bu motorda karşılığı yok.

- **Karar (Fikret, 2026-10-20):** yavaş okuma **mevcut motorda (edge) kalır**; Pocket yalnız
  normal hızda kullanılır. Zaman germe (WSOLA/phase vocoder) **eklenmedi** — telaffuz
  öğretiminde süreyi yapay uzatmak Fransızca prozodiyi bozar, yanlış telaffuz öğretir.
- Uygulama: `TTSEngine.accepts_rate=False` + `TTS_RATE_FALLBACK=edge`. Servis, hız isteğini
  karşılayamayan motoru atlar; **sessizce normal hızda ses döndürmez** (`TTSError` verir).
  Test: `tests/test_pocket_tts.py::test_slow_request_is_served_by_edge_not_pocket`.

**Ses kataloğu — cinsiyet ölçümle belirlendi, seçim kulakla yapıldı.** Modelle 27 hazır
Fransızca ses geliyor ama cinsiyet bilgisi yok, isimler de yanıltıcı (çok dilli ortak konuşmacılar
var). `tools/probe_voices.py` her sesle aynı cümleyi sentezleyip **medyan F0** ölçtü (erkek
≈85–155 Hz, kadın ≈165–255 Hz): 27 sesin **15'i erkek, 12'si kadın**. Ölçüm "erkek mi?" sorusunu
kesin cevaplıyor, "kulağa hoş geliyor mu?" sorusunu değil — o yüzden 27 örnek dinlendi. Katalog
(2026-10-20) **4 erkek + 4 kadın**, perde aralığına yayılmış sekiz ses:

| Ses id | Model sesi | F0 | Cinsiyet | Rol |
|--------|-----------|----|----------|-----|
| `pocket-fr-charles` | charles | 72 Hz | erkek | **erkek varsayılan** (`POCKET_VOICE_M`) |
| `pocket-fr-peter` | peter_yearsley | 87 Hz | erkek | alternatif |
| `pocket-fr-jean` | jean | 94 Hz | erkek | alternatif |
| `pocket-fr-george` | george | 109 Hz | erkek | alternatif |
| `pocket-fr-caro` | caro_davy | 166 Hz | kadın | alternatif |
| `pocket-fr-eve` | eve | 176 Hz | kadın | alternatif |
| `pocket-fr-anna` | anna | 203 Hz | kadın | **kadın varsayılan** (`POCKET_VOICE_F`) |
| `pocket-fr-estelle` | estelle | 231 Hz | kadın | alternatif |

Ölçülen diğer Fransızca sesler (michael 93, daan 92, rafael 133, mary 183, fantine 195,
azelma 218 Hz vb.) katalogda değil; `POCKET_VOICES` + `POCKET_VOICE_PROMPTS`'a bir satır
eklenerek alınır. Modelin yayınlanmış varsayılanı `estelle` olduğu için kodda yalnız onun için
hazır örnek wav yedeklemesi (`FALLBACK_FRENCH_PROMPT`) duruyor.

Uygulama erkek/kadın sesi ayırdığı için (`TTS_VOICE_F`/`TTS_VOICE_M`) pocket tarafında da iki
varsayılan var: `POCKET_VOICE_F=pocket-fr-anna`, `POCKET_VOICE_M=pocket-fr-charles`. Bir istek
pocket'e düştüğünde `_voice_for_engine` **sesin cinsiyetine** göre eşler; Henri → charles,
Denise → anna.

**Yavaş mod (2026-10-20: "yavaş modu da çevirelim").** `TTS_SLOW_STRATEGY=playback` (varsayılan):
hız kontrolü olmayan motordan (Pocket) **normal hızda** sentez istenir, yanıt
`X-TTS-Playback-Rate: 0.750` başlığı ile döner ve tarayıcı sesi `playbackRate` ile yavaşlatır

### 3.2.2 Yavaş mod "normal gibi" okunuyordu (2026-10-21)

Şikâyet: "yavaş olan konuşma normal ile aynı hızda okunuyor."

**Ölçüm (headless Chromium, gerçek sayfa).** 🐢 butonu tıklandığında ses elementi
`playbackRate`'i uyguluyordu ama değer **1.0** oluyordu; sunucu `-15%` isteğine
normal hızda ses + `X-TTS-Playback-Rate: 0.850` dönüyordu. İki ayrı hata vardı:

1. **Tarayıcı önbelleği.** `/static` mount'unda `Cache-Control` yoktu; tarayıcı
   `app.js`'i saatlerce önbellekten çalıştırabiliyordu. Eski `app.js` başlığı
   okumadığı için yeni sunucu sözleşmesi sessizce yok sayılıyordu — sayfada
   `setupTTSPlayback` kaynağı eski sürümdü (`String(fn).includes('TTSClient')`
   = false). Bu, sunucu değişikliklerinin tarayıcıya hiç ulaşmaması demek.
2. **Fark çok küçüktü.** 0.85 (yüzde 15) kulağa "aynı hız" geliyordu.

**Çözüm.**

- `Cache-Control: no-cache` — `/static` (`NoStaleStaticFiles`) ve `/` yanıtlarında;
  tarayıcı her açılışta doğrular (değişmemişse 304, ucuz).
- **Sürüm damgası:** `/` sayfası `index.html`'i okuyup her `static/*.js|css`
  referansına `?v=<en yeni mtime>` ekliyor (`routers/system.py::asset_version`).
  Herhangi bir dosya değişince URL değişir; tarayıcı eski kopyayı sunamaz.
- `TTS_SLOW_RATE` varsayılanı **-15% → -25%** (playbackRate **0.75**): 2,0 s'lik
  replik 2,7 s'de okunur, "yavaş" artık duyulur.
- **Tek oynatıcı:** `static/tts-client.js` (`TTSClient.fetchSpeech/playClip/
  playSpeech`) `X-TTS-Playback-Rate`'i uygular; `app.js`'teki dört ve
  `ui-enhancements.js`'teki bir oynatıcı artık oradan geçiyor. Speaking
  sekmesine de **🐢 Slow** düğmesi eklendi (aynı yanıtı yavaş okur).

**Doğrulama (temiz profil, gerçek sayfa).** Curriculum 🐢: `rate 0.75`, 2,0 s'lik
klip 2,7 s'de; 🔊: `rate 1`; diyalog "🐢 Slow": `0.75`; Speaking 🐢: 0.75
(pocket sesiyle). 4 yeni test (475 test yeşil).
(perde korunur). Sonuç: ağ beklemesi yok, edge/Piper yok, aynı ses — ölçüm: önbellek isabeti
0,04 s, yeni metin 0,8–1,0 s (eski yol: edge'e gidiş, ilk istekte saniyeler).
`X-TTS-Rate` yine `-15%` bildirilir, yani istemci sözleşmesi değişmez.

Eski davranış `TTS_SLOW_STRATEGY=engine` ile duruyor: yavaş istek `TTS_RATE_FALLBACK` motoruna
devredilir. O yolda **ses kimliği taşınmaz**: edge'e `pocket-fr-*` id'si verilmez, cinsiyete göre
gerçek edge sesi seçilir (charles → Henri, anna → Denise) — canlı denemede yakalanan hata:
`Invalid voice 'pocket-fr-anna'` → istek sessizce Piper'a düşüyordu
(`tests/test_pocket_tts.py::test_voice_mapping_for_edge_never_leaks_a_pocket_id`).

**Piper emekli (varsayılan kapalı).** `PIPER_ENABLED=false`; varsayılan yedek motor artık
`TTS_FALLBACK=pocket` (yerel, çevrimdışı, GPU'da 4× gerçek zaman). Piper yalnız ne ağ ne Pocket
çalışan makinede açılır. Böylece yavaş düğmesi bir daha robotik sese düşmez.

**Açılışta ısıtma (`TTS_WARMUP=true`).** Pocket ağırlıkları ilk istekte yükleniyordu; artık
açılışta arka planda yükleniyor — ilk "dinle" tıklaması 6,6 s yerine **1,0 s**.

**Yazılı sayılar (2026-10-20).** Pocket modeli rakamı **harf olarak** öğrenmemiş: tokenizer `25`
girdisini `['▁', '<0x32>', '<0x35>']` (ham bayt) olarak kodluyor, `vingt-cinq` ise gerçek
token'lara düşüyor. Sonuç: `Week_01.md:74`deki `❌ "Je suis 25 ans." → ✅ "J'ai 25 ans."` satırı
seslendirildiğinde "vingt-cinq" değil anlamsız bir ses çıkıyordu ("25 duyamadım"). Çözüm
`services/tts/french_text.py`: sentezden önce `prepare_for_speech()` çalışır —

- markdown/emoji temizliği (`**`, `*`, `` ` ``, `#`, `❌`, `✅`, `→`);
- Fransızca sayı sözcükleri (0–999 999 999 999): `deux cents` / `deux cent un`,
  `quatre-vingts` / `quatre-vingt-un`, `soixante et onze` / `soixante-douze`, `mille` (tekil);
- `1er` → premier, `1re` → première, `2e` → deuxième, `80e` → quatre-vingtième;
- saat `14h30` → "quatorze heures trente", `%` → "pour cent", `€` → "euros",
  binlik ayırıcı `1 500` → "mille cinq cents", ondalık `3,5` → "trois virgule cinq".

Sentez **ve** önbellek anahtarı normalize metinle üretilir; `A1`, `v0001` gibi kimlikler
dokunulmaz. Doğrulama: aynı satırın TTS→STT turu artık "Je suis 25 ans. J'ai 25 ans." dönüyor
(öncesi anlamsız). `tests/test_tts_french_text.py` (69 test).

**Ölçüm (bu makine, RTX 3050 Ti dizüstü 4 GB):**

| Cihaz | Model | Ağırlık | Sentez | Ses süresi | RTF | Not |
|-------|-------|---------|--------|------------|-----|-----|
| CPU | `french` (varsayılan) | ~209 MB | 1,40 s | 2,88 s | 0,48× | gerçek zamandan ~2× hızlı |
| CPU | `french_24l` | ~641 MB | 4,66 s | 3,28 s | 1,42× | ~0,7× (gerçek zamandan yavaş) |
| **CUDA** | `french` | ~209 MB | **0,65–0,78 s** | 2,8–3,0 s | **0,23–0,26×** | **3,9–4,3× gerçek zaman** |
| CUDA, whisper yanında | `french` | ~209 MB | 0,77 s | 3,20 s | 0,24× | 4,1× gerçek zaman |

**Cihaz seçimi (`POCKET_DEVICE`, 2026-10-20).** Varsayılan `auto`: torch bir GPU görürse model
oraya taşınıyor, görmüyorsa CPU'da kalıyor. CUDA'da sıcak sentez **2,5× → 4,1× gerçek zaman**
hızına çıkıyor (aday 20–30 ms → 17–21 ms); model **~450 MB VRAM** kaplıyor ve faster-whisper
(`large-v3-turbo`, int8_float16) yanındayken kartta **776 MB boş** kalıyor — 4 GB yeterli.
Taşıma başarısız olursa (OOM, sürücü) motor uyarı basıp CPU'ya döner, istek düşmez. int8
`quantize` yalnız CPU'da uygulanır (x86 hilesi; GPU'da sadece dönüşüm maliyeti). STT zaten
GPU'da: `STT_DEVICE=cuda` (varsayılan), `int8_float16`, `large-v3-turbo`.

Model yükleme (cache sıcak): 2–6 s; çıktı 24 kHz mono WAV. Yükleme tembel — motor ilk istekte
yükleniyor, uygulama açılışını yavaşlatmıyor. `POCKET_LANGUAGE` ile `french` ↔ `french_24l`
geçilebilir.

**Ağırlık kapısı ve çözümü.** Klonlama ağırlıkları ve hazır sesler `kyutai/pocket-tts` deposunda
**gated** (HF girişi + şart kabulü ister). Kyutai aynı dil modellerini **ve aynı hazır ses
embedding'lerini** `kyutai/pocket-tts-without-voice-cloning` aynasında kapısız yayınlıyor. Motor
sırayla şunları dener: hazır ses adı → kapısız ayna URL'i → (yalnız estelle için) yayınlanmış
örnek wav. Sonuç: **HF hesabı olmadan Fransızca konuşuyor**; yalnız *rastgele bir wav'ı klonlamak*
gated ağırlık istiyor (`POCKET_CLONE_WAV`).

**18.2M "flagship" modeli Fransızca değil.** 2026-10-20 blogunda duyurulan küçük modeller
(`english_18m_2026-10`, `english_7m_2026-10`, `english_2m_2026-10` ve `_refl` varyantları)
**yalnız İngilizce**; açık aynadaki 26 varyant içinde Fransızca için yalnız `french` ve
`french_24l` var. Fransızca öğretmeni için 18.2M model kullanılamaz.

**Ağırlık yeri:** `models/huggingface` (`HF_HOME`, `MODELS_HF_HOME`); `models/` gitignore'da.
Dikkat: bu makinede **kullanıcı cache'i** (`~/.cache/huggingface`) ses dosyalarını yazarken
`WinError 5` veriyor (HF'nin atomik rename'i engelleniyor); motor `HF_HOME`'u proje dizinine
sabitliyor, bu yüzden üretim yolu etkilenmiyor.

**Kurulum:** `pip install pocket-tts` (PyTorch ister; **CPU build yeterli**, CUDA gerekmez).

**Doğrulama:** `python tools/verify_kyutai.py` — pocket sentez → Kyutai STT → kelime hizalama +
yavaş okuma sözleşmesi. Ses ölçümü: `python tools/probe_voices.py`.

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

### 3.3.1 Kyutai STT (2026-10-20 eklendi — **artık varsayılan motor**)

**Bilinen sınır (2026-10-20 ölçümü).** Model iki dilli (`en_fr`), Fransızca'ya zorlanamıyor
(modelde dil koşullama girişi yok; `-fr` tek dilli sürümü yayınlanmadı). Kısa ve akustik olarak
belirsiz kliplerde İngilizce'ye kayabiliyor: TTS ile üretilmiş 14 kliplik matriste **2 klip**
("Je suis étudiant." → "just so you itch your jaw.", "J'ai vingt-cinq ans." → "25 ans.").
Sessizlik öneki (0,5/1,0 s) sonucu değiştirmiyor. Buna karşılık sessizlikte/gürültüde **0 kelime**
dönüyor — faster-whisper aynı sessizlikte "Sous-titrage ST' 501" uyduruyordu. Gerçek mikrofon
kayıtlarında karşılaşılırsa `WHISPER_ENABLED=true` + `STT_ENGINE=faster-whisper` ile geri dönülür.

**VAD (2026-10-20).** Kyutai'de VAD **yok**: `moshi` paketinde VAD modülü bulunmuyor,
Kyutai hub'ında VAD modeli yayınlanmamış (API taraması, 2026-10-20). Bu yüzden motor dosyanın
tamamını dinliyordu: cümlenin etrafındaki sessizlik gecikme demek ve akış halindeki decoder
sessizliği kelime olarak uyduruyor. Önüne **Silero VAD** (MIT, ~1 MB ONNX, `onnxruntime` zaten
kurulu) eklendi — `services/stt/vad.py`. Konuşma yoksa model **hiç yüklenmiyor**.

| Durum | Önce | Sonra |
|---|---|---|
| 3 s sessizlik kaydı | 1,43 s (boş metin) | **0,01 s** (model yüklenmez) |
| 1,5 s sessizlik + cümle + 1,5 s sessizlik | 2,39 s | **1,49 s** |
| Okuma doğruluğu (4 cümle, ort.) | 0,83 | **0,89** |

Ayarlar: `STT_VAD` (varsayılan açık), `STT_VAD_THRESHOLD=0.5`, `STT_VAD_MIN_SPEECH_MS=250`,
`STT_VAD_PAD_MS=250` (başlangıç ünsüzünü kesmemek için), `STT_VAD_MODEL` (elle model yolu).
Model sırası: `STT_VAD_MODEL` → `models/silero_vad.onnx` → faster-whisper'ın paketlediği kopya →
HF indirmesi. Model yoksa VAD sessizce kapanır, transkript yine üretilir.

**Sayılar (2026-10-20).** İki motor da sayıyı **rakamla** yazıyor ("J'ai 25 ans.", "14h30")
ama müfredat **sözcükle** yazıyor ("vingt-cinq", "quatorze heures trente"). Hizalama ham
karşılaştırma yaptığı için kusursuz okunan cümle 0,57 alıyordu. `align.py` artık iki tarafı da
`prepare_for_speech()` ile genişletiyor (`expand_numbers` / `expand_reference`): `25` →
"vingt-cinq", `14h30` → "quatorze heures trente", `1500` → "mille cinq cents". Tek konuşma
token'ı birkaç kelimeye açıldığında zaman damgaları korunur. Ölçüm (TTS ile üretilmiş cümleler):
0,57 → **1,00**, yanlış sayı hâlâ `different`.

**Ne:** [Kyutai STT](https://github.com/kyutai-labs/delayed-streams-modeling) — delayed streams
modeling (DSM) tabanlı, akışkan (streaming), kelime zaman damgası üreten 1B parametreli model
(`kyutai/stt-1b-en_fr`). `services/stt/kyutai_engine.py` ile ikinci STT motoru olarak eklendi;
varsayılan **faster-whisper `large-v3-turbo` olarak kaldı** (`STT_ENGINE=faster-whisper`) ve
`STT_ENGINE=kyutai` ile geçilir. Aynı anda **tek** STT motoru kurulur, böylece 4 GB VRAM'de
faster-whisper ile yarışmaz.

**Neden deneniyor:** whisper'dan farklı bir hata profili (DSM, 0,5 s gecikmeyle akışkan çözümleme,
kelime zamanlaması doğal olarak geliyor) ve Türkçe/Fransızca öğrenen için "kelime kelime vurgulama"
senaryosunda daha ucuz bir akış.

**Ölçüm (bu makine, RTX 3050 Ti 4 GB, bfloat16, CUDA):**

| Ölçüm | Değer |
|-------|-------|
| Ağırlıklar | 1,9 GB model + 367 MB mimi codec ≈ 2,3 GB (`models/huggingface`, gitignore) |
| Yükleme | 8–11 s (ilk seferde indirme hariç) |
| Hız | 3,76 s ses → 2,98 s (**RTF 0,79×**); 2,64 s ses → 1,51 s (**RTF 0,57×**) |
| Kelime zamanlaması | var (kelime başı/sonu), **kelime başına olasılık yok** (`temp=0`) |
| Noktalama | model veriyor (`Bonjour,` `aujourd'hui?`), kelimeye yapıştırılıyor |

**Transkript kalitesi:** iki örnek cümlede faster-whisper ile **anlamca aynı** metin
(`Bonjour, je m'appelle Jean. Comment allez-vous aujourd'hui?`); farklar yalnızca noktalama ve
bileşik kelime bölünmesi (`m'appelle`, `allez-vous`). Hizalama katmanı bu yüzden daha az "different"
üretiyor.

**Kelime zamanlaması düzeltmesi (ölçümle bulundu).** DSM metni sesin 0,5 s gerisinden üretiyor;
dosya sonunda yeterli kuyruk verilmezse **son kelimeler sessizce düşüyordu** ("aujourd'hui?" kayıptı).
Çözüm: akışın sonuna `TAIL_FLUSH_SECONDS = 1,0 s` yapay sessizlik ekleniyor. Bu kez de model bu
sessizlik sırasında ürettiği kelimeleri **sesin dışına** yerleştiriyordu (son kelime +1,02 s taşma).
Çözüm: `fit_word_timings()` zaman çizelgesini sesin süresine orantılı olarak sığdırıyor (sıra ve
göreli uzunluk korunur, taşma 0,00 s). Whisper'a göre sapma ±0,2 s (ilk kelimeler), kuyrukta
+0,3–0,5 s — **vurgulama için yeterli, fonem puanlaması için değil**.

**Kelime olasılığı yok → `uncertain` yok.** `temp=0` ile üretim yapıldığı için kelime başına
güven değeri yok; hizalama `correct / different / missing` üretir, **`uncertain` asla çıkmaz**.
Mevcut arayüz `uncertain` etiketini "şüpheli, dinle" anlamında kullanıyor; Kyutai seçildiğinde bu
sinyal kaybolur (bilinçli kabul, `tests/test_kyutai_stt.py` ile sabitlendi).

**Windows'ta zorunlu ayar:** moshi akış adımlarını `torch.compile` ile sarıyor; üretilen çekirdekler
Triton ister ve **Triton'un Windows yapısı yok** (`TritonMissing`). Motor, moshi'yi import etmeden
önce `NO_TORCH_COMPILE=1` ayarlıyor (moshi bu bayrağı import anında okuyor).

**Ses tensörü biçimi:** mimi kodlayıcı `[batch, kanal, zaman]` bekler; mono dosya `[1, 1, T]`.
İlk uygulamada `[T, 1]` verildiği için `AssertionError` alındı, düzeltildi ve doğrulandı
(`CompressionModel._encode_to_unquantized_latent expects audio of shape [B, C, T]`).

**Bağımlılık notu (dürüst kayıt):** `moshi` kurulurken `numpy<2.3`, `huggingface-hub<1.0`,
`aiohttp<3.12`, `safetensors<0.8` gibi üst sınırlar dayatıyor. Bu venv **bilerek** daha yeni
sürümlerde kaldı (`numpy 2.4.2`, `huggingface-hub 2.2.0`, `aiohttp 3.14.5`) ve `moshi` / `pocket-tts`
`--no-deps` ile kuruldu; kombinasyon uçtan uca doğrulandı (tam `pytest` + `verify_audio_stack.py` +
`verify_kyutai.py`). `requirements.txt` bu kararı yorumla belgeliyor.

**Ağırlık lisansı:** `kyutai/stt-1b-en_fr` CC-BY 4.0, açık erişim (kapı yok). Atıf: `NOTICE.md`.

**Doğrulama:** `python tools/verify_kyutai.py` (sentez → çözümleme → hizalama) ve
`python tools/probe_voices.py` (TTS ses ölçümü).

### 3.4 Gerçek zamanlı sesli sohbet (opsiyonel, Faz 7)

- **Önce:** "Bas-konuş" zinciri (yerel STT → DeepSeek → edge-tts) yeterli; LLM'in görevi basit konuşma. Ölçülen STT süresiyle tur başına birkaç saniye beklenir.
- **İleride ücretsiz seçenek:** Gemini 3.8 Live (ücretsiz katman).
- **Uyarı:** Konuşmadan konuşmaya modeller öğrencinin ne demek istediğini anlayıp hatayı gizler; oturum kaydı sonradan yerel STT ile değerlendirilmeli.

### 3.4.1 Konuşma ve kelime sekmeleri derse bağlandı (2026-10-21)

Şikâyet: "Speaking tab'daki konular gelinen seviyeye paralel olmalı; aralarında bağlantı yok.
Vocabulary kesin öyle — A1 ilk dersteyim, gelen kelimeler uçuk."

**Teşhis.** İki sekme de müfredattan bağımsız çalışıyordu:

| Sekme | Eski davranış | Neden kopuktu |
|---|---|---|
| Speaking | 12 mekândan **rastgele** senaryo (Banka, Havaalanı…), istemde sabit "A1-A2" | Haftanın konusu, kelimesi ve dilbilgisi hiç girmiyordu |
| Vocabulary | SRS destesindeki *tüm* kartlar | Deste `studied_days`'ten tohumlanıyor; A1.2 öğrencisinin destesinde hafta 29/32 kartları vardı (deneme sırasında dokunulmuş günler) → B1/B2 kelimeleri |

**Çözüm.**

- `services/levels.py::current_focus()` — öğrencinin **bulunduğu ders**: `current_level()` (Seviyeler
  sekmesinde seçilen seviye) + o seviyenin ilk *yazılmış ama bitmemiş* günü. Eski deneme
  kalıntıları (hafta 29/32) odağı kaydırmıyor.
- `services/speaking_topics.py` (yeni) — günün **SPEAKING bölümünü** servis eder: senaryo, hedefler,
  açılış repliği, referans cümleler, günün kelimeleri. "Başka senaryo" istendiğinde LLM'e
  *haftanın konusu + kelimeleri + seviye* verilir; dilbilgisi sınırı prompt'ta yazılı. LLM yoksa
  deterministik yedek üretilir (buton ölmez; eskiden 503 dönüyordu).
- Mekân listesi seviyeye göre: A1 ev/kafe/sınıf, A2 istasyon/otel/eczane, B1+ banka/havaalanı.
- `services/vocab_practice.py` — **yeni kelimeler** yalnızca mevcut seviyenin haftalarından
  (`scope_weeks`); tekrar kartları ve quiz maddeleri korunur (SRS bozulmasın). Günlük tekrar artık
  kendi kendine hafta tohumlamıyor. `/api/vocabulary/stats` ve `practice` yanıtları `scope` alanı
  döndürür; sekme "Working on: A1.2 · week 11 « My weekend »" satırını gösterir.
- Endpoint'ler: `GET /api/speaking/scenario` (dersin kendi görevi), `GET /api/speaking/random-scenario`
  (aynı haftanın varyantı; LLM yoksa `source: "fallback"`).

**Ölçüm (bu makine, A1.2 / hafta 11 öğrencisi).** Speaking: hafta 11 "My weekend" görevi, tier 1
(read aloud), açılış "Tu t'es levé tard samedi ?", 3 hedef, 5 kelime. Varyant: "Lundi, raconte !"
(sınıf, aynı hafta). Vocabulary: günlük tekrarda yalnızca hafta 11 kelimeleri
(*s'amuser, se reposer, se promener…*), hafta 29/32 kartları elendi.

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

### 4.0 Uygulama ajanı için devir notu (Faz 1'den başla)

**Hazır olan (dokunma, kullan):**

- `tools/validate_curriculum.py` → `parse_week_file(path)` referans parser'dır.
  - Döndürdüğü yapı: `{front, days: [{day, title, meta, sections, order}]}`.
  - YAML bölümleri (`DIALOGUE`, `VOCABULARY`, `PRACTICE`, `SPEAKING`, `QUIZ`, `HOMEWORK`, `EXAM`) dict/list olarak gelir; düz metin bölümleri (`GRAMMAR`, `TR NOTE`, `CULTURE`, `REVIEW`) markdown string olarak.
  - Yükleyici bunu import etmeli (ya da `services/curriculum_service.py`'ye taşıyıp aracı oradan çağırmalı); ikinci bir parser yazılmamalı.
- Ses tarafında hazır olanlar:
  - `services/tts` (önbellekli): `/api/audio/tts` ve `/api/audio/voices`.
  - `services/stt`: `/api/audio/transcribe` ve `/api/speaking/reading-check` (referans hizalaması).
  - `tools/prerender_audio.py`.
- Pilot veri: `curriculum/weeks/Week_29.md` (gün 141–145) ve `Week_32.md` (gün 156–160). Sesleri önbellekte (293 metin × normal + yavaş).
- Format sözleşmesi: `Curriculum_Framework.md` §7 (bölüm şemaları ve madde tipleri tablosu).

**Yapılacaklar (sırayla):**

> **Durum (2026-10-18, ikinci oturum): bu liste tamamlandı.** Uygulanan dosyalar:
>
> - `services/curriculum_service.py` — `parse_week_file()`'ı (`tools/validate_curriculum.py`) yeniden kullanan yükleyici; `available_weeks()`, `week_detail()`, `day_payload()`, `find_item()`, `exam_payload()`. Parse sonucu `(yol, mtime, boyut)` ile önbelleklenir.
> - `services/answer_check.py` — normalizasyon (boşluk, büyük/küçük harf, tipografik kesme, noktalama öncesi boşluk, sondaki nokta) + aksan koruması; aksan eksikse `almost_correct`; `match` tüm çiftleri ister; `reorder` jeton sırası ya da cümle kabul eder; `write_free`/`speak_read` `pending + model_answer`.
> - `db_curriculum.py` — `quiz_attempts` ve `exam_results` (tembel `CREATE TABLE IF NOT EXISTS`, startup'ta da çağrılır).
> - `routers/curriculum.py` — `GET /api/curriculum/weeks`, `/week/{n}`, `/day/{day}`, `/exam/{day}`; `POST /api/curriculum/check`, `/exam/submit`; `GET /api/curriculum/attempts`.
> - `routers/lessons.py` — `/api/lessons/load` v3 dosyası varsa yeni yükleyiciyi kullanır, yoksa eskiye düşer; hafta aralığı 1–156; sabit yollar `{lesson_id}`'den önce.
> - `static/curriculum.js` + `static/curriculum.css` + `templates/index.html` (Lessons sekmesi) — gün seçici, diyalog (f/m ses), markdown gramer + Fransızca örneklerde 🔊, TR NOTE kutusu, kelime kartları, on iki madde tipi, kayıt/telaffuz kontrolü, sınav ekranı ve puan tablosu.
> - `tests/test_curriculum_service.py`, `test_answer_check.py`, `test_api_curriculum.py`, `test_lessons_v3.py` → 107 test yeşil.

1. **Backend:** `GET /api/curriculum/weeks` (mevcut v3 haftaları + `status`), `GET /api/curriculum/day/{day}` (gün JSON'u, `raw` alanı hariç). Hafta/gün numarası dosyadan gelir, sabit tablo yok.
2. **Cevap kontrolü (sunucu tarafı):** `POST /api/curriculum/check` (`item_id`, `answer`) → `{correct, expected, explanation}`.
   - Normalizasyon: baştaki/sondaki boşluk, çoklu boşluk, büyük/küçük harf, tipografik kesme (’ → '), Fransızca noktalama öncesi boşluk farkı, sondaki nokta.
   - Aksanlar **atılmaz** (é ≠ e); aksan eksikse "neredeyse doğru" diye ayrıca işaretle.
   - `answer` liste ise herhangi biri kabul edilir. `match` tipinde tüm çiftler eşleşmeli; `reorder` tipinde cevap listesindeki cümlelerden biri.
   - `write_free` LLM rubriğine gider (Faz 3); o gelene kadar `model_answer` gösterilsin.
3. **Frontend ders ekranı:**
   - Sıra: DIALOGUE (satır satır, her satıra 🔊; `voice: f/m` → `TTS_VOICE_F/M`) → GRAMMAR (markdown) → TR NOTE (ayrı kutu) → VOCABULARY (kart; IPA, EN, TR, örnek + 🔊) → PRACTICE → SPEAKING → QUIZ → HOMEWORK → CULTURE.
   - Tekrar günlerinde REVIEW, sınav günlerinde EXAM bölümleri gösterilir.
4. **Madde bileşenleri:**
   - `mcq`, `true_false` (vrai/faux), `fill_blank`, `translate`, `reorder` (sürükle ya da tıkla), `match`
   - `listen_mcq` / `listen_write` / `dictation`: `audio` metni TTS ile çalınır, **metin ekranda gösterilmez**
   - `read_answer`: `text` gösterilir; `text` alanı `mcq` ve `true_false` maddelerinde de olabilir (sınav CE bölümü)
   - `write_free`
   - `speak_read`: kayıt → `/api/speaking/reading-check`
5. **SPEAKING:**
   - `reference` varsa okuma kontrolü (kelime renklendirme, `/api/speaking/reading-check`).
   - `ai_role/goals/starter` ile role-play LLM'e bağlanır (Faz 3). LLM gelene kadar sadece kayıt + transkript gösterilsin.
6. **EXAM ekranı:**
   - Dört bölüm sırayla; her maddenin `points` değeri.
   - Toplam ve bölüm puanı; geçme kuralı `pass.overall` (50) ve `pass.per_section_min` (5).
   - PE/PO maddeleri (`write_free`) LLM puanlamasına kadar "değerlendirme bekliyor" olarak saklanır.
7. **Kayıt:** `quiz_attempts` tablosu (gün, madde id, cevap, doğru/yanlış, zaman). Sınav sonucu için ayrı tablo.
8. **Eski yol:** `/api/lessons/load` v3 dosyası olan haftalarda yeni yükleyiciyi kullansın, diğerlerinde eskiye düşsün. Eski `curriculum_parser.py`, `quiz_parser.py`, `curriculum_loader.py` Faz 6 bitince silinecek.

**Kabul testleri (pytest + elle):**

- `python tools/validate_curriculum.py` → 0 hata.
- Gün 141–145 ve 156–160 arayüzde açılıyor; her gün tipinde tüm bölümler görünüyor.
- Kontrol örnekleri:
  - `d141-q03` için "achèterai" doğru, "acheterai" "aksan eksik" sayılıyor.
  - `d145-p10` için "Viendras-tu chez moi samedi ?" kabul ediliyor.
  - `d141-p07` (match) ve `d141-p08` (reorder) çalışıyor.
- `listen_*` / `dictation` maddelerinde ses önbellekten geliyor ve metin görünmüyor.
- Gün 160 sınavı 100 puan üzerinden hesaplanıyor; CO + CE otomatik (50 puan), PE + PO beklemede.
- Gün 158 SPEAKING `reference` cümleleri okuma kontrolünden geçiyor.

### Faz 0 — Ortam ve temizlik (~½ gün)

- [x] `.venv`'i Python 3.12 ile yeniden oluştur. `requirements.txt`'yi sürüm sabitleyerek yeniden yaz:
  - **Çekirdek:** `fastapi`, `uvicorn[standard]`, `python-multipart`, `pydantic`, `python-dotenv`, `PyYAML`, `openai` (DeepSeek/ClinePass için).
  - **Ses:** `edge-tts>=7.3.1`, `piper-tts==1.8.0` (yedek), `faster-whisper==1.2.1`, `av<16`, `nvidia-cublas-cu12`, `nvidia-cudnn-cu12==9.*`, `soundfile`.
  - **Test:** `pytest`, `httpx`.
  - **Kaldır:** `kokoro-onnx`, `openai-whisper` (torch ~2,5 GB), `google-genai` (anahtar silindi; Gemini TTS seçeneği kullanılmadı).
  - Bu sürüm kombinasyonu bu oturumda geçici bir ortamda çalıştırıldı (§3.5).
- [x] `.env.example`'ı yeniden yaz: `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`, `TTS_ENGINE=edge`, `TTS_FALLBACK=piper`, `PIPER_VOICE`, `STT_MODEL=large-v3-turbo`, `STT_DEVICE=cuda`, `STT_COMPUTE=int8_float16`, `DEV_MODE`. (Gemini anahtarı 2026-10-18'de öldüğü için `.env.example`'dan çıkarıldı; LLM anahtarı `data/api.txt`'de durur.)
- [x] Kokoro/Piper kalıntılarını sil:
  - **Scriptler:** `check_espeak.py`, `check_voices_json.py`, `convert_voices.py`, `download_kokoro.py`, `download_voices_bin.py`, `list_kokoro_voices.py`, `list_voices.py`, `list_models.py`, `test_all_voices.py`, `test_french_tts.py`, `test_improved_tts.py`, `test_kokoro.py`.
  - **Diğer dosyalar:** `test_denise.wav`, `test_henri.wav`, `models/`.
- [x] Debug log bloklarını kaldır. `.cursor/` ve `.dirac-cache/` klasörlerini `.gitignore`'a ekle.
- [x] `french_tutor.db`'yi git takibinden çıkar (`git rm --cached`) ve basit bir yedek scripti ekle.
- [ ] (Opsiyonel) Cline için proje kökünde `.clinerules`: "önce `IS_PLANI.md` §0 ve `Curriculum_Framework.md`".
- **Kabul:** `uvicorn main:app` hatasız başlar; `python tools/validate_curriculum.py` pilotu 0 hata ile geçer.

### Faz 1 — Çekirdek döngü: yeni müfredat yükleyici + quiz (~2–3 gün)

- [x] `services/curriculum_service.py`: `tools/validate_curriculum.py` içindeki `parse_week_file()`'ı kullanan yükleyici; `curriculum/weeks/Week_NN.md` → gün JSON'u (tüm bölümler yapılandırılmış).
- [x] `/api/lessons/load` yeni yükleyiciyi kullansın. Geçiş süresince v3 dosyası olmayan haftalar için eski klasöre düşsün. Sabit 22/52 hafta sınırlarını kaldır (aralık 1–156).
- [x] Yol sırasını düzelt (sabit yollar `{lesson_id}`'den önce).
- [x] Frontend: diyalog (satır satır, f/m ses), gramer (markdown), alıştırma/quiz için tip bazlı bileşenler:
  - `mcq`, `true_false`, `fill_blank`, `translate`, `reorder`, `match`
  - `listen_mcq`, `listen_write`, `dictation`
  - `read_answer`, `write_free`, `speak_read`
- [x] Cevap kontrolü: normalize et (boşluk, büyük/küçük harf, tipografik tırnak/kesme), kabul edilen varyantlar listesi; yanlış cevaplarda `explanation` göster.
- [x] Sonuç kaydı: yeni `quiz_attempts` tablosu (gün, madde id, doğru/yanlış, cevap, zaman); etiket bazlı zayıflık takibine girdi.
- [x] Testler (pytest): parser (pilot dosyaları), cevap kontrolü, `/api/lessons/load` (FastAPI TestClient).
- **Kabul:** §4.0'daki kabul testleri (pilot Hafta 29 ve 32). → 2026-10-18'de karşılandı (§9).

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
- [x] Frontend 🔊 butonları yapısal alanlardan gelsin; regex ile "Fransızca algılama" yalnızca gramer metni için kalsın. (Yeni ders ekranı `static/curriculum.js`; alanlardan üretiyor. Eski regex yolu yalnız eski haftaların modal'ında kaldı, Faz 6'da kalkacak.)
- [ ] Kör dinleme testi (§3.2) → karar ve bu plana not.
- **Kabul:** Pilotun tüm sesleri önbellekte; butonlar anında çalıyor.

### Faz 3 — LLM katmanı: DeepSeek (~1 gün)

- [x] `services/llm.py`: OpenAI SDK, `base_url`/`model`/`api_key` `.env`'den; `chat()` + `json_call(schema)`.
  - `json_call` şemayı hem prompt'a koyar hem de yanıtı doğrular (`validate_json`: tip/aralık/enum/required/ek alan/`items`); bozuk yanıtta modele hatayı söyleyip tekrar dener, 2 denemede olmazsa `LLMJSONError`.
  - Gateway 500/timeout gibi taşıma hataları artık `LLMError`'a çevrilip bir kez daha denenir (canlı testte 500 "empty response content" bir kez görüldü).
  - `LLM_DISABLED` kill-switch'i: testler ve çevrimdışı demo anahtarı görmez (`is_configured()` false, önbellekteki istemci düşürülür).
- [x] `ai_service`, speaking, homework, exam çağrılarını `llm.py`'ye taşı; `gemini-2.5-flash` sabitlerini ve `google-genai`'yi kaldır.
  - `services/grading.py` yeni katman: `grade_writing`, `grade_speaking`, `review_homework`, `roleplay_reply`, `roleplay_feedback`.
  - `/api/curriculum/check`: `write_free` / `speak_read` artık rubrikle puanlanıyor; anahtar yoksa eskisi gibi `pending` + model cevap.
  - `/api/curriculum/exam/submit`: PE/PO rubrikle puanlanıp **kısmi puan** alıyor (`points × score/100`), sınav `completed:true` olabiliyor; anahtar yoksa sınav "yarım" kalır.
  - `/api/homework/submit` + `/api/homework/check`: gerçek DB'ye yazan rubrik incelemesi (eski imza hatası düzeldi, `get_submission_by_lesson` / `get_user_submissions` eklendi).
  - `/api/speaking/roleplay`, `/api/speaking/roleplay/feedback` yeni uçlar; `/api/speaking/feedback` uyumluluk takma adı olarak duruyor.
- [x] Prompt'lar: role-play (tier'a göre, en fazla 3 düzeltme), konuşma geri bildirimi, yazma puanlaması (rubric → JSON şeması), sınav PE/PO puanlaması.
  - Hepsi `services/grading.py` içinde; CEFR seviyesine göre yönerge (`LEVEL_GUIDANCE`), `A2` gibi sahne etiketleri de destekli.
- [x] 20–30 gerçek örnekle küçük bir değerlendirme seti (transkript + ödev + beklenen puan aralığı).
  - `tests/data/llm_eval.json`: 24 örnek (12 yazma, 6 konuşma, 6 ödev) beklenen puan aralıklarıyla; `tools/eval_llm.py` canlı çalıştırır, %80 bant hedefi.
- **Not (2026-10-18, yapılandırma doğrulandı):** base URL `https://api.cline.bot/api/v1`, model `deepseek/deepseek-v4.1-flash-1017`, yöntem OpenAI `chat.completions`; canlı istek 200 döndürdü. Gateway, OpenAI gövdesini **`{"success": true, "data": {…choices…}}`** içine sarıyor: `services/llm.unwrap()` bunu açar. `max_tokens` ≤ 5 iken gateway `500 empty response content` veriyor; `MIN_MAX_TOKENS=64` taban uygulanıyor. `services/llm.py` (chat, injectable client) ve `GET /api/llm/status` hazır.
- **Kabul:** JSON hatası ≈ 0; role-play yanıtı < 3 sn.
- **Durum (2026-10-18):** 187 pytest yeşil (4 skip: canlı LLM testleri). `json_call` şema doğrulaması + onarım turu test edildi.
- **Canlı değerlendirme (`tools/eval_llm.py`, 24 örnek):** iyi koşulda **22/24 (%92)** bant içi, kötü koşulda 16/24 (%67). Fark, puanlama kalitesinden değil **gateway'in aralıklı `500 empty response content`** hatalarından geliyor; başarılı çağrıların puanları tutarlı (ör. 4 örnekte B1.1/B1.2 metinleri 77–88, A1 metinleri 90–100).
- **Gateway istikrarsızlığına karşı alınan önlemler:** `response_format: json_object` (desteklenmezse otomatik düşer), 0,8 sn throttle, 3 deneme + üstel bekleme, 45 sn zaman aşımı (`max_retries=0`), taşıma hatalarının `LLMError`'a çevrilmesi. Yine de başarısız olursa madde `pending` kalır + `grading_error` döner; öğrenci "Check"e tekrar basarak yeniden deneyebilir, sınav "yarım" kalır ve seviye atlanmaz.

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

- [x] 15 tanımsız fonksiyonun her biri için karar: yaz ya da uç noktayı kaldır. (2026-10-18)
  - **Kaldırıldı (3):** `routers/exams.py` ve `/api/exam/*` — yerini `/api/curriculum/exam/*` aldı, seviye sınavı Faz 5.5/5.6'da yeni altyapıyla gelecek. `db_exams.py` şimdilik duruyor (artık çağıran yok).
  - **Yazıldı (12):** `homework.py` `/pending` ve `/stats` v3 ödevli günlerden (`curriculum_service.homework_days()`); `srs.py` ve `vocabulary.py` yeni kart katmanı üzerinden (aşağıdaki SRS maddesi).
  - Aynı turda bulunan 16. hata: `/api/lessons/{id}/start`, `mark_lesson_started`'ı yanlış imzayla çağırıyordu → düzeltildi. (Not: eksik-isim taraması imza uyumsuzluğunu yakalamaz; bu hata elle bulundu.)
- [x] Ödev: `HOMEWORK` bloğundan; DeepSeek rubric puanlaması (JSON). (Faz 3'te yapıldı; `/pending` ve `/stats` bu turda v3 günlerine bağlandı. Eski `lessons` tablosundaki ödevler artık listelenmiyor — Faz 6'da zaten kalkıyor.)
- [ ] Blok sınavı:
  - `EXAM` bloğundan dört bölüm. CO önbellekli sesle, CE metinle, PE LLM rubriğiyle değerlendirilir. PO'da kayıt alınır, STT ve telaffuz değerlendirmesinden geçer, LLM rubriğiyle puanlanır.
  - DELF kuralı: toplam ≥ 50/100 ve her bölümde ≥ 5/25.
  - Kalınırsa ders kilitlenmez: zayıf etiketler tekrar olarak önerilir. **Yapıldı (2026-10-18):** `/api/curriculum/exam/submit` yanıtında `review_suggestions` (zayıf konu + tekrar edilecek günler). "Farklı maddelerle tekrar sınavı" Faz 5.6'ya bağlı, henüz yok.
- [x] SRS: `VOCABULARY` bloklarından kartlar; **mevcut SM-2 korundu** (FSRS sonraya, K14). (2026-10-18)
  - `db_srs.py` yeniden yazıldı: `vocab_cards` tablosu yalnızca zamanlama durumunu tutar; kelimenin kendisi (fr/en/tr/IPA/örnek) çalışma anında hafta dosyasından okunur → tek kaynak müfredat. Eski `srs_schedule` (ders bazlı yer tutucu, 0 satır) kullanılmıyor.
  - Kartlar, en az bir maddesi denenmiş günlerden otomatik açılır (`db_curriculum.studied_days`); her gün 5 aktif kelime. `receptive` kelimeler kart olmaz.
  - `services/vocab_practice.py`: İngilizce → Fransızca soru; benzer kelimelerle (önce aynı tür) 4 şıklı ya da yazarak; cevap sunucuda `answer_check` ile kontrol edilir (aksan eksikse "almost" = geçmez, SM-2 kalite 2); cevap soruda sızmaz. Yalnızca `daily` modu kartı yeniden zamanlar (`weak`/`all` sadece sayar). `le client, la cliente` gibi iki biçimli kelimede her iki biçim kabul.
  - Eski tarih karşılaştırması (`T` biçimli ISO ↔ `CURRENT_TIMESTAMP`) sıralamayı bozuyordu; artık tutarlı ISO.
  - Ölü `db_utils.get_vocab_stats` silindi; arayüz (Vocabulary sekmesi, SRS paneli) yeni sözleşmeye uyarlandı, çift SRS güncellemesi kaldırıldı.
  - **Yanlış maddeler karta dönüşür (2026-10-18):** `/api/curriculum/check` ve sınav gönderiminde yanlış cevaplanan, kendi başına oynatılabilen quiz/sınav maddeleri (`mcq`, `true_false`, `fill_blank`, `translate`; okuma metni/ses gerektirenler hariç) `kind='item'` kart olur, ertesi gün için planlanır. Kelime ekranı ve istatistikleri yalnız `kind='word'` kartları sayar; SRS paneli ikisini de gösterir. Eski DB'lerde `kind` sütunu otomatik eklenir.
- [x] Zayıflık takibi: etiket bazında doğruluk; tekrar günlerinde öneri. (2026-10-18)
  - `services/weakness.py`: ayrı tabloya yazılmaz, `quiz_attempts`'ten türetilir (geçmiş denemeler de sayılır, iyileşen konu listeden düşer). Konu = günün ilk **konu** etiketi (`review`/`exam` gün-türü etiketleri atlanır); konu başına son 20 cevap, en az 3 cevap, <%70 = zayıf. Sınav cevapları konuya sayılmaz (sınav birden çok konuyu kapsar), beceriye (skill) sayılır.
  - `GET /api/curriculum/weaknesses` (konu + beceri); Vocabulary panelindeki "Weak Topics" artık buradan beslenir ve tekrar edilecek günleri gösterir. Eski `weakness_tracking` tablosu (eski müfredattan kalma veriler) kullanılmıyor.

### Faz 5.5 — Giriş sayfası, seviye geçiş sınavı ve seviye kilidi (~2 gün, Faz 5'ten sonra)

**Disiplin kuralı (kullanıcı kararı, 2026-10-18):** Seviye sınavı **ancak o seviyenin tüm ders günleri tamamlandığında** açılır; erken giriş yok. Bu, "sınavı görüp şansımı deneyeyim" yolunu kapatır ve müfredatı sırayla bitirmeyi zorunlu kılar.

**Hız ilkesi (kullanıcı kararı, 2026-10-18, K15):** Takvim mutlak değil, **göreli** olmalı. Öğrenci bir günü atlayabilir, bir günde birkaç ders yapabilir, basit bölümleri hızlı, zor bölümleri yavaş geçebilir, istediği dersi tekrar edebilir. Bu yüzden: hiçbir yerde tarih, günlük limit, son tarih veya seri (streak) yok; açık bir seviyenin dersleri **her sırayla** açılır (gün atlama serbest, sınav için hepsi tamamlanmalı — K8); tamamlama **kalıcıdır** (tekrar yalnızca deneme ekler, ilerlemeyi geri almaz; quiz skoru "madde başına en az bir kez doğru" üzerinden sayılır); seviyeler ders sırasına bağlıdır, `levels.yaml`'da hafta = 5 ders günü birimi.

**Kilit kuralı (K16):** Bir seviye, başlangıç seviyesinden itibaren **tamamen yazılmış** ve sınavı geçilmemiş bir önceki seviye varsa kilitlidir. Yazılmamış (eksik) bir seviyenin sınavı yapılamayacağı için sonrakini engellemez; böylece yalnız pilot yazılıyken (şu an yalnız A2.1'de Hafta 29 ve 32) uygulama kilitlenmez, Faz 6'da seviyeler tamamlandıkça kilitler kendiliğinden devreye girer. Başlangıç seviyesinin altındaki seviyeler "skipped" (gerekli değil) sayılır.

**Neden:** Uygulama açıldığında öğrenci "hangi seviyedeyim, neye başlayabilirim?" cevabını görmeli. Bir üst seviyeye geçiş, öğrenilen seviyeye uygun bir sınavı geçmeye bağlı olmalı; sınav geçilmeden üst seviye açılmamalı. (Kullanıcı isteği, 2026-10-18.)

**Seviye modeli** — tek kaynak `curriculum/levels.yaml`; kod ve arayüz buradan okur:

| Seviye | Hafta | Gün | Geçiş sınavı (gün) | Not |
|--------|-------|-----|--------------------|-----|
| A1.1 | 1–10 | 1–50 | 50 | ilk açılışta tek açık seviye |
| A1.2 | 11–20 | 51–100 | 100 | DELF A1 denemesi (çerçeve §10) |
| A2.1 | 21–34 | 101–170 | 170 | |
| A2.2 | 35–48 | 171–240 | 240 | DELF A2 denemesi |
| B1.1 | 49–76 | 241–380 | 380 | B1 ara kontrolü (hafta 76) |
| B1.2 | 77–104 | 381–520 | 520 | DELF B1 denemesi |
| B2.1 | 105–130 | 521–650 | 650 | isteğe bağlı 3. yıl |
| B2.2 | 131–156 | 651–780 | 780 | DELF B2 denemesi (kurs sonu) |

Sınırlar çerçeve §2 ile uyumlu (A1 = gün 1–100, A2 = 101–240, B1 = 241–520, B2 = 521–780); B1.1/B1.2 ayrımı hafta 76'daki ara kontrolle çakışıyor. Kesin sınırlar `levels.yaml` içinde tek yerden değişir (bkz. §5, K7).

**Blok sınavından farkı**
- **Blok sınavı** (ör. gün 160): ders akışının parçası, o 4 haftalık bloğun içeriği, `EXAM` bloğundan gelir; dersi bitirir (Faz 1'de çalışıyor).
- **Seviye geçiş sınavı**: seviyenin tamamını kapsayan ayrı sınav; **üst seviyeye geçiş kapısı**. Aynı puanlama çekirdeği ve aynı DELF kuralı kullanılır (≥50/100 ve her bölüm ≥5/25).

**Yapılacaklar**

- [x] `curriculum/levels.yaml`: seviye kodu, başlık, hafta/gün aralığı, geçiş sınavı günü, sınav dosyası.
  - Yapıldı (2026-10-18): aralıklar plandaki tabloyla birebir (A1.1 = gün 1–50 … B2.2 = gün 651–780); `weeks: [ilk, son]`, günler haftadan türetilir. Test seviye haritası da gerçek dosyayı doğruluyor.
- [x] `services/levels.py`: seviye durumu (`locked` / `available` / `in_progress` / `passed`), aktif seviye çözümü, `is_day_allowed(day)`.
  - Yapıldı: durumlar `locked` / `available` / `in_progress` / `passed` + `skipped` (başlangıç seviyesinin altı); `is_day_allowed` → `require_day_allowed` (`LevelLocked` fırlatır); `overview()`, `exam_gate()`, `level_progress()`.
- [x] `db_levels.py` + `level_progress` tablosu (`level_code`, `status`, `attempts`, `best_score`, `passed_at`, `last_exam_id`); `exam_results`'a `level_code` kolonu.
  - Yapıldı: `level_progress` (`passed` kalıcı: sonradan kötü bir deneme geçişi geri almaz). `exam_results.level_code` kolonu seviye sınavı gönderimiyle eklendi (`db_curriculum.init_tables` mevcut dosyalara `ALTER TABLE` ile ekler); seviye sınavı satırları `day=0`, `week=0` ve `level_code` ile yazılır, böylece gün sorgularına karışmaz (`exam_days()` `day > 0` süzgeci).
- [x] Uç noktalar:
  - **Yapıldı (2026-10-18):** `GET /api/levels`, `GET /api/levels/{code}/days`, `POST /api/levels/{code}/start`, `GET /api/levels/{code}/exam` (üretilen kağıt; cevap anahtarı istemciye gitmez) ve `POST /api/levels/{code}/exam/submit`.
  - `GET /api/levels` → giriş sayfası için durum listesi (kilit nedeni + son skor).
  - `POST /api/levels/{code}/start` → yalnızca açık seviyeyi aktif yapar (`app_settings.current_level`).
  - `GET /api/levels/{code}/exam` → geçiş sınavı (4 bölüm, 100 puan, DELF kuralı); kağıt tohumu `"{level}:{attempt}"`, deneme numarası `attempts + 1`.
  - `POST /api/levels/{code}/exam/submit` → ortak puanlama çekirdeği (`services/exam_grading.py`); geçince seviye `passed` **ve** `current_level` bir üste geçer, kalınca `attempts += 1` ve üst seviye kilitli kalır. `completed:false` (PE/PO beklemede) hiçbir şeyi değiştirmez: deneme sayılmaz, aynı kağıt tekrar sunulur. Aynı seviyeyi tekrar geçmek aktif seviyeyi geri çekmez.
- [x] **Sunucu tarafı kilit (asıl güvence, arayüzdeki kilit yeterli değil):** `GET /api/curriculum/day/{day}`, `/api/curriculum/week/{n}` ve `/api/lessons/load`, aktif seviyenin üstündeki günler için `403 {"detail": "level_locked", "required": "A1.2"}` döner.
  - Yapıldı: hata gövdesi `detail.code` altında (`{"detail": {"code": "level_locked", "required": "A1.2", ...}}`). Korunan uçlar: `GET /api/curriculum/day|week|exam/...`, `POST /api/curriculum/check`, `exam/submit`, `day/{n}/speaking-skip`, `POST /api/lessons/load` (v3 dalı), `/api/audio/transcribe` ve `/api/speaking/reading-check` (`day` verilirse). Kilitli günde hiçbir deneme saklanmaz (test).
- [x] **Sınav açılma şartı (sert kural, K8):** seviye geçiş sınavı, o seviyenin **tüm ders günleri tamamlanmadan** açılmaz.
  - Yapıldı: `exam_gate()` sırası: seviye kilidi → tüm günler tamam (`403 days_incomplete`, `remaining`/`total`) → sınav tanımı var mı (`404 exam_unavailable`). Durum günler üzerinden hesaplanır; istemciden "tamamlandı" bayrağını kabul eden bir uç yok (test).
  - `GET /api/levels/{code}/exam` → günler bitmemişse `403 {"detail": "days_incomplete", "remaining": 13, "total": 50}`.
  - Giriş sayfasında sınav kartı: "37/50 gün · kalan 13 gün · sınav kilitli"; kilit nedeni yazılı.
  - Durum, seviyenin aralığındaki günler üzerinden **hesaplanır**, istemciden gelen bir "tamamlandı" bayrağı kabul edilmez.
- [x] **Gün tamamlama kuralı (K13 — disiplin):** bir ders günü şu üçü sağlandığında tamamlanır:
  - **K13 onaylandı (2026-10-18).** Konuşma kanıtı sunucuda tutulur: `/api/audio/transcribe` ve `/api/speaking/reading-check` isteğe bağlı `day` alır, konuşma gerçekten yazıya dökülürse `day_marks`'a `speaking_done` yazar; mikrofon yoksa `POST /api/curriculum/day/{n}/speaking-skip` (`speaking_skipped`, tamamlamayı engellemez). Sınav günü: sınav bir kez gönderildiyse tamam. `GET /api/curriculum/week/{n}` günlere `completed` ve `speaking` ekler.
  1. `PRACTICE` + `QUIZ` bölümlerindeki tüm otomatik puanlanan maddeler en az bir kez denenmiş (`quiz_attempts` üzerinden; `item_id` bazlı, sunucu tarafı),
  2. o günün quizinde en iyi skor ≥ %70 (çerçeve §10 günlük quiz eşiği),
  3. `SPEAKING` bölümü varsa en az bir kayıt gönderilmiş; mikrofon yoksa "atlandı" işaretlenebilir (tamamlamayı engellemez, giriş sayfasında not olarak görünür).
  - Blok sınavı günleri (ör. 160): sınav bir kez gönderilmişse tamam.
  - `services/levels.py: level_progress(level)` → `{completed_days, total_days, percent, remaining_days}`; `db_curriculum.day_summary()` mevcut sorgusu temel alınır, gerekirse `day_completion` görünümü/tablosu eklenir.
- [x] **Giriş sayfası** (`static/onboarding.js`, `index.html` içinde `#level-screen`): uygulama açılışında gösterilir. Seviye kartları (açık/kilitli, son skor, "Başla" / "Devam et" / "Geçiş sınavına gir"), ilk kurulumda A1.1 seçili. Seviye seçilince Lessons sekmesine geçilir; `?screen=levels` ile geri dönülür.
  - Yapıldı (kod): Levels sekmesi ilk ve varsayılan sekme (`static/onboarding.js`); kartlarda durum, ilerleme çubuğu, Başla/Devam/Gözden geçir, sınav satırı, kilit nedeni; "Başla" seviyeyi aktif yapıp ilk bitmemiş dersi açar. Ders ekranında tamamlanan günler ✔, konuşma için "No microphone? Skip speaking". Ayrı "açık/kilitli" ilk kurulum modalı (başlangıç seviyesi seçimi) aynen duruyor. **Chrome'da elle doğrulanmadı.**
- [ ] Sınav içeriği: sabit A/B seti **yok**; sorular Faz 5.6'daki üretim hattından dinamik gelir (şablon üreteçleri + küratörlü havuz). Sınav tanımı `curriculum/exams/Level_A11.yaml` … `Level_B22.yaml`. Maddelerin ≥%60'ı o seviyenin haftalarından, kalanı önceki seviyelerden (spiral); CO sesleri `tools/prerender_audio.py` ile önbelleğe alınır.
  - **İlk parça (2026-10-18):** A2.1 tanımı (`Level_A21.yaml`) ve verisi (`data/A2.1/`) yazıldı; kağıt her denemede üretiliyor. Diğer seviyelerin tanım/verisi Faz 6'da haftalarla birlikte yazılacak (o zamana kadar `exam_unavailable`).
- [x] Sınav tekrarı: her denemede farklı maddeler (Faz 5.6 anti-repeat kuralı); öğrenci cevabı ezberleyemez.
  - Yapıldı: `exam_item_history` son 3 denemenin parmak izlerini dışlar; tohum `{level}:{attempt}` aynı denemeyi yeniden üretir (denetlenebilir). Test: ardışık 5 denemede tekrar yok.
- [x] PE/PO puanlaması LLM rubriğiyle (Faz 3 bağımlılığı). LLM yokken sınav "yarım" kalır (50 puan otomatik + 50 beklemede) ve **seviye atlanamaz** — mevcut `completed: false` kuralı bunu zaten sağlıyor.
  - Yapıldı: `services/exam_grading.py` rubrik sonucunu `points × score/100` olarak verir; LLM yoksa `completed:false`, deneme sayılmaz, `current_level` değişmez (test).
- [x] Testler: seviye/erişim matrisi, 403 guard'ları, geçme–kalma akışı, tekrar sınavı, giriş sayfası uçları; Chrome'da kilitli seviye kartı ve kilitli gün.
  - **Backend yapıldı:** `tests/test_levels.py` (45 test: seviye haritası, K13, tekrar/sıra dışı/aynı oturumda çok gün, durum/kilit matrisi, 403 guard'ları, sınav kapısı, konuşma kanıtı, `set_app_setting` gerilemesi, sınav gönderimi/geçme–kalma/yükseltme, yarım sınav, tekrar sınavı, sonuç kaydı). **Eksik:** Chrome'da kilitli kart/gün ve seviye sınavı ekranı.
- [ ] **Kabul:** (a) ilk açılışta yalnızca A1.1 açık; (b) kilitli günün API'si 403; (c) geçiş sınavı geçilmeden `current_level` değişmiyor; (d) geçince üst seviye açılıyor ve giriş sayfası güncelleniyor; (e) sınav `completed:false` iken atlama yok; (f) başarısız sınav dersi kilitlemiyor, yalnızca üst seviyeyi kilitli tutuyor; (g) **seviyenin günleri bitmeden sınav açılmıyor** (`403 days_incomplete`), son günün tamamlanmasıyla açılıyor; (h) tamamlama durumu istemciden manipüle edilemiyor.
  - **Durum (2026-10-18):** (a) *revize:* ilk açılışta seçilen başlangıç seviyesi açık, altı "skipped", üstü yalnız tamamen yazılmış seviyeler geçilince kilitli (K16); (b) ✔ test; (c) ✔ test; (d) ✔ API testi (`/api/levels` kartı `passed`, `current_level` T.2, sonraki gün 200 — arayüz yenilemesi Chrome'da); (e) ✔ test; (f) ✔ test; (g) ✔ test; (h) ✔ test.

**Sıra/bağımlılık:** İskelet (levels.yaml, `services/levels.py`, `level_progress`, `GET /api/levels`, giriş sayfası) Faz 5 ile birlikte yapılabilir. Sınav içeriği ve PE/PO puanlaması Faz 3/4'e bağlı. Ara çözüm olarak önce yalnızca **giriş sayfası + kilit görünümü** yayınlanabilir; sunucu tarafı kilit sınavlarla birlikte devreye girer.

### Faz 5.6 — Sınav maddesi üretim hattı: dinamik sorular (~3 gün)

**Sorun:** Geçiş sınavı sabit bir soru setiyle yapılırsa tekrar sınavında aynı cümle ve aynı fiil çekimi döner; öğrenci cevabı ezberler, sınav ölçmez. Sınav her girişte **farklı maddelerle ama aynı kazanımları** ölçmeli. Ayrıca sınavların kendisi de üretilmeli; bugün yalnızca iki pilot hafta var.

**Yaklaşım: hibrit — parametrik üreteç + küratörlü havuz + çevrimdışı LLM fabrikası. Sınav anında LLM çağrısı yok.** (Maliyet, gecikme ve "model yanlış cevap uydurur" riski bu üçüyle çözülür.)

**1. Parametrik üreteçler (belkemiği — çevrimdışı, deterministik)**
Her madde ailesi için sabit iskelet + doldurulabilir slotlar; cevap **veriden** hesaplanır, üreteç cevabı uydurmaz:

```
frame : "L'année prochaine, je ____ (partir) en France."
slots : verb=[partir, prendre, visiter, …] · person=[je, tu, nous, …] · tense=[futur_simple]
answer: verbs.yaml paradigma tablosundan
```

Aileler: çekim (`fill_blank`), cinsiyet/sayı uyumu, artikel/partitif, zamir yerine koyma, sözcük sırası (`reorder`), zaman seçimi (`mcq`), kelime eşleştirme (`match`), çeviri (`translate`), dinleme (`listen_mcq` / `listen_write`, cümle TTS ile üretilir), dikte.
Kombinatorik: 20 fiil × 6 kişi × 4 şablon ≈ 480 varyant/aile → tek sınavda 8–10 madde; aynı maddenin tekrarı pratikte imkânsız.

**2. Küratörlü havuz (okuma/dinleme bağlamı)**
Seviye etiketli kısa metinler ve diyalog scriptleri (`passages.yaml`, `dialogues.yaml`), her biri 5–8 soruyla. Sınavda metin seçilir, sorular içinden örneklenir. Havuz küçük olduğu için kural: seviye başına ≥6 metin / ≥24 soru ve **son 3 denemede kullanılan metin dışlanır**.

**3. Çevrimdışı LLM fabrikası (çeşitlilik yedeği, sınav anında değil)**
`tools/generate_exam_items.py --level A2.1 --family conjugation --n 40`: DeepSeek aday madde üretir → otomatik doğrulayıcı → geçenler `curriculum/exams/pools/<level>_<family>.yaml`'a yazılır. İnsan bir kez gözden geçirir. Sınav anında latency/maliyet yok.

**4. Doğrulama (LLM'e güvenmeme kuralı)**
- Cevap anahtarı **paradigma/sözlük verisinden** hesaplanır; modelin verdiği cevap anahtarı kullanılmaz.
- Ölçütler: tek doğru cevap · şıklar farklı ve aynı türden · cevap prompt içinde sızmıyor · iskelet sözlükte doğrulanmış · seviye etiketi uyumlu · `translate` için TR/EN eşleşmesi · uzunluk sınırları.
- Aynı madde havuza iki kez giremez: `fingerprint = sha256(normalize(prompt) + "|" + answer)`.

**5. Tekrar önleme (anti-repeat)**
- `exam_item_history(user_id, level_code, fingerprint, attempt_no, used_at)`.
- Üreteç `seed = "{level}:{attempt_no}"` ile tohumlanır → aynı deneme yeniden üretilebilir (denetlenebilir), farklı denemelerde maddeler değişir.
- Seçim: son 3 denemenin parmak izleri ve son 3 metin dışlanır; her bölümde **etiket kotası** korunur (ör. 4 çekim, 2 uyum, 2 sözcük sırası, 1 çeviri) → tekrarda hem farklı hem dengeli.

**6. Sınav tanımı**
`curriculum/exams/Level_A21.yaml`: bölüm başına madde sayısı, etiket kotası, süre, geçme kuralı, kullanılacak havuz dosyaları. (Sabit sınav dosyası yerine tohum + havuz.)

**7. Veri dosyaları (seviye başına; Faz 6'da haftalarla birlikte yazılır)**
`curriculum/exams/data/<level>/`: `verbs.yaml` (paradigmalar), `vocab.yaml` (sözcük, cinsiyet, örnek, çeviri, etiket), `frames.yaml` (şablonlar), `passages.yaml` (okuma), `dialogues.yaml` (dinleme), `translations.yaml` (paralel cümleler).

**8. Testler**
- Determinizm: aynı tohum → aynı sınav.
- Farklı tohum: madde parmak izlerinin ≥%90'ı değişir.
- Cevap anahtarı: 200 örnekte bağımsız çözücüyle %100 uyuşma.
- Anti-repeat: ardışık 5 denemede tekrar yok.
- Kota: etiket dağılımı tanıma uyuyor; `listen_*` sesleri önbellekte.

**9. Kabul:** (a) aynı seviyede art arda 5 girişte madde tekrarı yok; (b) her sınav aynı etiket kotasını sağlıyor; (c) tüm cevap anahtarları veriden hesaplanıyor; (d) sınav anında LLM yok (yalnız PE/PO puanlaması); (e) üreteç + havuz doğrulayıcı olmadan hiçbir madde sınava giremiyor.

**Durum (2026-10-18): ilk parça bitti — üreteç + doğrulayıcı + anti-repeat + A2.1 verisi.**

- **1. Parametrik üreteçler:** `services/exam_items.py`. Dokuz aile: çekim (`fill_blank`), uyum, artikel/partitif (kural veriden: cinsiyet/sayı), zaman seçimi (`mcq`), sözcük sırası (`reorder`), çeviri (`translate`), kelime eşleştirme (`match`), dinleme (`listen_mcq` / `listen_write`), dikte. Cevap daima veriden: `verbs.yaml` paradigması, `vocab.yaml` biçimleri, `translations.yaml` Fransızca cümlesi, `passages.yaml` slotları. Örnek birleşim: çekimde 3 şablon × 8 fiil × 4 yer, dinlemede 3 şablon × 16 kombinasyon, okumada 3 metin × (96 + 64 + 36) kombinasyon × sorular.
- **2. Küratörlü havuz:** ilk dilim — `passages.yaml` parametrik metinler (tren duyurusu, davet, festival) ve 11 soru. Kural (seviye başına ≥6 metin / ≥24 soru) henüz karşılanmıyor; metinler Faz 6'da çoğalacak.
- **3. LLM fabrikası:** başlamadı (`tools/generate_exam_items.py` yok).
- **4. Doğrulama:** `validate_item` — tek doğru cevap, şık tekrarı, cevabın prompt'ta görünmesi, `____` zorunluluğu, çözülmemiş slot, uzunluk sınırları, `match`/`reorder` bütünlüğü, `model_answer`/`rubric` zorunluluğu. Cevap anahtarı `answer_check` ile bağımsız doğrulanıyor (testte 200+ madde).
- **5. Tekrar önleme:** `exam_item_history` (user, level, attempt, fingerprint); son 3 denemenin parmak izleri dışlanır; tohum `{level}:{attempt}`; kağıt içinde aynı prompt tekrarı tercih edilmez. Kota dolmazsa eski maddeler geri döner ve `reused` sayısı raporlanır (sessiz tekrar yok).
- **6. Sınav tanımı:** `curriculum/exams/Level_A21.yaml` — CO 25 (3 dinleme + 1 yazma + 1 dikte), CE 25 (5 okuma), PE 25, PO 25; geçme 50/100 + her bölüm ≥5/25.
- **7. Veri:** `curriculum/exams/data/A2.1/` — 10 fiil (present/futur simple/imparfait), 16 isim (cinsiyet/sayı/TR), 8 sıfat (4 biçim), 16 paralel cümle (EN/TR/FR), 3 metin.
- **8. Testler:** `tests/test_exam_items.py` (12 test): aynı tohum → aynı kağıt; farklı deneme → farklı maddeler; 5 denemede son 3'ün tekrarı yok; 200+ madde kendi cevabıyla `answer_check`'ten geçiyor; doğrulayıcı 12 klasik hatayı reddediyor; A2.1 kağıdı 4×25 ve tüm maddeler geçerli; okuma cevabı kendi metninde; kota/puan hataları; public kağıt cevapsız.
- **9. Kabul:** (a) ✔ ardışık 5 denemede tekrar yok (test); (b) ✔ kotalar tanıma uyuyor; (c) ✔ tüm cevaplar veriden (bağımsız çözücü testi); (d) ✔ sınav anında LLM yok — yalnız PE/PO rubriği; (e) ✔ doğrulayıcıdan geçmeyen madde kağıda giremiyor.

### Faz 6 — Müfredat yazımı (sürekli; hafta sonları)

- [ ] Her seviye yazılırken `curriculum/exams/data/<level>/` dosyaları da yazılır (Faz 5.6: fiil paradigmaları, sözcükler, şablonlar, metinler)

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

### Faz 6.1 — Müfredatın satır satır ikinci okuması (2026-10-22 eklendi)

**Neden:** Eleştiri düzeltmeleri (Blok 1–23: `18e8ec4`, `31ba95a`, `310f2b1`) yalnızca kuzenin eleştirisindeki (`curriculum_weeks_critique.md`) bulguları uyguladı, haftaları satır satır okumadı. Blok 1'in ikinci okuması (`a625814`) eleştiride olmayan gerçek hatalar buldu: iki kadın için *contents*, *liaison* denen elision, yanlış TR NOTE (*drôle*), öğretilmeden sınavda ölçülen yer edatları, Lyon'daki gişede Lyon'a bilet, karakter ve fiyat çelişkileri. Diğer bloklarda da benzerleri olmalı.

**Sıra:** Önce mevcut iş biter (eleştiri düzeltmeleri Blok 24–39 ve `CRITIQUE_FIX_PROGRESS.md`'deki açık işler). Sonra:

- [ ] Hafta 5–156 (Blok 2–39) satır satır okunur; 4 haftalık bloklar, alt ajan yok, her blok ayrı incelenir ve kısa rapor verilir.
- Her blokta bakılacaklar:
  1. **Fransızca:** uyum, cinsiyet, elision/liaison, büyük harf, çeviri, kural ifadeleri, TR NOTE'un doğruluğu.
  2. **Öğretilmeden kullanılan ya da ölçülen:** sözcük sözlükte girilmeden önce kullanılıyor mu; quiz/sınav öğretilmemiş yapıyı ölçüyor mu; düzey üstü madde var mı (öğretilmemiş sayı, sözcük, yapı).
  3. **Sahne ve karakter tutarlılığı:** kim nerede oturuyor, nasıl biri; fiyat ve saatler sınav bölümleri arasında tutuyor mu; sahne diyalogla uyuşuyor mu.
  4. **Cevap anahtarı ve öz-kontrol soruları** öğretilen kuralla çelişiyor mu.
  5. **Tasarım ve yoğunluk** (günde birden çok yeni yapı, tekrarlanan özetler): kaydedilir, düzeltilmez.
- Yöntem: bulgu dosyada doğrulanır → katılınan düzeltilir → `tools/validate_curriculum.py` 0 hata/0 uyarı → blok başına commit (yalnız hafta dosyaları). Yardımcılar: `.artifacts/critique_fix/`.
- Kapsam dışı (ayrı karar): sözlüğe girdi eklemek ya da sözcüğü öne almak (SRS ID'leri), konuları günler/haftalar arasında yeniden sıralamak.
- Bitince: tam pytest, korpus doğrulayıcı 0/0, ses ön-üretimi (`tools/prerender_audio.py`).
- İlerleme: `CRITIQUE_FIX_PROGRESS.md`.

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
| K7 | Seviye sınırları (hafta/gün) ve geçiş sınavı günleri | **Karar (2026-10-18):** plandaki tablo `levels.yaml`'da uygulandı; sınırlar ders sırasına bağlı, takvime değil (K15) |
| K8 | Geçiş sınavına girmek için seviyenin tüm günleri bitmeli mi? | **Karar (2026-10-18):** evet, sınav ancak seviyenin **tüm ders günleri tamamlanınca** açılır; tamamlanmamışsa API `403 days_incomplete` döner |
| K13 | “Gün tamamlandı” ne demek? | **Karar (2026-10-18, onaylandı):** o günün tüm otomatik puanlanan maddeleri en az bir kez denenmiş + quiz skoru ≥%70 (madde başına en az bir kez doğru) + SPEAKING varsa en az bir kayıt (mikrofon yoksa “atlandı” işareti). Sınav günleri: sınav bir kez gönderildiyse tamam |
| K9 | Geçiş sınavı sorularını kim üretir? | **Karar:** Faz 5.6 — parametrik üreteç (belkemiği) + küratörlü metin havuzu + çevrimdışı LLM fabrikası; sabit A/B seti yok |
| K11 | Sınav sırasında LLM çağrılsın mı? | **Öneri:** hayır; yalnız PE/PO puanlaması LLM ile, maddeler çevrimdışı hazır |
| K12 | Tekrar önleme penceresi | **Öneri:** son 3 denemenin maddeleri ve metinleri dışlanır |
| K10 | Yerleştirme sınavı (placement) ile üst seviyeye atlama | Şimdilik yok; istenirse aynı sınav altyapısıyla sonra eklenir |
| K14 | SRS algoritması ve eski sınav uçları | **Karar (2026-10-18):** SM-2 korunur (FSRS sonraya); eski `/api/exam/*` kaldırıldı, sınavlar `/api/curriculum/exam/*` + Faz 5.5/5.6 |
| K15 | İlerleme takvime mi, ders sırasına mı bağlı? | **Karar (2026-10-18, kullanıcı):** göreli. Gün atlama, bir günde birkaç ders, konuya göre hız, ders tekrarı serbest; tarih/günlük limit/son tarih/seri yok; tamamlama kalıcı |
| K16 | Yazılmamış seviyeler kilit koyar mı? | **Karar:** hayır; yalnız tamamen yazılmış ve sınavı geçilmemiş önceki seviye kilitler. Pilot aşamasında uygulama kilitlenmez, Faz 6 ilerledikçe kilitler devreye girer |

## 6. Riskler

- **Cline gateway'i aralıklı 500 veriyor**; son ölçümde hata gövdesi kök nedeni gösterdi: `inference request failed: failed to invoke model 'deepseek/deepseek-v4.1-flash-1017'` → sorun bizim istemimizde değil, sağlayıcı tarafında. Aynı istek bazen geçiyor bazen geçmiyor (24 örneklik sette %67–%92). Önlemler: `json_object` modu, throttle, 3 deneme + üstel bekleme, `LLMError` sarmalaması, zarif `pending` düşüşü. Sürerse K3 yedeği devreye girer: resmî DeepSeek API (`LLM_BASE_URL` tek satır).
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
| `curriculum/weeks/Week_NN.md` | Yeni formattaki haftalar (şu an 1–16; ayrıca pilot 29 ve 32) |
| `curriculum/LEGACY_QA.md` | Eski haftalardaki kesin hatalar (satır numaralı) |
| `tools/validate_curriculum.py` | Format doğrulayıcı + referans parser |
| `Research/NEW_CURRICULUM_REDESIGNED/` | Eski (v2) haftalar — salt okunur kaynak |
| `New_Curriculum/` | v1 taslakları — eskimiş; eski AI-üretim yoluyla birlikte kaldırılacak |
| `services/curriculum_service.py` | v3 yükleyici (referans parser'ı yeniden kullanır) |
| `services/answer_check.py` | Sunucu tarafı cevap kontrolü (normalizasyon, aksan, match/reorder) |
| `routers/curriculum.py` | `/api/curriculum/*` uç noktaları |
| `services/llm.py` | Cline gateway istemcisi (OpenAI chat completions + `data` sarmalını açma) |
| `core/secrets.py` | DPAPI şifreleme/çözme, dosyaya yazma, ACL sıkılaştırma |
| `tools/set_api_key.py` | Anahtarı şifreleyip `data/api.key`'e yazan araç (--status / --from-file / --delete) |
| `curriculum/levels.yaml` | Seviye ↔ hafta/gün aralıkları ve geçiş sınavı günleri (Faz 5.5) |
| `curriculum/exams/Level_*.yaml` | Seviye sınavı tanımı (bölüm sayıları, etiket kotası, havuzlar) |
| `curriculum/exams/data/<level>/*.yaml` | Üreteç verisi: fiil paradigmaları, sözcükler, şablonlar, metinler |
| `curriculum/exams/pools/<level>_<family>.yaml` | Doğrulanmış madde havuzları |
| `services/grading.py` | LLM rubrik puanlaması: yazma, konuşma, ödev, role-play (Faz 3) |
| `tools/eval_llm.py`, `tests/data/llm_eval.json` | 24 örneklik canlı değerlendirme seti |
| `services/exam_generator.py` | Parametrik üreteçler, tohum, anti-repeat, kota |
| `tools/generate_exam_items.py` | Çevrimdışı LLM madde fabrikası + doğrulayıcı |
| `services/levels.py`, `db_levels.py`, `routers/levels.py` | Seviye durumu, K13 tamamlama, kilit/guard'lar, `level_progress`, `/api/levels*` |
| `static/onboarding.js` | Giriş (seviye seçme) sayfası |
| `.env` (git dışı) | Yerel ayarlar: `LLM_BASE_URL`, `LLM_MODEL`; anahtar burada değil |
| `db_curriculum.py` | `quiz_attempts` + `exam_results` |
| `db_srs.py` | `vocab_cards` + SM-2 (kart oluşturma, tekrar, istatistik) |
| `services/vocab_practice.py` | Kart pratiği (kelime + yanlış madde): soru üretimi, cevap kontrolü, panel istatistikleri |
| `services/weakness.py` | Konu/beceri zayıflığı (denemelerden türetilir), tekrar önerileri |
| `tests/test_vocab_srs.py` | SM-2, kart oluşumu, pratik, SRS/vocabulary/homework uçları (28 test) |
| `tests/test_weakness_cards.py` | Zayıflık takibi, yanlış madde kartları, sınav önerileri, `kind` migrasyonu (21 test) |
| `tests/test_levels.py` | Seviye haritası, K13 tamamlama, kilit matrisi, 403 guard'ları, sınav kapısı, konuşma kanıtı (36 test) |
| `static/curriculum.js`, `static/curriculum.css` | Yeni ders ekranı |
| `data/api.key` | LLM API anahtarı — **DPAPI ile şifreli**, git dışı; yalnızca bu Windows kullanıcısı çözebilir (`tools/set_api_key.py`) |
| `data/api.txt` | Eski düz metin anahtar — yalnız geçiş yedeği; migrasyondan sonra silinir |
| `French_Tutor_SRS.md` | Gereksinimler (teknoloji bölümleri Faz 3–4 sonrası güncellenecek) |
| `DATABASE_QUICK_REFERENCE.md`, `TEST_NEW_CURRICULUM.md`, `Research/*.md` | Referans dokümanlar (TEST kılavuzu Faz 1 sonrası güncellenecek) |

## 9. Değişiklik günlüğü

| Tarih | Değişiklik |
|-------|------------|
| 2026-12-19 | [x] Seviye sınavı ekranı, deneme doğrulaması, tek işlemde kayıt, derslere devam, günlük kontrol listesi, dinamik kurs planı ve ilk kurulum bağlantıları tamamlandı. Puanlama iş parçacığına taşındı. Testler geçici veritabanına alındı ve arayüz akışı testi eklendi. |
| 2026-10-17 | Proje incelemesi; plan oluşturuldu; eski planlar silindi; çerçeve v3; pilot Blok 8 |
| 2026-10-17 | Kokoro sistemden kaldırıldı; ortam Python 3.12'de yeniden kuruldu; `services/tts` (edge-tts + Piper yedeği + içerik-hash önbelleği) ve `services/stt` (faster-whisper large-v3-turbo + referans hizalaması) kuruldu; 48 pytest yeşil |
| 2026-10-18 | Pilot dersler yazıldı: `Week_29.md` (futur simple) ve `Week_32.md` (davetler + blok 8 sınavı); doğrulayıcı 0 hata / 0 uyarı; sesler `prerender_audio.py` ile önbelleğe alındı; uygulama ajanı için devir notu (§4.0) eklendi |
| 2026-10-18 | LLM anahtarı bağlandı: `core/config.py` `LLM_API_KEY` boşsa `data/api.txt`'den okur (`LLM_API_KEY_SOURCE=file`), `Settings.__repr__` anahtarı maskeler, `.gitignore` + `tests/test_config_secrets.py` sızmayı engeller |
| 2026-10-18 | LLM yapılandırması kesinleşti: `LLM_BASE_URL=https://api.cline.bot/api/v1`, `LLM_MODEL=deepseek/deepseek-v4.1-flash-1017`, OpenAI chat completions; `services/llm.py` + `/api/llm/status` eklendi, canlı istek doğrulandı (12 test) |
| 2026-10-18 | Ölü Gemini anahtarı silindi: `.env` / `.env.example` temizlendi, `settings.GEMINI_API_KEY` kaldırıldı, `/api/health` artık `llm_configured`/`llm_model` döner, rol yapma senaryosu `services/llm`'e taşındı; legacy `ai_service`/`api_helpers` tek satırlık net hata verip düşüyor |
| 2026-10-18 | LLM anahtarı artık düz metin değil: `core/secrets.py` (Windows DPAPI) + `tools/set_api_key.py`; anahtar `data/api.key`'de şifreli, `data/api.txt` migrasyonla silindi, `.gitignore` her ikisini kapsıyor |
| 2026-10-18 | Diyalog bölümüne **“Play whole dialogue”** düğmesi eklendi: satırları sırayla oynatır, okunan satırı vurgular, 🐢 yavaş modu var, tıklayınca durur; tek satır 🔊 tıklaması oynatmayı keser |
| 2026-10-18 | “Show answer” düğmesi aç/kapa oldu: gösterirken **Hide answer**, gizlerken **Show answer**; Check sonrası otomatik olarak gizli duruma döner |
| 2026-10-18 | Plana **Faz 5.5** eklendi: giriş/seviye seçme sayfası, seviye geçiş sınavları ve sunucu tarafı seviye kilidi (`curriculum/levels.yaml`, `level_progress`, `403 level_locked`); §5'e K7–K10 açık kararları işlendi |
| 2026-10-18 | Plana **Faz 5.6** eklendi: dinamik sınav maddesi üretim hattı (parametrik üreteç + küratörlü havuz + çevrimdışı LLM fabrikası, cevap anahtarı veriden, anti-repeat + etiket kotası); §5 K9 güncellendi, K11–K12 eklendi; Faz 5.5'teki sabit A/B seti kaldırıldı |
| 2026-10-18 | **K8 kararı:** seviye geçiş sınavı, seviyenin tüm günleri tamamlanmadan açılmaz (`403 days_incomplete`, giriş sayfasında "37/50 gün"); gün tamamlama kuralı K13 olarak eklendi (tüm maddeler denenmiş + quiz ≥%70 + konuşma kaydı) |
| 2026-10-18 | **Faz 3 tamamlandı.** `services/llm.json_call` (şema + onarım turu + `json_object`), `services/grading.py` (yazma/konuşma/ödev/role-play rubrikleri), `write_free`+`speak_read` ve sınav PE/PO puanlaması, ödev uçlarının düzeltilmesi, yeni role-play uçları, 24 örneklik canlı değerlendirme seti, `LLM_DISABLED` kill-switch'i, 187 test |
| 2026-10-18 | **Faz 1 tamamlandı:** `services/curriculum_service.py`, `services/answer_check.py`, `db_curriculum.py`, `routers/curriculum.py`; `/api/lessons/load` v3 geçişi ve yol sırası düzeltmesi; yeni ders ekranı (`static/curriculum.js`, `curriculum.css`, Lessons sekmesi); 107 pytest yeşil. Pilot günler 141–145 ve 156–160 arayüzde doğrulandı; gün 160 sınavı CO+CE otomatik 50 puan, PE+PO beklemede |
| 2026-10-18 | **Faz 5 (ilk yarı):** 15 tanımsız fonksiyon çözüldü (eski `/api/exam/*` kaldırıldı; ödev `/pending` ve `/stats` v3 günlerinden); `/api/lessons/{id}/start` imza hatası düzeltildi; `db_srs.py` kart tabanlı SM-2 olarak yeniden yazıldı, `services/vocab_practice.py` ve yeni Vocabulary/SRS arayüzü; plan dosyasındaki çift §10 temizlendi; 217 pytest yeşil |
| 2026-10-18 | **Faz 5 (ikinci yarı):** `services/weakness.py` (denemelerden türetilen zayıf konu/beceri, `GET /api/curriculum/weaknesses`); yanlış quiz/sınav maddeleri `kind='item'` SRS kartı oluyor; sınav yanıtına `review_suggestions`; sınav ve tekrar/sınav-günü etiketleri konu hesabından dışlandı; 239 pytest yeşil |
| 2026-10-18 | **Faz 5.5 (ilk yarı):** `curriculum/levels.yaml`, `services/levels.py`, `db_levels.py`, `routers/levels.py`; K13 gün tamamlama (kalıcı, sıra bağımsız, konuşma kanıtı sunucuda); sunucu tarafı seviye kilidi (403 `level_locked`) ve sınav kapısı (`days_incomplete`); Levels sekmesi + gün tamamlanma işaretleri + konuşma atlama; **K15 göreli ilerleme ilkesi** ve K16 kilit kuralı; Curriculum_Framework'e tempo notu; `db_core.set_app_setting` commit gerilemesi düzeltildi (ayarlar hiç kaydedilmiyordu); 274 pytest yeşil |
| 2026-10-18 | **Faz 5.5 (ikinci yarı) + Faz 5.6 (ilk parça):** `POST /api/levels/{code}/exam/submit` ve ortak puanlama çekirdeği (`services/exam_grading.py`; blok sınavı da artık onu kullanıyor); `exam_results.level_code` + migration; geçince `current_level` bir üste, yarım sınav deneme saymaz. Parametrik üreteç + doğrulayıcı (`services/exam_items.py`), anti-repeat (`db_exam_items.py`), `curriculum/exams/Level_A21.yaml` + `data/A2.1/` (10 fiil, 16 isim, 8 sıfat, 16 çeviri, 3 metin); `tests/test_exam_items.py` (12) ve `tests/test_levels.py` (45); 296 pytest yeşil |
| 2026-10-18 | **Faz 6 (ilk hafta):** `curriculum/weeks/Week_01.md` (gün 1–5, A1 "Who are you?"): être tekil/çoğul, avoir + yaş, milliyetler, c'est / il est / il y a, 25 aktif kelime, 5 günlük tam bölüm seti; doğrulayıcı 0 hata/0 uyarı; hafta listesi testleri `[1, 29, 32]`; 299 pytest yeşil |
| 2026-10-18 | **Faz 6 (Week 2):** `curriculum/weeks/Week_02.md` (gün 6–10, A1 "People and things"): -ER fiilleri, cinsiyet + tanımlı/belirtisiz tanımlık, ne…pas, sorular (intonation / est-ce que / soru kelimeleri), 25 aktif kelime; doğrulayıcı 0 hata/0 uyarı (4 dosya); hafta listesi testleri sabit listeye bağlı olmaktan çıkarıldı; 299 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 1 tamam):** `Week_03.md` (gün 11–15: sıfat uyumu ve yeri, renkler, saç/göz, kişilik, quel/combien de) ve `Week_04.md` (gün 16–20: aller + à/au/aux, vurgu zamirleri, 21–69 sayıları ve fiyatlar, blok tekrarı, DELF A1 mini sınavı 4×25); 100 aktif kelime; gün 20 sınavı API'de 100 puan/12 madde; doğrulayıcı 6 dosya 0 hata/0 uyarı; 299 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 2 tamam):** `Week_05.md`–`Week_08.md` (gün 21–40): faire/hava, prendre + ulaşım, modal + mastar; partitif, miktar, 70–100 fiyatlar, je voudrais, pas de; saat/tarih, -IR/-RE, dönüşlü fiiller; iyelik, emir kipi, venir de + gün 39 blok tekrarı + gün 40 DELF A1/A2 mini sınavı (4×25); toplam 200 aktif kelime; doğrulayıcı 10 dosya 0 hata/0 uyarı; 299 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 3 tamam):** `Week_09.md`–`Week_12.md` (gün 41–60): passé composé (avoir/être, ortaç uyumu, irregüler ortaçlar), il y a / depuis, geçmişte dönüşlü fiiller, işaret sıfatları, şehir/ülke edatları, futur proche, ne…plus/jamais/rien/personne + gün 59 blok tekrarı + gün 60 DELF A2 mini sınavı (4×25); toplam 300 aktif kelime; sınavı yazılmamış seviye artık sonrakini kilitlemiyor (`services/levels.blocking_level` + testler); doğrulayıcı 14 dosya 0 hata/0 uyarı; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 4 tamam):** `Week_15.md`–`Week_16.md` (gün 71–80): yer edatları (à côté de / en face de / entre / devant / derrière), ev odaları ve dans/sur/sous, yön tarifi + yardım isteme, davet kabul/red; tabela-ilan okuma, kısa not ve 40–60 kelimelik mesaj yazma + gün 79 blok tekrarı + gün 80 DELF A1 mini sınavı (4×25); toplam 400 aktif kelime; doğrulayıcı 18 dosya 0 hata/0 uyarı; gün 71–80 API'de hatasız, gün 80 sınavı 100 puan/12 madde; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 5–8 tamam, paralel):** `Week_17.md`–`Week_28.md` + `Week_30.md`–`Week_31.md` (gün 81–160): A1 pekiştirme + DELF A1 denemesi (gün 100), imparfait ve passé composé/imparfait (gün 120 DELF A2 mini), superlativ–relatifler–zarflar–eleştiri (gün 140 DELF A2 mini), futur simple/conditionnel ve nezaket (pilot 29–32 arası); toplam 800 aktif kelime; dört ajan paralel yazdı, kelime çakışmaları merkezi denetimle çözüldü; içerik denetiminde 4 hata düzeltildi (hafta 20 PO `speak_read`, erken superlativ/futur simple, belirsiz konuşma hedefi); doğrulayıcı 32 dosya 0 hata/0 uyarı; gün 81–160 payload'ları hatasız; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 9–12 tamam, paralel) — A2 bitti:** `Week_33.md`–`Week_48.md` (gün 161–240): *y/en* ve yerler, doktorda gereklilik, ilişkiler ve iki zamir, randevu (gün 180); dolaylı anlatım, görüş + neden, *on/ça/tout*, forum yazısı (gün 200); fiil + *à/de* + mastar, *ne…que*, devrik soru, iş/başvuru, telefon-banka-posta-eczane (gün 220); A2 tekrarı ve dört DELF A2 kâğıdı + gün 240 DELF A2 denemesi; toplam 1200 aktif kelime; PO sınav maddeleri korpus genelinde `speak_read`'e çevrildi; erken dolaylı anlatım/"je pense que"/subjonktif örnekleri temizlendi; bilinen sapma: hafta 46 *si + imparfait → conditionnel* (müfredatta hafta 53); doğrulayıcı 48 dosya 0 hata/0 uyarı; gün 1–240 payload'ları hatasız; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 13–16 tamam, paralel) — B1 ilk yarı:** `Week_49.md`–`Week_64.md` (gün 241–320): plus-que-parfait ve anlatı bağlaçları, *dont* / *ce qui / ce que* (gün 260 DELF B1 mini); *si + imparfait → conditionnel*, hayal kurma, işaret ve iyelik zamirleri (gün 280); subjonctif présent kuruluşu ve düzensizleri, *il faut que* / *vouloir que* (gün 300); duygu ve görüş subjonktifi, neden-sonuç bağlaçları, görüş yazısı (gün 320); toplam 1600 aktif kelime; 35 kelime çakışması sonraki haftalarda değiştirildi; hafta 50'de erken *dont* düzeltildi; doğrulayıcı 64 dosya 0 hata/0 uyarı; gün 241–320 payload'ları ve dört sınav hatasız; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 17–20 tamam, paralel) — B1.1 bitti:** `Week_65.md`–`Week_80.md` (gün 321–400): karşıtlık/ödün/vurgu (gün 340); resmî dil, iş görüşmesi, edat alan fiiller (gün 360); B1 orta nokta tekrarı (gün 380 B1 ara sınavı); edilgen çatı, alternatifleri ve geçmişte dolaylı anlatım (gün 400); toplam 2000 aktif kelime; 29 kelime çakışması sonraki haftalarda değiştirildi; doğrulayıcı 80 dosya 0 hata/0 uyarı; gün 321–400 payload'ları ve dört sınav hatasız; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 21–24 tamam, paralel):** `Week_81.md`–`Week_96.md` (gün 401–480): medya ve pişmanlık (gün 420), zaman ve tarz (gün 440), amaç ve kesinlik (gün 460), gerçek konuşma Fransızcası (gün 480); toplam 2400 aktif kelime; 13 kelime çakışması sonraki haftada değiştirildi; doğrulayıcı 96 dosya 0 hata/0 uyarı; gün 401–480 payload'ları ve dört sınav hatasız; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 25–28 tamam, paralel) — B2 başladı:** `Week_97.md`–`Week_112.md` (gün 481–560): okuma Fransızcası ve passé simple (gün 500), DELF B1 hazırlığı ve **gün 520 DELF B1 denemesi**, ileri subjonctif / *quoi que* / *le fait que* (gün 540), ettirgen *faire/laisser* ve algı fiilleri (gün 560); toplam 2800 aktif kelime; doğrulayıcı 112 dosya 0 hata/0 uyarı; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 29–32 tamam, paralel):** `Week_113.md`–`Week_128.md` (gün 561–640): ileri bağlaçlar (gün 580), nominalisation ve rapor (gün 600), 250 kelimelik tartışma yazısı (gün 620), resmî mektuplar (gün 640); toplam 3200 aktif kelime; 37 kelime çakışması sonraki haftada değiştirildi; doğrulayıcı 128 dosya 0 hata/0 uyarı; 300 pytest yeşil |
| 2026-10-18 | **Faz 6 (Block 33–36 tamam, paralel):** `Week_129.md`–`Week_144.md` (gün 641–720): özet/aracılık (gün 660), radyo-TV ve dinleme (gün 680), *ne* explétif + edebî zamanlar tanıma (gün 700), iş hayatı teması (gün 720); toplam 3600 aktif kelime; 10 kelime çakışması sonraki haftada değiştirildi; doğrulayıcı 144 dosya 0 hata/0 uyarı; 300 pytest yeşil |
| 2026-10-18 | **FAZ 6 TAMAMLANDI (Block 37–39):** Week_145–Week_156 (gün 721–780): toplum/çevre/sağlık (gün 740), dil-edebiyat-sanat (gün 760), kapanış bloğu ve gün 780 DELF B2 denemesi; toplam 3900 aktif kelime, 156 hafta, 780 gün; doğrulayıcı 156 dosya 0 hata/0 uyarı; 300 pytest yeşil |
| 2026-10-18 | **Oturum sürekliliği:** `HANDOFF.md` (durum + sıradaki iş + kurallar) ve `tools/session_status.py` (hafta kapsamı, sıradaki hafta, aktif kelime aralığı, seviye/sınav durumu, doğrulayıcı özeti); compact/yeni oturum sonrası durum repodan okunur |
| 2026-10-18 | **Public/distro hazırlık denetimi (salt okunur, kod değişmedi, karar bekliyor):** LICENSE/README yok; gömülü anahtar yok, secret'lar `.gitignore`'da ama git geçmişi taranmalı (`api.txt`, `french_tutor.db` izleri); müfredat özgün, DELF için disclaimer gerekli; edge-tts unofficial uç, piper-tts GPL teyidi gerekli; `app.js` telemetri kalıntıları temizlenecek; DPAPI + `set_api_key.py` mevcut ama tarayıcıdan anahtar girişi, CPU profili ve prod başlatıcı eksik |
| 2026-10-18 | **Onaylı işler yapıldı:** `LICENSE` (MIT + üçüncü taraf/markalar notu) ve `README.md` (VS Code'suz kurulum + anahtar yönetimi) eklendi; `static/app.js`'teki 3 telemetri bloğu silindi (`addTTSButtonsToExamples()` korundu, kodda `7242`/`ingest` izi kalmadı). **Plana kalan açık iş:** Settings ekranından anahtar girişi (şifreleyip `data/api.key`'e yazan POST ucu) — dağıtım kararı verilene kadar kodlanmayacak |
| 2026-10-18 | **Lisans kararı: GPL-3.0-or-later.** Kullanıcı ticari beklenti olmadığını belirtti; Piper süreç içi import edildiği için proje bütünüyle aynı lisansa geçirildi. `LICENSE` yeniden yazıldı (GPL başlığı + SPDX + MIT'ten geçiş notu + üçüncü taraf + ayrıntılı atıf), resmî tam metin `COPYING`'e indirildi (35.149 bayt, gnu.org), `README.md` lisans bölümü güncellendi. Önceki revizyonlar MIT olarak yayımlandı ve o izinler geçerli. Kod değişikliği gerekmedi; Piper'ı subprocess'e taşıma seçeneği artık gerekli değil |
| 2026-10-18 | **Lisans dosya yapısı düzeltildi + ilk push:** GitHub `LICENSE`'ı "Other/NOASSERTION" algıladı (özel başlık metni). `LICENSE` artık **birebir GPL-3.0 metni** (COPYING ile aynı, 35.149 bayt); telif/geçiş notu, üçüncü taraf bildirimleri, siwis CC-BY atfı ve marka notu **`NOTICE.md`**'ye taşındı. Böylece GitHub lisansı GPL-3.0 olarak algılar. Ayrıca ilk temiz commit (`c66d052`) ve `git push --force origin master` yapıldı; uzak HEAD yerelle aynı (`bce8619 → c66d052`). Eski SHA'lar GitHub'da erişilebilir kalabilir (kullanıcı kabul etti) |
| 2026-10-18 | **Git geçmişi temizliği (public öncesi):** `git filter-repo` ile `french_tutor.db` (13+ blob, ~900 KB, kişisel çalışma verisi) ve `submissions/speaking_temp/` (2 kişisel ses kaydı) **tüm geçmişten** silindi; 74 → 70 commit (yalnız bu yollara dokunan commit'ler düştü). Öncesinde `../French_Tutor_backup_20261019_0034.bundle` yedeği alındı (5,3 MB, doğrulandı) ve iki kayıt bundle'dan diske geri kondu (artık izlenmiyor, `.gitignore` kapsamında). `origin` filter-repo tarafından kaldırıldı, geri eklendi. Doğrulama: `git rev-list --objects --all` içinde DB/kayıt yolu **yok**; izlenen `.db`/`.wav` sayısı **0**; geçmişte `api.txt` / `.env` / `data/` anahtar dosyası hiç commit'lenmemiş. **Durum:** Bu temizlikten sonra force-push yapıldı; eski commit SHA'ları GitHub'da erişilebilir kalabilir (kullanıcı kabul etti, içerik önemsiz düzeyde: 1 kısa ödev metni + 2 test kaydı). |

## 10. Silinen eski planlar (2026-10-17)
| 2026-10-20 | **Kyutai Pocket TTS + Kyutai STT eklendi (ikisi de deneysel, varsayılan değil).** TTS: `services/tts/pocket_engine.py`; 27 Fransızca sesin tamamı **F0 ile ölçüldü** (`tools/probe_voices.py`: 15 erkek, 12 kadın), 27 örnek dinlenip katalog iki sese indirildi — `pocket-fr-anna` (kadın, 203 Hz) ve `pocket-fr-charles` (erkek, 72 Hz); `POCKET_VOICE_F`/`POCKET_VOICE_M` ile cinsiyete göre eşleme. Modelde hız kontrolü olmadığı için `TTSEngine.accepts_rate=False` + `TTS_RATE_FALLBACK=edge`: yavaş istek edge'de okunur, sessizce normal hıza düşmez. Ölçüm: `french` RTF 0,48× (gerçek zamandan ~2× hızlı), `french_24l` RTF 1,42×; 18.2M "flagship" modeller **yalnız İngilizce** olduğu için Fransızca'da kullanılamıyor. Ağırlıklar gated (`kyutai/pocket-tts`) ama hazır sesler açık aynada (`pocket-tts-without-voice-cloning`) olduğundan **HF girişi olmadan** Fransızca sentez çalışıyor. STT: `services/stt/kyutai_engine.py` (`kyutai/stt-1b-en_fr`, DSM, `STT_ENGINE=kyutai`), RTF 0,57–0,79× (GPU), kelime zamanlaması var ama **kelime olasılığı yok → `uncertain` üretilmez**. Yol boyunca dört gerçek hata bulunup düzeltildi: mimi `[B,C,T]` biçimi, Windows'ta Triton yokluğu (`NO_TORCH_COMPILE=1`), dosya sonundaki kelimelerin düşmesi (+1,0 s kuyruk + `fit_word_timings` ile taşma 0,00 s) ve yavaş istekte edge'e pocket ses id'sinin verilmesi (`Invalid voice 'pocket-fr-anna'` → sessizce Piper'a düşüyordu; artık cinsiyete göre gerçek edge sesi seçiliyor). Kurulum: `torch 2.9.1+cu126`, `pocket-tts 4.0.0`, `moshi 0.2.13` (`--no-deps`; numpy/huggingface-hub sürümleri bilerek korundu). Cihaz: `POCKET_DEVICE=auto` — GPU varsa Pocket TTS CUDA'da (sıcak sentez CPU 2,5× → GPU **4,1×** gerçek zaman, ~450 MB VRAM, faster-whisper yanında 776 MB boş); STT zaten `STT_DEVICE=cuda`. Doğrulama: 335 pytest yeşil (35 yeni), `verify_audio_stack.py` (edge + Piper + faster-whisper) önce/sonra aynı sonuçları verdi, HTTP smoke, doğrulayıcı 156 dosya 0 hata. **Aynı oturumda revizyon (kullanıcı dinledikten sonra):** katalog 4 erkek + 4 kadına indirildi (charles 72, peter 87, jean 94, george 109 / caro 166, eve 176, anna 203, estelle 231 Hz); yavaş mod `TTS_SLOW_STRATEGY=playback` ile çevrimdışı oldu (normal hızda sentez + `X-TTS-Playback-Rate: 0.850`, tarayıcı `playbackRate` ile yavaşlatır, perde korunur; önbellek isabeti 0,04 s, yeni metin 0,8–1,0 s); **Piper emekli** (`PIPER_ENABLED=false`, `TTS_FALLBACK=pocket`); `POCKET_DEVICE=auto` ile GPU (2,5× → **4,1×** gerçek zaman, ~450 MB VRAM); `TTS_WARMUP=true` ile ilk tık 6,6 s → 1,0 s. |
| 2026-10-20 | **Sayılar ve işaretler artık sesletilebilir metne çevriliyor.** Pocket TTS tokenizer'ı rakamı ham bayt olarak kodluyor (`25` → `<0x32><0x35>`), yani "25" yazılı ders satırı seslendirildiğinde "vingt-cinq" değil anlamsız bir ses çıkıyordu (kullanıcı: "25 duyamadım"; kaynak `Week_01.md:74`). Yeni `services/tts/french_text.py` → `prepare_for_speech()`: markdown/emoji temizliği (❌ ✅ → `**`) + Fransızca sayı sözcükleri (0–999 999 999 999; `deux cents`/`deux cent un`, `quatre-vingts`/`quatre-vingt-un`, `soixante et onze`, `mille` tekil), `1er`→premier, `14h30`→"quatorze heures trente", `%`, `€`, binlik ayırıcı, ondalık "virgule". Sentez ve önbellek anahtarı normalize metinle; `A1`, `v0001` kimlikleri dokunulmaz. Doğrulama: aynı satırın TTS→STT turu artık "Je suis 25 ans. J'ai 25 ans." dönüyor. 69 yeni test. |
| 2026-10-20 | **faster-whisper devreden çıktı: STT artık Kyutai.** `STT_ENGINE=kyutai` varsayılan, `WHISPER_ENABLED=false` → uygulama whisper'ı hiç yüklemiyor (VRAM ve ~10 s açılış yükü kalktı). `build_engine()` whisper adı istendiğinde uyarı basıp Kyutai'ye düşer; `tools/verify_kyutai.py` karşılaştırma için `FasterWhisperEngine`'i doğrudan kurar. Kyutai kelime zaman damgası verir, olasılık vermez → okuma kontrolünde "uncertain" üretilmez. Doğrulama: `/api/speaking/reading-check` TTS ile üretilmiş cümlede kelimeleri doğru işaretliyor. |
| 2026-10-20 | **Okuma kontrolünde sayı eşleşmesi düzeltildi.** Motorlar sayıyı rakamla yazıyor, müfredat sözcükle; hizalama ham karşılaştırdığı için doğru okunan cümle 0,57 alıyordu. `services/stt/align.py` iki tarafı da `prepare_for_speech()` ile genişletiyor (`25`→"vingt-cinq", `14h30`→"quatorze heures trente", zaman damgaları korunur). Ölçüm: 0,57 → **1,00**; yanlış sayı hâlâ `different`. Ayrıca Kyutai sessizlikte/gürültüde 0 kelime dönerken faster-whisper "Sous-titrage ST' 501" ve "Merci." uyduruyordu — varsayılanı Kyutai yapmanın ikinci gerekçesi. |
| 2026-10-20 | **Kyutai önüne Silero VAD eklendi.** Kyutai'de VAD yok (`moshi`'de modül yok, hub'da model yok), motor dosyanın tamamını dinliyordu. `services/stt/vad.py` (Silero v5/v6 ONNX, `onnxruntime`) konuşmayı bulup kırpıyor; konuşma yoksa model hiç yüklenmiyor. Ölçüm: 3 s sessizlik 1,43 s → **0,01 s**, sessizlikle çevrili cümle 2,39 s → **1,49 s**, okuma doğruluğu 0,83 → **0,89**. `STT_VAD`, `STT_VAD_THRESHOLD`, `STT_VAD_MIN_SPEECH_MS`, `STT_VAD_PAD_MS`, `STT_VAD_MODEL`. |
| 2026-10-21 | **Speaking ve Vocabulary derse bağlandı.** Speaking rastgele 12 mekândan senaryo üretiyordu, Vocabulary destedeki tüm kartları gösteriyordu (A1.2 öğrencisinde hafta 29/32 kelimeleri). `levels.current_focus()` eklendi; `services/speaking_topics.py` günün SPEAKING bölümünü servis ediyor, LLM varyantı hafta+kelime+seviyeye bağlı, LLM yoksa deterministik yedek. Kelime tekrarı seviyenin haftalarıyla sınırlı, quiz maddeleri ve tekrarlar korunuyor. Yeni uçlar: `/api/speaking/scenario`, `scope` alanları. 25 yeni test. |
| 2026-10-21 | **Yavaş mod düzeltildi ("normal ile aynı hızda okunuyor").** İki kök neden: `/static` yanıtlarında `Cache-Control` yoktu, tarayıcı eski `app.js`'i çalıştırıp `X-TTS-Playback-Rate` başlığını yok sayıyordu; ve 0.85 farkı duyulmuyordu. `NoStaleStaticFiles` + `/` için `?v=<mtime>` sürüm damgası (`asset_version`), `TTS_SLOW_RATE` -15% → **-25%** (playbackRate 0.75), tek oynatıcı `static/tts-client.js` (app.js'teki 4 + ui-enhancements'taki 1 oynatıcı oradan geçiyor), Speaking sekmesine 🐢 düğmesi. Headless Chromium ölçümü: 🐢 0.75 (2,0 s klip 2,7 s), 🔊 1.0. 4 yeni test. |
| 2026-10-21 | **Sayfada build damgası + hız göstergesi.** Kullanıcı "hâlâ aynı" dediğinde hangi JavaScript'in çalıştığı tahmin edilemiyordu: `/` artık `<body data-build>` ve başlıkta `build <n>` gösteriyor, curriculum durum satırı çalan hızı yazıyor ("🐢 Slow playback (0.75×)"). Headless Chromium: normal 1.00 → "Normal playback", yavaş 0.75 → "Slow playback". 1 yeni test (commit `5cb3815`). |
| 2026-10-21 | **Kök neden bulundu: pocket her take'i farklı hızda üretiyor; yavaşlık artık ses dosyasına işleniyor (YARIM — commit edilmedi, ayrıntı §1.1).** Ölçüm: aynı gün 13,1–20,3 harf/sn (kadın ses 13–16, erkek 17–20), yani "bir satır hep yavaş, öbürü hep hızlı". `services/tts/stretch.py` (WSOLA) + `services/tts/tempo.py` (harf/sn ölçümü, kırpma) + serviste tek geçişte normalizasyon; `TTS_SLOW_STRATEGY=bake` varsayılan. Sonuç: normal **13,4–16,0**, yavaş **11,6–13,5** harf/sn. |
| 2026-10-22 | **Faz 6.1 eklendi: müfredatın satır satır ikinci okuması.** Blok 1'in ikinci okuması eleştiride olmayan hatalar buldu ve düzeltildi (`a625814`: uyum, elision/liaison, TR NOTE, öğretilmeden ölçülen yer edatları, karakter/fiyat çelişkileri). Hafta 5–156 aynı yöntemle okunacak; mevcut eleştiri düzeltmeleri (Blok 24–39) bittikten sonra başlar. |

Hepsi Geri Dönüşüm Kutusu'na gönderildi; izlenen dosyalar ayrıca git geçmişinden geri getirilebilir.

- `NEXT_SESSION.md` — oturum yapılacaklar listesi (içindeki hâlâ geçerli kurallar §0'a ve çerçeveye taşındı)
- `Implementation_Plan.md` — 12 aylık uygulama yol haritası
- `KOKORO_MIGRATION.md` — Piper → Kokoro geçiş planı (git'te yoktu)
- `Research/Curriculum_Implementation_Plan.md` — müfredat yeniden tasarım planı
- `Research/Phase_2_Detailed_12Month_Plan.md` — 12 aylık müfredat planı (geçerli yönergeleri çerçeveye taşındı)
- `Research/plan.md` — boş dosya
- `French_Tutor_SRS.md` §7 — eski yol haritası bölümü (yerine bu plana bağlantı)

## 11. Temizlik ve frontend XSS denetimi (2026-10-22)

Bu oturumda **hiçbir üretim dosyası değiştirilmedi**; bölüm salt bir denetim kaydıdır ve §11.6'daki kalan işlerin giriş noktasıdır.

### 11.1 Doğrulanan durum (ölçüm)

| Konu | Sonuç | Nasıl doğrulandı |
|------|-------|------------------|
| v3 müfredat kapsamı | **156 hafta, kesintisiz** (Hafta 1–156) | `curriculum/weeks/Week_*.md` → 156 dosya, min 1 / max 156, eksik hafta **yok**; `services/curriculum_service.py::available_week_numbers()` → 156, kesintisiz. Her hafta 5 gün = **780 gün** |
| Test taban çizgisi | **503 passed, 4 skipped** | `pytest` tam koşu |
| `Research/NEW_CURRICULUM_REDESIGNED/` | **Korunmalı** — yeni hafta üretimi için kaynak materyal | `curriculum_loader.py:20`, `curriculum_parser.py:13`, `routers/lessons.py:263`, `static/app.js:341` |
| `New_Curriculum/` (v1) | Kaldırılabilir — yalnız eski AI-üretim yolunun girdisi | `curriculum_loader.py:19`; başka canlı referans yok |

### 11.2 Ölü (dead) modül adayları — silme öncesi doğrulama gerekiyor

Taranan dosya/import grafiğine göre **hiçbir Python modülü tarafından import edilmiyor** ve canlı bir uç noktası yok:

| Modül | Durum | Kanıt |
|-------|-------|-------|
| `quiz_parser.py` | Ölü | Hiçbir router/servis import etmiyor; yalnız kendi içinde `import curriculum_loader`. Yalnız `IS_PLANI.md` içinde metinsel referans |
| `answer_validator.py` | Ölü | Hiçbir import yok; yalnız `IS_PLANI.md` içinde metinsel referans |
| `api_helpers.py` | Ölü | Hiçbir import yok; yalnız `IS_PLANI.md` içinde metinsel referans |
| `api_models.py` | Ölü | Hiçbir import yok; yalnız `IS_PLANI.md` içinde metinsel referans |
| `db_exams.py` | Ölü | Hiçbir router import etmiyor (`DATABASE_QUICK_REFERENCE.md:292` bunu 2026-10-18'de zaten teyit etmiş); sınavlar artık `db_curriculum` kullanıyor |
| `static/ui-enhancements.js` | **Etkisiz** — dosya `templates/index.html:238` ile yükleniyor ama | `UIEnhancements` nesnesi **hiçbir yerden çağrılmıyor**; `createQuizQuestion`, `createQuizFeedback`, `createLessonStatusIndicator` için **sıfır** çağrı yeri. `app.js` bu işleri kendi içinde yapıyor |

**Korunacaklar (yanlışlıkla silinmemeli):**

- `services/ai_service.py` — **silinmemeli.** `routers/lessons.py:210` `generate_lesson_from_curriculum` çağırıyor; `services/ai_service.py:215` `get_speaking_roleplay_response`; `tests/verify_phase2.py` ve `tests/test_legacy_gemini_removed.py` import ediyor.
- `services/audio_service.py` — `tests/verify_phase2.py:15` import ediyor.
- `services/prompt_manager.py`, `core/prompts.py` — `ai_service.py:25-26` ve `services/prompt_manager.py:10` kullanıyor.
- `curriculum_loader.py` — `services/ai_service.py:24` import ediyor (eski üretim yolu).
- `curriculum_parser.py` — `routers/lessons.py:20` import ediyor; v3 olmayan günler için hâlâ düşüyor.

### 11.3 Frontend XSS denetimi — 45 `innerHTML` sink'i

`static/app.js` (23), `static/curriculum.js` (15), `static/ui-enhancements.js` (6), `static/onboarding.js` (1).

**Güvenli (statik şablon / zaten kaçırılmış):**

- `curriculum.js` — `renderMarkdown()` → `inlineMd()` → **`escapeHtml()` ile kaçırıyor** (`:347-353`); `make('div', {html: ...})` yalnız bu yoldan besleniyor (`:495`). `host.innerHTML = ''` satırları (684, 785, 947, 1082, 1152, 1158, 1502, 1575, 1684, 1745, 1762, 1786) yalnız **temizleme** yapıyor. `curriculum.js` içindeki tüm LLM/grade alanları `make(..., {text: ...})` ile basılıyor → **`textContent` yolu, güvenli** (bkz. `renderFeedback`, `:1077-1120`).
- `app.js` — `escapeHtml()` (`:540`) **kelime pratiği** yolunda düzenli uygulanmış: `:648-676`, `:969`, `:1278-1288`, `:1420-1421`, `:1497-1510`, `:1581-1582`, `:1910-1917`, `:2007-2012`. `feedbackTextEl.innerHTML = text` (`:1516`) öncesi **her** dinamik alan kaçırılmış → güvenli.
- Statik hata mesajları (`:1227`, `:1231`, `:1329`, `:1654-1656`) — sabit metin, güvenli.

**⚠️ GÜVENLİK AÇIĞI — LLM/öğrenci çıktısı kaçırılmadan `innerHTML`'e basılıyor:**

| Yer | Değişken | Kaynak | Risk |
|-----|----------|--------|------|
| `app.js:1090-1099` | `${transcription}` ve `${feedback}` | `/api/speaking/feedback` → `grading.roleplay_reply` (LLM) + Whisper transkripti | **Yüksek.** Hem LLM yanıtı hem öğrenci transkripti doğrudan HTML'e giriyor. `feedback` LLM'in serbest metni; `transcription` saldırgan tarafından kontrol edilebilir (sözlü). Not: aynı ekranın **ikinci** yolu (`:2172`) doğru davranıyor — `feedbackContent.textContent = lastFeedback` |
| `app.js:1185-1192` | `${result.message}` | `/api/homework/submit` → `review_homework` (LLM `overall_feedback`) | **Yüksek.** LLM'in ödev geri bildirimi kaçırılmadan basılıyor |
| `app.js:2452-2458` → `:2465` | `${result.question}`, `${result.studentAnswer}`, `${result.correctAnswer}` | Quiz sorusu/cevabı (müfredat veya LLM) + **öğrencinin girdiği cevap** | **Orta-Yüksek.** `studentAnswer` öğrenci girdisidir → öğrenci kendi XSS'ini çalıştırabilir |
| `app.js:1748-1762` | `${lesson.title}` | `/api/lessons/load` → AI-üretimli ders başlığı | **Düşük-Orta.** Başlık LLM/müfredat kaynaklı |

**Sonuç:** `curriculum.js` (yeni ders ekranı) doğru desenli — `textContent` kullanıyor. **Eski ekran (`app.js`) LLM/öğrenci metinlerini hâlâ kaçırmadan basıyor.** Düzeltme `app.js` içinde 4 noktaya odaklanmalı: `:1090`, `:1185`, `:2452/2465`, `:1748`.

**Tercih edilen yöntem:** `escapeHtml` ile tek tek kaçırmak yerine **`textContent` + `document.createElement`**. `app.js` içinde `escapeHtml` zaten var ve kelime pratiğinde çalışıyor; her ikisi de kabul edilebilir ama `textContent` tercih edilmeli (LLM metni hiçbir zaman HTML olmamalı).

### 11.4 Frontend test altyapısı

- `package.json` **yok**; `static/escape.js` gibi bir ortak kaçış modülü **yok** (`escapeHtml` her dosyada ayrı ayrı tanımlı: `app.js:540`, `curriculum.js:110`).
- Node **v24.14.0** ve npm **11.13.0** kurulu — tarayıcı testi için kullanılabilir, ancak bağımlılık dosyası yok.
- Mevcut Python testleri frontend'i **yalnız metin olarak** kontrol ediyor (`tests/test_legacy_gemini_removed.py:35-38` dosya içeriğini okuyup assert ediyor). XSS regresyon testi için iki seçenek var: (a) Python'da statik analiz testi (sink sayımı + kaçış zorunluluğu), (b) Node + jsdom ile gerçek DOM testi. **Seçenek (a) mevcut konvansiyona uyuyor** ve ek bağımlılık gerektirmiyor.

### 11.5 Kısıtlar ve uyarılar

1. **`Research/NEW_CURRICULUM_REDESIGNED/` korunmalı** — yeni hafta içeriği için kaynak. Silinmemeli.
2. **`services/ai_service.py` silinmemeli** — `lessons.py` ve konuşma akışları canlı olarak kullanıyor.
3. **Paralel müfredat ajanı ile çakışma riski var** — `git status` şu an 60+ `curriculum/weeks/Week_*.md` dosyasında değişiklik gösteriyor. Legacy silme ve frontend düzenlemeleri bu dosyalara dokunmuyor, yine de commit alırken yalnız ilgili yolları stage et.
4. **PowerShell çıktısı ara katmanda bozuluyor** (`$` değişkenleri yutuluyor, `-c "..."` içinde Python kaçışları kırılıyor). Bu oturumda güvenilir yol: geçici `.artifacts/*.py` dosyasına yazıp çalıştırmak, ya da `read_files` aracı.

### 11.6 Kalan işler (sonraki oturum için)

- [x] **`IS_PLANI.md`'ye bu bölümü ekle** (bu oturumda yapıldı)
- [ ] `app.js:1090` — konuşma geri bildirimi: `feedback` ve `transcription` → `textContent`
- [ ] `app.js:1185` — ödev sonucu: `result.message` → `textContent`
- [ ] `app.js:2452/2465` — quiz sonuçları: `question` / `studentAnswer` / `correctAnswer` → `textContent`
- [ ] `app.js:1748` — ders başlığı → kaçır
- [ ] XSS regresyon testleri ekle (LLM geri bildirimi ve puanlama yanıtlarında HTML/script yükü)
- [ ] `lessons/load` ve `lessons/generate` uçlarını doğrula (silme sonrası)
- [ ] Yalnız **doğrulanmış ölü** modülleri sil: `quiz_parser.py`, `answer_validator.py`, `api_helpers.py`, `api_models.py`, `db_exams.py` (+ `static/ui-enhancements.js` ve `templates/index.html:238` include'u — ayrıca karar)
- [x] Odaklı testler → tam süit (`503 passed, 4 skipped` taban çizgisini koru)
- [x] `.artifacts/` altındaki geçici tarama betiklerini sil (`_dep2.py`, `_dep3.py`, `_dep4.py`, `_final2.py`, `_sinks.py`, `_sinks2.py`, `_sinks3.py`, `_cov.py` — bu oturumda silindi)


