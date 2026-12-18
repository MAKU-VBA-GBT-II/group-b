# Ajan 3 Denetim, Kalite Kontrol ve Müşteri Teslim Raporu

**Rapor Tarihi / Üretim Zamanı:** `2026-12-18T20:57:36Z`  
**Mesaj ID:** `MSG-G3-20261218-A3-001`  
**Referans Mesaj (Ajan 2):** `MSG-G3-20261218-A2-001`  
**Sorumlu:** DQ / Ajan 3 — Ece Naz Aktürk (`@ece-naz`)  
**Şirket:** Grup B — Logistics Intelligence Network (LIN)  

---

## 1. Genel Denetim ve Kalite Kontrol Özeti

| Metrik | Değer | Açıklama |
|---|---|---|
| **Genel Denetim Kararı** | **`ONAYLANDI`** | Ajan 2 çıktı paketi şema, tazelik ve tutarlılık onayından geçti |
| Toplam İncelenen Sevkiyat | 350 | G3 örnek sevkiyat evreni |
| Aktif Sevkiyat | 341 | Rota riski ve yakıt katsayısı uygulanan aktif operasyonlar |
| İptal Sevkiyat | 9 | Operasyonel teslim süresi boş bırakılan iptal kayıtları |
| Ortalama Risk Puanı | 11.01 / 100 | Şirket genel ortalama gecikme riski |
| Kritik Eşik Değeri | **65 Puan** | Eşik üstü sevkiyatlar için müşteri bildirimi zorunludur |
| Kritik Riskli Sevkiyat Sayısı | **5 Adet** | KGM kapalı yol bülteniyle eşleşen rota |
| Bağımsız Yeniden Hesap | **UYUMLU** | Ajan 1 `MSG-G3-20261218-A1-001` ham verisinden 350 sevkiyat yeniden puanlandı; 8 yüksek riskli kayıt birebir eşleşti |
| Tarih Penceresi | 3 gün (2026-12-18'den itibaren) | 70 sevkiyat pencere içinde (hava/yol uyarısı uygulandı), 271 ufuk dışında, 0 geçmiş tarihli |

---

## 2. Onaylanan Kritik Riskli Sevkiyat ve Müşteri Mesajı

### 🚨 Sevkiyat: `SVK-LINLO-0114` (Izmir -> Antalya)
- **Tahmini Ek Gecikme:** `+16.0 saat` (Toplam Teslimat: ~`47.0` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Izmir motorin 87.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: İzmir Çevre otoyolunun Sanayi kavşak kolları ile Fahrettin Altay kavşak kolları (tek_serit) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-LINLO-0114** takip numaralı **Izmir -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+16.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~47.0 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Izmir motorin 87.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: İzmir Çevre otoyolunun Sanayi kavşak kolları ile Fahrettin Altay kavşak kolları (tek_serit) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-LINLO-0200` (Trabzon -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`45.1` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-LINLO-0200** takip numaralı **Trabzon -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~45.1 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-LINLO-0246` (Trabzon -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`47.5` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-LINLO-0246** takip numaralı **Trabzon -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~47.5 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-LINLO-0247` (Trabzon -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`48.4` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-LINLO-0247** takip numaralı **Trabzon -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~48.4 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-LINLO-0348` (Trabzon -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`45.7` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-LINLO-0348** takip numaralı **Trabzon -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~45.7 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Maçka-Trabzon-Gümüşhane İl Sınırı yolunun 38. km. sinde bulunan Şehit Saner Ayar Tün... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
## 3. Ajan 3 Skill Doğrulama ve ACP Zincir Uyumu
- **Alma Skill'i (`skills/ajan3-alma`):** Ajan 2 JSON paketi eksik alan, aralık aşımı ve mantıksal tutarsızlık filtrelerinden geçirildi.
- **Bağımsız Yeniden Hesap:** Ajan 2 modülü kullanılmadan ham Ajan 1 verisi + şirket CSV'sinden risk puanları, ek gecikmeler ve özet metrikler yeniden hesaplandı; Ajan 2 ile uyumlu.
- **İşleme Skill'i (`skills/ajan3-isleme`):** Risk puanı eşiği (65) filtresi çalıştı; KGM kapalı yol bülteniyle rota tutarlılığı teyit edildi.
- **Teslim Skill'i (`skills/ajan3-teslim`):** Resmi duyuru linki içeren müşteri mesajı üretilerek `runs/2026-12-18T20-53-24Z-claude/ajan3.json` oluşturuldu.

*Bu rapor Logistics Intelligence Network (LIN) Ajan 3 denetim motoru tarafından üretilmiştir.*