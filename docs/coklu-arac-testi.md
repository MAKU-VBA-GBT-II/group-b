# Çoklu ACP aracı testi (İnşa Haftası 3, #104)

**Amaç (Duyuru 14 §1):** Aynı iş, Çekirdek üzerinden en az 2 farklı Zed ACP aracıyla uçtan uca çalıştırılır.
Oturum kayıtları `runs/` altında, bu not da araçlar arasındaki farkları özetler.

**İş metni (iki araçta da aynı, `config.json` → `varsayilan_is`):**
> Bugünkü MGM hava uyarıları, KGM yol durumu ve akaryakıt fiyatlarına göre şirketin riskli sevkiyatlarını belirle, denetle ve müşterilere gönderilecek bilgilendirme mesajlarını hazırla.

## Denenen araçlar

| Araç | `config.json` anahtarı | Komut | Giriş |
|---|---|---|---|
| Claude Code | `claude` | `npx -y @agentclientprotocol/claude-agent-acp` | `claude` |
| Codex | `codex` | `npx -y @agentclientprotocol/codex-acp` | `codex login` (ChatGPT hesabı) |

Çalıştırma (repo kökünden):

```bash
node cekirdek/cekirdek.mjs --arac claude --izin sor "<iş>"
node cekirdek/cekirdek.mjs --arac codex  --izin sor "<iş>"
```

## Oturum kayıtları

| Koşu | Araç | Sonuç | Çıkış kodu | Not |
|---|---|---|---|---|
| [`runs/2026-12-09T07-42-17Z-claude`](../runs/2026-12-09T07-42-17Z-claude/oturum.jsonl) | claude | onay (3/3) | 0 | Başarılı zincir |
| [`runs/2026-12-09T07-49-11Z-claude`](../runs/2026-12-09T07-49-11Z-claude/oturum.jsonl) | claude | durdu | 3 | Red döngüsü: `--ek ajan3="--max-ort-risk 5"` ile Ajan 3 → Ajan 2 reddi, 2 turdan sonra kontrollü duruş |
| [`runs/2026-12-09T13-43-02Z-claude`](../runs/2026-12-09T13-43-02Z-claude/oturum.jsonl) | claude | onay (3/3) | 0 | 9 Aralık gerçek Ajan 1 verisiyle başarılı zincir |
| [`runs/2026-12-13T21-17-04Z-codex`](../runs/2026-12-13T21-17-04Z-codex/oturum.jsonl) | codex | durdu | 3 | Codex sandbox'ı `python`'u bulamadı. Ajan 1 üç kez reddedildi, kontrollü duruş (aşağıda Sorun 2) |
| [`runs/2026-12-13T23-13-05Z-codex`](../runs/2026-12-13T23-13-05Z-codex/oturum.jsonl) | codex | **onay** (1 red turuyla) | **0** | Başarılı zincir: Ajan 1 → Ajan 2 (red → yeniden) → Ajan 3 |

Kayıtlarda e-posta `<gizlendi>`, makine yolları `<repo>` / `~` ile maskelendi (#106'daki kural). Bunun dışında kayıtlara dokunulmadı.

## Karşılaştırma

Değerler `oturum.jsonl` olaylarından sayıldı. Toplam süre ilk ve son olay arasındaki zaman, ajan süreleri `ajan_basladi` → `ajan_bitti` farkı.

| Ölçüt | Claude (`13-43-02Z`) | Claude (`07-42-17Z`) | Codex (`23-13-05Z`) |
|---|---|---|---|
| Sonuç | onay, 0 red | onay, 0 red | onay, 1 red (Çekirdek denetimi, Ajan 2) |
| Toplam süre | 980 sn | 375 sn | 835 sn |
| Ajan 1 / 2 / 3 süresi | 340 / 219 / 312 sn | 59 / 31 / 53 sn | 206 / 302 + 169 (red turu) / 138 sn |
| `arac_izi` olayı | 74 | 71 | 28 |
| İzin isteği (`izin_karari`) | 5 | 5 | 3 (yalnızca 3 ajan betiği) |
| Skill dosyalarını okudu mu | Evet, her ajan 3 `SKILL.md` | Evet, her ajan 3 `SKILL.md` | Evet, her ajan 3 `SKILL.md` (`Get-Content`; başarısız olunca `Read file` / `python -c` ile yeniden denedi) |
| Komutu aynen çalıştırdı mı | Evet. Ajan 1 komutu bir kez yeniden denendi | Evet | Evet. Red turunda `--red-json` eklenmiş haliyle |
| Kendi doğrulama komutu | Ajan 1 çıktısını `python -c` ile okudu | Ajan 1 `python -c`, Ajan 2 PowerShell `ConvertFrom-Json` | Yok |
| Red döngüsü | Ayrı koşuda sınandı (`07-49-11Z`, çıkış 3) | – | Kendiliğinden çalıştı: hem başarılı koşuda (1 tur) hem `21-17-04Z`'de (2 tur, çıkış 3) |

### Claude'da gözlenenler
- Her ajan önce kendi üç `SKILL.md` dosyasını okudu, sonra prompt'taki komutu değiştirmeden çalıştırdı.
- İzin istekleri yalnızca komut çalıştırmak için geldi (dosya yazma isteği yok). Betikler çıktıyı kendileri yazdığı için ajan ayrıca dosya yazmadı.
- Komut sonrasında ajan, çıktıyı küçük bir okuma komutuyla doğruladı. Bu fazladan bir izin isteği demek. Windows'ta bu doğrulama bir kez PowerShell sözdizimiyle yapıldı, yani ajan OS'e uyum sağladı.
- Süreler koşudan koşuya çok değişiyor (375 sn ile 980 sn). Fark çoğunlukla model yanıt süresi ve Ajan 1'in canlı web çekiminden geliyor.

### Codex'te gözlenenler
- **Oturum modları farklı.** Codex `default` modunu tanımıyor (`read-only`, `workspace-write`, `agent`, `agent-full-access`). Çekirdek bunu `uyari` olayı olarak kaydediyor ve oturum `agent` modunda kalıyor. Bu modda Codex **hiç izin istemeden** komutları kendi sandbox'ında çalıştırdı (`21-17-04Z`: 0 `izin_karari`).
- **`read-only` modunda izinler Çekirdek'e geliyor.** Başarılı koşuda oturum `read-only` açıldı (`mod` olayı: `agent` → `read-only`). Dosya yazan her betik için Codex izin istedi, onaylanan komut sandbox dışında kullanıcının kendi hesabıyla çalıştı.
- **Komutları PowerShell ile sarıyor.** İzin isteğinde başlık düz komut, ham girdi ise `powershell.exe -Command '<komut>'` (bazen `-NoProfile` ile). Bazen skill okumayla betiği `;` ile tek komutta birleştirdi.
- **Ret, turu bitiriyor.** Claude'da reddedilen bir istekten sonra ajan devam ediyor (`00-35-17Z`: reddedilen `cat skills/...` yerine aynı dosyaları kendi `Read` aracıyla okudu). Codex'te `reject_once` (`No, and tell Codex what to do differently`) turu `cancelled` ile kapattı. Çekirdek bunu kullanıcı iptali sayıp 130 ile çıktı. Bu yüzden Codex'te izin listesi dar tutulursa zincir red döngüsüne değil iptale düşüyor.
- **Onaylanan komut bitmeden turu kapatabiliyor.** Ajan 2'nin ilk turunda komut sandbox'ta başarısız oldu ve Codex izin istemeden turu bitirdi ("işlem henüz tamamlanmadı"). Çekirdek dosyayı bulamayınca kendi red zarfını yazdı ve Ajan 2'yi geri gönderdi. İkinci turda izin istendi ve paket üretildi. Yani Çekirdek'in "ajanın beyanına değil dosyaya bak" kuralı burada işe yaradı.
- Daha az araç çağrısı yapıyor (28'e karşı 71-74) ve kendi doğrulama komutunu çalıştırmıyor. Doğrulamayı tamamen Çekirdek'e bırakıyor.
- Üst klasördeki kişisel `AGENTS.md`'yi de okuyup oradaki dosyayı (`RTK.md`) aradı. Claude bunu yapmadı. Codex, çalışma dizininin üstündeki `AGENTS.md` dosyalarını da bağlama alıyor.

## Çıkan sorunlar ve çözümleri

| # | Sorun | Araç | Çözüm / öneri |
|---|---|---|---|
| 1 | Kullanıcının `~/.codex/config.toml` dosyasındaki model (`gpt-6-astra`) ChatGPT hesabıyla desteklenmiyor: `The 'gpt-6-astra' model is not supported when using Codex with a ChatGPT account.` Ajan hiçbir şey yapamadan bitti | codex | Koşu süresince `model = "gpt-6-luna"` yapıldı, sonra geri alındı. `codex-acp` argümanına `-c model=...` eklemek **etki etmedi**. README'ye "Codex: hesabınızın desteklediği modeli `codex` içinden seçin" notu eklenmeli |
| 2 | `agent` modunda Codex komutları ayrı bir Windows hesabıyla (`CodexSandboxOffline`) çalıştırıyor. Python kullanıcı profiline kurulu olduğu için (`%LOCALAPPDATA%\Programs\Python`) sandbox hesabı onu göremiyor: PATH'te olsa da `python` bulunamadı | codex | Oturum `read-only` açıldı. Onaylanan komut kullanıcı hesabıyla çalıştığı için `python` bulundu. Öneri: `config.json`'da araç başına `oturum_modu` (ör. `codex: read-only`, `claude: default`). Sözleşme değişikliği olduğu için önce #101'e yazılacak. `.venv` tek başına bunu çözmez, çünkü Windows'ta `.venv\Scripts\python.exe` profil altındaki temel Python'a yönlendiriyor |
| 3 | Playwright Chromium kurulu değildi. Ajan 1 betiği red zarfı (çıkış 2) yerine çıkış 1 ile çöktü | hepsi | `python -m playwright install chromium` (#102'deki `baslat.py` bunu yapıyor). Ajan 1'in bu durumda red zarfı yazması iyi olur (@sema788) |
| 4 | Codex ret sonrası turu iptal ediyor (bkz. yukarı) | codex | Çekirdek'te `cancelled` + ret kararı birlikte gelirse iptal yerine red zarfıyla geri gönderme düşünülebilir |
| 5 | 9 Aralık ilk denemelerinde (`00-35-17Z`, `01-01-20Z`) Ajan 1 çıktısı Çekirdek denetiminden geçmedi | claude | Ajan 1 betiği ve Çekirdek denetimi düzeltildi (#95, #100). Bu iki koşu kanıt olarak repoya eklenmedi |
| 6 | İzin sorusu sırasında stdin kapanırsa istek reddediliyor | hepsi | Bilinçli tasarım (`kaynak: girdi_kapandi`) |

### Codex koşusunda izinlerin nasıl verildiği
Codex koşuları `--izin sor` ile yapıldı. İzin soruları, Çekirdek'in stdin'ine bağlanan küçük bir yardımcı betikle yanıtlandı (kayıtta `kaynak: kullanici_girdi_borusu`). Bu betik **yalnızca** prompt'ta verilen üç ajan betiğine (`python src/ajan1_alma.py`, `src/ajan2_risk.py`, `src/ajan3_denetim.py`, `runs/<oturum>/` yollarıyla) ve `skills/` ile `docs/` altındaki dosyaları okuyan `Get-Content` çağrılarına izin verdi, geri kalan her şeyi reddetti. Başarılı koşuda 3 istek geldi, üçüne de izin verildi. Başarılı koşudan önce, yardımcı betiğin Codex'in PowerShell sargısını (`-Command`, `-NoProfile`, `;`) tanımadığı için yanlışlıkla reddettiği 4 deneme ve model/Chromium kaynaklı 3 deneme oldu. Bunlar iptalle bittiği için kanıt olarak eklenmedi.

## Sonuç
- **İki araçta da zincir uçtan uca onaylandı:** Claude `07-42-17Z` / `13-43-02Z`, Codex `23-13-05Z`. İki araç da skill'leri okudu ve prompt'taki komutu değiştirmeden çalıştırdı.
- **Claude daha öngörülebilir:** `default` modda izinler doğrudan Çekirdek'e geliyor, ret sonrası ajan devam ediyor, ilk turda onay alıyor.
- **Codex Windows'ta ek ayar istiyor:** desteklenen bir model, `read-only` oturum modu ve Python'un sandbox hesabının görebileceği bir yerde olması (ya da `read-only` ile sandbox dışında çalışma). Bunlarla da bir red turu gerekti.
- **Demo için öneri:** birincil araç `claude`, ikinci araç gösterimi için `codex` (`read-only` modla), yapay zekâ olmadan Çekirdek/red döngüsü için `sahte`.
