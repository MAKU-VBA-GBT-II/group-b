---
name: ajan1-teslim
description: Ajan 1'in onay paketini doğrular, teslim kaydını logs/ klasörüne yazar ve PR öncesi kontrol listesini tamamlar. Ajan 1 teslimi hazırlanırken kullan.
---

# ajan1-teslim: Doğrulama ve teslim kaydı

## Adımlar
1. Paketi doğrula:
   `python -c "import json;d=json.load(open('data/ajan1_gercek_ciktisi.json',encoding='utf-8'));print(d['durum'], d['mesaj_id'], len(d['veri']['akaryakit_fiyatlari']))"`
   Çıktı `onay MSG-G3-... 8` olmalı.
2. docs/kaynak-notlari-ajan1.md içindeki kontrol işaretleri gerçekten yapılanlarla aynı mı bak.
3. logs/ajan1-oturum.md dosyasının var olduğunu ve ACP çalıştırma kaydını içerdiğini kontrol et.
4. Kontrol listesini (#75) PR açıklamasına işle.

## Kurallar
- API anahtarı ya da .env dosyası eklenmez.
- Doğrulanmamış adım "tamam" diye işaretlenmez.

## Nasıl çalıştırılır
Ajana: "ajan1-teslim skill'ini kullanarak Ajan 1 teslim kontrolünü yap."