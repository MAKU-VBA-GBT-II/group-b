---
name: ajan1-alma
description: Grup B Ajan 1'in MGM uyarı haritasından tarayıcı ile (Playwright) veri çekmesi için kullanılır. Ham veriyi data/ajan1_ham.json dosyasına yazar. Web verisi toplanacağı zaman kullan.
---

# ajan1-alma: Tarayıcıyla web verisi çekme

## Amaç
MGM uyarı haritasını headless tarayıcıda açıp il renklerini okumak. Yorum ya da tahmin yapılmaz, yalnızca sayfadaki değerler kaydedilir.

## Girdiler
- Kaynak listesi: docs/kaynak-notlari-ajan1.md
- Kod: src/ajan1_alma.py

## Adımlar
1. Kaynağın robots.txt ve kullanım koşullarının notta "evet" olarak işaretli olduğunu kontrol et.
2. `python src/ajan1_alma.py` çalıştır. Script MGM'nin bugün (`Gun=1`) ve yarın (`Gun=2`) haritalarını açar, istekler arasında 3 saniye bekler.
3. Çıktıdaki `data/ajan1_mgm_ekran.png` görüntüsüne bak. Harita yüklenmiş mi?
4. `data/ajan1_ham.json` dosyasında renk kayıtları dolu mu kontrol et.

## Kurallar
- Kişisel veri toplanmaz.
- İstekler arası en az 3 saniye beklenir.
- Renk ya da değer uydurulmaz. Okunamayan kayıt boş bırakılır.

## Kullanılan dosyalar
- Okur: docs/kaynak-notlari-ajan1.md
- Yazar: data/ajan1_ham.json, data/ajan1_mgm_ekran.png
- Çalıştırır: src/ajan1_alma.py

## Nasıl çalıştırılır
Ajana: "ajan1-alma skill'ini kullanarak MGM haritasından veriyi çek ve data/ajan1_ham.json'a yaz."
Elle: `python src/ajan1_alma.py`