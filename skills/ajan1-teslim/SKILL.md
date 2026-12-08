---
name: ajan1-teslim
description: Ajan 1'in Çekirdek oturum klasörüne yazdığı onay paketini (runs/<oturum-id>/ajan1.json) ve çıkış kodlarını doğrular.
---

# ajan1-teslim: Doğrulama ve Çekirdek teslimi (İnşa Haftası 2)

## Çekirdek Akışı
Çekirdek (`cekirdek/cekirdek.mjs`) Ajan 1'i çalıştırdığında teslim paketi `--cikti runs/<oturum-id>/ajan1.json` yoluna yazılır:
```bash
python src/ajan1_alma.py --cikti runs/<oturum-id>/ajan1.json
```
- **Çıkış kodu `0`:** Geçerli `durum: "onay"` paketi `--cikti` yoluna, ham veri `data/ajan1_ham.json` yoluna yazıldı.
- **Çıkış kodu `2`:** Toplama veya sözleşme hatası; standart §4 red zarfı `--cikti-red-json` (`runs/<oturum-id>/ajan1_red.json`) yoluna yazıldı.
- **Çıkış kodu `1`:** Geçersiz CLI parametresi veya okunamayan `--red-json` dosyası.

## Adımlar
1. Paketi doğrula:
   `python -c "import json;d=json.load(open('runs/<oturum-id>/ajan1.json',encoding='utf-8'));print(d['durum'], d['mesaj_id'], d['uretim_zamani'], len(d['veri']['mgm_uyarilari']), len(d['veri']['kgm_yol_durumu']), len(d['veri']['akaryakit_fiyatlari']))"`
   Çıktı `onay MSG-G3-...` ile başlamalı; her üç liste mevcut olmalı ve akaryakıt sayısı `8` olmalıdır.
2. `docs/kaynak-notlari-ajan1.md` içindeki kaynak izinleri ve kullanım şartları notlarının güncelliğini kontrol et.
3. Çekirdek koşusundan sonra `runs/<oturum-id>/oturum.jsonl` içinde Ajan 1'in `ajan1.json` ürettiğini ve Ajan 2'ye devredildiğini doğrula.

## Kurallar
- API anahtarı ya da `.env` dosyası eklenmez.
- Çekirdek koşusu sırasında repoda `data/ajan1_ham.json` ve istenen `--cikti` dosyası dışında gereksiz dosya değişikliği yapılmaz.
