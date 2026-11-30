# Ajan 3 (Denetim, Kalite Kontrol & Müşteri İletişimi) — ACP Elle Çalıştırma Kanıtı

**Tarih:** 2026-11-30  
**Geliştirici / Sorumlu:** Ece Naz Aktürk (`@ece-naz`) — Ajan 3 & Data Quality (DQ)  
**Çalışma Ortamı:** Google Antigravity / Gemini 3.8 Flash & Zed ACP JSON-RPC 2.0 İstemcisi  
**İlgili Görev / Issue:** [Issue #77: [Ajan 3] İnşa Haftası 1](https://github.com/MAKU-VBA-GBT-II/group-b/issues/77)  
**Sözleşme:** [docs/mesaj-bicimi.md](https://github.com/MAKU-VBA-GBT-II/group-b/blob/main/docs/mesaj-bicimi.md)  
**Ham ACP Oturum Kaydı:** [`logs/oturum-20261130-antigravity-ajan3.jsonl`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/feature/ajan3-kanit/logs/oturum-20261130-antigravity-ajan3.jsonl)  

---

## 1. Çalıştırma Özeti

Duyuru 11 kapsamında belirlenen *"ajanı kendi ACP uyumlu aracında elle çalıştırma"* şartı doğrultusunda, Ajan 3 denetim motoru Antigravity ACP oturumu altında yürütülmüştür.

### Koşulan Görev
> "Ajan 2'den gelen veriyi (`data/ornek-ajan2.json`) denetle, risk eşiğini (65) aşan sevkiyatlar için müşteri bildirim paketi ve yönetim raporu üret; hatalı veri için standart red zarfı oluştur."

---

## 2. Terminal ve Araç Koşum İzi (Execution Trace)

### 2.1. Denetim Motorunun Çalıştırılması
```bash
$ python src/ajan3_denetim.py
```
**Çıktı:**
```text
[OK] Ajan 2 paketi basariyla dogrulandi (mesaj_id: MSG-A2-20261128-001, toplam_sevkiyat: 140).
[INFO] Esik ustu (risk >= 65) kritik sevkiyat sayisi: 1
[OK] 1 adet musteri bilgilendirme mesaji hazirlandi.
[OK] Onayli teslim paketi kaydedildi: data/ajan3_mesaj.json
[OK] Denetim raporu kaydedildi: data/ajan3_denetim_raporu.md
[OK] Standart red zarfi ornegi kaydedildi: data/ajan3_red_ornek.json
=== Ajan 3 Denetim ve Teslim Calismasi Basariyla Tamamlandi ===
```

### 2.2. Otomatik Testlerin Koşulması (Unit & Integration)
```bash
$ python -m unittest discover -s tests -p "test_*.py" -v
```
**Çıktı:**
```text
test_bayat_veri_geri_gonderilir (test_ajan2.Ajan2RiskTestleri.test_bayat_veri_geri_gonderilir) ... ok
test_mgm_kgm_risk_puanlama_ve_teslim_paketi (test_ajan2.Ajan2RiskTestleri.test_mgm_kgm_risk_puanlama_ve_teslim_paketi) ... ok
test_uyumsuz_birim_geri_gonderilir (test_ajan2.Ajan2RiskTestleri.test_uyumsuz_birim_geri_gonderilir) ... ok
test_cli_dinamik_sehir_ve_agirlik_araligi (test_ajan2.SimulasyonG3Testleri.test_cli_dinamik_sehir_ve_agirlik_araligi) ... ok
test_gecersiz_parametre_hatalari (test_ajan2.SimulasyonG3Testleri.test_gecersiz_parametre_hatalari) ... ok
test_varsayilan_8_sehir_ve_tekrarlanabilirlik (test_ajan2.SimulasyonG3Testleri.test_varsayilan_8_sehir_ve_tekrarlanabilirlik) ... ok
test_01_gecerli_ajan2_paketi_dogrulama (test_ajan3.TestAjan3Denetim.test_01_gecerli_ajan2_paketi_dogrulama) ... ok
test_02_eksik_alan_geri_gonderim (test_ajan3.TestAjan3Denetim.test_02_eksik_alan_geri_gonderim) ... ok
test_03_sayisal_tutarsizlik_geri_gonderim (test_ajan3.TestAjan3Denetim.test_03_sayisal_tutarsizlik_geri_gonderim) ... ok
test_04_gecersiz_risk_puani_geri_gonderim (test_ajan3.TestAjan3Denetim.test_04_gecersiz_risk_puani_geri_gonderim) ... ok
test_05_gecersiz_url_geri_gonderim (test_ajan3.TestAjan3Denetim.test_05_gecersiz_url_geri_gonderim) ... ok
test_06_esik_suzme_ve_onay (test_ajan3.TestAjan3Denetim.test_06_esik_suzme_ve_onay) ... ok
test_07_musteri_mesaji_uretimi (test_ajan3.TestAjan3Denetim.test_07_musteri_mesaji_uretimi) ... ok
test_08_uctan_uca_calistir (test_ajan3.TestAjan3Denetim.test_08_uctan_uca_calistir) ... ok
test_09_standart_red_zarfi_uretimi (test_ajan3.TestAjan3Denetim.test_09_standart_red_zarfi_uretimi) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.422s

OK
```

---

## 3. Üretilen ve Doğrulanan Çıktılar

| Dosya | Tür | Açıklama |
|---|---|---|
| [`data/ajan3_mesaj.json`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/main/data/ajan3_mesaj.json) | Onay Çıktısı | 140 sevkiyattan Trabzon ➔ Adana rotasında Ilgar Geçidi kapalı yol nedeniyle 76 risk puanı alan `SVK-G3-0093` için KGM bağlantılı müşteri bildirim paketi |
| [`data/ajan3_denetim_raporu.md`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/main/data/ajan3_denetim_raporu.md) | Yönetim Raporu | DQ ve PM incelemesi için onay, metrik ve olay özet tablosu |
| [`data/ajan3_red_ornek.json`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/main/data/ajan3_red_ornek.json) | Red Çıktısı | Ajan 2 özetinde sayısal tutarsızlık (`toplam != aktif + iptal`) durumunda üretilen `docs/mesaj-bicimi.md` §4 standart red zarfı |
| [`logs/oturum-20261130-antigravity-ajan3.jsonl`](https://github.com/MAKU-VBA-GBT-II/group-b/blob/feature/ajan3-kanit/logs/oturum-20261130-antigravity-ajan3.jsonl) | ACP Oturum Kaydı | Zed ACP JSON-RPC 2.0 zaman damgalı protokol olay ve izin kararları kaydı |
