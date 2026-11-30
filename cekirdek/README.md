# Çekirdek: Zed ACP istemcisi (İnşa Haftası 1, #74)

Çekirdek, `config.json` dosyasında seçilen bir **Zed ACP** aracını alt süreç olarak başlatır ve
stdin/stdout üzerinden JSON-RPC 2.0 ile konuşur (`initialize` → `session/new` → `session/prompt`).
Ajanın izin isteklerini terminalde kullanıcıya sorar, cevabını canlı gösterir ve her mesajı
zaman damgasıyla `logs/` klasörüne yazar.

Arşivlenmiş IBM ACP (`acp-sdk`) **kullanılmaz**. Kodda API anahtarı ya da `.env` yoktur. Araç,
kullanıcının yerel oturumuyla çalışır.

## Gereksinim
- Node.js 18 veya üstü. Ek paket gerekmez. ACP adaptörleri zaten npm paketi olduğu için Node her durumda gerekiyor.
- Seçilen araçta oturum açılmış olmalı: Claude için `claude`, Codex için `codex login`, Mistral için `vibe`.

## Çalıştırma
Repo kök dizininden:

```bash
node cekirdek/cekirdek.mjs                      # config'deki varsayilan_gorev'i aktif araçla çalıştırır
node cekirdek/cekirdek.mjs "src/simulasyon.py'yi çalıştır ve çıktıyı özetle"
node cekirdek/cekirdek.mjs --arac codex "..."   # aracı komut satırından değiştir
node cekirdek/cekirdek.mjs --arac sahte         # yapay zekâ olmadan protokol testi
```

Ajan bir komut çalıştırmak ya da dosya yazmak istediğinde Çekirdek durup şunu sorar:

```
⚠ [izin] Ajan şu işlem için izin istiyor: `wc -l data/lojistik_sevkiyat_g3_ornek.csv`
  1) Allow [allow_once]
  2) Always Allow [allow_always]
  3) Reject [reject_once]
  Seçiminiz (1-3, e=bir kez izin ver, h=reddet):
```

Girdi kapanırsa (ör. stdin yoksa) istek **reddedilir**. Ctrl+C ile `session/cancel` gönderilir.

## config.json
| Alan | Anlamı |
|---|---|
| `aktif_arac` | `araclar` içinden hangisinin başlatılacağı (`--arac` ile ezilebilir) |
| `araclar.<ad>.komut` / `argumanlar` | ACP aracını başlatan komut |
| `araclar.<ad>.ortam` | (isteğe bağlı) alt sürece verilecek ek ortam değişkenleri. Anahtar koymayın |
| `calisma_dizini` | Ajanın çalışacağı dizin (config dosyasına göre göreli, varsayılan repo kökü) |
| `log_dizini` | Oturum kayıtlarının yazılacağı dizin |
| `izin_modu` | `sor` (varsayılan), `evet` (hepsine bir kez izin), `hayir` (hepsini reddet) |
| `oturum_modu` | `session/new` sonrası `session/set_mode` ile seçilecek ajan modu. Claude için `default` (Manual) her değişiklikten önce izin sordurur. Kullanıcının kendi ayarı `auto` olsa bile izinler Çekirdek'e gelir. Boş bırakılırsa ajanın kendi modu kullanılır |
| `varsayilan_gorev` | Görev metni verilmezse kullanılan test görevi |

Tanımlı araçlar: `claude` (`@agentclientprotocol/claude-agent-acp`), `codex` (`@agentclientprotocol/codex-acp`),
`vibe` (`vibe-acp`), `sahte` (test ajanı, `cekirdek/sahte_ajan.mjs`).

## Oturum kaydı
Her çalıştırma `logs/oturum-<zaman>-<araç>.jsonl` dosyası üretir. Her satır bir olaydır:

| `tur` | İçerik |
|---|---|
| `baslangic` | araç, komut, çalışma dizini, izin modu, görev |
| `giden` / `gelen` | ham JSON-RPC mesajları |
| `arac_izi` | ajanın araç çağrıları (başlık, tür, girdi/komut, durum), dosya okuma/yazma |
| `izin_karari` | hangi araç için hangi seçenek seçildi ve kararın kaynağı (`kullanici_terminal` vb.) |
| `sonuc` / `hata` / `bitis` | stopReason, hata mesajı, çıkış kodu |

Sadece araç izini görmek için:

```bash
grep -e arac_izi -e izin_karari logs/oturum-*.jsonl
```
