---
name: ajan3-alma
description: Ajan 3 için Ajan 2'nin gerçek risk analiz paketini alır; şema, tazelik, sayısal tutarlılık, kaynak zorunluluğu ve şirket veri seti uyumunu denetler.
---

# ajan3-alma — Ajan 3 Girdi Alma ve Doğrulama Skill'i (İnşa Haftası 2)

## Amaç
Çekirdek üzerinden gelen gerçek Ajan 2 risk analiz paketini (`runs/<oturum-id>/ajan2.json`, varsayılan `data/ajan2_mesaj.json`) ve şirket sevkiyat veri setini (`data/lojistik_sevkiyat_g3_ornek.csv`) alır; `docs/mesaj-bicimi.md` ve `docs/veri-sozlugu.md` (v3.0) kurallarına göre doğrular. Eksik, bayat, tutarsız veya eşik üstü risk tespitinde standart red zarfı üreterek işi gerekçesiyle ilgili ajana (`Ajan_1_WebToplayici` veya `Ajan_2_RiskAnaliz`) geri gönderir.

## Girdiler (Parametreli — Çekirdek Uyumlu)
- `--ajan2-json`: Ajan 2 mesaj paketi (`runs/<oturum-id>/ajan2.json`, varsayılan `data/ajan2_mesaj.json`)
- `--ajan1-json`: Ajan 1 ham paketi (`runs/<oturum-id>/ajan1.json`); verilirse Ajan 2 sonuçları bağımsız yeniden hesaplanır (Çekirdek her koşuda geçirir)
- `--sevkiyat-csv`: Şirket sevkiyat verisi (varsayılan `data/lojistik_sevkiyat_g3_ornek.csv`)
- `--max-yas-gun`: Paket tazelik üst sınırı (varsayılan `7`)
- `--referans-tarih`: Tazelik kontrolü için referans tarih `YYYY-MM-DD` (varsayılan: bugün)
- `--zorunlu-kaynaklar`: Opsiyonel virgülle ayrılmış zorunlu dış kaynak listesi (örn. `MGM,KGM,AKARYAKIT`)
- `--max-ort-risk`: Opsiyonel ortalama risk üst sınırı (gerçek koşuda red döngüsü tetikleme senaryosu)

## Kontrol Kuralları
1. **Zarf ve Kimlik Denetimi:** `mesaj_id`, `uretim_zamani`, `kaynak_ajan` (`Ajan_2_RiskAnaliz`), `hedef_ajan` (`Ajan_3_Denetim`) alanları doğrulanır.
2. **Tazelik Denetimi:** Ajan 2 paketinin üretim zamanı `--max-yas-gun` (varsayılan 7 gün) sınırını aşamaz (`ERR_STALE_DATA`).
3. **Sayısal Tutarlılık:** `toplam_sevkiyat == aktif_sevkiyat + iptal_sevkiyat` eşitliği sağlanmalı, risk puanları 0–100 arasında olmalıdır (`ERR_NUMERICAL_INCONSISTENCY`, `ERR_INVALID_RISK_SCORE`).
4. **Kaynak İzlenebilirliği:** Tüm dayanak kaynaklarda geçerli `http://` veya `https://` `kaynak_url` bulunmalıdır (`ERR_INVALID_URL` / `ERR_MISSING_SOURCE` ➔ `hedef_ajan: Ajan_1_WebToplayici`).
5. **Veri Kümesi Eşleşmesi:** Riskli olarak bildirilen `sevkiyat_id` kayıtları şirket CSV veri setinde mevcut olmalıdır (`ERR_UNKNOWN_SHIPMENT`).
6. **Bağımsız Yeniden Hesap (#120):** `--ajan1-json` verildiğinde Ajan 3, `ajan2_risk.py`'yi import **etmeden** ham Ajan 1 verisi + şirket CSV'sinden her sevkiyatın risk puanını ve ek gecikmesini kendisi hesaplar; Ajan 2'nin `ozet` metrikleri (toplam/aktif/iptal, yüksek riskli sayısı, ortalama risk), listedeki her yüksek riskli sevkiyatın `risk_puani` / `ek_gecikme_saat` değeri ve listeden düşmüş yüksek riskli sevkiyatlar karşılaştırılır. Uyuşmazlıkta `ERR_RECOMPUTE_MISMATCH`, Ajan 2 paketi başka bir Ajan 1 mesajına dayanıyorsa `ERR_REFERENCE_MISMATCH` ile Ajan 2'ye red zarfı döner. Sonuç `ajan3.json` içindeki `bagimsiz_dogrulama` alanına ve rapora yazılır.
7. **Tarih Penceresi (`--ufuk-gun N`, #117):** Ajan 2 ile aynı pencere kuralı bağımsız hesapta da uygulanır; Ajan 2'nin `ozet.tarih_penceresi` sayılarıyla karşılaştırılır. Pencere yalnız bir tarafta açıksa veya sayılar farklıysa `ERR_RECOMPUTE_MISMATCH` (`ozet.tarih_penceresi`) ile Ajan 2'ye geri gönderilir.

## Nasıl Çalıştırılır (Çekirdek Akışı — Çapraz-OS)
Çekirdek, `.venv` Python ortamını `PATH` önüne ekleyerek ve `PYTHONUTF8=1` ile betiği çalıştırır (göreceli yollar `pathlib.Path` ile repo kökünden çözülür; sabit makine yolu kullanılmaz):
```bash
python src/ajan3_denetim.py --ajan2-json runs/<oturum-id>/ajan2.json --ajan1-json runs/<oturum-id>/ajan1.json --cikti runs/<oturum-id>/ajan3.json
```
*(macOS/Linux sistem Python'unda elle çalıştırırken `python3` kullanılabilir.)*

## Geri Gönderim (Reddetme) Protokolü (Duyuru 12 & `docs/mesaj-bicimi.md` §4)
Kural ihlali veya denetim politikası aşımı tespit edildiğinde:
- `runs/<oturum-id>/ajan3_red.json` (veya `--cikti-red-json`) dosyasına standart red zarfı (`durum: red`, `hedef_ajan`, `referans_mesaj_id`, `gerekce`, `sorunlu_alanlar`, `hata_kodu`) yazılır.
- Betik Çekirdek'in yakalaması için **`2` çıkış koduyla** sonlanır (`0` = onay, `2` = red zarfı yazıldı, `1` = sistem/dosya hatası).
- Gerçek koşuda red döngüsünü sınamak için `--max-ort-risk` veya `--zorunlu-kaynaklar` eşiği kullanılabilir.
