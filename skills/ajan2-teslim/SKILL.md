---
name: ajan2-teslim
description: Ajan 2 risk analizi çıktısını ortak JSON mesaj formatına (Ajan_3_Denetim hedefli) ve CSV raporuna dönüştürür; kaynak URL ve zaman damgasını doğrular.
---

# ajan2-teslim — Ajan 2 Teslim ve Mesaj Paketleme Skill'i

## Amaç
`src/ajan2_risk.py` tarafından üretilen risk puanlarını, rota özetini ve yüksek riskli sevkiyat listesini `docs/mesaj-bicimi.md` sözleşmesine uygun olarak Ajan 3'ün (`Ajan_3_Denetim`) beklediği ortak JSON mesaj biçimine (örnek: `data/ornek-ajan2.json`; Çekirdek koşusunda `runs/<oturum-id>/ajan2.json`) ve tam risk tablosuna dönüştürür.

## Çıktı Formatı ve Kurallar
1. **JSON Mesaj Zarfı (`data/ornek-ajan2.json`):**
   - `mesaj_id` (`MSG-G3-YYYYMMDD-A2-001`)
   - `uretim_zamani` (UTC ISO-8601)
   - `kaynak_ajan`: `"Ajan_2_RiskAnaliz"`
   - `hedef_ajan`: `"Ajan_3_Denetim"`
   - `durum`: `"onay"`
   - `referans_mesaj_id`: Ajan 1 mesaj ID'si
   - `kaynaklar`: Kullanılan tüm benzersiz dış `kaynak_url` ve `erisim_tarihi` listesi
   - `ozet` ve `yuksek_riskli_sevkiyatlar`
2. **CSV Raporu:** Tüm sevkiyatların risk puanı, seviyesi, ek gecikme saati, yakıt etkili ücreti, `kaynak_url_listesi`, `ajan1_mesaj_id` ve `uretim_zamani`. Yol: `--cikti` verildiyse aynı klasörde `ajan2_risk.csv`, yoksa `data/ajan2_risk_analizi.csv`.
3. **Teslim Öncesi Doğrulama:** `yuksek_riskli_sevkiyatlar` içindeki her kaydın en az bir geçerli `kaynak_url` + `erisim_tarihi` kanıtı taşıması zorunludur; aksi halde teslim paketi yazılmaz ve `GeriGonderimHatasi` fırlatılır.
4. **İzlenebilirlik:** Her sayı kaynağını ve üretim zamanını taşır: `ozet` ve her sevkiyat kaydında `ajan1_mesaj_id` ve `uretim_zamani`; `ozet.ajan1_uretim_zamani`; her sevkiyatta `dayanak_kaynaklar` (`kaynak_url`, `erisim_tarihi`).
5. **Çıktı yolu:** `--cikti runs/<oturum-id>/ajan2.json` (Çekirdek); verilmezse `data/ajan2_mesaj.json`.

## Ajan 3 Reddine Yanıt (`--red-json`)
> **Çapraz-OS:** Komutlar Windows, macOS ve Linux'ta aynıdır. `python`, etkin `.venv` ortamının Python'udur (Çekirdek ajanı `.venv` `PATH` önceliği ve `PYTHONUTF8=1` ile çalıştırır; `.venv` dışında macOS/Linux'ta `python3` gerekebilir). Yollar repo köküne göre ve `/` ile yazılır; betik bunları `pathlib.Path` ile çözer, sabit makine yolu kullanılmaz. JSON çıktıları UTF-8 BOM'suz yazılır.

```bash
python src/ajan2_risk.py --ajan1-json runs/<id>/ajan1.json --cikti runs/<id>/ajan2.json --red-json runs/<id>/ajan3_red.json
```
- Zarf `durum: red` ve `hedef_ajan: Ajan_2_RiskAnaliz` olmalıdır; değilse çıkış kodu `1`.
- `sorunlu_alanlar` Ajan 1'in getirdiği veriyi gösteriyorsa (`kaynak_url`, `erisim_tarihi`, `kaynaklar`, `veri.`), Ajan 2 düzeltemez: reddi gerekçesi ve Ajan 3 red kimliğiyle `ajan2_red.json` olarak Ajan 1'e aktarır (çıkış kodu `2`).
- Aksi halde yeniden hesaplar; yeni paket `mesaj_id` `...-A2-002` olur ve `geri_gonderme` alanında yanıt verilen red (`red_mesaj_id`, `kaynak_ajan`, `gerekce`, `sorunlu_alanlar`) yazılır (çıkış kodu `0`).
- Tur sayısı ve üst sınır (en fazla 2) Çekirdek'tedir.

## Örnek Çıktı Parçası
```json
{
  "mesaj_id": "MSG-G3-20261128-A2-001",
  "kaynak_ajan": "Ajan_2_RiskAnaliz",
  "hedef_ajan": "Ajan_3_Denetim",
  "referans_mesaj_id": "MSG-G3-20261128-A1-001",
  "durum": "onay"
}
```

## Reddetme Durumları
1. `kaynak_url` veya `uretim_zamani` taşımayan sayısal çıktıların Ajan 3'e iletilmesi reddedilir.
2. `hedef_ajan` alanı `Ajan_3_Denetim` olmayan teslim paketleri reddedilir.
