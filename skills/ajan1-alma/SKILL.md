---
name: ajan1-alma
description: Grup B Ajan 1'in MGM uyarı haritası, KGM günlük yol bülteni ve Petrol Ofisi motorin fiyatlarını Playwright ile sağlam biçimde toplaması için kullanılır.
---

# ajan1-alma: Tarayıcıyla web verisi çekme (İnşa Haftası 2)

## Amaç
MGM uyarı haritası (bugün `Gun=1` ve yarın `Gun=2`), KGM Günlük Yol Durumu Bülteni ve Petrol Ofisi akaryakıt tablosunu headless Chromium (Playwright) ile canlı okumak. Yorum ya da tahmin yapılmaz; yalnızca sayfadaki değerler kaydedilir.

## Girdiler (Parametreli — Çekirdek Uyumlu)
- Kaynak listesi ve yasal kontroller: `docs/kaynak-notlari-ajan1.md`
- Kod: `src/ajan1_alma.py`
- `--cikti` / `--cikti-json`: `docs/mesaj-bicimi.md` §2 onay paketinin yazılacağı yol (Çekirdek: `runs/<oturum-id>/ajan1.json`, varsayılan `data/ajan1_gercek_ciktisi.json`)
- `--ham-cikti`: ham veri kaydı (varsayılan `data/ajan1_ham.json`)
- `--ekran-cikti`: MGM bugün haritası ekran görüntüsü (varsayılan `data/ajan1_mgm_ekran.png`)
- `--bekleme-sn`: istekler arası en az bekleme süresi (varsayılan `3.0` sn; 3 saniyenin altına inilmez)
- `--zaman-asimi-ms`: sayfa ve seçici bekleme zaman aşımı (varsayılan `60000` ms)
- `--deneme`: zaman aşımı veya boş sonuçta yeniden deneme sayısı (varsayılan `3`)
- `--red-json`: Ajan 2, Ajan 3 veya Çekirdek'ten gelen red zarfı; verilirse yalnızca sorunlu kaynağı yeniden toplar.
- `--kgm-atla`: KGM bültenine hiç gidilmez; paket `yol_verisi_durumu: "alinamadi"` taşır, zincir yalnız hava tahminiyle sürer (#129). Yalnız istendiğinde kullanılır; Çekirdek: `--ek "ajan1=--kgm-atla"`.

## Adımlar
1. `docs/kaynak-notlari-ajan1.md` içindeki robots.txt ve kullanım koşulları notlarının geçerli olduğunu kontrol et.
2. Repo kökünden parametreli komutu çalıştır:
   `python src/ajan1_alma.py --cikti runs/<oturum-id>/ajan1.json`
3. Yeniden denemeye rağmen sayfa yüklenmez veya boş sonuç dönerse betik `runs/<oturum-id>/ajan1_red.json` (`--cikti-red-json`) dosyasına §4 red zarfı yazar ve `2` çıkış koduyla durur.

## Kurallar
- Kişisel veri toplanmaz; kodda/repoda API anahtarı veya `.env` bulunmaz.
- Göreceli yollar repo kökünden çözülür.
- İstekler arası en az 3 saniye beklenir.
- Renk ya da değer uydurulmaz; okunamayan veya eksik kayıt red zarfıyla bildirilir.
