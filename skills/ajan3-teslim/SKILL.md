---
name: ajan3-teslim
description: Onaylanan riskli sevkiyatlar için resmi duyuru bağlantılı şeffaf müşteri mesajları üretir ve Çekirdek oturum klasörüne ACP teslim paketi + Markdown raporu yazar.
---

# ajan3-teslim — Ajan 3 Müşteri Mesajı ve Nihai Teslim Skill'i (İnşa Haftası 2)

## Amaç
Denetimden geçen kritik riskli sevkiyatlar için müşteriye iletilecek şeffaf, resmi Karayolları (KGM) veya Meteoroloji (MGM) dayanak bağlantılarını içeren bilgilendirme metinlerini oluşturur. Nihai sonuçları Çekirdek oturum klasörüne (`runs/<oturum-id>/`) standart JSON paketi (`durum: "onay"`) ve yönetim denetim raporu olarak teslim eder.

## Çıktılar (Parametreli — Çekirdek Uyumlu)
- **`--cikti` / `--cikti-json`** (`runs/<oturum-id>/ajan3.json`, varsayılan `data/ajan3_mesaj.json`): `durum: "onay"`, `denetim_ozeti`, `denetlenen_yuksek_riskli_sevkiyatlar` ve `musteri_bildirim_mesajlari` alanlarını içeren nihai ACP mesaj paketi.
- **`--cikti-md`** (`runs/<oturum-id>/ajan3_rapor.md`, varsayılan `data/ajan3_denetim_raporu.md`): Kullanıcıya ve yönetime sunulacak Markdown denetim ve müşteri bilgilendirme raporu.
- **`--cikti-red-json`** (`runs/<oturum-id>/ajan3_red.json`): Yalnızca denetim reddi durumunda yazılan `docs/mesaj-bicimi.md` §4 standart red zarfı (çıkış kodu `2`).

## Müşteri Mesajı Standartları
1. Sevkiyat takip numarası (`sevkiyat_id`), güzergah ve tahmini ek gecikme süresi net belirtilir.
2. Gecikmenin dayandığı resmi KGM veya MGM duyurusu **tıklanabilir web bağlantısı** olarak mesaja eklenir.
3. Tüm JSON ve Markdown çıktıları **UTF-8 BOM'suz** kaydedilir; kodda ve çıktılarda kişisel veri, sabit makine yolu, API anahtarı veya `.env` bilgisi bulunmaz.

## Nasıl Çalıştırılır (Çekirdek Akışı — Çapraz-OS)
```bash
python src/ajan3_denetim.py --ajan2-json runs/<oturum-id>/ajan2.json --cikti runs/<oturum-id>/ajan3.json
```
*(macOS/Linux elle çalıştırmada `python3` kullanılabilir.)*
