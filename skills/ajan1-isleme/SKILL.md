---
name: ajan1-isleme
description: Ajan 1'in ham verisini (data/ajan1_ham.json) Ortak Mesaj Biçimi'ne (docs/mesaj-bicimi.md) çevirir, zorunlu alanları ekler, kural ihlalinde red zarfı üretir. Ham veri üretildikten sonra kullan.
---

# ajan1-isleme: Ham veriyi sözleşmeye çevirme

## Girdiler
- data/ajan1_ham.json (ajan1-alma çıktısı)
- Biçim: docs/mesaj-bicimi.md (Ajan 1 → Ajan 2 bölümü).

## Çıktılar
- Onay paketi: data/ajan1_gercek_ciktisi_2aralik.json (durum: onay; önceki koşum: data/ajan1_gercek_ciktisi.json)
- Red zarfı (gerekirse): data/ajan1_red.json (durum: red)

## Dönüşüm kuralları
1. mesaj_id biçimi MSG-G3-YYYYMMDD-A1-XXX olmalı.
2. uretim_zamani ISO-8601 UTC olmalı.
3. Her kayıtta kaynak, kaynak_url ve erisim_tarihi (YYYY-MM-DD) dolu olmalı. Eksik kayıt pakete girmez.
4. Akaryakıt birimi TL/LT olmalı, fiyat_tl pozitif sayı olmalı.
5. Ham veride olmayan değer uydurulmaz.

## Red kuralları
- erisim_tarihi üretim tarihinden 3 günden eskiyse: ERR_STALE_DATA
- Zorunlu alan eksikse: ERR_SCHEMA_MISSING
- Birim uyumsuzsa: ERR_UNIT_MISMATCH
Red zarfında: mesaj_id, uretim_zamani, kaynak_ajan, hedef_ajan, referans_mesaj_id, durum (red), gerekce, sorunlu_alanlar, hata_kodu bulunur.

## Nasıl çalıştırılır
Ajana: "ajan1-isleme skill'ini kullanarak data/ajan1_ham.json'u sözleşmeye çevir."