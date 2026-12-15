# Ajan 3 Denetim, Kalite Kontrol ve Müşteri Teslim Raporu

**Rapor Tarihi / Üretim Zamanı:** `2026-12-15T20:51:52Z`  
**Mesaj ID:** `MSG-G3-20261215-A3-001`  
**Referans Mesaj (Ajan 2):** `MSG-G3-20261215-A2-001`  
**Sorumlu:** DQ / Ajan 3 — Ece Naz Aktürk (`@ece-naz`)  
**Şirket:** Grup B — Logistics Intelligence Network (LIN)  

---

## 1. Genel Denetim ve Kalite Kontrol Özeti

| Metrik | Değer | Açıklama |
|---|---|---|
| **Genel Denetim Kararı** | **`ONAYLANDI`** | Ajan 2 çıktı paketi şema, tazelik ve tutarlılık onayından geçti |
| Toplam İncelenen Sevkiyat | 140 | G3 örnek sevkiyat evreni |
| Aktif Sevkiyat | 134 | Rota riski ve yakıt katsayısı uygulanan aktif operasyonlar |
| İptal Sevkiyat | 6 | Operasyonel teslim süresi boş bırakılan iptal kayıtları |
| Ortalama Risk Puanı | 34.63 / 100 | Şirket genel ortalama gecikme riski |
| Kritik Eşik Değeri | **65 Puan** | Eşik üstü sevkiyatlar için müşteri bildirimi zorunludur |
| Kritik Riskli Sevkiyat Sayısı | **23 Adet** | KGM kapalı yol bülteniyle eşleşen rota |

---

## 2. Onaylanan Kritik Riskli Sevkiyat ve Müşteri Mesajı

### 🚨 Sevkiyat: `SVK-G3-0034` (Trabzon -> Izmir)
- **Tahmini Ek Gecikme:** `+16.0 saat` (Toplam Teslimat: ~`45.2` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: İzmir Çevre Otoyolunun Bornova Viyadüğü Aydın (tek_serit) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0034** takip numaralı **Trabzon -> Izmir** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+16.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~45.2 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: İzmir Çevre Otoyolunun Bornova Viyadüğü Aydın (tek_serit) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0052` (Antalya -> Trabzon)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`48.1` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 88.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0052** takip numaralı **Antalya -> Trabzon** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~48.1 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Antalya motorin 88.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0086` (Ankara -> Trabzon)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`40.9` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Ankara motorin 87.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0086** takip numaralı **Ankara -> Trabzon** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~40.9 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Ankara motorin 87.0 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0093` (Trabzon -> Adana)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`53.1` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0093** takip numaralı **Trabzon -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~53.1 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0007` (Ankara -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`51.8` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Ankara motorin 87.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0007** takip numaralı **Ankara -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~51.8 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Ankara motorin 87.0 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0025` (Antalya -> Ankara)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`41.1` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 88.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0025** takip numaralı **Antalya -> Ankara** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~41.1 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Antalya motorin 88.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0072` (Trabzon -> Adana)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`30.1` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0072** takip numaralı **Trabzon -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~30.1 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0059` (Bursa -> Trabzon)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`43.9` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Bursa motorin 86.9 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0059** takip numaralı **Bursa -> Trabzon** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~43.9 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Bursa motorin 86.9 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0076` (Izmir -> Trabzon)
- **Tahmini Ek Gecikme:** `+16.0 saat` (Toplam Teslimat: ~`40.6` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Izmir motorin 87.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: İzmir Çevre Otoyolunun Bornova Viyadüğü Aydın (tek_serit) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0076** takip numaralı **Izmir -> Trabzon** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+16.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~40.6 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Izmir motorin 87.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: İzmir Çevre Otoyolunun Bornova Viyadüğü Aydın (tek_serit) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0079` (Ankara -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`36.2` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Ankara motorin 87.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0079** takip numaralı **Ankara -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~36.2 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Ankara motorin 87.0 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0088` (Ankara -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`33.6` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Ankara motorin 87.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0088** takip numaralı **Ankara -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~33.6 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Ankara motorin 87.0 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0140` (Ankara -> Antalya)
- **Tahmini Ek Gecikme:** `+24.0 saat` (Toplam Teslimat: ~`33.8` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Ankara motorin 87.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0140** takip numaralı **Ankara -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+24.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~33.8 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Ankara motorin 87.0 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0002` (Ankara -> Adana)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`22.5` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Ankara motorin 87.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0002** takip numaralı **Ankara -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~22.5 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Ankara motorin 87.0 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0008` (Adana -> Antalya)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`23.6` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Adana motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0008** takip numaralı **Adana -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~23.6 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Adana motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0010` (Adana -> Ankara)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`24.3` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Adana motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0010** takip numaralı **Adana -> Ankara** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~24.3 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Adana motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0017` (Izmir -> Adana)
- **Tahmini Ek Gecikme:** `+4.0 saat` (Toplam Teslimat: ~`28.9` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Izmir motorin 87.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: İzmir Çevre Otoyolunun Bornova Viyadüğü Aydın (tek_serit) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0017** takip numaralı **Izmir -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+4.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~28.9 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Izmir motorin 87.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: İzmir Çevre Otoyolunun Bornova Viyadüğü Aydın (tek_serit) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0026` (Gaziantep -> Trabzon)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`26.1` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Gaziantep motorin 87.9 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0026** takip numaralı **Gaziantep -> Trabzon** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~26.1 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Gaziantep motorin 87.9 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0054` (Antalya -> Adana)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`24.4` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 88.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0054** takip numaralı **Antalya -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~24.4 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Antalya motorin 88.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0090` (Trabzon -> Bursa)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`31.3` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0090** takip numaralı **Trabzon -> Bursa** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~31.3 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Trabzon motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0112` (Adana -> Ankara)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`22.9` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Adana motorin 87.8 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0112** takip numaralı **Adana -> Ankara** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~22.9 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Adana motorin 87.8 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle Kırıkkale-Kırşehir yolunun 10.km... (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0113` (Antalya -> Adana)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`25.6` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 88.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0113** takip numaralı **Antalya -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~25.6 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Antalya motorin 88.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0129` (Bursa -> Trabzon)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`30.5` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Bursa motorin 86.9 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Trabzon sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)
  - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0129** takip numaralı **Bursa -> Trabzon** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~30.5 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Bursa motorin 86.9 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Trabzon sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Ovit Dağı Geçidi (53-35) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Trabzon-Gümüşhane İl Sınırı-Salmankaş Geçidi (29-26) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: Salmankaş Geçidi-Arpalı-Bayburt (69-75) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-01) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> - **KGM**: OF-ÇAYKARA-BAYBURT (SOĞANLI GEÇİDİ) (915-02) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0138` (Antalya -> Adana)
- **Tahmini Ek Gecikme:** `+12.0 saat` (Toplam Teslimat: ~`25.3` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 88.3 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **MGM**: Adana sari (renk_sari_bugun) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1)
  - **MGM**: Adana sari (renk_sari_yarin) — [https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2)
  - **KGM**: Hadim-Alanya (42-65) (kapali) — [https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0138** takip numaralı **Antalya -> Adana** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre tahmini **+12.0 saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~25.3 saat).
> 
> **Gecikme Gerekçesi:**
> Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:
> - **AKARYAKIT**: Antalya motorin 88.3 TL/LT ([Resmi Duyuru Bağlantısı](https://www.petrolofisi.com.tr/akaryakit-fiyatlari))
> - **MGM**: Adana sari (renk_sari_bugun) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1))
> - **MGM**: Adana sari (renk_sari_yarin) ([Resmi Duyuru Bağlantısı](https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2))
> - **KGM**: Hadim-Alanya (42-65) (kapali) ([Resmi Duyuru Bağlantısı](https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
## 3. Ajan 3 Skill Doğrulama ve ACP Zincir Uyumu
- **Alma Skill'i (`skills/ajan3-alma`):** Ajan 2 JSON paketi eksik alan, aralık aşımı ve mantıksal tutarsızlık filtrelerinden geçirildi.
- **İşleme Skill'i (`skills/ajan3-isleme`):** Risk puanı eşiği (65) filtresi çalıştı; KGM kapalı yol bülteniyle rota tutarlılığı teyit edildi.
- **Teslim Skill'i (`skills/ajan3-teslim`):** Resmi duyuru linki içeren müşteri mesajı üretilerek `data/ajan3_mesaj.json` oluşturuldu.

*Bu rapor Logistics Intelligence Network (LIN) Ajan 3 denetim motoru tarafından üretilmiştir.*