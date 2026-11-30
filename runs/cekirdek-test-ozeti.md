# Çekirdek Test Özeti — `data/lojistik_sevkiyat_g3_ornek.csv`

_Oluşturma: 2026-12-01 · Veri sentetiktir (simülasyon ürünü)._

## Satır sayısı
- `wc -l` çıktısı: **141** satır (1 başlık + 140 veri satırı; dosya LF satır sonlu, son satır yeni satırla bitiyor).
- **Sevkiyat sayısı: 140** (`SVK-G3-0001` … `SVK-G3-0140`, 2026-11-20 – 2026-11-26 arası, her gün 20 sevkiyat).

## Şehirler (8 şehir)
Adana, Ankara, Antalya, Bursa, Gaziantep, İstanbul, İzmir, Trabzon.

| Şehir | Çıkış | Varış |
|---|---:|---:|
| Adana | 18 | 19 |
| Ankara | 23 | 17 |
| Antalya | 27 | 16 |
| Bursa | 17 | 15 |
| Gaziantep | 17 | 15 |
| İstanbul | 11 | 24 |
| İzmir | 13 | 23 |
| Trabzon | 14 | 11 |

## Taşıma modu dağılımı
| Mod | Adet | Oran |
|---|---:|---:|
| kara | 73 | %52,1 |
| demiryolu | 29 | %20,7 |
| deniz | 19 | %13,6 |
| hava | 19 | %13,6 |

## Durum dağılımı
| Durum | Adet | Oran |
|---|---:|---:|
| zamanında | 108 | %77,1 |
| gecikmeli | 26 | %18,6 |
| iptal | 6 | %4,3 |

## Kısa yorum
Sevkiyatların yarısından fazlası kara yoluyla yapılıyor; en çok çıkış Antalya'dan, en çok varış İstanbul ve İzmir'e. Sevkiyatların yaklaşık %77'si zamanında teslim edilmiş, %19'u gecikmiş, %4'ü iptal olmuş.
