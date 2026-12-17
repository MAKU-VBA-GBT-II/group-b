# AGENTS.md — Grup B Logistics Intelligence Network (LIN) Skill Envanteri

Bu repo, **Logistics Intelligence Network (LIN — Grup B)** çok ajanlı lojistik risk analizi ve müşteri iletişim programını içerir.
Her ajan, Çekirdek (`cekirdek/cekirdek.mjs`) tarafından Zed ACP üzerinden çağrıldığında önce kendi `SKILL.md` dosyalarını okuyup talimatları izler.

---

## Görev 3 — Çok Ajanlı Sistem Skill Envanteri (9 Zorunlu Skill)

| Ajan | Skill | Konum | Sahibi | Ne işe yarar | Çekirdek / CLI Kullanımı |
|---|---|---|---|---|---|
| **Ajan 1** | `ajan1-alma` | `skills/ajan1-alma/SKILL.md` | Ajan 1 — Sema Coşkun | MGM uyarı haritası, KGM günlük yol bülteni ve Petrol Ofisi motorin fiyatlarını Playwright ile canlı toplar | `python src/ajan1_alma.py --cikti runs/<oturum-id>/ajan1.json` |
| **Ajan 1** | `ajan1-isleme` | `skills/ajan1-isleme/SKILL.md` | Ajan 1 — Sema Coşkun | Ham veriyi `docs/mesaj-bicimi.md` §2 sözleşmesine çevirir; `--red-json` ile yalnız sorunlu kaynağı yeniler | `python src/ajan1_alma.py --cikti runs/<oturum-id>/ajan1.json --red-json runs/<oturum-id>/red-1.json` |
| **Ajan 1** | `ajan1-teslim` | `skills/ajan1-teslim/SKILL.md` | Ajan 1 — Sema Coşkun | Onay paketini (`durum: onay`) ve çıkış kodlarını (`0` onay, `2` §4 red zarfı) doğrulayarak Çekirdek'e teslim eder | Çekirdek akışında `ajan1.json` / `ajan1_red.json` doğrulaması |
| **Ajan 2** | `ajan2-alma` | `skills/ajan2-alma/SKILL.md` | Ajan 2 — Aykut Çakıcı | Ajan 1 gerçek çıktısını ve şirket sevkiyat CSV'sini şema, tazelik (<= 3 gün), birim (`TL/LT`) ve URL açısından doğrular | `python src/ajan2_risk.py --ajan1-json runs/<oturum-id>/ajan1.json --cikti runs/<oturum-id>/ajan2.json` |
| **Ajan 2** | `ajan2-isleme` | `skills/ajan2-isleme/SKILL.md` | Ajan 2 — Aykut Çakıcı | MGM, KGM koridor haritası ve akaryakıt verilerini 140 sevkiyatla birleştirip çift saymasız 0–100 risk puanı hesaplar | `src/ajan2_risk.py` (İşleme aşaması, `--red-json` destekli) |
| **Ajan 2** | `ajan2-teslim` | `skills/ajan2-teslim/SKILL.md` | Ajan 2 — Aykut Çakıcı | Kaynak URL, `ajan1_mesaj_id` ve `uretim_zamani` taşıyan `ajan2.json` + `ajan2_risk.csv` (veya redde `ajan2_red.json`) üretir | Çekirdek akışında `runs/<oturum-id>/ajan2.json` teslimi |
| **Ajan 3** | `ajan3-alma` | `skills/ajan3-alma/SKILL.md` | Ajan 3 — Ece Naz Aktürk | Gerçek Ajan 2 paketini şema, tazelik, sayısal tutarlılık (`toplam == aktif + iptal`), URL ve şirket CSV eşleşmesiyle denetler; ham Ajan 1 verisinden risk puanlarını bağımsız yeniden hesaplar | `python src/ajan3_denetim.py --ajan2-json runs/<oturum-id>/ajan2.json --ajan1-json runs/<oturum-id>/ajan1.json --cikti runs/<oturum-id>/ajan3.json` |
| **Ajan 3** | `ajan3-isleme` | `skills/ajan3-isleme/SKILL.md` | Ajan 3 — Ece Naz Aktürk | Kritik risk eşiği (`--esik 65`) süzgecini ve opsiyonel denetim politikalarını (`--max-ort-risk`, `--zorunlu-kaynaklar`) uygular | `src/ajan3_denetim.py` (İşleme aşaması; ihlalde çıkış `2` + `ajan3_red.json`) |
| **Ajan 3** | `ajan3-teslim` | `skills/ajan3-teslim/SKILL.md` | Ajan 3 — Ece Naz Aktürk | Resmi KGM/MGM bağlantılı şeffaf müşteri mesajlarını ve yönetim raporunu UTF-8 BOM'suz JSON/Markdown olarak teslim eder | Çekirdek akışında `runs/<oturum-id>/ajan3.json` + `ajan3_rapor.md` |

> **Çekirdek Zinciri (Görev 3):** `Ajan 1 → Ajan 2 → Ajan 3`. Ajan 2 veya Ajan 3 kural ihlali tespit ederse `docs/mesaj-bicimi.md` §4 standart red zarfı (`durum: red`, `hedef_ajan`, `gerekce`, `sorunlu_alanlar`, `hata_kodu`) yazar ve Çekirdek hedef ajanı en fazla `max_red_turu` (2) tur yeniden çalıştırır.

---

## Önceki Görevler (Görev 2 — Referans Skill'ler)

| Skill | Konum | Sahibi | Ne işe yarar | Nasıl kullanılır |
|---|---|---|---|---|
| `be-simulasyon` | `skills/be-simulasyon/SKILL.md` | BE / Ajan 2 — Aykut Çakıcı | G3 dinamik parametreli lojistik sevkiyat simülasyon verisi üretir | `python src/simulasyon.py` |
| `dq-sozluk` | `skills/dq-sozluk/SKILL.md` | DQ — Ece Naz Aktürk | G2 veri şeması, parametreleri ve analiz planını tanımlar | Görev #46 için `docs/veri-sozlugu.md` |
| `fe-gorsel` | `skills/fe-gorsel/SKILL.md` | FE — Sema Coşkun | G2 simülasyon verisinden 3 grafik üretir | `python src/grafik_uret.py` |
| `dq-analiz` | `skills/dq-analiz/SKILL.md` | DQ — Ece Naz Aktürk | Sevkiyat verisinden 5 metrik, gözlem ve eylem önerisi çıkarır | Görev #49 için `docs/analiz-g2.md` |
| `dq-test` | `skills/dq-test/SKILL.md` | DQ — Ece Naz Aktürk | G2 test senaryolarını tanımlar ve PR doğrulamasını yürütür | Görev #50 için `tests/test-cases.md` |
| `pm-rapor` | `skills/pm-rapor/SKILL.md` | PM — Sude Çukurtaş | Haftalık raporu commit/Issue geçmişinden hazırlar | Ajana: "pm-rapor skill'ini oku" |

---

## Ortak Kurallar
- **Sıfır gizli bilgi:** Repoda ve oturum kayıtlarında API anahtarı, `.env` dosyası veya kişisel veri bulunmaz; yalnızca Zed ACP yerel oturumu kullanılır.
- **Çapraz-OS hijyeni:** Kodda ve skill'lerde makineye özel sabit yol (`C:\Users\...`, `/Users/...`, sabit `\`) bulunmaz; göreceli yollar `pathlib.Path` ile repo kökünden çözülür. JSON dosyaları **UTF-8 BOM'suz** yazılır.
- **Sentetik şirket verisi:** Tüm şirket sevkiyat verileri sabit tohumla (`src/simulasyon.py`) tekrarlanabilir olarak üretilir.
- **GitHub süreci:** `main` dalına yalnızca branch + PR + en az 1 ekip arkadaşının somut çapraz inceleme onayıyla girilir.
