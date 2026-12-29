# Logistics Intelligence Network (LIN) — Grup B

**Veri Bilimi ve Analitiği II (MAKÜ)** dersi kapsamında geliştirilen **Çok Ajanlı Lojistik Risk Analizi ve Müşteri İletişimi Programı**.

Kullanıcı programa tek bir iş verir; **Çekirdek** (`cekirdek/cekirdek.mjs`), **Zed ACP** (Agent Client Protocol, stdin/stdout JSON-RPC 2.0) üzerinden **Ajan 1 → Ajan 2 → Ajan 3** zincirini sırayla çalıştırır, her bilgisayar aracında kullanıcıdan izin alır, kural ihlali veya denetim reddi durumunda en fazla 2 tur geri gönderir ve tüm izleri `runs/<oturum-id>/oturum.jsonl` içinde toplar.

> **Hızlı başlangıç:** `python baslat.py` (terminal arayüzü) · **`python baslat.py --web`** (şirket web paneli → http://127.0.0.1:8765, ayrıntı §3.3)

---

## 1. Şirket Senaryosu ve 3 Ajan Özeti

**Şirket:** Logistics Intelligence Network (LIN — Lojistik)  
**Problem:** Türkiye'nin 8 ana lojistik merkezi (İstanbul, Ankara, İzmir, Bursa, Antalya, Adana, Trabzon, Gaziantep) arasındaki 140 sentetik sevkiyat, güncel meteorolojik uyarılar (MGM), kapalı/tek şerit yollar (KGM) ve motorin fiyatları (Petrol Ofisi) nedeniyle gecikme ve maliyet riski altındadır.

```text
Kullanıcı İşi ──▶ [ Çekirdek (Zed ACP) ]
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
   [ Ajan 1 ]  ──▶  [ Ajan 2 ]  ──▶  [ Ajan 3 ] ──▶ Müşteri Mesajları & Rapor
  Web Toplayıcı     Risk Analizi    Denetim/Teslim
        ▲               ▲               │
        └─────── red (en fazla 2 tur) ──┘
```

| Bileşen | Sorumlu | Görev | Ana Dosyalar |
|---|---|---|---|
| **Çekirdek + Arayüz** | Sude Çukurtaş (`@sudecukurtas`) & İpek Özarslan (`@ipek0-0`) | Zed ACP bağlantısı, 3 ajanlık zincir, izin onay ekranı, en fazla 2 turlu geri gönderme döngüsü ve birleşik oturum kaydı | `baslat.py`, `cekirdek/cekirdek.mjs`, `cekirdek/config.json` |
| **Ajan 1 (Web Toplayıcı)** | Sema Coşkun (`@sema788`) | Playwright (headless Chromium) ile MGM, KGM ve Petrol Ofisi canlı verilerini toplar; `--red-json` ile yalnız sorunlu kaynağı yeniler | `src/ajan1_alma.py`, `skills/ajan1-*/SKILL.md` |
| **Ajan 2 (Risk Analizi)** | Aykut Çakıcı (`@Aykuutt`) | Ajan 1 gerçek verisini 140 şirket sevkiyatıyla birleştirip çift saymasız 0–100 risk puanı, ek gecikme ve yakıt etkili ücret hesaplar | `src/ajan2_risk.py`, `skills/ajan2-*/SKILL.md` |
| **Ajan 3 (Denetim & Teslim)** | Ece Naz Aktürk (`@ece-naz`) | Ajan 2 çıktısını şema, tazelik, sayısal tutarlılık ve kritik eşik (65 puan) kurallarıyla denetler; onayda resmi bağlantılı müşteri mesajları + rapor, redde §4 red zarfı üretir | `src/ajan3_denetim.py`, `skills/ajan3-*/SKILL.md` |

> Tüm ajan skill'leri kök dizindeki [`AGENTS.md`](AGENTS.md) envanterinde, ortak mesaj ve geri gönderme sözleşmesi ise [`docs/mesaj-bicimi.md`](docs/mesaj-bicimi.md) belgesinde tanımlıdır.

---

## 2. Ön Koşullar

- **Python 3.10+** (`baslat.py` ve `requirements.txt` Python 3.10+ ile uyumludur)
- **Node.js 18+** (`npx` ile birlikte)
- Yerel oturumu açılmış **en az 1 Zed ACP uyumlu araç**:
  - **Claude Code:** `claude` ile giriş yapılmış olmalı
  - **Codex (ChatGPT):** `codex login` ile giriş yapılmış olmalı *(Codex'te hesabınızın desteklediği modeli seçin)*
  - **Mistral Vibe:** `mistral-vibe` (`vibe-acp`) kurulu ve oturumu açık olmalı

> **Sıfır API Anahtarı Kuralı:** Kodda ve repoda hiçbir API anahtarı veya `.env` dosyası bulunmaz; tüm araçlar kullanıcının kendi yerel oturumuyla çalışır.

---

## 3. İndirip Tek Komutla Çalıştırma (Windows · macOS · Linux)

### 3.1. Depoyu İndirme
```bash
git clone https://github.com/MAKU-VBA-GBT-II/group-b.git
cd group-b
```
*(Alternatif olarak GitHub Releases sayfasındaki `final` sürüm ZIP'ini indirip açabilirsiniz.)*

### 3.2. Tek Komutla Kurulum ve Başlatma
```bash
# Windows
python baslat.py

# macOS / Linux
python3 baslat.py
```

`baslat.py` yalnızca Python standart kütüphanesiyle çalışır ve ilk çalıştırmada şu adımları otomatik tamamlar:
1. Repo içinde izole sanal ortam (`.venv`) oluşturur *(sistem Python'una dokunmaz, PEP 668 hatasına takılmaz)*.
2. `requirements.txt` bağımlılıklarını, `npm install` paketlerini ve Playwright Chromium tarayıcısını otomatik kurar.
3. Sonraki çalıştırmalarda kurulumu atlayıp doğrudan etkileşimli Çekirdek arayüzünü açar.

**Sık kullanılan seçenekler:**
```bash
python baslat.py --sadece-kur                       # Arayüzü açmadan yalnız kurulum ve doğrulama (CI / temiz kurulum)
python baslat.py --yeniden-kur                      # .venv kurulumunu zorla yeniler
python baslat.py --arac claude --izin sor           # Claude Code ile canlı 3 ajanlık zincir
python baslat.py --arac codex --izin sor            # Codex ile canlı 3 ajanlık zincir
python baslat.py --arac vibe --izin sor             # Mistral Vibe ile canlı 3 ajanlık zincir
python baslat.py --arac sahte --izin evet           # Yapay zekâsız çevrimdışı protokol testi
python baslat.py --web                              # Şirket web paneli (http://127.0.0.1:8765)
```
*(İsteğe bağlı çift tıklanabilir kısayollar: Windows `baslat.bat`, macOS `baslat.command`, Linux `baslat.sh`.)*

### 3.3. Şirket Web Paneli (#117)
`python baslat.py --web` (veya doğrudan `python web/sunucu.py`) tarayıcıda yerel bir web paneli açar. Yalnızca bu bilgisayardan (`127.0.0.1`) erişilir ve ek bağımlılık istemez.

- **Tanıtım sayfası:** 8 merkezli rota haritası ve son Ajan 1 verisinden “bugünün koşulları”.
- **Şirket hesabı:** Her şirket kendi hesabını açar (şifreler PBKDF2 ile tuzlanıp saklanır); kayıt gerektirmeyen, örnek karayolu sevkiyatlarıyla gelen demo şirketi de vardır.
- **Sevkiyat listesi (analiz öncesi):** Kalkış/varış şehri, tarih, ağırlık ve durumla tek tek ekleme/düzenleme/silme; tarih aralığı + şehir/rota + adetle toplu oluşturma; CSV içe/dışa aktarma ve **boş CSV şablonu indirme** (#134). Bu sekme yalnız kullanıcının girdiği planlanan değerleri (planlanan ücret, planlanan süre) gösterir; risk puanı burada yer almaz.
- **Analiz:** “Analizi başlat” gerçek Çekirdek'i çalıştırır; şirketin sevkiyat CSV'si `--sevkiyat-csv` ile Ajan 2 ve Ajan 3'e geçer. Adımlar canlı izlenir, ajanın her komut isteği panelde **onaylanır/reddedilir**.
- **Sonuçlar (analiz sonrası):** Riskli sevkiyatlar (puan, neden, planlanan → tahmini teslim süresi ve planlanan → yakıt etkili ücret yan yana, resmi kaynak linkleri), şirket imzalı müşteri mesajları, analiz geçmişi ve rapor/CSV indirme.
- **Ayarlar:** Şirket profili, hizmet şehirleri, ACP aracı, izin modu, kritik eşik, ortalama risk sınırı, zorunlu kaynaklar, red turu sınırı, şifre ve hesap silme.

Şirket verileri `panel_veri/` klasöründe tutulur ve `.gitignore` ile repoya girmez.

**Yalnız karayolu (#130):** Yol kapanması riski yalnız karayoluna uygulandığı için program yalnız karayolu sevkiyatlarıyla çalışır; panelde taşıma modu seçimi yoktur. CSV'de `tasima_modu` sütunu yoksa ya da boşsa kayıt karayolu sayılır; başka bir mod yazan satır nedeni ve satır numarasıyla reddedilir. Daha önce kaydedilmiş karayolu dışı kayıtlar sessizce çevrilmez: listede **"Analiz dışı"** olarak işaretlenir ve analize alınmaz; kullanıcı düzenleyip karayolu olarak kaydedebilir ya da silebilir.

**CSV şablonu (#134):** *Sevkiyat listesi → Boş şablon indir* `sevkiyat-sablonu.csv` dosyasını verir (yalnız başlık satırı; Türkçe Excel için noktalı virgül ayraçlı, UTF-8 BOM'lu). Zorunlu sütunlar `tarih`, `cikis_sehri`, `varis_sehri`, `agirlik_kg`; isteğe bağlı `ucret_tl`, `durum`. Şablon, içe aktarmanın kullandığı sütun listesinden (`web/sunucu.py` → `ICE_AKTARMA_SUTUNLARI`) üretilir; içe aktarma virgüllü ve noktalı virgüllü dosyaları okur.

| Analiz öncesi — sevkiyat listesi | Analiz sonrası — riskli sevkiyatlar |
|---|---|
| ![Web paneli — sevkiyat listesi (analiz öncesi)](visuals/web-panel-analiz-oncesi.jpg) | ![Web paneli — riskli sevkiyatlar (analiz sonrası)](visuals/web-panel-analiz-sonrasi.jpg) |

*Görüntüler 29 Aralık'ta demo şirketiyle, hızlı deneme (`sahte`) aracı ve varsayılan **v2** hesabıyla panelden yapılmış bir analizden alınmıştır. Hızlı deneme arşivdeki 2 Aralık Ajan 1 verisini kullanır; bu pakette güzergâh ve günlük yakıt verisi olmadığı için kartlarda "harita verisi yok" ve "yakıt fiyatı alınamadı" yazar. Bu alanlar canlı (Claude/Codex) koşuda dolar.*

**Tarih penceresi:** Varsayılan **v2** hesabında her sevkiyat, Ajan 1 verisinin toplandığı günden itibaren 11 günlük pencerede kendi gününün hava tahminiyle puanlanır (#129). Eski **v1** hesabında pencere Ayarlar → *Tahmin penceresi* ile seçilir (varsayılan 3 gün). Daha ileri ya da geçmiş tarihli sevkiyatlar işaretlenir ve uyarı puanı almaz; böylece paneldeki tarih aralığı sonucu gerçekten değiştirir.

**Gerçek koşudan ekran görüntüleri** (18 Aralık, #130 öncesi arayüz) — Claude Code ile panelden başlatılan, 4 izni elle onaylanmış canlı koşu: [`runs/2026-12-18T20-53-24Z-claude`](runs/2026-12-18T20-53-24Z-claude) (350 sevkiyat, 70'i pencere içinde, 8 yüksek riskli, 5 müşteri mesajı, Ajan 3 bağımsız denetim uyumlu):

![Web paneli — riskli sevkiyatlar](visuals/web-panel-riskli-sevkiyatlar.jpg)

![Web paneli — müşteri mesajları](visuals/web-panel-musteri-mesajlari.jpg)

---

## 4. `config.example.json` Kullanımı ve Araç Seçimi

Kök dizindeki [`config.example.json`](config.example.json) dosyası **anahtarsız**, **UTF-8 BOM'suz** örnek yapılandırmadır ve 3 resmî demo Zed ACP aracını hazır olarak içerir:

| Araç Anahtarı | Resmî Zed ACP Başlatma Komutu |
|---|---|
| `claude` | `npx -y @agentclientprotocol/claude-agent-acp` |
| `codex` | `npx -y @agentclientprotocol/codex-acp` |
| `vibe` | `vibe-acp` |
| `sahte` | `node cekirdek/sahte_ajan.mjs` *(çevrimdışı test)* |

Varsayılan yapılandırma `cekirdek/config.json` dosyasındadır. Kendi ayarınızı sıfırdan oluşturmak veya sıfırlamak için:
```bash
# macOS / Linux
cp config.example.json cekirdek/config.json

# Windows (PowerShell)
Copy-Item config.example.json cekirdek\config.json
```
Varsayılan aracı değiştirmek için `cekirdek/config.json` içindeki `"aktif_arac"` alanını (`"claude"`, `"codex"` veya `"vibe"`) düzenleyebilir ya da çalıştırırken `--arac <ad>` bayrağını verebilirsiniz.

> **Not (Codex):** Codex'te hesabınızın desteklediği modeli seçin.

---

## 5. Gerçek Uçtan Uca Koşudan Örnek Çıktı ve Ekran Görüntüsü

### 5.1. Başarılı Koşu (`Ajan 1 → Ajan 2 → Ajan 3 → onay`)
- **Gerçek Oturum Kaydı:** [`runs/2026-12-09T07-42-17Z-claude/oturum.jsonl`](runs/2026-12-09T07-42-17Z-claude/oturum.jsonl)
- **Ajan 3 Çıktıları:** [`ajan3.json`](runs/2026-12-09T07-42-17Z-claude/ajan3.json) · [`ajan3_rapor.md`](runs/2026-12-09T07-42-17Z-claude/ajan3_rapor.md)

```text
| Metrik                        | Değer          |
|-------------------------------|----------------|
| Genel Denetim Kararı          | ONAYLANDI      |
| Toplam İncelenen Sevkiyat     | 140            |
| Aktif / İptal Sevkiyat        | 134 / 6        |
| Ortalama Risk Puanı           | 15.34 / 100    |
| Kritik Eşik / Müşteri Mesajı  | 65 Puan / 2    |
```

### 5.2. Geri Gönderme (Red) Döngüsü Koşusu (`max_red_turu: 2`)
- **Komut:** `node cekirdek/cekirdek.mjs --arac claude --izin sor --ek "ajan3=--max-ort-risk 5"`
- **Gerçek Oturum Kaydı:** [`runs/2026-12-09T07-49-11Z-claude/oturum.jsonl`](runs/2026-12-09T07-49-11Z-claude/oturum.jsonl) (`red-1.json` → `red-2.json` → `red-3.json`, üst sınırda kontrollü duruş, çıkış kodu `3`).

### 5.3. Canlı MGM Veri Toplama Ekran Görüntüsü (Ajan 1 — Playwright)
![Ajan 1 MGM Canlı Harita Ekran Görüntüsü](runs/2026-12-09T07-42-17Z-claude/ajan1_mgm_ekran.png)

---

## 6. Birim Testleri ve Klasör Yapısı

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

| Yol | Açıklama |
|---|---|
| `baslat.py` | Çapraz-OS tek komutlu kurulum ve başlatıcı (Windows/macOS/Linux) |
| `cekirdek/` | Zed ACP istemcisi (`cekirdek.mjs`), `config.json`, `sahte_ajan.mjs` |
| `src/` | `ajan1_alma.py`, `ajan2_risk.py`, `ajan3_denetim.py`, `simulasyon.py` |
| `skills/` | 3 ajan × 3 skill (`alma`, `isleme`, `teslim` — toplam 9 skill) |
| `docs/` | `mesaj-bicimi.md`, `kaynak-notlari-ajan1.md`, `veri-sozlugu.md`, `oneri.md` |
| `runs/` | Gerçek ACP uçtan uca koşu kayıtları (`oturum.jsonl` ve ara dosyalar) |
| `tests/` | `test_ajan1.py`, `test_ajan2.py`, `test_ajan3.py` ve `test-log.md` |
| `AGENTS.md` | Güncel 9 skill envanteri ve ortak kurallar |
| `config.example.json` | Anahtarsız, BOM'suz örnek Çekirdek yapılandırması |
