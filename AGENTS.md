# AGENTS.md GRUP-B Logistics Intelligence Network(LIN) SKİLL Envanteri

Bu repo, Şirket B (Lojistik) için parametreli sentetik sevkiyat veri hattı içerir.
Ajan, görev aldığında ilgili `SKILL.md` dosyasını okuyup talimatları izlemelidir.

| Skill | Konum | Sahibi | Ne işe yarar | Nasıl kullanılır |
|---|---|---|---|---|
| dq-sozluk | `skills/dq-sozluk/SKILL.md` | DQ — Ece Naz Aktürk | G2 veri şeması, parametreleri ve analiz planını tanımlar | Görev #46 için bu skill'i oku; `docs/veri-sozlugu.md` hazırla |
| be-simulasyon | `skills/be-simulasyon/SKILL.md` | BE / Ajan 2 — Aykut Çakıcı | G3 dinamik parametreli lojistik sevkiyat simülasyon verisi üretir | `python src/simulasyon.py` |
| ajan2-alma | `skills/ajan2-alma/SKILL.md` | Ajan 2 — Aykut Çakıcı | Ajan 1 web verisini ve şirket CSV'sini şema/tazelik/birim açısından doğrular | `python src/ajan2_risk.py` (Alma aşaması) |
| ajan2-isleme | `skills/ajan2-isleme/SKILL.md` | Ajan 2 — Aykut Çakıcı | MGM/KGM/akaryakıt verilerini rotalarla eşleştirip 0-100 risk puanı hesaplar | `python src/ajan2_risk.py` (İşleme aşaması) |
| ajan2-teslim | `skills/ajan2-teslim/SKILL.md` | Ajan 2 — Aykut Çakıcı | Risk çıktısını kaynak URL ve zaman damgalı Ajan 3 JSON/CSV paketine dönüştürür | `python src/ajan2_risk.py` (Teslim aşaması) |
| ajan3-alma | `skills/ajan3-alma/SKILL.md` | DQ / Ajan 3 — Ece Naz Aktürk | Ajan 2 paketini alır; şema, tazelik, sayısal tutarlılık ve şirket veri seti uyumunu denetler | `python src/ajan3_denetim.py` (Alma aşaması) |
| ajan3-isleme | `skills/ajan3-isleme/SKILL.md` | DQ / Ajan 3 — Ece Naz Aktürk | Risk puanı eşik süzgecini uygular; yüksek riskli sevkiyatları ve yol/hava olaylarıyla rota gerekçesini denetler | `python src/ajan3_denetim.py` (İşleme aşaması) |
| ajan3-teslim | `skills/ajan3-teslim/SKILL.md` | DQ / Ajan 3 — Ece Naz Aktürk | Riskli sevkiyatlar için resmi duyuru bağlantılı şeffaf müşteri mesajları üretir ve ACP teslim paketi hazırlar | `python src/ajan3_denetim.py` (Teslim aşaması) |
| fe-gorsel | `skills/fe-gorsel/SKILL.md` | FE — Sema Coşkun | G2 simülasyon verisinden 3 grafik üretir (zaman serisi, kırılım, dağılım) | `python src/grafik_uret.py` (taslak Issue'ya eklendikten sonra) |
| dq-analiz | `skills/dq-analiz/SKILL.md` | DQ — Ece Naz Aktürk | Sevkiyat verisinden 5 metrik, gözlem ve eylem önerisi çıkarır | Görev #49 için bu skill'i oku; `docs/analiz-g2.md` hazırla |
| dq-test | `skills/dq-test/SKILL.md` | DQ — Ece Naz Aktürk | G2 test senaryolarını tanımlar ve PR doğrulamasını yürütür | Görev #50 için bu skill'i oku; `tests/test-cases.md` hazırla |
| pm-rapor | `skills/pm-rapor/SKILL.md` | PM — Sude Çukurtaş | Haftalık raporu commit/Issue geçmişinden hazırlar | Ajana: "pm-rapor skill'ini oku" |
| ajan1-alma | `skills/ajan1-alma/SKILL.md` | Ajan 1 — Sema Coşkun | MGM uyarı haritasını headless tarayıcıda (Playwright) açıp il renklerini okur, ham veriyi üretir | `python src/ajan1_alma.py` |
| ajan1-isleme | `skills/ajan1-isleme/SKILL.md` | Ajan 1 — Sema Coşkun | Ham veriyi Ortak Mesaj Biçimi'ne çevirir, zorunlu alanları ekler, kural ihlalinde red zarfı üretir | Ajana: "ajan1-isleme skill'ini kullan" |
| ajan1-teslim | `skills/ajan1-teslim/SKILL.md` | Ajan 1 — Sema Coşkun | Onay paketini doğrular, teslim kaydını ve kontrol listesini hazırlar | Ajana: "ajan1-teslim skill'ini kullan" |

## Devir teslim zinciri (Görev 2)
DQ şema/sözlük → BE veri simülasyonu (ve paralel FE taslak) → DQ BE PR inceleme/onay → DQ analiz & FE nihai görseller → DQ test & PM rapor.
Her adım ilgili Issue'ya commit hash'li yorumla biter.
> Kural: Roller görevden göreve döner (plan §1.3); skill'ler rolle birlikte el değiştirir. Yeni sahibi skill'i günceller ve bu tablodaki "Sahibi" sütununu değiştirir.

## Kurallar
- Veri sentetiktir; gerçek kişi veya firma verisi asla depoya girmez.
- Veri üretimi sabit tohumla tekrarlanabilir olmalıdır.
- Yeni skill eklendikçe bu dosya güncellenir.
- "GitHub'da yoksa, yapılmamıştır": her iş bir Issue'ya bağlıdır; bitince Issue'ya kanıt yorumu (commit hash + dosya) yazılır.
- Gerçek kişi verisi asla depoya girmez; tüm veriler simülasyon ürünüdür.
- Veri üretimi sabit tohumla tekrarlanabilir olmalıdır.
- Hafta 5'ten itibaren `main`'e yalnızca PR ile girilir; kod/veri PR'ları DQ onayı olmadan merge edilmez.
