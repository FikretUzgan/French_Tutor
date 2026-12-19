# İlerleme senkronizasyonu (progress sync) — tasarım

Tarih: 2026-12-19 · Durum: onaylandı

## Amaç

Kurs yaklaşık üç yıl sürüyor ve öğrenci ileride başka bir PC'ye geçebilir. Bu yüzden ulaşılan son aşama bulutta durmalı. Kayıt yalnız anlamlı anlarda yapılır: bir ders günü bittiğinde ve bir sınav bittiğinde. Her cevapta kayıt yapılmaz.

## Kararlar

| Konu | Karar | Gerekçe |
|---|---|---|
| Bulut yeri | Ayrı özel repo: `FikretUzgan/French_Tutor_Progress` | Kod repo'su public. İlerleme verisi cevapları, ödev metinlerini ve sınav sonuçlarını içerir. |
| Biçim | DB'nin tamamı metin olarak dökülür: `progress.sql` (SQLite `iterdump`) | Git metin farkını iyi sıkıştırır, repo üç yılda küçük kalır. Geri yükleme tek komuttur ve şema değişse de çalışır. |
| Ses kayıtları | Kapsam dışı | Uygulama konuşma kaydını diske yazmıyor. Gün kanıtı `day_marks` tablosunda. |
| Yerel klon | `data/progress/` (kod repo'sunda gitignore'da) | Proje klasörü kendi içinde kalır. |

Değerlendirilip reddedilenler: DB dosyasını binary commit etmek (repo zamanla GB'lara çıkar) ve tablo tablo JSON dışa aktarımı (fazla kod, şema değişince kırılgan).

## Bileşenler

### `services/progress_sync.py`

- Tek bir arka plan işçi thread'i ve bir kuyruk kullanır. Git komutları sırayla çalışır, hiçbir istek git'i beklemez.
- `request_checkpoint(message)` kuyruğa iş ekler. Birikmiş istekler tek commit'te birleştirilir.
- İşçinin adımları:
  1. DB'yi `progress.sql` olarak döker.
  2. `DURUM.md` yazar: seviye, son biten gün, sıradaki gün, tarih.
  3. Değişiklik yoksa durur.
  4. Değişiklik varsa `git add` ve `git commit -m <mesaj>` çalıştırır.
  5. `git push` yapar.
- `data/progress/` bir git klonu değilse özellik kapalıdır, uygulama eskisi gibi çalışır. Testlerde varsayılan olarak kapalıdır.
- Sunucu açılışında push edilmemiş commit'ler push edilir.
- Durum bilgisi `/api/health` yanıtına eklenir: son kayıt, push edilmemiş commit sayısı, uyarı.

### Tetikleyiciler

| Olay | Yer | Örnek mesaj |
|---|---|---|
| Gün tamamlanmamıştan tamamlanmışa geçti | Cevap kontrolü, konuşma kaydı/okuma kontrolü, konuşma atlama | `Gün 12 tamamlandı · A1.1 · Hafta 3` |
| Blok sınavı gönderildi | `POST /api/curriculum/exam/submit` | `Blok sınavı · Gün 25 · 62/100` |
| Seviye sınavı puanlanıp sayıldı (`completed`) | `POST /api/levels/{code}/exam/submit` | `A1.1 seviye sınavı · geçti · 78/100` |

Geçiş, kayıttan önceki ve sonraki `day_state` karşılaştırılarak bulunur. Bitmiş günü tekrar etmek, kelime tekrarı ve yarım kalmış (pending) seviye sınavı commit üretmez.

### `tools/progress_sync.py` (komut satırı)

- `setup`: bu PC'de bir kez çalışır. Özel repoyu `gh repo create --private` ile açar (repo varsa onu kullanır), `data/progress/`'a klonlar ve ilk checkpoint'i alır.
- `restore`: yeni PC'de çalışır. Repoyu klonlar, mevcut DB'yi `data/backups/`'a yedekler, DB'yi `progress.sql`'den kurar ve `DURUM.md`'yi gösterir. Sunucu kapalıyken çalıştırılır.
- `status`: son commit'i, push edilmemiş commit sayısını ve remote durumunu gösterir.

### Arayüz

Üstteki mevcut durum satırında `☁ Son kayıt: Gün 12 · 21:40` gibi kısa bir not gösterilir. Sorun varsa uyarı gösterilir.

## Hata durumları

- **İnternet yok veya push başarısız:** Commit yerelde kalır. Bir sonraki checkpoint'te ve sunucu açılışında yeniden denenir. Ders isteği hiçbir koşulda hata vermez.
- **SSH parola isterse:** Git `GIT_TERMINAL_PROMPT=0` ve `ssh -o BatchMode=yes` ile ve süre sınırıyla çalışır. Push takılıp beklemez, hızlıca başarısız olur ve durum satırında uyarı çıkar.
- **İki PC çakışması:** Push hiçbir zaman zorlanmaz (`--force` yok), buluttaki daha ileri kayıt ezilmez. Remote reddederse durum "diverged" olur ve "bulutta daha yeni ilerleme var, `restore` çalıştırın" uyarısı gösterilir. Varsayım: aynı anda tek PC kullanılır.
- **Tutarlılık:** Döküm ayrı bir bağlantıyla yalnız commit edilmiş veriyi okur. Seviye sınavı tek işlemde kaydedildiği için yarım bir sınav buluta gitmez.
- **Geri yükleme güvenliği:** Mevcut DB önce `data/backups/`'a yedeklenir. Dolu bir DB'nin üzerine yazmak açık onay ister.

## Yeni PC'ye geçiş

1. Kod repo'sunu klonla, `.venv`'i kur, `pip install -r requirements.txt`.
2. `python tools/set_api_key.py`: anahtar DPAPI ile makineye bağlı şifrelendiği için taşınmaz, yeniden girilir.
3. `python tools/progress_sync.py restore`.
4. `python start_server.py`: uygulama kalınan günden açılır.

## Testler

- **Senkronizasyon:** Sahte remote olarak `.pytest_tmp` altında yerel bir bare repo kullanılır. Kontrol edilecekler:
  - Checkpoint commit edip push ediyor.
  - Değişiklik yokken commit atlanıyor.
  - Remote erişilemezken commit yerelde kalıyor ve sonra push ediliyor.
  - Remote ilerideyken hiçbir şey ezilmiyor.
- **Tetikleyiciler:**
  - Bir günü tamamlamak tam bir checkpoint isteği üretiyor, tekrar etmek üretmiyor.
  - Blok sınavı ve sayılan seviye sınavı checkpoint üretiyor, pending seviye sınavı üretmiyor.
- **Geri yükleme:** Dökülen DB boş bir DB'ye yüklenince seviye ekranı aynı çıkıyor.
- **Elle doğrulama:** `setup` sonrası bir günü bitirip commit'i GitHub'da görmek.
