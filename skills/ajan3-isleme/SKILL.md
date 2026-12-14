---
name: ajan3-isleme
description: Ajan 3 için gerçek Ajan 2 çıktısında risk puanı eşik süzgecini uygular; yüksek riskli sevkiyatları ve yol/hava olaylarıyla rota gerekçesini denetler.
---

# ajan3-isleme — Ajan 3 Risk Eşik ve Tutarlılık Denetim Skill'i (İnşa Haftası 2)

## Amaç
Ajan 2'nin gerçek risk analiz sonuçları içerisinden kritik risk eşiğini (`--esik` / `--kritik-esik`, varsayılan `65`) aşan kayıtları filtreler. Her kritik sevkiyatın somut risk gerekçesine (`risk_nedenleri`) ve resmi dayanak bağlantısına (`dayanak_kaynaklar`) sahip olduğunu doğrular.

## Girdiler
- Doğrulanmış Ajan 2 veri paketi (`runs/<oturum-id>/ajan2.json`)
- Kritik risk puanı eşiği: `--esik` / `--kritik-esik` (varsayılan `65`)

## Denetim Kuralları
1. **Eşik Filtreleme:** Risk puanı $\ge 65$ olan sevkiyatlar müşteri bilgilendirme sürecine dahil edilir; eşik altı kayıtlar `ESIK_ALTI` olarak denetim günlüğüne işlenir.
2. **Gerekçe Kontrolü:** Kritik riskli olarak işaretlenen her sevkiyatta en az 1 somut risk nedeni (`operasyonel_gecikme`, `kgm_kapali_...`, `mgm_...`, `yuksek_akaryakit_maliyeti`) bulunmalıdır; eksikse `Ajan_2_RiskAnaliz` hedefine `ERR_SCHEMA_MISSING` ile red üretilir.
3. **Resmi Dayanak Kontrolü:** Her kritik sevkiyatta en az 1 geçerli resmi kaynak bağlantısı bulunmalıdır; eksikse `Ajan_1_WebToplayici` hedefine `ERR_MISSING_SOURCE` ile red üretilir.

## Nasıl Çalıştırılır (Çekirdek Akışı — Çapraz-OS)
Göreceli yollar `pathlib.Path` ile repo kökünden çözülür (macOS/Linux elle çalıştırmada `python3` kullanılabilir):
```bash
python src/ajan3_denetim.py --ajan2-json runs/<oturum-id>/ajan2.json --cikti runs/<oturum-id>/ajan3.json --esik 65
```
