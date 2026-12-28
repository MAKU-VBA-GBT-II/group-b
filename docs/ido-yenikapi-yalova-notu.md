# İDO Yenikapı–Yalova Hattı Kamyon Kabulü ve Geçiş Ücretleri Notu (#143)

**Hazırlayan:** İpek Özarslan (Junior — `@ipek0-0`)  
**Tarih:** 2026-12-27  
**İlgili Issue:** [#143](https://github.com/MAKU-VBA-GBT-II/group-b/issues/143)

---

## 1. İDO Yenikapı–Yalova Hızlı Feribot Hattı Kamyon Kabul Durumu

- **Resmî web incelemesi (2026-12-27):**
  - İDO'nun [Yenikapı–Yalova hızlı feribot hattında](https://www.ido.com.tr) standart biletlemede otomobil, SUV/jip, minivan, panelvan, minibüs ve hafif ticari araçlar (kamyonet) listelenmektedir; ağır tonajlı **kamyon ve tırlar için yayımlanmış sabit tarife bulunmamaktadır**.
  - İDO'nun konvansiyonel arabalı vapur tarifesi ve kamyon/tır sınıfları (`Kamyonet`, `Kamyon 2 Aks - Otobüs`, `3 Aks Otobüs - 3 Aks Tır`, `Tır`) **[Eskihisar–Topçular](https://www.idoarabali.com.tr/Home/PriceList)** hattında yayımlanmaktadır.
  - Standart tarife dışı ticari ağır araç / proje yükü geçişleri için İDO kurumsal satış kanalı (`satis@ido.com.tr`) ve **İDO Çözüm Merkezi (`0850 222 44 36`)** üzerinden özel teyit gerekmektedir.
- **Telefonla teyit notu:** Bu doküman 2026-12-27 tarihli resmî İDO web tarife incelemesine dayanmaktadır. `0850 222 44 36` hattından sözlü teyit alındığında tarih ve temsilci notu bu bölüme eklenecektir.
- **Sistem kararı:** Sabit ve doğrulanabilir kamyon/tır tarifesi bulunduğu için proje hesaplamalarında feribot seçeneği olarak yalnızca **Eskihisar–Topçular** hattı kullanılmaktadır (`data/gecis_ucretleri.csv`).

---

## 2. Geçiş Ücretleri Tablosu Kaynak ve Yürürlük Notu (`data/gecis_ucretleri.csv`)

- **Osmangazi Köprüsü & Altınova çıkışı (yürürlük: `2026-07-01`):**
  - Kaynak: [Otoyol A.Ş. Geçiş Ücreti Hesapla](https://isletme.otoyolas.com.tr/gecis-ucreti-hesapla/) (resmî hesaplayıcıdan 2026-12-27 tarihinde doğrulanmıştır; KDV dâhil).
  - Osmangazi Köprüsü (İzmir yönü) → Altınova toplamından köprü ücreti düşülerek Altınova çıkış payı hesaplanmıştır:
    - 2. sınıf (`kamyonet` ve `kamyon`, 2 aks, dingil ≥ 3,20 m): Köprü `1.870 TL` + Altınova `105 TL` = **`1.975 TL`** *(Not: `data/arac_tipleri.csv`'deki `kamyonet` referansı Ford Transit 350L olup resmî Ford Türkiye kataloğuna göre dingil mesafesi **3.954 mm / 3,95 m**'dir; KGM sınıflandırmasında aks aralığı ≥ 3,20 m olan 2 akslı araçlar **2. sınıf** sayıldığı için `data/gecis_ucretleri.csv`'de 1. sınıf satırı yer almaz ve `kamyonet` doğrudan 2. sınıfla eşleşir.)*
    - 3. sınıf (3 aks): Köprü `2.225 TL` + Altınova `105 TL` = **`2.330 TL`**
    - 4. sınıf (`tir`, 4–5 aks): Köprü `2.950 TL` + Altınova `120 TL` = **`3.070 TL`**
    - 5. sınıf (6+ aks): Köprü `3.720 TL` + Altınova `165 TL` = **`3.885 TL`**
- **İDO Eskihisar–Topçular (2026 resmî tek yön tarifesi):**
  - Kaynak: [İDO Arabalı Vapur Ücret Tarifesi](https://www.idoarabali.com.tr/Home/PriceList) (2026-12-27 tarihinde doğrudan doğrulanmıştır):
    - `Kamyonet` (2 aks): **`1.460 TL`**
    - `Kamyon 2 Aks`: **`1.610 TL`**
    - `3 Aks Otobüs - 3 Aks Tır`: **`1.610 TL`**
    - `Tır` (4–5 aks): **`2.250 TL`**
- **Yılbaşı tarife uyarısı:** Köprü, otoyol ve feribot ücretleri yılbaşında güncellenebilir. Yeni tarife yürürlüğe girdiğinde eski satırlar silinmeden yeni `gecerlilik_tarihi` ile eklenebilir (`gecis_ucreti_bul` seçili günde geçerli en güncel tarifeyi alır).
