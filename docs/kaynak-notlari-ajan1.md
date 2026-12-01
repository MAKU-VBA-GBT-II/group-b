# Kaynak notları — Ajan 1 (Görev 3)

Bu dosya, Ajan 1'in kullandığı kaynakları, erişim tarihlerini ve kontrol sonuçlarını kayıt altına alır. Her "evet" işareti, ilgili kontrolün gerçekten yapıldığını gösterir.

## 1. MGM Meteorolojik Uyarılar (Türkiye uyarı haritası)
- URL (bugün, 1 Aralık): https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1
- URL (yarın, 2 Aralık): https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2
- Erişim tarihi: 2026-12-01
- Alma yöntemi: Playwright (headless Chromium) ile `src/ajan1_alma.py` çalıştırıldı, 81 il renk değeri okundu (`data/ajan1_ham.json`).
- Renk eşlemesi: Sarı renk (rgb 247,247,57), MGM harita açıklamasındaki "Az Tehlikeli" seviyesi ile `seviye: sari` olarak eşlendi. Turuncu ve kırmızı, kontrol edilen iki günde görülmedi. Bu eşleme bir yorumdur; kaynakta tür bilgisi yok, `tur` alanı renk kaynaklı olarak işaretlendi.
- Bugün ve yarın haritasında yeşil iller uyarı değildir; yalnızca sarı iller pakete alındı (16 bugün, 21 yarın).
- robots.txt kontrol edildi: evet. Genel kural (`User-agent: *`) için `Allow: /` var; `/Meteouyari/` yasak değil. `meta-externalagent` ve `Amazonbot` için tüm site yasak, bu botlar kullanılmıyor.
- Kullanım koşulları kontrol edildi: evet. mgm.gov.tr üzerindeki kullanım koşulları / yasal uyarı sayfalarında otomatik erişim, veri çekme, tarama veya bot kullanımına dair bir kısıt bulunmadı.
- Tarayıcı gerekti mi: evet (harita dinamik olarak yükleniyor).
- Kişisel veri: toplanmadı.

## 2. KGM Günlük Yol Durumu Bülteni
- URL: https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx
- Erişim tarihi: 2026-12-02
- Bülten tarihi: 1.12.2026 (güncelleme 07:55)
- Alınan kayıtlar: "Kar ve Tipi Nedeniyle Kapalı Yollar" tablosundaki 12 kayıt (durum: kapali), bülten maddelerinden 2 kapalı kayıt (İzmir Çevre yolu Bornova bağlantı kolu gece kapanışı; Antalya-Alanya Alanya Tünelleri istikameti). Diğer bülten maddeleri (şerit işaretlemesi, kontrollü geçiş, dikkat uyarıları) pakete alınmadı, çünkü kapalı ya da tek şerit değiller.
- Tabloda "1-34 toplam 34" yazıyor, bu not dosyasında 12 kapalı yol kaydı kullanılıyor. Tamamı için sayfanın alt kısmını yeniden kontrol etmek gerekebilir.
- Kış programı kodları (D: daimi açık, I: imkan bulundukça açık, PD: program dışı) kayıt bazında notlara eklenmedi; durum alanı kapali olarak yazıldı.
- robots.txt kontrol edildi: evet. https://www.kgm.gov.tr/robots.txt sayfası bulunamadı (404), dolayısıyla robots.txt ile tanımlı bir tarama engeli yok.
- Kullanım koşulları kontrol edildi: Sayfa alt kısmındaki "Site Kullanım Şartları" bağlantısı: https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/Root/SiteKullanimSartlari.aspx. Bulunan ek belgeler: Bilgi Güvenliği Politikası (kurumsal) ve Kişisel Verilerin İşlenmesine İlişkin Aydınlatma Metni. Toplanan veriler kişisel veri içermez.
- Tarayıcı gerekti mi: hayır, bülten sayfası HTML olarak açılıp kayıtlar kopyalandı.
- Kişisel veri: toplanmadı.

## 3. Akaryakıt fiyatı (Petrol Ofisi)
- URL: https://www.petrolofisi.com.tr/akaryakit-fiyatlari
- Erişim tarihi: 2026-12-02
- Alınan ürün: V/Max Diesel (motorin), 8 merkez: Trabzon, Antalya, Ankara, İstanbul (Avrupa), İzmir, Adana, Bursa, Gaziantep.
- Fiyat birimi: TL/LT. Sayfada her değer "KDV dahil fiyat, KDV hariç fiyat" olarak iki sayı içeriyor; pakete KDV dahil (ilk sayı) değer yazıldı. KDV hariç değerler pakete alınmadı.
- Sayfada fiyat tarihi görünmüyor; erişim tarihi bu nedenle kullanıldı.
- robots.txt kontrol edildi: evet. `User-agent: *` için `Allow: /` var. Tek yasak `/*arama-sonuclari?q=` (site içi arama sonuçları); `/akaryakit-fiyatlari` yasak değil.
- Kullanım koşulları kontrol edildi: evet. Yasal uyarı sayfasında sitenin içeriğinin kopyalanması ve dağıtılması yasak olarak yazılı. Konu eğitmene (@eofdred) sorulduğunda, eğitim ve analiz amaçlı kullanımda tablonun depoda kalmasının sakıncası olmadığı yazılı olarak bildirildi (#75 yorumu). Kaynak, bu izin kapsamında kullanılmaktadır.
- Tarayıcı gerekti mi: evet (fiyat tablosu tarayıcıda açıldı).
- Kişisel veri: toplanmadı.

## Kişisel veri (tüm kaynaklar)
Toplanmadı: evet. Ad, telefon, adres ve kullanıcı yorumu gibi kişisel veri hiçbir kaynaktan alınmadı.