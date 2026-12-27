# Navigasyon Karşılaştırması — Valhalla (Kamyon) vs OSRM / KGM (#133)

**Hazırlayan:** İpek Özarslan (Junior — `@ipek0-0`)  
**Tarih:** 2026-12-27  
**İlgili Issue:** [#133](https://github.com/MAKU-VBA-GBT-II/group-b/issues/133)  
**Karşılaştırılan Kaynaklar:**
1. **Programın kullandığı kaynak:** [Valhalla OSM (`valhalla1.openstreetmap.de/route`)](https://valhalla1.openstreetmap.de/route) — `truck` profili, `top_speed: 90 km/s`, `use_ferry: 0` (`data/guzergah_onbellek.json`, 2026-12-26).
2. **İkinci navigasyon kaynağı:** [OSRM (`router.project-osrm.org`)](https://router.project-osrm.org) — varsayılan `driving` (otomobil) profili, 2026-12-27 ölçümü.
3. **Referans mesafe kaynağı:** KGM İller Arası Mesafe Cetveli (il merkezleri arası standart karayolu mesafesi).

---

## 1. Beş Güzergâh Karşılaştırma Tablosu

*(Yalnızca sürüş süresi karşılaştırılmıştır; yasal mola, 11 saatlik dinlenme, 4 saatlik yükleme ve canlı trafik hariçtir.)*

| Güzergâh | Valhalla (`truck`, `use_ferry=0`) | OSRM (`driving` otomobil) | Mesafe Farkı | Süre Farkı | KGM Referans |
|---|---:|---:|---:|---:|---:|
| **İstanbul → Ankara** | 517 km · 6 sa 58 dk (418 dk) | 444 km · 4 sa 39 dk (279 dk) | **+73 km** | **+2 sa 19 dk** | 453 km |
| **İstanbul → Bursa** | 227 km · 3 sa 19 dk (199 dk) | 158 km · 1 sa 53 dk (113 dk) | **+69 km** | **+1 sa 26 dk** | 244 km |
| **İstanbul → İzmir** | 551 km · 7 sa 31 dk (451 dk) | 478 km · 4 sa 40 dk (280 dk) | **+73 km** | **+2 sa 51 dk** | 566 km |
| **İzmir → Antalya** | 452 km · 5 sa 53 dk (353 dk) | 461 km · 5 sa 20 dk (320 dk) | **−9 km** | **+33 dk** | — |
| **Trabzon → Antalya** | 1245 km · 15 sa 56 dk (956 dk) | 1182 km · 14 sa 14 dk (854 dk) | **+63 km** | **+1 sa 42 dk** | — |

---

## 2. Büyük Farkların Nedenleri

1. **İstanbul çıkışlı rotalarda ağır vasıta köprü kısıtı (+69 ile +73 km):**  
   İstanbul'da ağır ticari araçlar (kamyon/tır) 15 Temmuz Şehitler ve Fatih Sultan Mehmet köprülerinden geçemediği için Valhalla'nın `truck` profili güzergâhı **Kuzey Marmara Otoyolu + Yavuz Sultan Selim Köprüsü** üzerinden dolaştırır. OSRM `driving` (otomobil) profili ise şehir içi köprülerden veya feribottan doğrudan geçtiği için mesafe ~70 km daha kısa çıkar.
2. **Yasal kamyon hız sınırı (`top_speed: 90` km/s):**  
   Karayolları Trafik Yönetmeliği madde 100 gereği kamyon hız sınırı otoyolda 90, bölünmüş yolda 85, çift yönlü yolda 80 km/s'tir. Mesafelerin neredeyse aynı olduğu **İzmir → Antalya** hattında bile (452 km vs 461 km) 33 dakikalık fark doğrudan hız sınırından kaynaklanır.
3. **Feribot tercihi (`use_ferry: 0`):**  
   OSRM varsayılan `driving` profili **İstanbul → Bursa** ve **İstanbul → İzmir** hatlarında feribot kestirmelerini kullanabilirken, Valhalla `use_ferry: 0` ile yalnızca karayolu/Osmangazi Köprüsü üzerinden rota çizer. (Feribotlu seçenekler #143 kapsamında iki parçalı olarak ayrı hesaplanmaktadır.)
4. **Uzun dağlık güzergâhlarda ana yol tercihi (Trabzon → Antalya, +63 km):**  
   Kamyon profili eğim, dingil ve yol genişliği kısıtları nedeniyle dar kestirme il yolları yerine ana devlet yollarını seçer.
5. **Canlı trafik yokluğu:**  
   Hem Valhalla hem OSRM statik OpenStreetMap yol hızlarına dayanır; anlık trafik yoğunluğu bu sürelere dahil değildir.
