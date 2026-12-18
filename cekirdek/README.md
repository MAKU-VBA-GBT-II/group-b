# Çekirdek: 3 ajanlık zincir (İnşa Haftası 2, #85)

Kullanıcı tek bir iş verir. Çekirdek seçilen **Zed ACP** aracını alt süreç olarak başlatır ve
`Ajan 1 → Ajan 2 → Ajan 3` zincirini sırayla çalıştırır: her ajan için ayrı `session/new` +
`session/prompt` açar, prompt'ta ajanın skill'lerini ve çalıştıracağı komutu verir. Ajanların izin
isteklerini kullanıcıya onaylatır, her adımın çıktısını `docs/mesaj-bicimi.md`'ye göre kendisi
denetler, red gelirse işi gerekçesiyle geri gönderir (en fazla `max_red_turu` tur) ve tüm izi tek
bir oturum kaydında toplar.

Arşivlenmiş IBM ACP (`acp-sdk`) **kullanılmaz**. Kodda API anahtarı ya da `.env` yoktur. Araç,
kullanıcının yerel oturumuyla çalışır.

## Gereksinim ve kurulum
- Python 3.10+ ve Node.js 18+ (Çekirdek ek npm paketi kullanmaz). Seçilen araçta oturum açılmış olmalı:
  Claude için `claude`, Codex için `codex login`, Mistral için `vibe`.
- Kurulumu repo kökündeki **`baslat.py`** yapar (yalnızca Python standart kütüphanesi, Windows/macOS/Linux):

```bash
python baslat.py                 # gerekirse kurulum, ardından Çekirdek (etkileşimli)
python baslat.py --sadece-kur    # yalnızca kurulum + ortam doğrulaması (CI, temiz klasör testi)
python baslat.py --yeniden-kur   # kurulumu baştan yap
python baslat.py --arac sahte --izin evet   # diğer argümanlar Çekirdek'e aynen geçer
```

  İlk çalıştırmada repo içinde `.venv` oluşturulur (sistem Python'una dokunulmaz, PEP 668), ardından
  `requirements.txt`, `npm install` ve `python -m playwright install chromium` kurulur. Dosyalar değişmedikçe
  sonraki çalıştırmalarda kurulum atlanır (`.venv/lin-kurulum.json`). Kısayollar: `baslat.bat` (Windows),
  `baslat.command` (macOS), `baslat.sh` (Linux/macOS).

### İzole ortam ve UTF-8 (#102)
- Çekirdek ACP aracını başlatırken `.venv/bin` (Linux/macOS) veya `.venv\Scripts` (Windows) yolunu alt sürecin
  `PATH`'inin **başına** ekler, `VIRTUAL_ENV`'i ayarlar ve `PYTHONUTF8=1` tanımlar. Böylece ajanların çalıştırdığı
  `python` her işletim sisteminde `.venv`'deki Python'dur ve Türkçe karakterler Windows konsolunda bozulmaz.
- `config.json`'daki ajan komutları `{python} src/...` biçimindedir. `{python}`, `.venv` varsa `python`
  (PATH'te önde olan `.venv` Python'u), yoksa sistemde bulunan `python`/`python3` olur.
- ACP komutu `shutil.which` eşdeğeriyle çözülür (`.venv`, `node_modules/.bin`, `PATH`; Windows'ta `PATHEXT` ile
  `npx.cmd`, `vibe-acp.exe`). Bulunamazsa Çekirdek ne kurulması gerektiğini söyleyip `1` ile çıkar.
- **Araç başına oturum modu (#104):** Çekirdek her `session/new` sonrasında `session/set_mode` ile izinlerin
  kendisine sorulduğu modu seçer. Mod adları araca göre değişir: Claude'da `default`, Codex'te `read-only`
  (Codex `default`'u tanımaz; `agent` modunda izin sormadan ayrı bir Windows hesabında çalışır ve `python`'u
  bulamaz). Bu yüzden `araclar.<ad>.oturum_modu` varsa o, yoksa genel `oturum_modu` kullanılır.
- `oturum.jsonl`'e yazılırken repo kökü `<repo>`, kullanıcı klasörü `~` olarak maskelenir (Windows `C:\\…`,
  `C:/…`, Git Bash `/c/…` ve WSL `/mnt/c/…` biçimleri dahil); kayıtlarda makineye özel yol kalmaz. ACP aracının
  gönderdiği hesap kimliği (`email`, `organization`, `account_id` vb. alanlar) `<gizli>`, metin içinde kalan
  e-posta adresleri `<e-posta>` olarak yazılır.

## Çalıştırma
Repo kök dizininden (`python baslat.py ...` ile aynı argümanlar):

```bash
node cekirdek/cekirdek.mjs                                  # etkileşimli: araç seçimi + iş girişi
node cekirdek/cekirdek.mjs --arac claude "iş metni"         # doğrudan
node cekirdek/cekirdek.mjs --arac sahte --izin evet         # yapay zekâ olmadan zincir testi
node cekirdek/cekirdek.mjs --ek ajan3="--max-ort-risk 10"   # ajan betiğine ek argüman (red senaryosu)
node cekirdek/cekirdek.mjs --max-red 1 ...                  # red üst sınırını bu koşu için değiştir
```

Çıkış kodları: `0` zincir onaylandı, `3` kontrollü duruş (red sınırı aşıldı), `1` hata, `130` iptal (Ctrl+C).

## Ekranda ne görülür
- **Canlı ilerleme:** her adımın başında `━━━ (2/3) [Ajan 2 | red turu 1/2] risk analizi ━━━`, ardından ajanın
  yanıt akışı ve araç çağrıları (`▶`, `│ komut`, `└ completed/failed`).
- **İzin onayı:** ajan komut çalıştırmak ya da dosya yazmak istediğinde Çekirdek durur:
  ```
  ⚠ [Ajan 2] İZİN: ajan şu işlemi yapmak istiyor: `python src/ajan2_risk.py --ajan1-json runs/…/ajan1.json …`
    1) Allow [allow_once]
    2) Always Allow [allow_always]
    3) Reject [reject_once]
    Seçiminiz (1-3, e=bir kez izin ver, h=reddet):
  ```
  Girdi kapanırsa (ör. stdin yoksa) istek **reddedilir**.
  Reddetmek programı kapatmaz: ajan çıktısını üretemezse Çekirdek red zarfı yazıp aynı ajanı yeniden çalıştırır
  ve izin tekrar sorulur; üst sınır aşılırsa `3` ile durur. Codex ret sonrası turu `cancelled` ile bitirir,
  bu da aynı şekilde işlenir (#104). Yalnızca Ctrl+C iptaldir (`130`).
- **Red:** `✘ [Ajan 2] RED: Ajan_2_RiskAnaliz → Ajan_1_WebToplayici`, gerekçe ve sorunlu alanlar,
  ardından `↩ geri gönderiliyor → Ajan 1`.
- **Son sonuç:** adım + süre tablosu, klasörde üretilen dosyaların listesi, ardından ya Ajan 3 raporunun ilk satırları ya da kontrollü duruş gerekçesi.

## Zincir ve geri gönderme kuralları
1. Her ajan çıktısını `runs/<oturum-id>/ajanN.json` yoluna yazar; Ajan 1, 2 ve 3 girdi/çıktı yollarını
   parametreyle alır (`config.json` → `ajanlar[].komut`).
2. Adım bitince Çekirdek ajanın beyanına değil dosyalara bakar:
   - `ajanN_red.json` yazılmışsa (`durum: red`) zarftaki `hedef_ajan` yeniden çalıştırılır. Prompt'a
     gerekçe, sorunlu alanlar ve zarfın yolu eklenir; Ajan 1 ve Ajan 2 zarfı `--red-json` ile de alır.
   - Çıktı yoksa ya da sözleşmeye uymuyorsa (zarf alanları, `durum: onay`, `kaynak_ajan`, Ajan 1'in
     üç veri listesi) Çekirdek kendi red zarfını (`kaynak_ajan: Cekirdek`) yazar ve aynı ajanı yeniden çalıştırır.
3. Yeniden çalışan ajandan sonra zincir oradan devam eder (ör. Ajan 3 reddi → Ajan 2 → Ajan 3).
4. Red sayısı `max_red_turu`'yu aşarsa program çökmeden durur, son gerekçeyi gösterir ve `3` ile çıkar.

## Koşu klasörü `runs/<oturum-id>/`
| Dosya | İçerik |
|---|---|
| `oturum.jsonl` | Koşunun **tek birleşik kaydı** (aşağıda) |
| `ajan1.json`, `ajan2.json`, `ajan3.json` | Ajanların son onay paketleri |
| `ajan1_ham.json`, `ajan1_mgm_ekran.png` | Ajan 1 canlı çekim ham kaydı ve MGM ekran görüntüsü |
| `ajan2_risk.csv`, `ajan3_rapor.md` | Ajan 2 risk tablosu, Ajan 3 raporu |
| `ajanN_red.json`, `ajanN_cekirdek_red.json` | Ajanın veya Çekirdek denetiminin yazdığı son red zarfı |
| `red-1.json`, `red-2.json`, … | Her red'in numaralı kopyası (geri gönderme kanıtı) |
| `*.turN-oncesi.json` | Yeniden çalışmadan önceki turun çıktıları |

`oturum.jsonl`'de her satır bir olaydır ve şu alanları taşır: `zaman`, `olay`, `arac`, `ajan`, `red_turu`.

| `olay` | İçerik |
|---|---|
| `baslangic` | oturum kimliği, iş, araç komutu, izin modu, `max_red_turu`, zincir, ek argümanlar |
| `ajan_basladi` / `ajan_bitti` | ACP oturum kimliği, girdi dosyası, red zarfı, gönderilen prompt / `stop_reason`, `sure_sn` |
| `mod` / `uyari` | `session/set_mode` geçişi (`onceki` → `yeni`) veya desteklenmeyen `oturum_modu` uyarısı |
| `arac_izi` | ajanın araç çağrıları (komut, sayfa, dosya), çıktıları ve durumları |
| `izin_karari` | hangi işlem için hangi seçenek seçildi (`secenek`, `karar`) ve kararın kaynağı |
| `ajan_onay` / `red` / `geri_gonderme` | denetim sonucu, red zarfının tamamı (`zarf`, `arsiv`), kime geri gönderildiği |
| `arsiv` | yeniden çalışma öncesi önceki turun dosyalarının `.turN-oncesi.json` olarak arşivlenmesi |
| `giden` / `gelen` | ham JSON-RPC mesajları |
| `arac_stderr` / `ayristirilamayan` | ACP alt sürecinin stderr çıktısı veya JSON dışı stdout satırları |
| `sonuc` / `hata` / `bitis` | zincirin sonucu ve adım tablosu, hata mesajı, çıkış kodu |
| `guvenlik_reddi` | reddedilen `fs/read_text_file` / `fs/write_text_file` isteği: `islem`, `yol`, `neden` |
| `ortam_temizligi` | ACP aracına aktarılmayan API anahtarı değişkenlerinin **yalnızca adları** |
| `zaman_asimi` | süresi dolan ajan adımı (`zaman_asimi_sn`); ardından `session/cancel` gönderilir |

Sadece izi görmek için (Linux / macOS):

```bash
grep -E '"olay":"(ajan_basladi|arac_izi|izin_karari|red|geri_gonderme|sonuc)"' runs/<oturum-id>/oturum.jsonl
```

Windows PowerShell'de:

```powershell
Select-String -Pattern '"olay":"(ajan_basladi|arac_izi|izin_karari|red|geri_gonderme|sonuc)"' runs/<oturum-id>/oturum.jsonl
```

## Güvenlik (#119)
- **Dosya yol sınırı:** Ajanın `fs/read_text_file` isteği yalnızca repo kökü içinde, `fs/write_text_file` isteği
  yalnızca o koşunun klasöründe (ve `yazilabilir_dizinler`'de) karşılanır. `..`, mutlak yol, başka sürücü, repo
  dışına giden sembolik bağ ve `.git/` erişimi JSON-RPC hatasıyla (`-32602`) reddedilir ve `guvenlik_reddi` olarak kaydedilir.
- **API anahtarı ortam temizliği:** `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `OPENAI_API_KEY`, `CODEX_API_KEY`,
  `MISTRAL_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY` ve adı `_API_KEY` ile biten her değişken ACP alt sürecine
  aktarılmaz; araç kullanıcının yerel oturumuyla çalışır. Kayda değerler değil, yalnızca adlar yazılır.
- **Zaman aşımı:** Bir ajan adımı `zaman_asimi_sn` içinde bitmezse Çekirdek `session/cancel` gönderir ve zincir
  kontrollü durur (çıkış `3`).
- Not: ajanın kendi araçlarıyla çalıştırdığı komutlar (Claude Code / Codex terminali) bu yol sınırına girmez; onlar
  her seferinde izin ekranına gelir (`izin_modu: sor`).
- Testler: `node --test tests/test_cekirdek_guvenlik.mjs`; uçtan uca senaryolar 3-OS CI'da sahte ajanla
  (`SAHTE_KACIS=1`, `SAHTE_BEKLE=sn`) koşar.

## config.json
| Alan | Anlamı |
|---|---|
| `aktif_arac` | `araclar` içinden varsayılan araç (`--arac` ile ya da etkileşimli seçimle değişir) |
| `araclar.<ad>.komut` / `argumanlar` / `ortam` | ACP aracını başlatan komut (ortama anahtar koymayın) |
| `calisma_dizini` / `kosu_dizini` | Ajanların çalıştığı dizin (repo kökü) / koşu klasörlerinin kökü |
| `izin_modu` | `sor` (varsayılan), `evet` (hepsine bir kez izin), `hayir` (hepsini reddet) |
| `oturum_modu` | Her oturumda `session/set_mode` ile seçilen mod. Claude için `default`, izinlerin Çekirdek'e gelmesini sağlar |
| `max_red_turu` | En fazla kaç kez geri gönderileceği (varsayılan `2`) |
| `zaman_asimi_sn` | Her ajan adımının süre sınırı (varsayılan `900`, `0` = kapalı). Ajan bazında `ajanlar[].zaman_asimi_sn`, komut satırında `--zaman-asimi sn` ile değişir. Kullanıcı izin ekranındayken süre işlemez |
| `yazilabilir_dizinler` | Ajanın `fs/write_text_file` ile yazabileceği ek dizinler (repo köküne göre). Koşu klasörü her zaman yazılabilir |
| `varsayilan_is` | İş verilmezse kullanılan iş metni |
| `ajanlar[]` | Zincir sırası. `anahtar`, `ad`, `kod` (mesajlardaki ajan adı), `cikti`, `red_cikti`, `komut`, `gorev` (prompt şablonu), `zorunlu_diziler`, `red_parametresi`, `sahte_komut` |

Prompt şablonlarında kullanılabilen yer tutucular: `{is}`, `{kosu}`, `{girdi}`, `{cikti}`, `{red_cikti}`,
`{red_arg}`, `{ek}`, `{komut}`.

## Sahte araçla test
`--arac sahte` gerçek yapay zekâ çağırmaz. Prompt'un sonundaki `SAHTE_KOMUT:` satırını izin alarak
çalıştırır: Ajan 1 yerine kayıtlı 2 Aralık paketini (`data/ajan1_gercek_ciktisi_2aralik.json`) kopyalar,
Ajan 2 ve 3'ün gerçek betiklerini koşar. Bu yüzden **kanıt koşusu sayılmaz**, yalnızca Çekirdek'i sınar:

```bash
node cekirdek/cekirdek.mjs --arac sahte --izin evet                                       # bayat veri: Ajan 2 reddi, 2 turdan sonra kontrollü duruş
node cekirdek/cekirdek.mjs --arac sahte --izin evet --ek ajan2="--referans-tarih 2026-12-03"   # başarılı zincir
node cekirdek/cekirdek.mjs --arac sahte --izin evet --ek ajan2="--referans-tarih 2026-12-03" --ek ajan3="--max-ort-risk 5"   # Ajan 3 → Ajan 2 reddi
SAHTE_RET=iptal node cekirdek/cekirdek.mjs --arac sahte --izin hayir                      # Codex gibi: ret turu "cancelled" ile bitirir, çıkış 3 (bash)
```
