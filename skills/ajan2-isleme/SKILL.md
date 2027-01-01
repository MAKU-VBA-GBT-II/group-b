---
name: ajan2-isleme
description: Ajan 2 için MGM uyarıları, KGM yol bülteni ve akaryakıt fiyatlarını sevkiyat rotalarıyla eşleştirip Python ile 0-100 rota risk puanı ve gecikme tahmini hesaplar.
---

# ajan2-isleme — Ajan 2 Risk Puanlama ve Maliyet İşleme Skill'i

## Amaç
`ajan2-alma` adımından geçen dış piyasa/kamu verilerini şirketimizin sentetik sevkiyat rotalarıyla Python (`src/ajan2_risk.py`) kullanarak birleştirir; her sevkiyat ve rota için 0–100 risk puanı, ek gecikme süresi ve akaryakıt etkili maliyet çarpanı hesaplar.

## İşleme Kuralları (`docs/veri-sozlugu.md` v3.0 & `docs/oneri.md`)
1. **MGM Meteorolojik Risk:** Çıkış veya varış ilinde uyarı varsa:
   - `sari`: `+25` puan
   - `turuncu`: `+50` puan
   - `kirmizi`: `+75` puan
   - **İl başına tek puan:** Aynı ilin bugün (`Gun=1`) ve yarın (`Gun=2`) uyarıları tek olay sayılır; yalnızca en yüksek seviye puanlanır, tüm uyarılar `dayanak_kaynaklar`'da kalır. Çıkış ve varış illeri ayrı ayrı puanlanır.
2. **KGM Yol Durumu Riski (`tasima_modu == "kara"`):** Güzergah/koridor eşleşen karayolu sevkiyatlarında:
   - `kapali`: `+35` puan ve tahmini teslim süresine `+12.0` saat eklenir.
   - `tek_serit`: `+15` puan ve tahmini teslim süresine `+4.0` saat eklenir.
   - **Şehir başına en ağır kayıt:** Aynı şehre bağlanan kapanışlar alternatif güzergahlardır, gecikmeleri üst üste binmez. Rotanın her ucu için yalnızca en ağır KGM kaydı puanlanır; iki ucu birden etkileyen tek kayıt bir kez sayılır. Puanlanmayan eşleşmeler de dayanak olarak kalır; ayrımı `puana_eklendi` (true/false) alanı taşır. İç not `detay` metnine yazılmaz, çünkü Ajan 3 `detay`'ı müşteri mesajına koyar.
   - **Koridor haritası (`KORIDOR_SEHIR_HARITASI`):** Geçit adı içermeyen kayıtlar yalnızca metinde merkez il adı (İstanbul, Ankara, İzmir, Bursa, Antalya, Adana, Trabzon, Gaziantep) geçerse eşleşir. 7 Aralık KGM bülteniyle eklenen geçitler: Alacabel / Seydişehir-Akseki → Ankara, Antalya; Hadim-Alanya → Antalya; İnegöl-Domaniç → Bursa; Salmankaş → Trabzon. Ağdaki merkezler arası koridora düşmeyen geçitler (ör. Sertavul) bilinçli olarak eşlenmez.
3. **Akaryakıt Etkisi:** Sabit baz fiyat kaldırıldı (#132). Yakıt yalnız `v2`'de, güzergâh ortalamasına göre puana ve ücrete girer; `v1`'de `yakit_etkili_ucret_tl` baz ücrete eşittir.
4. **Operasyonel Durum:** `durum == "gecikmeli"` kayıtları `+20` baz risk alır. `durum == "iptal"` kayıtlarında risk `0`, teslim süresi **boş (`""`)** bırakılır.
5. **Sınıflandırma:** Toplam risk puanı `100` ile sınırlandırılır (`dusuk`: 0–29, `orta`: 30–59, `yuksek`: 60–79, `kritik`: 80–100).
6. **Tarih Penceresi (`--ufuk-gun N`, #117):** Verildiğinde sevkiyat tarihi puana girer. Referans gün Ajan 1 paketinin `uretim_zamani` günüdür. Referans gün ile sonraki `N-1` gün içindeki sevkiyatlara (`tahmin_penceresi: ufuk_ici`) MGM/KGM etkisi tam uygulanır; daha ileri tarihliler `ufuk_disi` (`tahmin_ufku_disinda`), referans günden önceki tarihliler `gecmis` (`gecmis_tarihli_sevkiyat`) olarak işaretlenir ve MGM/KGM puanı/ek gecikmesi almaz (akaryakıt ve operasyonel gecikme puanı kalır). Özetteki `tarih_penceresi` alanı pencere sayılarını taşır. Verilmezse tarih puana girmez (eski davranış). Web paneli varsayılan olarak `--ufuk-gun 3` geçirir.

7. **Süre Dökümü (`sure_dokumu`, #133):** Her aktif sevkiyatın teslim süresi parçalarıyla yazılır; `aciklama` alanı bunu tek cümleyle anlatır. Hesap `src/ajan2_hesap.py` içindedir.
   - Ajan 1 paketinde rotanın `guzergah_sureleri` kaydı varsa (yalnız karayolu): **sürüş** (harita) + **mola** (4,5 saatten sonra 45 dk) + **dinlenme** (günde 9 saat sürüşten sonra 11 saat) + **yükleme/boşaltma** (4 saat, varsayım) + **hava/yol gecikmesi**. Mola ve dinlenme Karayolları Trafik Yönetmeliği md. 98'e dayanır; araçta tek şoför varsayılır.
   - Tahmini varış, işin sevkiyat günü 08.00'de başladığı varsayımıyla hesaplanır. Canlı trafik bilgisi yoktur.
   - Harita kaydı yoksa sürüş süresi uydurulmaz; şirketin planladığı süre kullanılır ve bu yazılır (`yontem: planlanan_sure`).
   - Şirket kaydında zaten `gecikmeli` olan sevkiyatın gecikme süresi ve nedeni bilinmez; açıklamada belirtilir.

## Yeni Puan Kuralları (`--hesap v2`)
Varsayılan `v2`'dir; yukarıdaki 1, 2, 3 ve 6. maddelerin yerine aşağıdakileri uygular. Ajan 3 aynı kuralları bağımsız hesaplar ve sürümü paketteki `ozet.hesap_surumu` alanından okur. `--hesap v1` yalnız eski koşuları karşılaştırmak içindir.

1. **Hava tahmini (#129):** Pencere bugün + 10 gündür. Çıkış ilinde sevkiyat gününün, varış ilinde **varış gününün** tahmini kullanılır. İl başına yalnız en ağır olay puanlanır; MGM uyarısı ve tahmin toplanmaz. MGM uyarısı yalnız ait olduğu gün (bugün/yarın) geçerlidir.

   | Olay | 25 puan | 50 puan | 75 puan |
   |---|---|---|---|
   | Kar (cm/gün) | ≥ 1 | ≥ 5 | ≥ 15 |
   | Yağış (mm/gün) | ≥ 21 | ≥ 51 | ≥ 76 |
   | Rüzgâr hamlesi (km/s) | ≥ 62 | ≥ 75 | ≥ 89 |

   En düşük sıcaklık ≤ 0 °C: yağış ya da kar varsa buzlanma `+25`, yoksa don `+10`. Eşikler **ekip varsayımıdır**; puanlar MGM renk ölçeğine (sarı 25 / turuncu 50 / kırmızı 75) uydurulmuştur.
2. **Yol kapanması:** KGM günlük bülteni yalnız yayımlandığı günün sevkiyatlarına uygulanır. Paket `yol_verisi_durumu: "alinamadi"` derse zincir durmaz ve KGM kaynak olarak listelenmez.
   Hangi seferin etkilendiğine şehir adıyla değil **rota çizgisine uzaklıkla** karar verilir (#141):
   - Bültendeki yol, `data/kgm_yol_koordinatlari.csv` içinde KGM yol numarası ya da yer adlarıyla aranır. Tabloda yolun uçları değil **içinden** noktalar (uzunluğunun %25, %50, %75'i) vardır; çünkü bir yolun ucu, o yolu kullanmayan rotaya değebilir (Hadim-Alanya'nın Alanya ucu Adana → Antalya rotasına yaklaşık 1 km'dir).
   - Bütün noktalar çizgiye en çok 5 km uzaksa sefer **etkilenir**; hiçbiri değilse **etkilenmez**; bir kısmı yakınsa kapalı kesimin rotada olup olmadığı bilinmediği için puan verilmez, yol `yol_kontrolu.hesaplanamayan` içine yazılır.
   - Koordinatı bilinmeyen yol için tahmin yapılmaz: `ozet.etkisi_hesaplanamayan_yollar` ("bu yolun etkisi hesaplanamadı"). Rota çizgisi yoksa `yontem: rota_cizgisi_yok` yazılır ve yol puanı eklenmez.
   - Aynı yolun birden çok kesimi bir kez, rotadaki farklı yollar ayrı ayrı puanlanır (toplam en çok 100).
   - **Alternatif güzergâh (#168):** Ajan 1 `alternatif_guzergahlar` verdiyse kapalı yol için sabit 12 saat yerine iki yolun **sürüş + mola + dinlenme** farkı eklenir (kısa çıkarsa 0). Alternatifin üstünde tek şerit varsa onun 4 saati de eklenir. Yakıt alternatifin mesafesiyle hesaplanır; fiyat ortalaması asıl güzergâhın illerinden kalır. Kapalı yolun `+35` puanı değişmez.
   - Alternatif, bültendeki koordinatı bilinen bütün kapalı yollardan 5 km'den uzak geçmelidir. Alternatif yoksa, rota çizgisi yoksa, kapalı yola yakınsa ya da sefer feribotluysa 12 saat kuralı kalır ve neden `alternatif_guzergah.neden` alanına yazılır.
   - Koordinatlar OpenStreetMap'tendir (© OpenStreetMap katkıcıları, ODbL); `harita_yol_no` sütunu noktanın alındığı yolun haritadaki numarasını ya da adını gösterir. Yeni yol eklemek için tabloya satır eklemek yeterlidir.
3. **Dayanak ve güven (`hava`):** `hava_ve_yol`, `yalniz_hava_tahmini` ya da `hava_verisi_eksik`. Güven varış gününe göredir: 0-3 gün `yuksek`, 4-7 `orta`, 8-10 `dusuk`. Tahmin eksikse `hava_tahmini_eksik` nedeni yazılır; "risk yok" denmez.
4. **Yakıt fiyatı (#132):** Sabit baz fiyat yoktur. Normal fiyat, güzergâhtaki illerin **o günkü** ortalamasıdır; ortalamadan en az %0,5 ucuz/pahalı iller işaretlenir. `+5` puan yalnız çıkış ili pahalıysa verilir, çünkü yakıtın orada alındığı varsayılır. Yakıt geciktirmez, maliyeti artırır; bu yüzden puanı küçük kalır. Günün fiyatı yoksa eski fiyat kullanılmaz (`bugunku_fiyat_alinamadi`).
5. **Araç ağırlığı (#131):** tüketim = boş + (dolu − boş) × yük ÷ kapasite; ücrete yalnız `litre × (çıkış ili fiyatı − normal fiyat)` eklenir. Araç tipi yazılmamışsa yükü taşıyan en küçük araç seçilir. Kapasiteyi aşan kayıt analize alınmaz, `ozet.reddedilenler` içinde nedeniyle listelenir.

Tablolar: `data/guzergah_illeri.csv` (`cikis,varis,iller`; iller `;` ile) ve `data/arac_tipleri.csv` (`arac_tipi,bos_agirlik_kg,kapasite_kg,bos_tuketim_l100km,dolu_tuketim_l100km`; ek sütun olabilir). Dosya yoksa ortalama yalnız çıkış ve varış ilinden alınır, litre hesaplanmaz.
6. **Feribot mu kara mı (#143, `gecis_karsilastirma`):** Bir ucu İstanbul olan karayolu seferinde iki seçeneğin maliyeti karşılaştırılır; ucuz olan önerilir.
   - Maliyet = yakıt (çıkış ilinin o günkü fiyatı × araç ağırlığına göre litre) + geçiş ücreti. Müşteri ücreti iki seçenekte aynı olduğundan maliyet farkı kâr farkıdır; mutlak kâr ve saatlik maliyet yazılmaz.
   - Kara yolunun Osmangazi Köprüsü'nden geçtiği **rota çizgisinden** bulunur (köprü ortasına en çok 1,5 km); köprüden geçiyorsa köprü ve Altınova çıkışı ücreti eklenir. Kuzey Marmara, Yavuz Sultan Selim Köprüsü ve Anadolu Otoyolu ücretleri hesapta yoktur.
   - Feribot, Eskihisar-Topçular hattıdır: süreye 34 dk geçiş eklenir. İskelede bekleme bilinmediği için "en az" denir. Geçiş süresi mola sayılmaz.
   - Ücretler `data/gecis_ucretleri.csv`'den, sevkiyat gününde geçerli en yeni tarifeyle alınır. Sütunlar: `gecis` (`osmangazi_koprusu`, `altinova_cikisi`, `eskihisar_topcular`), `arac_sinifi`, `aks_sayisi`, `ucret_tl`, `gecerlilik_tarihi`, `kaynak_url`; aynı aks sayısında farklı sınıf varsa isteğe bağlı `arac_tipi`. Araç tablosunda da `aks_sayisi` gerekir.
   - Ücret, güzergâh ya da aks sayısı eksikse sayı uydurulmaz: o taraf `null`, neden `eksik` alanında, öneri yoktur ve sefer kara güzergâhıyla hesaplanır.
   - Feribot önerilirse süre, mola, varış günü havası, yakıt ve kapalı yol kontrolü feribotlu güzergâhla yapılır.

## Örnek Kullanım
> **Çapraz-OS:** Komutlar Windows, macOS ve Linux'ta aynıdır. `python`, etkin `.venv` ortamının Python'udur (Çekirdek ajanı `.venv` `PATH` önceliği ve `PYTHONUTF8=1` ile çalıştırır; `.venv` dışında macOS/Linux'ta `python3` gerekebilir). Yollar repo köküne göre ve `/` ile yazılır; betik bunları `pathlib.Path` ile çözer, sabit makine yolu kullanılmaz. JSON çıktıları UTF-8 BOM'suz yazılır.

```bash
python src/ajan2_risk.py --sevkiyat-csv data/lojistik_sevkiyat_g3_ornek.csv   # girdi: en güncel gerçek Ajan 1 çıktısı
```

## Reddetme Durumları
1. Sentetik olmayan gerçek müşteri/kişi verisi ekleme talepleri reddedilir.
2. İptal sevkiyatlara teslim süresi veya ek gecikme saati atayan hesaplamalar reddedilir.
3. Sabit/uydurma risk puanı yerine Ajan 1 kaynaklarına dayanmayan sonuçlar reddedilir.
