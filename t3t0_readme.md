# T3T0

**T3T0**, Python ve Tkinter ile geliştirilmiş; **Touhou temalı özel yeteneklere (Spell Book)**, **gerçek zamanlı hızlanan dinamik müzik motoruna**, **ekran sarsıntısı ve parçacık efektlerine** ve **kalıcı yerel skor tablosuna** sahip 2D bir Tetris oyunudur.

---

## Özellikler

- **Klasik & Adil Oynanış:** `10×20` ızgara üzerinde **7-Bag (7'li Torba)** blok dağıtımı, hayalet taş (*ghost piece*), **Wall-Kick** döndürme desteği ve sonraki 5 bloğun önizlemesi.
- **3 Farklı Oyun Modu:**
  - **40 Satır (Sprint):** 40 satırı en kısa sürede temizlemeye çalışın.
  - **4 Dakika (Ultra):** 4 dakikada maksimum satır ve skora ulaşın. Son 60 saniyede müzik `1.25x`, son 15 saniyede `1.5x` hızlanır; bloklar üst 5 satıra ulaştığında gerilim tonu (`pitch`) devreye girer.
  - **Sınırsız (Marathon):** Klasik sonsuz Tetris deneyimi.
- **Spell Book (Özel Yetenekler):**
  - **`[Z]` Master Spark:** Lazer animasyonuyla en alt 4 satırı anında temizler. *(40 Satır: 1 Hak | 4 Dk: 30 sn CD | Sınırsız: 40 sn CD)*
  - **`[X]` Philosopher's Stone:** Sıradaki 12 bloğu `4 I + 4 O + 4 (.)` olarak dönüştürür ve oyun hızını `0.8x` yavaşlatır. *(40 Satır: 1 Hak | 4 Dk: 60 blok | Sınırsız: 80 blok)*
  - **`[C]` Sakuya's World:** Zamanı 13 saniye durdurur ve ekranı negatif renklere çevirir; süre bitince orta 4 sütunu keser. *(40 Satır & 4 Dk: 1 Hak | Sınırsız: 16 Tetris)*
- **Dinamik Ses ve Müzik Sistemi (`SesYoneticisi`):**
  - Kombo yaptıkça satır silme sesi kademeli olarak tizleşir (`1.08 ** seviye`).
  - Windows (`winmm` MCI / `winsound`), Linux (`mpv` IPC soketi / `ffplay`) ve opsiyonel `pygame` desteği.
- **Görsel Geri Bildirim (Game Feel):**
  - Duvara çarpma ve satır silme anlarında mikro ekran sarsıntısı.
  - 4'lü **Tetris** temizlemesinde çatlak ve yerçekimli parçacık kırılma animasyonu.
  - `Space` (Hard Drop) sırasında düşüş izi efekti.
- **Kalıcı Skor Tablosu:** Modlara göre ayrı ayrı sıralanan ve ilk 3 sırayı madalya renkleriyle vurgulayan `skorlar.json` kaydı.
- **Tam Ekran Desteği:** `[F11]` ile `1.5x` ölçekli tam ekran modu ve özel arka plan desteği.

---

## Kontroller

| Tuş | İşlev |
| :--- | :--- |
| `←` / `→` | Bloğu sola / sağa hareket ettir |
| `↓` | Yumuşak indirme (Soft Drop) |
| `↑` | Bloğu 90° döndür (Wall-Kick destekli) |
| `Space` | Anında düşür (Hard Drop) |
| `Z` | Master Spark yeteneğini kullan |
| `X` | Philosopher's Stone yeteneğini kullan |
| `C` | Sakuya's World yeteneğini kullan |
| `P` | Duraklatma menüsü (Pause) |
| `F11` | Tam ekran aç / kapat (`1.5x` boyut) |

---

## Kurulum ve Çalıştırma

### 1. Depoyu Klonlayın
```bash
git clone https://github.com/emirataberkulu/T3T0.git
cd T3T0
```

### 2. Gerekli (Opsiyonel) Kütüphaneler
Oyun, Python'un standart kütüphaneleriyle doğrudan çalışabilir. Ancak daha kaliteli görsel ölçekleme, negatif renk dönüşümü ve gecikmesiz ses için aşağıdaki paketlerin kurulması önerilir:

```bash
pip install pygame pillow
```

### 3. Oyunu Başlatın
```bash
python TETO.py
```

---

## Dosya ve Kaynak Yapısı

Oyun, kaynak dosyalarını (`images/`, `musics/` ve `skorlar.json`) otomatik olarak tarar:

```text
T3T0/
├── TETO.py          # Ana oyun kodu (SesYoneticisi ve TetrisApp)
├── skorlar.json     # Kalıcı skor kayıtları
├── images/          # Arka plan ve yetenek sprite görselleri (PNG/JPG/GIF)
└── musics/          # Menü, oyun modları ve ses efektleri (MP3/WAV/OGG)
```

---

## `.exe` Olarak Paketleme (PyInstaller)

Oyunu Python kurulumu gerektirmeyen tek parça bir Windows çalıştırılabilir dosyasına dönüştürmek için:

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name T3T0 \
  --add-data "images;images" \
  --add-data "musics;musics" \
  --add-data "skorlar.json;." \
  TETO.py
```

> **Not:** Salt okunur medya dosyaları `.exe` içine gömülür (`sys._MEIPASS`), sürekli güncellenen `skorlar.json` ise ilk açılışta `.exe` dosyasının yanındaki klasöre kopyalanarak kalıcı olarak saklanır.

---

## Geliştirici

**Emir Ataberk Ulu**  
GitHub: [@emirataberkulu](https://github.com/emirataberkulu)