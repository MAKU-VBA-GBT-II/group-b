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
- Bülten tarihi: 2.12.2026 (tablo güncelleme: `2.12.2026 21:05:00`)
- Alınan kayıtlar:
  - **"Kar ve Tipi Nedeniyle Kapalı Yollar" tablosu:** Sayfadaki tabloda sayfalama yoktur; `SIRA NO 1–21` arası **21 kayıt** doğrudan listelenmektedir ve tamamı (`durum: kapali`) pakete alınmıştır. (Notun önceki sürümünde geçen `"1-34 toplam 34"` ifadesi, `yol.kgm.gov.tr/kapaliyollar` harita/liste görünümündeki veya önceki günkü toplam kapalı yol sayısından kalmaydı ve ilk koşumda yalnızca 12 kayıt kopyalanmıştı; 2 Aralık 21:05 canlı kontrolünde bülten sayfasındaki tablonun tamamı olan 21 kaydın hepsi eksiksiz eklendi.)
  - **"Yol Durum Bülteni" metin maddeleri (9 madde):** Yalnızca `kapali` veya `tek_serit` olan 7 madde pakete alındı:
    - `kapali` (5): Aydın-Denizli otoyolu (Aydın istikameti kapalı), Ermenek-Mut yolu (03.12.2026 10:00–17:00 planlı patlatma kapanışı), Selçuk-Kuşadası yolu (heyelan, Kuşadası yönü kapalı), Tosya-İskilip yolu (köprü yapımı, trafiğe kapalı), Yedisu-Erzincan İl Sınırı yolu (köprü bakım onarımı, Erzincan istikameti kapalı).
    - `tek_serit` (2): Adana-Şanlıurfa otoyolu (2 şerit kapalı, sol şeritten kontrollü), İyidere-Rize-Pazar yolu (bölünmüş yolun her iki yönü tek şeritten kontrollü).
    - Alınmayan 2 madde: Kınalı-Malkara yolu (alt geçit ayak imalatı / trafik işaretlerine dikkat uyarısı) ve Nurdağı-Gaziantep yolu (yol yapım çalışması / kontrollü geçiş); kapalı veya tek şerit daralması belirtilmediği için kapsam dışı bırakıldı.
- Kış programı kodları (D: daimi açık, I: imkan bulundukça açık, PD: program dışı) sözleşmedeki `kgm_yol_durumu` şemasında ayrı alan olmadığı için pakette `durum: kapali` olarak işlendi.
- robots.txt kontrol edildi: evet. https://www.kgm.gov.tr/robots.txt sayfası bulunamadı (404), dolayısıyla robots.txt ile tanımlı bir tarama engeli yok.
- Kullanım koşulları kontrol edildi: evet. https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/Root/SiteKullanimSartlari.aspx sayfasının tam metni okundu. Özet sonuçlar:
  - **Madde 1 (Telif ve Kullanım):** Sitedeki tüm içerik KGM'ye aittir (`© Tüm hakları saklıdır`). **Kaynak gösterilmek kaydıyla eğitim, araştırma ve bilgilendirme amacıyla kullanılabilir; ticari amaçla kullanılamaz; değiştirilemez, çoğaltılamaz, dağıtılamaz veya başka bir platformda yayımlanamaz.**
  - **Madde 7 (Güvenlik / Erişim):** Otomatik erişim (`bot`/`scraping`) kelimesi açıkça geçmemekle birlikte, sistem güvenliğini tehdit eden, çalışmasını engelleyen, veri bütünlüğünü bozan veya yetkisiz erişim girişiminde bulunan faaliyetler yasaklanmıştır.
  - **Madde 4 & 8 (Sorumluluk ve KVKK):** Bilgiler bilgilendirme amaçlıdır; ziyaret sırasında teknik erişim logları (IP, erişim zamanı, ziyaret edilen sayfalar) 6698 sayılı KVKK kapsamında tutulabilir, kişisel veri toplanmaz.
  - **Değerlendirme:** Çalışma ticari amaç taşımayan ders/eğitim projesi olduğu için Madde 1 kapsamında kaynak (`kaynak: KGM`, `kaynak_url`) gösterilerek özet yol durumu kayıtları kullanılmaktadır; ham sayfa veya doküman çoğaltılıp yayımlanmamaktadır.
- Tarayıcı gerekti mi: evet (güncel 2.12.2026 21:05 tablosu ve Site Kullanım Şartları sayfası tarayıcıda okundu).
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
## Ek kaynaklar (#129, #132, #133)
- Hava tahmini: Open-Meteo (`api.open-meteo.com`), API anahtarı yok, bugün + 10 gün.
  - Kullanım koşulları (https://open-meteo.com/en/terms, kontrol: 2026-12-26): ücretsiz API yalnız ticari olmayan kullanım içindir; sınır günde 10.000, saatte 5.000, dakikada 600 çağrıdan azdır; veri CC BY 4.0 lisanslıdır.
  - Değerlendirme: ders projesi ticari değildir; koşu başına 8 çağrı yapılır. Kaynak: "Weather data by Open-Meteo.com".
- Mesafe ve sürüş süresi: FOSSGIS Valhalla (`valhalla1.openstreetmap.de`, `truck`), veri © OpenStreetMap katkıcıları (ODbL).
  - Kullanım koşulları (kontrol: 2026-12-26): ortak demo sunucusu adil kullanım kurallarına bağlıdır (https://github.com/valhalla/valhalla). Kullanıcı başına saniyede 1 istek sınırı vardır (https://github.com/valhalla/valhalla/discussions/3373); üretim/ticari kullanım için değildir.
  - Değerlendirme: ders projesidir; istekler arasında 1,1 saniye beklenir, `User-Agent` gönderilir, sonuçlar `data/guzergah_onbellek.json` içinde saklanır.
- Yakıt: bütün illerin motorin fiyatı alınır. İstanbul için Avrupa yakası kullanılır.
