---
name: ajan2-alma
description: Ajan 2 için Ajan 1 web veri paketini ve şirket sevkiyat verisini okur; eksik alan, bayat tarih, uyumsuz birim ve kaynak URL eksiklerini denetler.
---

# ajan2-alma — Ajan 2 Girdi Alma ve Doğrulama Skill'i

## Amaç
Ajan 1'in gerçek çıktısını (en güncel `data/ajan1_gercek_ciktisi*.json`; Çekirdek zincirinde `--ajan1-json` ile verilen dosya) ve şirket içi sentetik sevkiyat verisini (`data/lojistik_sevkiyat_g3_ornek.csv`) alır; `docs/mesaj-bicimi.md` ve `docs/veri-sozlugu.md` (v3.0) standartlarına göre doğrular. Eksik, bayat veya uyumsuz veri tespitinde standart red zarfı üreterek işi gerekçesiyle Ajan 1'e geri gönderir.

## Girdiler
- Ajan 1 mesaj paketi: `--ajan1-json` (varsayılan: `durum: onay` olan ve `uretim_zamani` en yeni `data/ajan1_gercek_ciktisi*.json`; hiç yoksa `data/ajan1_mesaj.json`). Seçilen dosya `[BILGI] Ajan 1 girdisi: ...` satırıyla yazdırılır. Örnek/sahte ara dosya yalnızca testlerde kullanılır.
- Sevkiyat veri seti: `--sevkiyat-csv` (varsayılan: `data/lojistik_sevkiyat_g3_ornek.csv`)
- Red zarfı çıktı dosyası: `--cikti-red-json` (varsayılan: `--cikti` ile aynı klasörde `ajan2_red.json`; Çekirdek bu dosyayı okur)
- Ajan 3'ten gelen red zarfı: `--red-json` (opsiyonel; ayrıntı `ajan2-teslim` skill'inde)

## Çekirdek Akışı (İnşa Haftası 2, #87)
> **Çapraz-OS:** Komutlar Windows, macOS ve Linux'ta aynıdır. `python`, etkin `.venv` ortamının Python'udur (Çekirdek ajanı `.venv` `PATH` önceliği ve `PYTHONUTF8=1` ile çalıştırır; `.venv` dışında macOS/Linux'ta `python3` gerekebilir). Yollar repo köküne göre ve `/` ile yazılır; betik bunları `pathlib.Path` ile çözer, sabit makine yolu kullanılmaz. JSON çıktıları UTF-8 BOM'suz yazılır.

Çekirdek her koşu için `runs/<oturum-id>/` klasörü açar ve Ajan 2'yi şöyle çağırır:
```bash
python src/ajan2_risk.py --ajan1-json runs/<oturum-id>/ajan1.json --cikti runs/<oturum-id>/ajan2.json
```
- Çıkış kodu `0`: `ajan2.json` (`durum: onay`) ve `ajan2_risk.csv` yazıldı → Ajan 3'e geçilir.
- Çıkış kodu `2`: `ajan2_red.json` (`durum: red`, `hedef_ajan: Ajan_1_WebToplayici`) yazıldı → Çekirdek Ajan 1'i gerekçeyle yeniden çalıştırır.
- Çıkış kodu `1`: Girdi dosyası okunamadı veya `--red-json` Ajan 2'ye hitap etmiyor (program hatası, red değil).
- Tazelik sınırı: `--max-yas-gun` (varsayılan `3` gün)
- Referans tarih: `--referans-tarih` (opsiyonel YYYY-MM-DD)

## Kontrol Kuralları
1. **Zorunlu Zarf Alanları:** `mesaj_id`, `uretim_zamani`, `kaynak_ajan`, `hedef_ajan`, `veri` alanları boş olamaz (`ERR_MISSING_FIELD`).
2. **Tazelik Denetimi:** `uretim_zamani` ve dış kaynak `erisim_tarihi` değerleri referans tarihten `max_yas_gun` (3 gün) günden eski olamaz (`ERR_STALE_DATA`).
3. **Birim & Değer Denetimi:** `akaryakit_fiyatlari` listesinde her kayıtta `birim == "TL/LT"` ve `fiyat_tl > 0` olmalıdır (`ERR_UNIT_MISMATCH`).
4. **Kaynak İzlenebilirliği:** Her MGM, KGM ve akaryakıt kaydında geçerli `http://` veya `https://` `kaynak_url` bulunmalıdır.
5. **Sevkiyat Şeması:** CSV dosyası v3.0 10 sütununa uymalı, `cikis_sehri != varis_sehri` olmalı, ücrette virgül ondalık bulunmamalı ve `iptal` satırlarında `teslim_suresi_saat` boş olmalıdır.

6. **İsteğe Bağlı Bölümler:** `guzergah_sureleri` (#133), `feribotlu_guzergahlar` (#143) ve `hava_tahmini` (#129) varsa alanları, sayıları, tarihleri ve `kaynak_url`'leri doğrulanır (`docs/mesaj-bicimi.md` §2.1). `rota_cizgisi` (#141) varsa en az iki geçerli `[enlem, boylam]` noktası içermelidir. Yoksa paket reddedilmez. `yol_verisi_durumu: "alinamadi"` ise `kgm_yol_durumu` boş olabilir; işaret yoksa eksik yol bölümü yine reddedilir.
7. **Araç Tipi:** Sevkiyat CSV'sinde `arac_tipi` sütunu isteğe bağlıdır (#131).

## Standart Geri Gönderme (Red) Zarfı
Herhangi bir kural ihlal edildiğinde `GeriGonderimHatasi` fırlatılır ve `docs/mesaj-bicimi.md` formatında aşağıdaki red zarfı kaydedilir:
```json
{
  "mesaj_id": "MSG-G3-YYYYMMDD-RED-001",
  "uretim_zamani": "2026-11-28T12:00:00Z",
  "kaynak_ajan": "Ajan_2_RiskAnaliz",
  "hedef_ajan": "Ajan_1_WebToplayici",
  "referans_mesaj_id": "MSG-G3-...",
  "durum": "red",
  "gerekce": "Ajan 1 verisi bayat: ... (> 3 gün).",
  "sorunlu_alanlar": ["uretim_zamani"],
  "hata_kodu": "ERR_STALE_DATA"
}
```

## Nasıl Çalıştırılır
```bash
# Gerçek Ajan 1 çıktısıyla (varsayılan girdi seçimi):
python src/ajan2_risk.py --cikti-red-json data/ajan2_red.json

# Belirli bir Ajan 1 paketiyle:
python src/ajan2_risk.py --ajan1-json data/ajan1_gercek_ciktisi_2aralik.json --sevkiyat-csv data/lojistik_sevkiyat_g3_ornek.csv

# Red testi ve red zarfı kaydı:
python src/ajan2_risk.py --ajan1-json data/bozuk_girdi.json --cikti-red-json data/ajan2_red_ornek.json
```
