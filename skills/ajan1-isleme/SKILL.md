---
name: ajan1-isleme
description: Ajan 1'in ham verisini Ortak Mesaj Biçimi'ne (docs/mesaj-bicimi.md §2) çevirir, şema/URL/birim doğrulaması yapar ve --red-json ile gelen red zarflarına göre yalnızca ilgili kaynağı yeniler.
---

# ajan1-isleme: Sözleşmeye çevirme ve red ile yeniden toplama (İnşa Haftası 2)

## Girdiler
- Canlı tarayıcı verisi (`src/ajan1_alma.py`) veya kısmi yenilemede önceki onay paketi (`--onceki-cikti` / `--cikti`)
- Biçim: `docs/mesaj-bicimi.md` (§2 Ajan 1 → Ajan 2 ve §4 Standart Red Zarfı)
- Red zarfı (varsa): `--red-json runs/<oturum-id>/red-N.json`

## Çıktılar
- Onay paketi (`--cikti`): `runs/<oturum-id>/ajan1.json` (`durum: onay`, `kaynak_ajan: Ajan_1_WebToplayici`, `hedef_ajan: Ajan_2_RiskAnaliz`)
- Red zarfı (`--cikti-red-json`): `runs/<oturum-id>/ajan1_red.json` (`durum: red`, çıkış kodu `2`)

## Dönüşüm ve Doğrulama Kuralları
1. `mesaj_id` biçimi `MSG-G3-YYYYMMDD-A1-XXX` olmalı; red sonrası yenilemede sıra numarası artar (`-002`, `-003`).
2. `uretim_zamani` gerçek ISO-8601 UTC (`Z`) zaman damgası olmalı.
3. `veri.mgm_uyarilari`, `veri.kgm_yol_durumu` ve `veri.akaryakit_fiyatlari` listelerindeki her kayıtta `kaynak`, `kaynak_url` (`http`/`https`) ve `erisim_tarihi` (`YYYY-MM-DD`) dolu olmalı.
4. `akaryakit_fiyatlari` boş olamaz; her kayıtta `birim: "TL/LT"` ve `fiyat_tl > 0` zorunludur.

## Red Girdisi (`--red-json`) Davranışı
- Red zarfındaki `hata_kodu`, `sorunlu_alanlar` ve `gerekce` alanları okunur:
  - Yalnızca `akaryakit_fiyatlari` / `birim` / `fiyat_tl` kaynaklıysa sadece Petrol Ofisi verisi yeniden çekilir; taze MGM ve KGM kayıtları korunur.
  - Yalnızca `mgm_uyarilari` kaynaklıysa sadece MGM yeniden çekilir.
  - Yalnızca `kgm_yol_durumu` kaynaklıysa sadece KGM yeniden çekilir.
  - `ERR_STALE_DATA` (`uretim_zamani`) veya genel redde tüm kaynaklar taze olarak yeniden çekilir.
- Korunan kayıtların `erisim_tarihi` 3 günden eskiyse güvenlik gereği onlar da yeniden çekilir.

## Nasıl Çalıştırılır
```bash
# Red zarfıyla hedefli yeniden toplama:
python src/ajan1_alma.py --cikti runs/<oturum-id>/ajan1.json --red-json runs/<oturum-id>/red-1.json
```
