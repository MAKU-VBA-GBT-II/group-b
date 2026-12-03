# Ajan 2 (Risk Analizi) — Çalıştırma ve Oturum Kanıtı

**Tarih:** 2026-12-01  
**Geliştirici / Sorumlu:** Aykut Çakıcı (`@Aykuutt`) — BE & Ajan 2  
**Çalışma Ortamı:** Google Antigravity CLI (Python 3.11.6)  
**İlgili Görev / Issue:** [Issue #76: [Ajan 2] İnşa Haftası 1](https://github.com/MAKU-VBA-GBT-II/group-b/issues/76)  
**İlgili PR:** [PR #81: docs(ajan2): Duyuru 11 ACP oturum kaydi ve calistirma kaniti](https://github.com/MAKU-VBA-GBT-II/group-b/pull/81)  
**Sözleşme:** [docs/mesaj-bicimi.md](https://github.com/MAKU-VBA-GBT-II/group-b/blob/main/docs/mesaj-bicimi.md)  
**Çekirdek ACP Oturum Kaydı (Claude, elle izin):** [`logs/oturum-2026-12-02T21-52-20-058Z-claude.jsonl`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/feature/ajan2-kanit/logs/oturum-2026-12-02T21-52-20-058Z-claude.jsonl)  
**Antigravity Oturum Kaydı (Transcript Export):** [`logs/oturum-antigravity-ajan2.jsonl`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/feature/ajan2-kanit/logs/oturum-antigravity-ajan2.jsonl)

---

## 0. Çekirdek Üzerinden Gerçek ACP Çalıştırması (2026-12-02)

İnceleme önerisi doğrultusunda Ajan 2, grubun Çekirdek istemcisiyle (`cekirdek/cekirdek.mjs`, Zed ACP) **gerçek Claude ajanıyla** çalıştırıldı:

```text
node cekirdek/cekirdek.mjs --arac claude "Ajan 2 (risk analizi) olarak calis: skills/ajan2-alma, skills/ajan2-isleme ve skills/ajan2-teslim SKILL.md dosyalarini oku. Sonra ... python -m unittest tests/test_ajan2.py -v ... python src/ajan2_risk.py --referans-tarih 2026-11-28 ... red testi icin --referans-tarih 2026-12-05 --cikti-red-json runs/ajan2_red_acp.json ..."
```

- **Oturum:** `initialize` (protokol v1, `@agentclientprotocol/claude-agent-acp` 0.114.0) → `session/new` → mod `auto -> default` (Manual) → `session/prompt`; bitiş `stopReason: end_turn`, çıkış kodu `0`.
- **İzinler:** Ajan, 3 SKILL.md dosyasını (alma, işleme, teslim) okudu, ardından komut çalıştırmak için **4 kez izin istedi**; her biri terminalden elle `e` ile verildi (`izin_karari` kayıtları: `secenek: allow-once`, `kaynak: kullanici_terminal`, 21:58:25Z – 21:59:11Z).
- **Sonuç (ajanın kendi özeti):** 6/6 test OK; 140 sevkiyat (134 aktif, 6 iptal), ortalama risk 13.13; yüksek riskli **SVK-G3-0093** (Trabzon → Adana, puan 70, +16 saat; KGM Ilgar Geçidi kapalı, Pozantı Kavşağı tek şerit). Red testi çıkış kodu `2`, `ERR_STALE_DATA`, sorunlu alan `uretim_zamani` → [`runs/ajan2_red_acp.json`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/feature/ajan2-kanit/runs/ajan2_red_acp.json).
- **Not:** İlk komut denemesi kullanıcının yerel Claude Code kancası (`Fact-Forcing Gate`) tarafından bir kez engellendi (kayıtta `failed`), ajan komutu yeniden denedi ve izin istedi. Kayıttaki Claude hesap e-postası gizlilik için `[e-posta gizlendi]` ile değiştirildi; başka değişiklik yapılmadı.
- **Ajanın gözlemi (düzeltildi):** Bu oturumdaki red zarfında `referans_mesaj_id` `"BILINMIYOR"` çıktı. Kök neden: `main()` `red_zarfi_olustur()`'u Ajan 1 `mesaj_id`'si olmadan çağırıyordu. Düzeltmeden sonra `al_ve_dogrula` geri gönderimde hataya Ajan 1 `mesaj_id`'sini ekliyor (ör. `MSG-G3-20261126-001`); JSON okunamıyorsa `"BILINMIYOR"` kalıyor. Testler: `test_red_zarfi_ajan1_mesaj_idsini_tasir`, `test_okunamayan_json_red_zarfi_bilinmiyor`. `runs/ajan2_red_acp.json` ACP oturumunun özgün çıktısı olarak değiştirilmeden bırakıldı.

---

## 1. Çalıştırma Özeti ve Ortam Bilgisi

Duyuru 11 kapsamında belirlenen *"ajanı kendi aracında elle çalıştırma"* şartı doğrultusunda, Ajan 2 risk analizi motoru (`src/ajan2_risk.py`) ve skill seti (`skills/ajan2-alma`, `skills/ajan2-isleme`, `skills/ajan2-teslim`) **Google Antigravity** ortamında yürütülmüştür.

Bu belgedeki kayıtlar, Antigravity oturumunun `.system_generated/logs/transcript.jsonl` dosyasından **doğrudan ve filtrelenmeden dışa aktarılan gerçek sistem olaylarına** (Step 168 – 182) dayanmaktadır. Önceki incelemede (`@sudecukurtas`) belirtilen sahte ajan kaydı kaldırılmış; yerine gerçek komut çağrıları, zaman damgaları ve terminal çıktıları eklenmiştir.

---

## 2. Birim ve Entegrasyon Testlerinin Koşulması

### 2.1. Ajan 2 & Simülasyon Testleri (`tests/test_ajan2.py`)
- **Zaman Damgası:** `2026-12-01T19:25:28Z` (Step 172 – 173)
- **Komut:** `python -m unittest tests/test_ajan2.py -v`
- **Gerçek Çıktı (6/6 OK):**

```text
test_bayat_veri_geri_gonderilir (tests.test_ajan2.Ajan2RiskTestleri.test_bayat_veri_geri_gonderilir) ... ok
test_mgm_kgm_risk_puanlama_ve_teslim_paketi (tests.test_ajan2.Ajan2RiskTestleri.test_mgm_kgm_risk_puanlama_ve_teslim_paketi) ... ok
test_uyumsuz_birim_geri_gonderilir (tests.test_ajan2.Ajan2RiskTestleri.test_uyumsuz_birim_geri_gonderilir) ... ok
test_cli_dinamik_sehir_ve_agirlik_araligi (tests.test_ajan2.SimulasyonG3Testleri.test_cli_dinamik_sehir_ve_agirlik_araligi) ... ok
test_gecersiz_parametre_hatalari (tests.test_ajan2.SimulasyonG3Testleri.test_gecersiz_parametre_hatalari) ... ok
test_varsayilan_8_sehir_ve_tekrarlanabilirlik (tests.test_ajan2.SimulasyonG3Testleri.test_varsayilan_8_sehir_ve_tekrarlanabilirlik) ... ok

----------------------------------------------------------------------
Ran 6 tests in 7.926s

OK
[OK] Dogrulama basarili: 140 satir kural kontrolunden gecti.
```

### 2.2. Tüm Depo Test Paketi (`tests/test_ajan2.py` + `tests/test_ajan3.py`)
- **Zaman Damgası:** `2026-12-01T19:29:52Z` (Step 178 – 182)
- **Komut:** `python -m unittest discover -s tests -p "test_*.py" -v`
- **Sonuç:** `Ran 15 tests in 8.477s` — `OK` (6 Ajan 2 + 9 Ajan 3 testi hatasız geçti).

---

## 3. Risk Analizi Motoru ve Red Testi Koşumları (`src/ajan2_risk.py`)

### 3.1. Başarılı Akış (Üretim & Teslim)
- **Komut:** `python src/ajan2_risk.py --ajan1-json data/ornek-ajan1.json --referans-tarih 2026-11-28`
- **Gerçek Çıktı:**
```text
[OK] Ajan 2 Risk Analizi tamamlandi: 140 sevkiyat incelendi, 1 yuksek/kritik riskli sevkiyat -> C:\Users\Lenovo\Desktop\group-b\data\ajan2_mesaj.json
```
- **Özet Bulgular:**
  - İncelenen toplam sevkiyat: `140` (`134` aktif, `6` iptal)
  - Ortalama risk puanı: `13.13 / 100`
  - Yüksek riskli sevkiyat: **`SVK-G3-0093`** (`Trabzon -> Adana`, `kara`, `gecikmeli`, risk puanı: `70`, ek gecikme: `+16.0` saat, tahmini teslimat: `57.1` saat; dayanaklar: KGM Ilgar Geçidi `kapali`, Pozantı Kavşağı `tek_serit`, Trabzon motorin `86.5 TL/LT`).

### 3.2. Sınır Durumu: Bayat Veri Red Testi
- **Komut:** `python src/ajan2_risk.py --ajan1-json data/ornek-ajan1.json --referans-tarih 2026-12-05 --cikti-red-json $env:TEMP\ajan2_red_test.json`
- **Gerçek Çıktı (Çıkış kodu: `2`):**
```text
[GERI GONDERIM - AJAN 2] Ajan 1 verisi bayat: üretim tarihi 2026-11-26, referans tarih 2026-12-05 (> 3 gün).
[BILGI] Standart red zarfı kaydedildi -> C:\Users\Lenovo\AppData\Local\Temp\ajan2_red_test.json
```
- Üretilen red zarfı `docs/mesaj-bicimi.md` §4 standardına uygundur (`durum: "red"`, `hata_kodu: "ERR_STALE_DATA"`, `sorunlu_alanlar: ["uretim_zamani"]`, `hedef_ajan: "Ajan_1_WebToplayici"`).

---

## 4. `data/ajan2_mesaj.json` Güncelleme Gerekçesi

`main` dalındaki önceki `data/ajan2_mesaj.json` dosyası (commit `891fd06`), `docs/mesaj-bicimi.md` §3'te zorunlu kılınan `"durum": "onay"` alanını içermiyordu ve `2026-11-25T23:14:55Z` tarihli eski bir koşuma aitti. `src/ajan2_risk.py` yeniden çalıştırıldığında dosya güncel sözleşmeye uygun olarak yeniden üretilmiştir:
- `"durum": "onay"` alanı eklendi,
- `"mesaj_id"` (`MSG-G3-20261201-A2-001`) ve `"uretim_zamani"` (`2026-12-01T19:29:42Z`) güncel koşum zamanına göre güncellendi.
- Tüm sayısal metrikler ve `SVK-G3-0093` risk hesaplamaları birebir korunmuştur.
