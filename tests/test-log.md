# Lojistik Sevkiyat Veri Kalitesi ve Sistem Test Sonuç Günlüğü (test-log.md)

**Şirket:** Grup B — Logistics Intelligence Network (LIN)  
**Mevcut Aşama:** Görev 4 — Referans Veri Tabloları, Boş CSV Şablonu Excel Denemesi ve Geçiş Ücretleri Doğrulaması (#131, #132, #133, #134, #143)  

---

## 7. Koşum: Ekip Dışı Panel Denemesi (#130) (2026-12-29)

**Deneyen:** Sude Çukurtaş (`@sudecukurtas`)  
**Ortam:** Windows 11 / PowerShell, `python baslat.py --web`, demo şirketi, hızlı deneme (`sahte`), varsayılan v2 hesabı

| No | Adım | Sonuç | Durum |
|---:|---|---|---|
| **1** | Panel demo şirketiyle açıldı, analiz tamamlandı | "Analiz tamamlandı" bildirimi, iki sekme dolu | **GEÇTİ** |
| **2** | Panel ekip dışından bir aile üyesine, açıklama yapılmadan gösterildi | Genel izlenim olumlu ("güzel") | **YAPILDI** |
| **3** | "Hangisi şirketin girdiği plan, hangisi programın hesapladığı sonuç?" (sekme altındaki "analiz öncesi/sonrası" yazıları gösterilmeden) | Biraz düşündükten sonra doğru sekmeleri gösterdi | **GEÇTİ** |
| **4** | Riskli sevkiyatlar kartında "planlanan ücret ne kadar, hesaplanan ücret ne kadar?" | İki ücreti de buldu | **GEÇTİ** |
| **5** | "+ Sevkiyat ekle" formunda "uçakla ya da gemiyle gönderebilir misin?" | Taşıma şekli seçeneği olmadığını gördü (yalnız karayolu) | **GEÇTİ** |

**Değerlendirme:** Paneli ilk kez gören kişi, sekmelerin analiz öncesi/sonrası ayrımını kimseye sormadan buldu; kısa bir düşünme süresi gerekti. Planlanan ve hesaplanan ücret bulundu. Karayolu dışı mod seçilemiyor. #130'un ekip dışı deneme maddesi karşılandı.

---

## 6. Koşum: Görev 4 — Boş CSV Şablonu Excel Denemesi (#134) ve Referans Tabloları Doğrulaması (#131, #132, #133, #143) (2026-12-27)

**Test Eden:** İpek Özarslan (Junior — `@ipek0-0`)  
**İlgili Issue'lar:** [#131](https://github.com/MAKU-VBA-GBT-II/group-b/issues/131), [#132](https://github.com/MAKU-VBA-GBT-II/group-b/issues/132), [#133](https://github.com/MAKU-VBA-GBT-II/group-b/issues/133), [#134](https://github.com/MAKU-VBA-GBT-II/group-b/issues/134), [#143](https://github.com/MAKU-VBA-GBT-II/group-b/issues/143)  
**İşletim Sistemi / Kabuk:** Windows 11 (`win32`) / PowerShell  
**Python Sürümü:** `3.14.8`  
**Node.js Sürümü:** `v26.14.0`  
**Test Edilen Dal:** `feature/junior-veri-tablolari-131-143` (`main` @ `4b8a1d4` üzerine)

### A. Boş CSV Şablonu İndirme ve Türkçe Excel Biçimiyle Yükleme Denemesi (#134)

Yerel panel sunucusu (`web/sunucu.py`) üzerinde izole geçici veri klasörüyle demo oturumu açılarak boş şablon indirme ve 5 Türkçe Excel sevkiyatı geri yükleme akışı uçtan uca test edildi:

| No | Adım / Senaryo | Beklenen | Gerçekleşen Sonuç | Durum |
|---:|---|---|---|---|
| **1** | `GET /api/sevkiyatlar/sablon` (boş şablon indirme) | `sevkiyat-sablonu.csv`, UTF-8 BOM + `;` ayraçlı 7 sütun başlığı | HTTP `200`, `attachment; filename="sevkiyat-sablonu.csv"`, UTF-8 BOM mevcut, başlık: `tarih;cikis_sehri;varis_sehri;agirlik_kg;ucret_tl;durum;arac_tipi` | **GEÇTİ** |
| **2** | Türkçe Excel biçiminde 5 sevkiyat doldurma | `;` ayraçlı, `GG.AA.YYYY` tarihli, `İstanbul`/`İzmir` Türkçe karakterli, ondalık virgüllü (`3400,50`) ve boş isteğe bağlı alanlı satırlar hazırlanır | 5 satır hazırlandı: (1) `28.12.2026;İstanbul;İzmir;4500;3400,50;zamaninda;kamyon`, (2) `29.12.2026;İstanbul;Bursa;1200;;zamaninda;kamyonet`, (3) `30.12.2026;İzmir;Antalya;8200;4100;gecikmeli;kamyon`, (4) `31.12.2026;Trabzon;Gaziantep;15000;;zamaninda;tir`, (5) `2026-12-28;Ankara;Adana;950;1850;zamaninda;` | **GEÇTİ** |
| **3** | `POST /api/sevkiyatlar/ice-aktar` (UTF-8 BOM'lu geri yükleme) | 5/5 sevkiyat hatasız eklenir, Türkçe şehirler ve tarihler normalleşir | HTTP `201`, `eklenen: 5`, `atlanan: 0`, `hatalar: []` | **GEÇTİ** |
| **4** | `GET /api/sevkiyatlar` (Türkçe karakter ve alan doğrulaması) | Bozuk karakter yok; `İstanbul` → `Istanbul`, `İzmir` → `Izmir`, `GG.AA.YYYY` → `YYYY-MM-DD`, boş `ucret_tl` otomatik hesaplanır | 5 kayıt sorunsuz geri okundu (`SVK-G3-0001`..`SVK-G3-0005`): `3400,50` → `3400.50`, boş ücretler (`848.00 TL`, `8708.00 TL`) otomatik dolduruldu, `kamyonet`/`kamyon`/`tir` ve boş `arac_tipi` korundu | **GEÇTİ** |
| **5** | `GET /api/sabitler` (`arac_tipleri.csv` entegrasyonu) | Yeni `data/arac_tipleri.csv` panel sabitlerine yansır | `kamyonet` (`1350 kg`), `kamyon` (`10800 kg`), `tir` (`24500 kg`) eksiksiz döndü | **GEÇTİ** |

**Excel Kodlama Notu (#134):** İndirilen `sevkiyat-sablonu.csv` dosyası UTF-8 BOM (`\ufeff`) ve noktalı virgül (`;`) ile üretildiği için Türkçe Excel'de sütunlar tek hamlede ayrı açılır ve **CSV UTF-8 (Virgülle ayrılmış)** olarak kaydedildiğinde Türkçe karakterler bozulmadan geri yüklenir. Eski Excel sürümlerinde dosya yanlışlıkla **ANSI / Windows-1254** olarak kaydedilirse tarayıcıdaki `dosya.text()` (UTF-8) okuması `İ/ı/ş/ğ/ç/ö/ü` karakterlerini bozabilir; kullanıcıların UTF-8 CSV biçimini koruması gerekir.

### B. Referans Tabloları ve Birim Test Doğrulaması (#131, #132, #133, #143)

| No | Kontrol | Gerçekleşen Sonuç | Durum |
|---:|---|---|---|
| **1** | `data/arac_tipleri.csv` (#131, #143) | 3 araç tipi (`kamyonet` 2 aks, `kamyon` 2 aks, `tir` 5 aks), üretici katalog kaynak URL'leriyle eklendi; `ajan2_hesap.arac_tablosu_oku` ve `ajan3_denetim` ile okundu | **GEÇTİ** |
| **2** | `data/guzergah_illeri.csv` (#132) | 8 merkezin tüm 28 şehir çifti (çift yönlü 56 kayıt), `data/guzergah_onbellek.json` rota çizgileriyle doğrulandı (`Istanbul>Ankara`: `Istanbul;Kocaeli;Sakarya;Duzce;Bolu;Ankara`) | **GEÇTİ** |
| **3** | `docs/navigasyon-karsilastirma.md` (#133) | 5 rota için Valhalla (`data/guzergah_onbellek.json`) ile canlı OSRM ölçümü ve KGM mesafe matrisi karşılaştırıldı, fark nedenleri belgelendi | **GEÇTİ** |
| **4** | `data/gecis_ucretleri.csv` + PR #147 uyumluluk (#143) | 15 satırlık resmi 1 Temmuz 2026 Osmangazi/Altınova/Eskihisar–Topçular tarifesi PR #147 `gecis_karsilastir` ile doğrulandı (`kamyonet` Ford Transit 350L dingil mesafesi 3.954 mm ≥ 3,20 m olduğundan 2. sınıf): `Istanbul>Bursa` kamyon → feribot 695 TL ucuz (+32 dk); tır → feribot 1.216 TL ucuz (+32 dk); kamyonet → feribot 648 TL ucuz (+32 dk); `Istanbul>Antalya` kamyon → kara 902 TL ucuz (+44 dk) | **GEÇTİ** |
| **5** | Tam birim test paketi (`python -m unittest discover -s tests -p "test_*.py"`) | **158 / 158 test geçti** | **GEÇTİ** |

---

## 5. Koşum: Görev 3 İnşa Haftası 3 — Temiz Klasörde Gerçek ACP Aracıyla (Codex) Canlı Koşu (2026-12-15)

**Test Eden:** Aykut Çakıcı (Ajan 2 — `@Aykuutt`; Çekirdeği yazmayan üye)  
**İlgili Issue:** [#101](https://github.com/MAKU-VBA-GBT-II/group-b/issues/101) (final kontrol listesi: temiz klasörde kurulum ve canlı koşu)  
**İşletim Sistemi / Kabuk:** Windows 11 Pro (`win32`)  
**Python Sürümü:** `3.11.6` (`.venv` izole sanal ortam)  
**Node.js Sürümü:** `v24.21.0`  
**ACP Aracı:** `codex` (`npx -y @agentclientprotocol/codex-acp`, ChatGPT hesabıyla `codex login`; oturum modu `read-only`)  
**Test Edilen Sürüm:** `main` @ `0ad6e3c`, mevcut çalışma klasörü dışında boş bir klasöre sıfırdan `git clone`  
**Oturum Kaydı:** [`runs/2026-12-15T20-47-50Z-codex`](../runs/2026-12-15T20-47-50Z-codex/oturum.jsonl)

### Adımlar ve Sonuçlar

| No | Adım / Komut | Beklenen | Gerçekleşen Sonuç | Durum |
|---:|---|---|---|---|
| **1** | `git clone https://github.com/MAKU-VBA-GBT-II/group-b.git` (boş klasörde) | Temiz kopya | `main` @ `0ad6e3c` | **GEÇTİ** |
| **2** | `python baslat.py --sadece-kur` (1. kurulum) | `.venv`, `requirements.txt`, `npm install`, Playwright Chromium kurulur, çıkış `0` | `.venv` (Python 3.11.6) oluşturuldu, bağımlılıklar ve Chromium kuruldu. Ortam doğrulaması: Playwright kurulu, `claude`/`codex`/`sahte` hazır (`vibe` bu makinede yok). Çıkış kodu `0` | **GEÇTİ** |
| **3** | `python baslat.py --sadece-kur` (2. çalıştırma) | Kurulum atlanır | Kurulum atlandı, ortam doğrulaması başarılı. Çıkış kodu `0` | **GEÇTİ** |
| **4** | `python baslat.py --arac codex --izin sor` | Ajan 1 → 2 → 3 onay, çıkış `0` | Zincir **3/3 onay, 0 red turu**, çıkış kodu **`0`**. Toplam 245 sn (Ajan 1 / 2 / 3: 100 / 52 / 84 sn) | **GEÇTİ** |
| **5** | Oturum modu ve izinler (`oturum.jsonl`) | Codex `read-only`, izinler Çekirdek'e gelir | Her ajanda `mod`: `agent → read-only`. **3** `izin_karari` (yalnızca üç ajan betiği), üçü de `allow_once` | **GEÇTİ** |
| **6** | Kayıt maskeleme denetimi | Makine yolu ve e-posta kalmaz | Makine yolu (`C:\Users\...`, `/Users/...`): **0** (Çekirdek `<repo>` / `~` ile maskeledi). Codex'in `auth/status_update` mesajındaki hesap e-postası (2 yer) önceki koşulardaki gibi `<gizlendi>` ile maskelendi. Başka düzenleme yapılmadı. Dosyalar UTF-8 BOM'suz | **GEÇTİ** |

**Zincir çıktısı:** Ajan 1: 9 MGM uyarısı, 36 KGM yol kaydı, 8 akaryakıt fiyatı (`MSG-G3-20261215-A1-001`). Ajan 2: 140 sevkiyat, 27 yüksek/kritik riskli (`MSG-G3-20261215-A2-001`). Ajan 3: denetim `ONAYLANDI`, 23 müşteri bilgilendirme mesajı (`MSG-G3-20261215-A3-001`).

### Notlar
1. **Codex modeli:** `~/.codex/config.toml` içindeki varsayılan model (`gpt-6-astra`) ChatGPT hesabıyla desteklenmiyor (`docs/coklu-arac-testi.md`, Sorun 1). Koşu süresince `model = "gpt-6-luna"` yapıldı, koşudan sonra eski hâline getirildi. README'deki "hesabınızın desteklediği modeli seçin" notu bu durum içindir.
2. **İzinlerin yanıtlanması:** Koşu `--izin sor` ile yapıldı. İzin soruları, Çekirdek'in stdin'ine bağlanan küçük bir yardımcı betikle yanıtlandı (kayıtta `kaynak: kullanici_girdi_borusu`). Betik yalnızca üç ajan betiğine ve `skills/`/`docs/` okumalarına izin verecek, geri kalanı reddedecek şekilde ayarlıydı. Gelen 3 isteğin üçü de ajan betikleriydi.
3. #111'deki 4. koşum `sahte` araçla yapılmıştı. Bu koşu, final kontrol listesindeki "Çekirdeği yazmayan bir üye temiz klasörde kurulum ve canlı koşuyu denemiş" maddesinin gerçek ACP aracıyla kanıtıdır.

---

## 4. Koşum: Görev 3 İnşa Haftası 3 — Temiz Klasör Provası ve Temizlik Taraması (2026-12-13)

**Test Eden:** İpek Özarslan (Junior — `@ipek0-0`)  
**İlgili Issue'lar:** [#101](https://github.com/MAKU-VBA-GBT-II/group-b/issues/101), [#106](https://github.com/MAKU-VBA-GBT-II/group-b/issues/106)  
**İşletim Sistemi / Kabuk:** Windows 11 (`win32`) / PowerShell  
**Python Sürümü:** `3.14.8` (`.venv` izole sanal ortam)  
**Node.js Sürümü:** `v26.14.0`  
**ACP Aracı:** `sahte` (`node cekirdek/sahte_ajan.mjs`, protokol ve 3 ajanlık zincir doğrulaması; bu makinede yerel Claude Code / Codex oturumu bulunmadığı için gerçek ACP kanıt koşuları PR #97 ve PR #98 ile `runs/` altındadır)  
**Test Edilen Entegrasyon:** `origin/feature/cekirdek-insa3` (PR #110) + `origin/feature/ajan1-insa3` (PR #109) + `origin/feature/ajan2-insa3` (PR #108) + `origin/feature/ajan3-insa3-hijyen` (PR #107), sıfırdan izole temiz klasörde (`git worktree`)  

### Temiz Klasör Provası Adımları ve Sonuçları

| No | Adım / Komut | Beklenen | Gerçekleşen Sonuç | Durum |
|---:|---|---|---|---|
| **1** | `python baslat.py --sadece-kur` (1. kurulum) | `.venv` oluşur, `requirements.txt`, `npm install`, Playwright Chromium kurulur, çıkış `0` | `.venv` (Python 3.14.8) oluşturuldu; `playwright==1.63.0`, `pandas==3.0.6`, `numpy==2.5.4`, `matplotlib==3.11.2`, `npm.CMD install` ve Chromium/Headless Shell kuruldu. Çıkış kodu `0` | **GEÇTİ** |
| **2** | `python baslat.py --sadece-kur` (2. çalıştırma) | Parmak izi eşleşir, kurulum atlanır | `[baslat] bağımlılıklar güncel, kurulum atlandı.` Çıkış kodu `0` | **GEÇTİ** |
| **3** | `.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v` | Tüm birim testleri geçer | **53 / 53 test geçti** (`1.023s`, PR #107'deki BOM ve `config.example.json` testleri dahil) | **GEÇTİ** |
| **4** | `python baslat.py --arac sahte --izin evet --ek ajan2="--referans-tarih 2026-12-02"` | Ajan 1 → 2 → 3 onay, çıkış `0` | 3 ajan onaylandı, 33 müşteri mesajı üretildi, çıkış kodu `0` | **GEÇTİ** |
| **5** | `python baslat.py --arac sahte --izin evet --max-red 1 --ek ajan2="--referans-tarih 2026-12-02" --ek ajan3="--max-ort-risk 10"` | Ajan 3 → Ajan 2 geri gönderme + kontrollü duruş, çıkış `3` | 1 red turu sonrası çökmeden kontrollü duruş, çıkış kodu `3` | **GEÇTİ** |
| **6** | Yeni oluşan `runs/*-sahte*/oturum.jsonl` yol maskeleme denetimi | 0 maskelenmemiş makine yolu | `C:\Users\...` / `/Users/...` sızıntısı: **0** | **GEÇTİ** |
| **7** | GitHub Actions 3-OS CI (`capraz-os-test.yml`, PR #110) | `ubuntu-latest`, `macos-latest`, `windows-latest` yeşil | Koşu [#49041790972](https://github.com/MAKU-VBA-GBT-II/group-b/actions/runs/49041790972) 3 işletim sisteminde **`success`** | **GEÇTİ** |

### Çıkan Sorunlar ve Bildirilen Eksikler
1. **Kök `README.md` eksikliği (PR #107 / Issue #105):** Temiz klasörde yalnızca kök `README.md` izlendiğinde hâlâ Hafta 1 içeriği yer alıyor; `python baslat.py` kurulum ve çalıştırma adımları kök `README.md`'ye henüz eklenmemiş (PR #107 incelemesinde bildirildi).
2. **`config.example.json` göreli yol ve `{python}` tutarsızlığı (PR #107):** `config.example.json` kök dizine göre `"calisma_dizini": "."`, `"kosu_dizini": "runs"` ve sabit `"python ..."` kullanıyor; PR #110'daki `cekirdek/config.json` ise `".."`, `"../runs"` ve çapraz-OS `.venv` için `"{python} ..."` kullanıyor (PR #107 incelemesinde bildirildi).
3. **Gerçek ACP oturum gereksinimi:** Bu bilgisayarda `claude` / `codex` oturumu açık olmadığından temiz klasörde gerçek ACP koşusu yapılamadı (`npx` hazır görünüyor; gerçek oturum girişi olan bir makinede tek komutla koşulabilir).

### Temizlik Taraması (146 Takip Edilen Dosya — `origin/main` → Düzeltme Sonrası)

| Kontrol Kalemi | Tarama Öncesi (`origin/main`) | Aksiyon | Tarama Sonrası |
|---|---|---|---|
| **API anahtarı / gizli token** | 0 | — | **0 (Temiz)** |
| **`.env` veya `.venv/` klasörü** | 0 | — | **0 (Temiz)** |
| **Geçici çöp dosyalar (`*.tmp`, `__pycache__`, `.DS_Store`)** | 0 | — | **0 (Temiz)** |
| **UTF-8 BOM** | 2 dosya (`data/ajan1_mesaj.json`, `data/ornek-ajan1.json`) | BOM temizlendi | **0 (Temiz)** |
| **Maskelenmemiş e-posta** | 3 dosya (`logs/oturum-2026-11-30*.jsonl`) | `<gizlendi>` ile maskelendi | **0 (Temiz)** |
| **Sabit makine yolu (`C:\Users\...`, `/Users/...`)** | 11 dosya (`logs/` ve `runs/` oturum kayıtları) | `<repo>` ve `~` ile maskelendi, tüm JSONL satırları doğrulandı | **0 (Temiz)** |

---

## 3. Koşum: Görev 2 Nihai Veri Kalite Test Koşumu (2026-11-02)

**Test Eden (G2):** Ece Naz Aktürk (DQ — `@ece-naz`) · **Dosya:** `data/lojistik_sevkiyat_g2.csv` · **Commit:** [`869dd1b`](https://github.com/MAKU-VBA-GBT-II/group-b/commit/869dd1b) · **Referans:** [`tests/test-cases.md`](test-cases.md), [`docs/veri-sozlugu.md`](../docs/veri-sozlugu.md) (v2.0)

| No | Senaryo Adı | Test Tarihi | Test Eden | Gerçekleşen Sonuç | Durum | İlgili Kural / Not |
|---:|---|---|---|---|---|---|
| **1** | Dosya Varlığı ve UTF-8 Okuma | 2026-11-02 | Ece Naz Aktürk (DQ) | `data/lojistik_sevkiyat_g2.csv` UTF-8 olarak okundu; 900 veri satırı mevcut | **GEÇTİ** | Başlık + 900 satır |
| **2** | Hedef Satır Sayısı Doğrulaması | 2026-11-02 | Ece Naz Aktürk (DQ) | Tam 900 veri satırı mevcut (60 gün × 15 sevkiyat/gün hedefi %100 sağlandı) | **GEÇTİ** | Hedef: 900 |
| **3** | Sütun Sayısı, İsimleri ve Sırası | 2026-11-02 | Ece Naz Aktürk (DQ) | 10 sütun adı ve sırası `docs/veri-sozlugu.md` v2.0 ile birebir eşleşiyor | **GEÇTİ** | 10 sütun tam uyum |
| **4** | Kimlik Formatı ve Benzersizlik | 2026-11-02 | Ece Naz Aktürk (DQ) | 900 kimliğin tamamı benzersiz; `SVK-G2-0001`...`SVK-G2-0900` formatında | **GEÇTİ** | 0 tekrarlanan ID |
| **5** | Tarih Formatı ve 60 Günlük Periyot | 2026-11-02 | Ece Naz Aktürk (DQ) | Tüm tarihler ISO `YYYY-MM-DD`; `2026-01-01` ile `2026-03-01` arasında tam 60 gün | **GEÇTİ** | Periyot eksiksiz |
| **6** | 8 Lojistik Merkez ve Farklı Şehir | 2026-11-02 | Ece Naz Aktürk (DQ) | 8 izinli merkez kullanıldı; hiçbir satırda `cikis_sehri == varis_sehri` yok | **GEÇTİ** | 0 hatalı rota |
| **7** | 4 Taşıma Modu Temsili | 2026-11-02 | Ece Naz Aktürk (DQ) | `kara` (451), `demiryolu` (186), `hava` (135), `deniz` (128) modlarının tümü mevcut | **GEÇTİ** | 4 mod aktif |
| **8** | Sayısal Aralıklar ve Tipler | 2026-11-02 | Ece Naz Aktürk (DQ) | Ağırlık 50–10000 kg, mesafe 100–1800 km, ücret pozitif ve tam 2 ondalık basamaklı | **GEÇTİ** | 0 kural ihlali |
| **9** | Durum ve İptal Boşluk Kuralı | 2026-11-02 | Ece Naz Aktürk (DQ) | 49 iptal kaydında teslim süresi tam boş; 851 aktif kayıtta süre pozitif ve 1 ondalıklı | **GEÇTİ** | İptal kuralı tam |
| **10**| Tohum 42 ile Deterministik Tekrarlanabilirlik | 2026-11-02 | Ece Naz Aktürk (DQ) | `src/simulasyon.py --tohum 42` komutu ile üretilen veri mevcut CSV ile %100 eşleşti | **GEÇTİ** | Deterministik üretim |

**Özet (3. Koşum):** 10 senaryo, 10 geçti, 0 kaldı. Veri kalitesi skoru: **%100 (Kusursuz)**.

---

## Tarihsel Koşum Arşivi (Görev 1)

### 2. Koşum: Görev 1 Otomatik Koşum (2026-10-27)
- **Koşucu:** `src/test_calistir.py` (G1)
- **Sonuç:** 8 senaryo, 8 geçti, 0 kaldı (Hedef 300 satırlık `data/lojistik-sevkiyat.csv`).

### 1. Koşum: Görev 1 Manuel Doğrulama (2026-10-22)
- **Test Eden:** Aykut Çakıcı (DQ)
- **Sonuç:** 8 senaryo, 8 geçti, 0 kaldı.

---

## Görev 2 Test Sonuç Değerlendirmesi
1. **Şema ve Veri Tutarlılığı:** Backend simülasyon betiği `src/simulasyon.py`, veri sözlüğü v2.0 kurallarını eksiksiz uygulamıştır.
2. **Kritik İptal Alanı:** 49 iptal kaydının tamamında teslim süresinin boş bırakıldığı doğrulanmış, analiz ve görselleştirme metriklerinin bozulması engellenmiştir.
3. **Tekrarlanabilirlik:** Sabit tohum (seed=42) kuralı tam olarak sağlanmış, projenin tekrarlanabilirlik ilkesi korunmuştur.
