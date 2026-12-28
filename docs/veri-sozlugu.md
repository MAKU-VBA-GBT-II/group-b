# Veri Sözlüğü — Çok Ajanlı Şirket Programı (Görev 3)

**Sürüm:** v3.0 (Görev 3 — Çok Ajanlı Lojistik Karar Destek Sistemi Uyumlu)  
**Rol ve Sorumlu:** DQ / Ajan 3 — Ece Naz Aktürk (@ece-naz) & BE / Ajan 2 — Aykut Çakıcı (@Aykuutt)  
**Şirket:** Grup B — Logistics Intelligence Network (LIN)  
**Tarih:** 2026-11-24  
**İlgili Duyuru:** [Duyuru 10](https://github.com/MAKU-VBA-GBT-II/ders/blob/main/Duyuru-10_2026-11-20.md)  

---

## 1. Genel Bakış ve Amaç
Bu veri sözlüğü, Görev 3 kapsamında geliştirilen **Çok Ajanlı Şirket Programı** için veri modellerini, parametrik simülasyon kurallarını ve dış web kaynakları (MGM, KGM, Akaryakıt) ile şirket içi sentetik sevkiyat verilerinin eşleştirme standartlarını belirler.

Sistemde:
- **İç Veri (Sentetik):** Şirketin aktif sevkiyat operasyonları, rotalar, ağırlıklar, taşıma modları ve baz maliyetler.
- **Dış Veri (Gerçek & Kamusal):** Meteoroloji Genel Müdürlüğü (MGM) meteorolojik uyarı haritası, Karayolları Genel Müdürlüğü (KGM) yol durumu bülteni ve serbest akaryakıt pompa fiyatları.
- **Kişisel Veri:** Sistemde gerçek kişi, şoför, müşteri kimliği veya kişisel profil verisi kesinlikle barındırılmaz ve toplanmaz.

---

## 2. Veri Kümesi Özellikleri
- **Örnek Veri Dosyası:** `data/lojistik_sevkiyat_g3_ornek.csv`
- **Hedef Satır Sayısı:** 140 satır (7 gün × 20 sevkiyat/gün)
- **Karakter Kodlaması:** UTF-8
- **Ayraç:** Virgül (`,`)
- **Tohum (Seed):** 42 (Tekrarlanabilir)

---

## 3. Dinamik Simülasyon Parametreleri (Duyuru 10 Kural 3)
`src/simulasyon.py` betiği, web kaynaklarından gelen uyarılara göre dışarıdan dinamik liste ve aralık parametreleri alabilir:

| Parametre | Tip | Varsayılan | Açıklama |
|---|---|---|---|
| `--tohum` (`seed`) | Tam sayı | `42` | Rastgelelik tohumu |
| `--gun-sayisi` (`days`) | Tam sayı | `7` | Simüle edilecek gün sayısı (analiz haftası) |
| `--gunluk-sevkiyat` | Tam sayı | `20` | Gün başına üretilecek sevkiyat sayısı |
| `--baslangic-tarihi` | Metin | `2026-11-20` | `YYYY-MM-DD` ISO başlangıç tarihi |
| `--sehirler` | Metin | `None` (Tüm 8 merkez) | Web uyarısı alan illere odaklanmak için virgülle ayrılmış şehir listesi (örn: `"Istanbul,Ankara,Trabzon"`) |
| `--fiyat-carpani` | Ondalık | `1.0` | Dış piyasadan çekilen akaryakıt fiyatına göre dinamik navlun çarpanı |
| `--min-agirlik` | Tam sayı | `50` | Minimum sevkiyat ağırlığı (kg) |
| `--max-agirlik` | Tam sayı | `10000` | Maksimum sevkiyat ağırlığı (kg) |
| `--gecikme-olasiligi`| Ondalık | `0.15` | Baz operasyonel gecikme olasılığı |
| `--iptal-olasiligi`  | Ondalık | `0.05` | Baz iptal olasılığı |

---

## 4. Alan Tanımları ve Veri Şeması

| Alan Adı | Veri Tipi | Zorunlu | Format / Kural | Örnek |
|---|---|:---:|---|---|
| `sevkiyat_id` | String | Evet | Benzersiz format: `SVK-G3-XXXX` | `SVK-G3-0012` |
| `tarih` | String (ISO) | Evet | `YYYY-MM-DD` ISO tarih formatı | `2026-11-20` |
| `cikis_sehri` | String | Evet | Web kaynaklarıyla eşleşen 8 merkez il | `Antalya` |
| `varis_sehri` | String | Evet | 8 merkez il (`varis_sehri != cikis_sehri`) | `Istanbul` |
| `tasima_modu` | String | Hayır | Yalnız `kara`; sütun yoksa ya da boşsa `kara` sayılır (#130) | `kara` |
| `agirlik_kg` | Integer | Evet | `50` - `10000` kg arası tam sayı | `4538` |
| `mesafe_km` | Integer | Evet | Karayolu ve mod katsayılı mesafe (`100` - `1800` km) | `700` |
| `ucret_tl` | Float | Evet | `((agirlik * 0.50) + (mesafe * mod_çarpanı * 1.6)) * fiyat_carpani` (2 ondalık) | `3389.00` |
| `teslim_suresi_saat` | Float | Koşullu | 1 ondalık basamak. **Kural:** `durum == 'iptal'` ise **BOŞ** kalmalıdır. | `24.0` |
| `durum` | String | Evet | `zamaninda`, `gecikmeli`, `iptal` | `gecikmeli` |
| `arac_tipi` | String | Hayır | Boşsa yükü taşıyabilen en küçük araç otomatik seçilir (#131) | (boş) |

---

## 5. Web Kaynakları Eşleme Şeması (Ajanlar Arası Veri Bağı)

| Dış Web Kaynağı | Web Veri Alanı | İç Veri Eşleşmesi (`data/`) | Ajan 2 İşleme Kuralı |
|---|---|---|---|
| **MGM Uyarı Haritası** | Uyarı Alan İl (`il_adi`), Uyarı Türü (`tur: kar/firtina`), Uyarı Seviyesi (`seviye: sari/turuncu/kirmizi`) | `cikis_sehri` ve `varis_sehri` | Rota güzergahında sarı uyarı varsa risk puanı +25, turuncu uyarıda +50 puan eklenir. |
| **KGM Yol Bülteni** | Güzergah (`guzergah`), Durum (`kapali/tek_serit`), Neden (`kar/heyelan`) | `cikis_sehri` - `varis_sehri` mesafesi | Kapalı yolda tahmini gecikme süresine +12 saat eklenir, teslim süresi güncellenir. |
| **Akaryakıt Fiyatı** | İl bazlı motorin pompa fiyatı (`fiyat_tl`) | `ucret_tl` | Simülasyonun `--fiyat-carpani` katsayısını belirler. |

---

## 6. Ajanlar Arası Mesajlaşma Formatı (JSON Standardı)

Ajan 1'den Ajan 2'ye ve Ajan 2'den Ajan 3'e aktarılan mesaj paketlerinde bulunması zorunlu alanlar:
```json
{
  "mesaj_id": "MSG-G3-20261124-001",
  "uretim_zamani": "2026-11-24T10:00:00Z",
  "kaynak_ajan": "Ajan_1_WebToplayici",
  "hedef_ajan": "Ajan_2_RiskAnaliz",
  "veri": {
    "mgm_uyarilari": [
      {
        "il": "Trabzon",
        "seviye": "turuncu",
        "tur": "yogun_kar",
        "kaynak_url": "https://www.mgm.gov.tr/tahmin/meteorolojik-uyari-ve-degerlendirmeler.aspx"
      }
    ],
    "kgm_yol_durumu": [
      {
        "guzergah": "Trabzon-Gaziantep",
        "durum": "tek_serit",
        "kaynak_url": "https://www.kgm.gov.tr"
      }
    ]
  }
}
```

---

## 7. Referans Tabloları (Araç, Güzergâh İlleri ve Geçiş Ücretleri — #131, #132, #143)

### 7.1 Araç Tipleri Tablosu (`data/arac_tipleri.csv` — #131, #143)
Yakıt tüketimi ve köprü/feribot araç sınıfı eşleşmesi için kullanılan teknik katalog tablosudur (UTF-8 BOM'suz, virgül ayraçlı):

| Alan Adı | Veri Tipi | Zorunlu | Açıklama | Örnek |
|---|---|:---:|---|---|
| `arac_tipi` | String | Evet | Araç tipi kısa adı (`kamyonet`, `kamyon`, `tir`) | `kamyon` |
| `bos_agirlik_kg` | Float | Evet | Boş araç ağırlığı (kg) | `7200` |
| `kapasite_kg` | Float | Evet | Yasal taşıma kapasitesi / istiap haddi (kg, > 0) | `10800` |
| `bos_tuketim_l100km` | Float | Evet | Boş tüketim (L/100 km) | `22.0` |
| `dolu_tuketim_l100km` | Float | Evet | Tam yüklü tüketim (L/100 km, `>= bos_tuketim_l100km`) | `28.0` |
| `aks_sayisi` | Integer | Evet | Yere değen toplam aks sayısı (`2`, `5` vb. — #143 geçiş sınıfı için) | `2` |
| `kaynak_adi` | String | Evet | Üretici katalog / referans adı | `Ford Trucks 1833 4x2 Yol Kamyonu Teknik Katalog` |
| `kaynak_url` | String (URL) | Evet | Kaynak web bağlantısı | `https://www.fordtrucks.com.tr/tr/yol-kamyonlari/1833` |

### 7.2 Güzergâh İlleri Tablosu (`data/guzergah_illeri.csv` — #132)
8 lojistik merkez arasındaki 28 karayolu güzergâhının sırasıyla geçtiği illeri tanımlar (dönüş yönü ters sırayla otomatik okunur):

| Alan Adı | Veri Tipi | Zorunlu | Açıklama | Örnek |
|---|---|:---:|---|---|
| `cikis` | String | Evet | Çıkış merkezi | `Istanbul` |
| `varis` | String | Evet | Varış merkezi | `Ankara` |
| `iller` | String | Evet | Noktalı virgül (`;`) ile ayrılmış sıralı il listesi | `Istanbul;Kocaeli;Sakarya;Duzce;Bolu;Ankara` |
| `kaynak_url` | String (URL) | Evet | Harita / güzergâh doğrulama bağlantısı | `https://www.openstreetmap.org/directions` |

### 7.3 Geçiş Ücretleri Tablosu (`data/gecis_ucretleri.csv` — #143)
İstanbul seferlerinde kara (Osmangazi Köprüsü + Altınova çıkışı) ve feribot (İDO Eskihisar–Topçular) geçiş ücretlerini taşır:

| Alan Adı | Veri Tipi | Zorunlu | Açıklama | Örnek |
|---|---|:---:|---|---|
| `gecis` | String | Evet | Geçiş kodu: `osmangazi_koprusu`, `altinova_cikisi`, `eskihisar_topcular` | `osmangazi_koprusu` |
| `arac_sinifi` | String | Evet | İşletmeci resmî sınıf adı (`1. sınıf`, `2. sınıf`, `Kamyon 2 Aks`, `Tır`) | `2. sınıf` |
| `aks_sayisi` | Integer | Evet | Eşleşecek aks sayısı | `2` |
| `arac_tipi` | String | Hayır | Aynı aks sayısında özel sınıf ayrımı için (ör. `kamyonet`); boşsa o aks sayısının genel satırıdır | `kamyonet` |
| `ucret_tl` | Float | Evet | Tek yön KDV dâhil geçiş ücreti (TL, 2 ondalık) | `1870.00` |
| `gecerlilik_tarihi` | String (ISO) | Evet | Tarifenin yürürlük tarihi (`YYYY-MM-DD`) | `2026-07-01` |
| `kaynak_url` | String (URL) | Evet | Resmî tarife sayfası bağlantısı | `https://isletme.otoyolas.com.tr/gecis-ucreti-hesapla/` |

---

## 8. Kabul ve Doğrulama Kriterleri
- [x] `src/simulasyon.py` betiği `--sehirler` argümanıyla sadece seçilen iller arasında sevkiyat üretebilmelidir.
- [x] Dış web kaynaklarındaki il isimleri ile simülasyondaki `cikis_sehri` ve `varis_sehri` birebir uyumlu olmalıdır.
- [x] `durum == 'iptal'` kayıtlarında `teslim_suresi_saat` alanı kesinlikle boş bırakılmalıdır.
- [x] Üretilen tüm sayılar kaynak URL ve zaman damgasıyla taşınmalıdır.
