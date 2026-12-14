# Lojistik Sevkiyat Veri Kalitesi ve Sistem Test Sonuç Günlüğü (test-log.md)

**Şirket:** Grup B — Logistics Intelligence Network (LIN)  
**Mevcut Aşama:** Görev 3 — İnşa Haftası 3 (Final: Çapraz-OS Kurulum, Temiz Klasör Provası ve Temizlik Taraması)  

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
