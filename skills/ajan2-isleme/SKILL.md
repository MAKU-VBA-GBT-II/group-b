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
3. **Akaryakıt Etkisi:** Ajan 1'deki il bazlı motorin fiyatları `85.0 TL/LT` baz değeriyle oranlanarak `yakit_etkili_ucret_tl` hesaplanır; `%2` üzeri artışta `+5` maliyet risk puanı eklenir.
4. **Operasyonel Durum:** `durum == "gecikmeli"` kayıtları `+20` baz risk alır. `durum == "iptal"` kayıtlarında risk `0`, teslim süresi **boş (`""`)** bırakılır.
5. **Sınıflandırma:** Toplam risk puanı `100` ile sınırlandırılır (`dusuk`: 0–29, `orta`: 30–59, `yuksek`: 60–79, `kritik`: 80–100).
6. **Tarih Penceresi (`--ufuk-gun N`, #117):** Verildiğinde sevkiyat tarihi puana girer. Referans gün Ajan 1 paketinin `uretim_zamani` günüdür. Referans gün ile sonraki `N-1` gün içindeki sevkiyatlara (`tahmin_penceresi: ufuk_ici`) MGM/KGM etkisi tam uygulanır; daha ileri tarihliler `ufuk_disi` (`tahmin_ufku_disinda`), referans günden önceki tarihliler `gecmis` (`gecmis_tarihli_sevkiyat`) olarak işaretlenir ve MGM/KGM puanı/ek gecikmesi almaz (akaryakıt ve operasyonel gecikme puanı kalır). Özetteki `tarih_penceresi` alanı pencere sayılarını taşır. Verilmezse tarih puana girmez (eski davranış). Web paneli varsayılan olarak `--ufuk-gun 3` geçirir.

## Örnek Kullanım
> **Çapraz-OS:** Komutlar Windows, macOS ve Linux'ta aynıdır. `python`, etkin `.venv` ortamının Python'udur (Çekirdek ajanı `.venv` `PATH` önceliği ve `PYTHONUTF8=1` ile çalıştırır; `.venv` dışında macOS/Linux'ta `python3` gerekebilir). Yollar repo köküne göre ve `/` ile yazılır; betik bunları `pathlib.Path` ile çözer, sabit makine yolu kullanılmaz. JSON çıktıları UTF-8 BOM'suz yazılır.

```bash
python src/ajan2_risk.py --sevkiyat-csv data/lojistik_sevkiyat_g3_ornek.csv   # girdi: en güncel gerçek Ajan 1 çıktısı
```

## Reddetme Durumları
1. Sentetik olmayan gerçek müşteri/kişi verisi ekleme talepleri reddedilir.
2. İptal sevkiyatlara teslim süresi veya ek gecikme saati atayan hesaplamalar reddedilir.
3. Sabit/uydurma risk puanı yerine Ajan 1 kaynaklarına dayanmayan sonuçlar reddedilir.
