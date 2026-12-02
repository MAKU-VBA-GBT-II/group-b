---
name: ajan1-teslim
description: Ajan 1'in onay paketini doğrular, teslim kaydını logs/ klasörüne yazar ve PR öncesi kontrol listesini tamamlar. Ajan 1 teslimi hazırlanırken kullan.
---

# ajan1-teslim: Doğrulama ve teslim kaydı

## Adımlar
1. Paketi doğrula:
   `python -c "import json;d=json.load(open('data/ajan1_gercek_ciktisi_2aralik.json',encoding='utf-8'));print(d['durum'], d['mesaj_id'], d['uretim_zamani'], len(d['veri']['mgm_uyarilari']), len(d['veri']['kgm_yol_durumu']), len(d['veri']['akaryakit_fiyatlari']))"`
   Çıktıda `durum` değeri `onay` olmalı; `mgm_uyarilari`, `kgm_yol_durumu` ve `akaryakit_fiyatlari` (`8`) sayıları paketle tutarlı olmalı.
2. docs/kaynak-notlari-ajan1.md içindeki kontrol işaretleri gerçekten yapılanlarla aynı mı bak.
3. logs/ajan1-oturum.md dosyasının var olduğunu ve ACP çalıştırma kaydını içerdiğini kontrol et.
4. Kontrol listesini (#75) PR açıklamasına işle.

## Kurallar
- API anahtarı ya da .env dosyası eklenmez.
- Doğrulanmamış adım "tamam" diye işaretlenmez.

## Nasıl çalıştırılır
Ajana: "ajan1-teslim skill'ini kullanarak Ajan 1 teslim kontrolünü yap."