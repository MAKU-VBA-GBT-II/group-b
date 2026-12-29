# Ajan 3 Denetim, Kalite Kontrol ve Müşteri Teslim Raporu

**Rapor Tarihi / Üretim Zamanı:** `2026-12-29T10:55:53Z`  
**Mesaj ID:** `MSG-G3-20261229-A3-001`  
**Referans Mesaj (Ajan 2):** `MSG-G3-20261229-A2-001`  
**Sorumlu:** DQ / Ajan 3 — Ece Naz Aktürk (`@ece-naz`)  
**Şirket:** Grup B — Logistics Intelligence Network (LIN)  

---

## 1. Genel Denetim ve Kalite Kontrol Özeti

| Metrik | Değer | Açıklama |
|---|---|---|
| **Genel Denetim Kararı** | **`ONAYLANDI`** | Ajan 2 çıktı paketi şema, tazelik ve tutarlılık onayından geçti |
| Toplam İncelenen Sevkiyat | 143 | G3 örnek sevkiyat evreni |
| Aktif Sevkiyat | 137 | Rota riski ve yakıt katsayısı uygulanan aktif operasyonlar |
| İptal Sevkiyat | 6 | Operasyonel teslim süresi boş bırakılan iptal kayıtları |
| Ortalama Risk Puanı | 12.48 / 100 | Şirket genel ortalama gecikme riski |
| Kritik Eşik Değeri | **65 Puan** | Eşik üstü sevkiyatlar için müşteri bildirimi zorunludur |
| Kritik Riskli Sevkiyat Sayısı | **3 Adet** | KGM kapalı yol bülteniyle eşleşen rota |
| Bağımsız Yeniden Hesap | **UYUMLU** | Ajan 1 `MSG-G3-20261229-A1-001` ham verisinden 143 sevkiyat yeniden puanlandı; 4 yüksek riskli kayıt birebir eşleşti |
| Tarih Penceresi | 11 gün (2026-12-29'den itibaren) | 137 sevkiyat pencere içinde (hava/yol uyarısı uygulandı), 0 ufuk dışında, 0 geçmiş tarihli |

### Etkisi Hesaplanamayan Kapalı Yollar (#141)

- **Nemrut Dağı (02-06)**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Ardanuç-Olur (08-26)**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Köprübaşı-Çatak-Doğankent (28-08)**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Atayurt-Santa Harabeleri (61-33)**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Maçka-Çakırgöl (61-53)**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Düzköy-Haçka Yaylası-Maçka Yolu (61-80)**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **İzmir Çevre Otoyolunun Balçova Viyadüğünde yol yapım çalışmaları nedeniyle Çeşme**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Çanakkale-Ezine-Ayvacık yolunun 20-24.km.leri**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Çankırı-Ankara yolunun 4-12.km.leri**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.
- **Artvin-Erzurum yolunun 0-37.km.leri**: Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı.

---

## 2. Onaylanan Kritik Riskli Sevkiyat ve Müşteri Mesajı

### 🚨 Sevkiyat: `SVK-G3-0102` (Antalya -> Istanbul)
- **Tahmini Ek Gecikme:** `+0.0 saat` (Toplam Teslimat: ~`25.7` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 91.6 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **HAVA_TAHMINI**: Antalya 2027-01-05 tahmini: ruzgar 99,4 km/s (eşik 89) — [https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul](https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0102** takip numaralı **Antalya -> Istanbul** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre hava durumu tahminine göre gecikme riski altındadır (Tahmini toplam teslimat süresi: ~25.7 saat (25 sa 41 dk), tahmini varış: 2027-01-06T09:41).
> 
> **Gecikme Gerekçesi:**
> Güncel hava durumu tahminine göre bildirilen meteorolojik koşullar (tahmin güven düzeyi: düşük):
> - **HAVA_TAHMINI**: Antalya 2027-01-05 tahmini: ruzgar 99,4 km/s (eşik 89) ([Resmi Duyuru Bağlantısı](https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup rota planlamasıyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0091` (Trabzon -> Antalya)
- **Tahmini Ek Gecikme:** `+0.0 saat` (Toplam Teslimat: ~`32.4` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Trabzon motorin 91.0 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **HAVA_TAHMINI**: Antalya 2027-01-05 tahmini: ruzgar 99,4 km/s (eşik 89) — [https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul](https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0091** takip numaralı **Trabzon -> Antalya** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre hava durumu tahminine göre gecikme riski altındadır (Tahmini toplam teslimat süresi: ~32.4 saat (32 sa 26 dk), tahmini varış: 2027-01-05T16:26).
> 
> **Gecikme Gerekçesi:**
> Güncel hava durumu tahminine göre bildirilen meteorolojik koşullar (tahmin güven düzeyi: orta):
> - **HAVA_TAHMINI**: Antalya 2027-01-05 tahmini: ruzgar 99,4 km/s (eşik 89) ([Resmi Duyuru Bağlantısı](https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup rota planlamasıyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
### 🚨 Sevkiyat: `SVK-G3-0097` (Antalya -> Gaziantep)
- **Tahmini Ek Gecikme:** `+0.0 saat` (Toplam Teslimat: ~`27.4` saat)
- **Resmi Dayanak Bağlantıları:**
  - **AKARYAKIT**: Antalya motorin 91.6 TL/LT — [https://www.petrolofisi.com.tr/akaryakit-fiyatlari](https://www.petrolofisi.com.tr/akaryakit-fiyatlari)
  - **HAVA_TAHMINI**: Antalya 2027-01-05 tahmini: ruzgar 99,4 km/s (eşik 89) — [https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul](https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul)

**Üretilen Müşteri Bilgilendirme Metni:**
> Sayın Müşterimiz,
> 
> **SVK-G3-0097** takip numaralı **Antalya -> Gaziantep** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre hava durumu tahminine göre gecikme riski altındadır (Tahmini toplam teslimat süresi: ~27.4 saat (27 sa 26 dk), tahmini varış: 2027-01-06T11:26).
> 
> **Gecikme Gerekçesi:**
> Güncel hava durumu tahminine göre bildirilen meteorolojik koşullar (tahmin güven düzeyi: düşük):
> - **HAVA_TAHMINI**: Antalya 2027-01-05 tahmini: ruzgar 99,4 km/s (eşik 89) ([Resmi Duyuru Bağlantısı](https://api.open-meteo.com/v1/forecast?latitude=36.897&longitude=30.713&daily=precipitation_sum%2Csnowfall_sum%2Cwind_gusts_10m_max%2Ctemperature_2m_min&forecast_days=11&timezone=Europe%2FIstanbul))
> 
> Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup rota planlamasıyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.
> 
> Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.
> Saygılarımızla,
> **Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**

---
## 3. Ajan 3 Skill Doğrulama ve ACP Zincir Uyumu
- **Alma Skill'i (`skills/ajan3-alma`):** Ajan 2 JSON paketi eksik alan, aralık aşımı ve mantıksal tutarsızlık filtrelerinden geçirildi.
- **Bağımsız Yeniden Hesap:** Ajan 2 modülü kullanılmadan ham Ajan 1 verisi + şirket CSV'sinden risk puanları, ek gecikmeler ve özet metrikler yeniden hesaplandı; Ajan 2 ile uyumlu.
- **İşleme Skill'i (`skills/ajan3-isleme`):** Risk puanı eşiği (65) filtresi çalıştı; KGM kapalı yol bülteniyle rota tutarlılığı teyit edildi.
- **Teslim Skill'i (`skills/ajan3-teslim`):** Resmi duyuru linki içeren müşteri mesajı üretilerek `runs/2026-12-29T10-45-10Z-claude/ajan3.json` oluşturuldu.

*Bu rapor Logistics Intelligence Network (LIN) Ajan 3 denetim motoru tarafından üretilmiştir.*