"""
Görev 3: src/ajan3_denetim.py Birim ve Entegrasyon Testleri
Sorumlu: Ajan 3 — Ece Naz Aktürk (@ece-naz)
"""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

KOK_DIZIN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK_DIZIN / "src"))

import ajan3_denetim

SABIT_BUGUN = date(2026, 11, 28)


def _ornek_gecerli_ajan2_paketi():
    return {
        "mesaj_id": "MSG-G3-TEST-A2-001",
        "uretim_zamani": "2026-11-26T10:00:00Z",
        "kaynak_ajan": "Ajan_2_RiskAnaliz",
        "hedef_ajan": "Ajan_3_Denetim",
        "referans_mesaj_id": "MSG-G3-TEST-001",
        "kaynaklar": [
            {
                "kaynak": "KGM",
                "kaynak_url": "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx",
                "erisim_tarihi": "2026-11-26",
            }
        ],
        "ozet": {
            "toplam_sevkiyat": 140,
            "aktif_sevkiyat": 134,
            "iptal_sevkiyat": 6,
            "yuksek_ve_kritik_risk_sayisi": 1,
            "ortalama_risk_puani": 13.13,
            "ortalama_motorin_tl": 86.10,
            "genel_yakit_carpani": 1.0129,
        },
        "yuksek_riskli_sevkiyatlar": [
            {
                "sevkiyat_id": "SVK-G3-0093",
                "tarih": "2026-11-24",
                "rota": "Trabzon -> Adana",
                "tasima_modu": "kara",
                "durum": "gecikmeli",
                "baz_ucret_tl": "5253.50",
                "yakit_etkili_ucret_tl": "5345.96",
                "risk_puani": 70,
                "risk_seviyesi": "yuksek",
                "ek_gecikme_saat": 16.0,
                "tahmini_teslim_suresi_saat": "57.1",
                "risk_nedenleri": [
                    "operasyonel_gecikme",
                    "kgm_kapali_Ilgar Geçidi",
                ],
                "dayanak_kaynaklar": [
                    {
                        "kaynak": "KGM",
                        "detay": "Ilgar Geçidi (kapali)",
                        "kaynak_url": "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx",
                        "erisim_tarihi": "2026-11-26",
                    }
                ],
            }
        ],
    }


class TestAjan3Denetim(unittest.TestCase):
    def test_01_gecerli_ajan2_paketi_dogrulama(self):
        """Geçerli bir Ajan 2 girdi paketi al_ve_denetle filtresinden başarıyla geçmelidir."""
        paket = _ornek_gecerli_ajan2_paketi()
        sonuc = ajan3_denetim.al_ve_denetle(paket, bugun=SABIT_BUGUN)
        self.assertTrue(sonuc)

    def test_02_eksik_alan_geri_gonderim(self):
        """Zorunlu bir kök alan eksik olduğunda GeriGonderimHatasi fırlatılmalıdır."""
        paket = _ornek_gecerli_ajan2_paketi()
        del paket["mesaj_id"]
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(paket, bugun=SABIT_BUGUN)
        self.assertIn("mesaj_id", str(ctx.exception))
        self.assertEqual(ctx.exception.hata_kodu, "ERR_SCHEMA_MISSING")

    def test_03_sayisal_tutarsizlik_geri_gonderim(self):
        """toplam_sevkiyat != aktif + iptal olduğunda tutarsızlık tespit edilmeli ve iade edilmelidir."""
        paket = _ornek_gecerli_ajan2_paketi()
        paket["ozet"]["toplam_sevkiyat"] = 150  # 134 + 6 = 140 != 150
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(paket, bugun=SABIT_BUGUN)
        self.assertIn("tutarsızlık", str(ctx.exception).lower())
        self.assertEqual(ctx.exception.hata_kodu, "ERR_NUMERICAL_INCONSISTENCY")
        self.assertEqual(ctx.exception.hedef_ajan, "Ajan_2_RiskAnaliz")

    def test_04_gecersiz_risk_puani_geri_gonderim(self):
        """0-100 aralığı dışındaki risk puanı iade gerekçesi olmalıdır."""
        paket = _ornek_gecerli_ajan2_paketi()
        paket["yuksek_riskli_sevkiyatlar"][0]["risk_puani"] = 105
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(paket, bugun=SABIT_BUGUN)
        self.assertIn("0-100", str(ctx.exception))
        self.assertEqual(ctx.exception.hata_kodu, "ERR_INVALID_RISK_SCORE")

    def test_05_gecersiz_url_geri_gonderim(self):
        """http/https olmayan geçersiz kaynak URL'si reddedilmelidir."""
        paket = _ornek_gecerli_ajan2_paketi()
        paket["kaynaklar"][0]["kaynak_url"] = "ftp://gecersiz.kaynak"
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(paket, bugun=SABIT_BUGUN)
        self.assertIn("URL", str(ctx.exception))
        self.assertEqual(ctx.exception.hata_kodu, "ERR_INVALID_URL")
        self.assertEqual(ctx.exception.hedef_ajan, "Ajan_1_WebToplayici")

    def test_06_esik_suzme_ve_onay(self):
        """denetle_ve_suz fonksiyonu eşik üstü riskli sevkiyatları doğru süzmeli ve onaylamalıdır."""
        paket = _ornek_gecerli_ajan2_paketi()
        sonuc = ajan3_denetim.denetle_ve_suz(paket, kritik_esik=65)
        self.assertEqual(sonuc["onaylanan_adet"], 1)
        self.assertEqual(sonuc["onaylanan_sevkiyatlar"][0]["sevkiyat_id"], "SVK-G3-0093")

    def test_07_musteri_mesaji_uretimi(self):
        """Üretilen müşteri mesajında takip no, güzergah ve resmi tıklanabilir link bulunmalıdır."""
        paket = _ornek_gecerli_ajan2_paketi()
        sev = paket["yuksek_riskli_sevkiyatlar"][0]
        bildirim = ajan3_denetim.musteri_mesaji_hazirla(sev)

        self.assertEqual(bildirim["sevkiyat_id"], "SVK-G3-0093")
        mesaj_metni = bildirim["musteri_mesaji_metni"]
        self.assertIn("SVK-G3-0093", mesaj_metni)
        self.assertIn("Trabzon -> Adana", mesaj_metni)
        self.assertIn("https://www.kgm.gov.tr", mesaj_metni)
        self.assertIn("[Resmi Duyuru Bağlantısı]", mesaj_metni)

    def test_08_uctan_uca_calistir(self):
        """calistir() fonksiyonu geçici dizinde JSON paketini ve Markdown raporunu eksiksiz üretmelidir."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_yol = Path(tmpdir)
            girdi_json = tmp_yol / "ajan2.json"
            girdi_json.write_text(
                json.dumps(_ornek_gecerli_ajan2_paketi(), ensure_ascii=False),
                encoding="utf-8",
            )

            cikti_json = tmp_yol / "ajan3.json"
            cikti_md = tmp_yol / "ajan3_rapor.md"

            paket = ajan3_denetim.calistir(
                ajan2_json_yolu=girdi_json,
                cikti_json_yolu=cikti_json,
                cikti_md_yolu=cikti_md,
                kritik_esik=65,
                referans_tarih=SABIT_BUGUN,
            )

            self.assertTrue(cikti_json.exists())
            self.assertTrue(cikti_md.exists())
            self.assertEqual(paket["durum"], "onay")
            self.assertEqual(paket["kaynak_ajan"], "Ajan_3_Denetim")
            self.assertEqual(paket["hedef_ajan"], "Cekirdek_Ve_Arayuz")
            self.assertEqual(len(paket["musteri_bildirim_mesajlari"]), 1)

    def test_09_standart_red_zarfi_uretimi(self):
        """Duyuru 11/12 standardı red zarfı beklenen alanları eksiksiz içermelidir."""
        red = ajan3_denetim.red_zarfi_uret(
            ajan2_paketi={"mesaj_id": "MSG-G3-TEST-A2-001"},
            gerekce="Sayısal tutarsızlık",
            sorunlu_alanlar=["ozet.toplam_sevkiyat"],
            hata_kodu="ERR_NUMERICAL_INCONSISTENCY",
        )
        self.assertEqual(red["durum"], "red")
        self.assertEqual(red["kaynak_ajan"], "Ajan_3_Denetim")
        self.assertEqual(red["hedef_ajan"], "Ajan_2_RiskAnaliz")
        self.assertEqual(red["hata_kodu"], "ERR_NUMERICAL_INCONSISTENCY")
        self.assertIn("ozet.toplam_sevkiyat", red["sorunlu_alanlar"])

    def test_10_bayat_veri_geri_gonderim(self):
        """7 günden eski Ajan 2 paketi ERR_STALE_DATA ile reddedilmelidir."""
        paket = _ornek_gecerli_ajan2_paketi()
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(paket, bugun=date(2026, 12, 10))
        self.assertEqual(ctx.exception.hata_kodu, "ERR_STALE_DATA")
        self.assertEqual(ctx.exception.hedef_ajan, "Ajan_2_RiskAnaliz")

    def test_11_red_tetikleyici_ort_risk_esigi(self):
        """max_ort_risk denetim üst sınırı aşıldığında Ajan 2'ye red zarfı tetiklenmelidir."""
        paket = _ornek_gecerli_ajan2_paketi()
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(paket, bugun=SABIT_BUGUN, max_ort_risk=10.0)
        self.assertEqual(ctx.exception.hata_kodu, "ERR_AUDIT_THRESHOLD_EXCEEDED")
        self.assertEqual(ctx.exception.hedef_ajan, "Ajan_2_RiskAnaliz")
        self.assertIn("ozet.ortalama_risk_puani", ctx.exception.sorunlu_alanlar)

    def test_12_red_tetikleyici_eksik_zorunlu_kaynak(self):
        """Zorunlu kaynak eksikse red zarfı hedef_ajan=Ajan_1_WebToplayici olarak üretilmelidir."""
        paket = _ornek_gecerli_ajan2_paketi()
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.al_ve_denetle(
                paket,
                bugun=SABIT_BUGUN,
                zorunlu_kaynaklar=["MGM", "KGM", "AKARYAKIT"],
            )
        self.assertEqual(ctx.exception.hata_kodu, "ERR_MISSING_SOURCE")
        self.assertEqual(ctx.exception.hedef_ajan, "Ajan_1_WebToplayici")
        self.assertIn("kaynaklar", ctx.exception.sorunlu_alanlar)

    def test_13_cli_runs_klasoru_onay(self):
        """CLI --cikti runs/<id>/ajan3.json ile onayda çıkış kodu 0 ve rapor aynı klasöre yazılmalıdır."""
        with tempfile.TemporaryDirectory() as tmpdir:
            oturum_dir = Path(tmpdir) / "runs" / "oturum-test-onay"
            oturum_dir.mkdir(parents=True, exist_ok=True)
            a2_yol = oturum_dir / "ajan2.json"
            a3_yol = oturum_dir / "ajan3.json"
            a2_yol.write_text(
                json.dumps(_ornek_gecerli_ajan2_paketi(), ensure_ascii=False),
                encoding="utf-8",
            )

            sonuc = subprocess.run(
                [
                    sys.executable,
                    str(KOK_DIZIN / "src" / "ajan3_denetim.py"),
                    "--ajan2-json",
                    str(a2_yol),
                    "--cikti",
                    str(a3_yol),
                    "--referans-tarih",
                    "2026-11-28",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(sonuc.returncode, 0, msg=sonuc.stderr)
            self.assertTrue(a3_yol.exists())
            self.assertTrue((oturum_dir / "ajan3_rapor.md").exists())
            self.assertFalse(a3_yol.read_bytes().startswith(b"\xef\xbb\xbf"))
            cikt = json.loads(a3_yol.read_text(encoding="utf-8"))
            self.assertEqual(cikt["durum"], "onay")

    def test_14_cli_runs_klasoru_red_cikis_kodu_2(self):
        """CLI denetim reddi durumunda çıkış kodu 2 dönmeli ve ajan3_red.json aynı klasöre yazılmalıdır."""
        with tempfile.TemporaryDirectory() as tmpdir:
            oturum_dir = Path(tmpdir) / "runs" / "oturum-test-red"
            oturum_dir.mkdir(parents=True, exist_ok=True)
            a2_yol = oturum_dir / "ajan2.json"
            a3_yol = oturum_dir / "ajan3.json"
            a2_yol.write_text(
                json.dumps(_ornek_gecerli_ajan2_paketi(), ensure_ascii=False),
                encoding="utf-8",
            )

            sonuc = subprocess.run(
                [
                    sys.executable,
                    str(KOK_DIZIN / "src" / "ajan3_denetim.py"),
                    "--ajan2-json",
                    str(a2_yol),
                    "--cikti",
                    str(a3_yol),
                    "--referans-tarih",
                    "2026-11-28",
                    "--max-ort-risk",
                    "10.0",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(sonuc.returncode, 2, msg=sonuc.stderr)
            red_yol = oturum_dir / "ajan3_red.json"
            self.assertTrue(red_yol.exists())
            self.assertFalse(red_yol.read_bytes().startswith(b"\xef\xbb\xbf"))
            red = json.loads(red_yol.read_text(encoding="utf-8"))
            self.assertEqual(red["durum"], "red")
            self.assertEqual(red["hedef_ajan"], "Ajan_2_RiskAnaliz")
            self.assertEqual(red["referans_mesaj_id"], "MSG-G3-TEST-A2-001")
            self.assertEqual(red["hata_kodu"], "ERR_AUDIT_THRESHOLD_EXCEEDED")

    def test_15_repo_yolu_coz_capraz_os(self):
        """Göreceli yollar çalışma dizininden bağımsız olarak repo kökünden çözülmelidir."""
        cozulen = ajan3_denetim.repo_yolu_coz("data/ajan2_mesaj.json")
        self.assertEqual(cozulen, KOK_DIZIN / "data" / "ajan2_mesaj.json")

    def test_16_config_example_json_sema_ve_bom_kontrolu(self):
        """Kök config.example.json BOM'suz, anahtarsız ve 3 resmî demo ACP aracını içermelidir."""
        ayar_yol = KOK_DIZIN / "config.example.json"
        self.assertTrue(ayar_yol.exists(), "config.example.json kök dizinde bulunmalıdır")
        ham = ayar_yol.read_bytes()
        self.assertFalse(ham.startswith(b"\xef\xbb\xbf"), "config.example.json UTF-8 BOM içermemelidir")
        ayar = json.loads(ham.decode("utf-8"))
        araclar = ayar.get("araclar", {})
        self.assertEqual(araclar["claude"]["komut"], "npx")
        self.assertIn("@agentclientprotocol/claude-agent-acp", araclar["claude"]["argumanlar"])
        self.assertEqual(araclar["codex"]["komut"], "npx")
        self.assertIn("@agentclientprotocol/codex-acp", araclar["codex"]["argumanlar"])
        self.assertEqual(araclar["codex"].get("oturum_modu"), "read-only")
        self.assertEqual(araclar["vibe"]["komut"], "vibe-acp")


# --- Issue #120: bağımsız yeniden hesap, dinamik rapor yolu, mesaj_id tutarlılığı ---

AJAN1_GERCEK_DOSYALAR = ("ajan1_gercek_ciktisi_2aralik.json", "ajan1_gercek_ciktisi_7aralik.json")


def _csv_oku(yol=KOK_DIZIN / "data" / "lojistik_sevkiyat_g3_ornek.csv"):
    import csv

    with open(yol, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _ajan1_oku(ad):
    return json.loads((KOK_DIZIN / "data" / ad).read_text(encoding="utf-8-sig"))


def _ajan2_ile_paket(ajan1, sevkiyatlar=None, ufuk_gun=None):
    """Gerçek Ajan 2 motoruyla (yalnız testte import edilir) Ajan 3'ün aldığı paketi kurar."""
    import ajan2_risk

    analiz = ajan2_risk.isle_risk_analizi(ajan1, sevkiyatlar or _csv_oku(), ufuk_gun=ufuk_gun)
    return {
        "mesaj_id": "MSG-G3-TEST-A2-120",
        "referans_mesaj_id": ajan1["mesaj_id"],
        "ozet": analiz["ozet"],
        "yuksek_riskli_sevkiyatlar": analiz["yuksek_riskli_sevkiyatlar"],
    }


class TestAjan3BagimsizDenetim(unittest.TestCase):
    def test_17_ajan3_modulu_ajan2_import_etmez(self):
        """Bağımsızlık: ajan3_denetim.py, ajan2_risk modülünü import etmemelidir."""
        kaynak = (KOK_DIZIN / "src" / "ajan3_denetim.py").read_text(encoding="utf-8")
        self.assertNotRegex(kaynak, r"^\s*(import|from)\s+ajan2_risk", )
        self.assertNotIn("import ajan2_risk", kaynak)

    def test_18_gercek_veride_ajan2_ile_bire_bir_uyum(self):
        """Gerçek Ajan 1 çıktılarında bağımsız hesap Ajan 2'nin tüm puanlarıyla uyuşmalıdır."""
        for ad in AJAN1_GERCEK_DOSYALAR:
            with self.subTest(ajan1=ad):
                ajan1 = _ajan1_oku(ad)
                paket = _ajan2_ile_paket(ajan1)
                sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, _csv_oku())
                self.assertTrue(sonuc["yapildi"])
                self.assertEqual(sonuc["yeniden_hesaplanan_sevkiyat"], paket["ozet"]["toplam_sevkiyat"])
                self.assertEqual(sonuc["dogrulanan_yuksek_riskli"], len(paket["yuksek_riskli_sevkiyatlar"]))
                self.assertEqual(sonuc["bagimsiz_ortalama_risk_puani"], paket["ozet"]["ortalama_risk_puani"])

    def test_19_hatali_risk_puani_red(self):
        """Ajan 2 bir sevkiyata yanlış puan verirse ERR_RECOMPUTE_MISMATCH ile Ajan 2'ye dönülmelidir."""
        ajan1 = _ajan1_oku(AJAN1_GERCEK_DOSYALAR[1])
        paket = _ajan2_ile_paket(ajan1)
        paket["yuksek_riskli_sevkiyatlar"][0]["risk_puani"] -= 7
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, _csv_oku())
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")
        self.assertEqual(ctx.exception.hedef_ajan, "Ajan_2_RiskAnaliz")
        self.assertIn("yuksek_riskli_sevkiyatlar[0].risk_puani", ctx.exception.sorunlu_alanlar)

    def test_20_hatali_ek_gecikme_red(self):
        """Ek gecikme saati ham veriden hesaplanandan farklıysa reddedilmelidir."""
        ajan1 = _ajan1_oku(AJAN1_GERCEK_DOSYALAR[1])
        paket = _ajan2_ile_paket(ajan1)
        idx = next(
            i for i, s in enumerate(paket["yuksek_riskli_sevkiyatlar"]) if s["ek_gecikme_saat"]
        )
        paket["yuksek_riskli_sevkiyatlar"][idx]["ek_gecikme_saat"] += 6.0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, _csv_oku())
        self.assertIn(f"yuksek_riskli_sevkiyatlar[{idx}].ek_gecikme_saat", ctx.exception.sorunlu_alanlar)

    def test_21_eksik_yuksek_riskli_ve_ortalama_red(self):
        """Listeden düşürülen yüksek riskli sevkiyat ve oynanmış ortalama yakalanmalıdır."""
        ajan1 = _ajan1_oku(AJAN1_GERCEK_DOSYALAR[1])
        paket = _ajan2_ile_paket(ajan1)
        dusen = paket["yuksek_riskli_sevkiyatlar"].pop()
        paket["ozet"]["ortalama_risk_puani"] = round(paket["ozet"]["ortalama_risk_puani"] - 5, 2)
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, _csv_oku())
        self.assertIn("yuksek_riskli_sevkiyatlar", ctx.exception.sorunlu_alanlar)
        self.assertIn("ozet.ortalama_risk_puani", ctx.exception.sorunlu_alanlar)
        self.assertIn(dusen["sevkiyat_id"], ctx.exception.gerekce)

    def test_22_farkli_ajan1_referansi_red(self):
        """Ajan 2 paketi başka bir Ajan 1 mesajına dayanıyorsa ERR_REFERENCE_MISMATCH verilmelidir."""
        ajan1 = _ajan1_oku(AJAN1_GERCEK_DOSYALAR[1])
        paket = _ajan2_ile_paket(ajan1)
        paket["referans_mesaj_id"] = "MSG-G3-20261202-A1-001"
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, _csv_oku())
        self.assertEqual(ctx.exception.hata_kodu, "ERR_REFERENCE_MISMATCH")

    def test_23_mesaj_id_zaman_damgasindan_turetilir(self):
        """teslim_paketi_olustur: mesaj_id tarihi verilen zaman_damgasi ile aynı olmalıdır."""
        paket = _ornek_gecerli_ajan2_paketi()
        denetim = ajan3_denetim.denetle_ve_suz(paket)
        sonuc = ajan3_denetim.teslim_paketi_olustur(paket, denetim, [], zaman_damgasi="2026-11-28T10:00:00Z")
        self.assertEqual(sonuc["mesaj_id"], "MSG-G3-20261128-A3-001")
        self.assertEqual(sonuc["uretim_zamani"], "2026-11-28T10:00:00Z")
        self.assertFalse(sonuc["bagimsiz_dogrulama"]["yapildi"])

    def test_24_rapor_gercek_cikti_yolunu_yazar(self):
        """Rapor 3. bölümü sabit data/ajan3_mesaj.json yerine gerçek --cikti yolunu yazmalıdır."""
        paket = _ornek_gecerli_ajan2_paketi()
        denetim = ajan3_denetim.denetle_ve_suz(paket)
        teslim = ajan3_denetim.teslim_paketi_olustur(paket, denetim, [], zaman_damgasi="2026-11-28T10:00:00Z")
        md = ajan3_denetim.denetim_raporu_markdown_olustur(
            teslim, cikti_json_yolu=KOK_DIZIN / "runs" / "oturum-x" / "ajan3.json"
        )
        self.assertIn("`runs/oturum-x/ajan3.json` oluşturuldu", md)
        self.assertNotIn("data/ajan3_mesaj.json", md)

    def test_25_cli_ajan1_json_ile_uctan_uca(self):
        """CLI --ajan1-json ile gerçek zincir: çıkış 0, paket ve raporda bağımsız doğrulama kaydı."""
        ajan1_yol = KOK_DIZIN / "data" / AJAN1_GERCEK_DOSYALAR[1]
        with tempfile.TemporaryDirectory() as tmpdir:
            kosu = Path(tmpdir)
            a2 = subprocess.run(
                [sys.executable, str(KOK_DIZIN / "src" / "ajan2_risk.py"), "--ajan1-json", str(ajan1_yol),
                 "--cikti", str(kosu / "ajan2.json"), "--referans-tarih", "2026-12-08"],
                capture_output=True, text=True,
            )
            self.assertEqual(a2.returncode, 0, msg=a2.stderr)
            a3 = subprocess.run(
                [sys.executable, str(KOK_DIZIN / "src" / "ajan3_denetim.py"),
                 "--ajan2-json", str(kosu / "ajan2.json"), "--ajan1-json", str(ajan1_yol),
                 "--cikti", str(kosu / "ajan3.json")],
                capture_output=True, text=True,
            )
            self.assertEqual(a3.returncode, 0, msg=a3.stderr)
            cikti = json.loads((kosu / "ajan3.json").read_text(encoding="utf-8"))
            self.assertTrue(cikti["bagimsiz_dogrulama"]["yapildi"])
            self.assertEqual(cikti["bagimsiz_dogrulama"]["uyusmazlik_sayisi"], 0)
            self.assertEqual(cikti["mesaj_id"][7:15], cikti["uretim_zamani"][:10].replace("-", ""))
            rapor = (kosu / "ajan3_rapor.md").read_text(encoding="utf-8")
            self.assertIn("Bağımsız Yeniden Hesap | **UYUMLU**", rapor)

    def test_26_config_ajan1_json_gecirir(self):
        """Çekirdek config'leri Ajan 3 komutuna Ajan 1 ham çıktısını geçirmelidir."""
        for yol in (KOK_DIZIN / "config.example.json", KOK_DIZIN / "cekirdek" / "config.json"):
            with self.subTest(config=yol.name):
                ayar = json.loads(yol.read_text(encoding="utf-8"))
                ajan3 = next(a for a in ayar["ajanlar"] if a["anahtar"] == "ajan3")
                self.assertIn("--ajan1-json {kosu}/ajan1.json", ajan3["komut"])


def _karisik_tarihli_sevkiyatlar(ajan1):
    """Örnek CSV'yi Ajan 1 veri gününün öncesine, penceresine ve sonrasına dağıtır."""
    from datetime import timedelta

    gun = date.fromisoformat(ajan1["uretim_zamani"][:10])
    kaymalar = (-1, 0, 1, 2, 3, 6)
    satirlar = _csv_oku()
    for i, s in enumerate(satirlar):
        s["tarih"] = (gun + timedelta(days=kaymalar[i % len(kaymalar)])).isoformat()
    return satirlar


class TestAjan3TarihPenceresi(unittest.TestCase):
    """#117 / PR #126: Ajan 2'nin tarih penceresi bağımsız hesapta da aynen uygulanır."""

    def setUp(self):
        self.ajan1 = _ajan1_oku(AJAN1_GERCEK_DOSYALAR[1])
        self.sevkiyatlar = _karisik_tarihli_sevkiyatlar(self.ajan1)

    def test_27_ayni_pencereyle_ajan2_ile_uyumlu(self):
        paket = _ajan2_ile_paket(self.ajan1, self.sevkiyatlar, ufuk_gun=3)
        sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(paket, self.ajan1, self.sevkiyatlar, ufuk_gun=3)
        pencere = sonuc["tarih_penceresi"]
        self.assertEqual(pencere["ufuk_gun"], 3)
        self.assertGreater(pencere["ufuk_ici"], 0)
        self.assertGreater(pencere["ufuk_disi"], 0)
        self.assertGreater(pencere["gecmis"], 0)
        self.assertEqual(pencere["ufuk_ici"], paket["ozet"]["tarih_penceresi"]["ufuk_ici"])

    def test_28_pencere_yalniz_bir_tarafta_acikse_red(self):
        paket = _ajan2_ile_paket(self.ajan1, self.sevkiyatlar, ufuk_gun=3)
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(paket, self.ajan1, self.sevkiyatlar)
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")
        self.assertIn("ozet.tarih_penceresi", ctx.exception.sorunlu_alanlar)

    def test_29_rapor_pencere_satirini_yazar(self):
        paket = {**_ornek_gecerli_ajan2_paketi()}
        denetim = ajan3_denetim.denetle_ve_suz(paket)
        teslim = ajan3_denetim.teslim_paketi_olustur(
            paket, denetim, [], zaman_damgasi="2026-11-28T10:00:00Z",
            bagimsiz_dogrulama={"yapildi": True, "ajan1_mesaj_id": "MSG-X", "yeniden_hesaplanan_sevkiyat": 10,
                                "dogrulanan_yuksek_riskli": 1,
                                "tarih_penceresi": {"ufuk_gun": 3, "referans_tarih": "2026-12-06",
                                                    "ufuk_ici": 5, "ufuk_disi": 3, "gecmis": 2}},
        )
        md = ajan3_denetim.denetim_raporu_markdown_olustur(teslim)
        self.assertIn("| Tarih Penceresi | 3 gün (2026-12-06'den itibaren) | 5 sevkiyat pencere içinde", md)


class TestAjan3V2BagimsizDenetim(unittest.TestCase):
    """#129, #131, #132, #133: Ajan 3 v2 bağımsız denetim ve müşteri mesajı testleri."""

    def _v2_fixture(self, yol_verisi_yok=False):
        ajan1 = {
            "mesaj_id": "MSG-G3-20261224-A1-001",
            "uretim_zamani": "2026-12-24T09:00:00Z",
            "kaynak_ajan": "Ajan_1_WebToplayici",
            "hedef_ajan": "Ajan_2_RiskAnaliz",
            "durum": "onay",
            "veri": {
                "mgm_uyarilari": [],
                "kgm_yol_durumu": [],
                "akaryakit_fiyatlari": [
                    {"il": "Istanbul", "urun": "motorin", "fiyat_tl": 89.20, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Kocaeli", "urun": "motorin", "fiyat_tl": 89.50, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Sakarya", "urun": "motorin", "fiyat_tl": 89.80, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Duzce", "urun": "motorin", "fiyat_tl": 90.00, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Bolu", "urun": "motorin", "fiyat_tl": 90.20, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Ankara", "urun": "motorin", "fiyat_tl": 90.30, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Trabzon", "urun": "motorin", "fiyat_tl": 91.50, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Antalya", "urun": "motorin", "fiyat_tl": 89.00, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                ],
                "guzergah_sureleri": [
                    {
                        "cikis": "Istanbul", "varis": "Ankara", "mesafe_km": 476, "surus_dk": 437,
                        "iller": ["Istanbul", "Kocaeli", "Sakarya", "Duzce", "Bolu", "Ankara"],
                        "kaynak_url": "https://valhalla1.openstreetmap.de/route", "erisim_tarihi": "2026-12-24",
                    },
                    {
                        "cikis": "Trabzon", "varis": "Antalya", "mesafe_km": 1245, "surus_dk": 956,
                        "iller": ["Trabzon", "Ankara", "Antalya"],
                        "kaynak_url": "https://valhalla1.openstreetmap.de/route", "erisim_tarihi": "2026-12-24",
                    },
                ],
                "hava_tahmini": [
                    {"il": "Istanbul", "tarih": "2026-12-28", "yagis_mm": 0.0, "kar_cm": 0.0,
                     "ruzgar_hamle_kmh": 20.0, "en_dusuk_sicaklik_c": 5.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"},
                    {"il": "Ankara", "tarih": "2026-12-28", "yagis_mm": 0.0, "kar_cm": 16.0,
                     "ruzgar_hamle_kmh": 30.0, "en_dusuk_sicaklik_c": -4.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"},
                    {"il": "Trabzon", "tarih": "2026-12-29", "yagis_mm": 80.0, "kar_cm": 0.0,
                     "ruzgar_hamle_kmh": 35.0, "en_dusuk_sicaklik_c": 4.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"},
                    {"il": "Antalya", "tarih": "2026-12-30", "yagis_mm": 0.0, "kar_cm": 0.0,
                     "ruzgar_hamle_kmh": 25.0, "en_dusuk_sicaklik_c": 10.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"},
                ],
            },
        }
        if yol_verisi_yok:
            ajan1["veri"]["yol_verisi_durumu"] = "alinamadi"
        araclar = [
            {"arac_tipi": "kamyon", "bos_agirlik_kg": 8000.0, "kapasite_kg": 10000.0,
             "bos_tuketim_l100km": 20.0, "dolu_tuketim_l100km": 28.0},
        ]
        sevkiyatlar = [
            {
                "sevkiyat_id": "SVK-V2-0001", "tarih": "2026-12-28",
                "cikis_sehri": "Istanbul", "varis_sehri": "Ankara",
                "tasima_modu": "kara", "agirlik_kg": "8000", "mesafe_km": "450",
                "ucret_tl": "15000.00", "teslim_suresi_saat": "7.0", "durum": "zamaninda",
                "arac_tipi": "kamyon",
            },
            {
                "sevkiyat_id": "SVK-V2-0002", "tarih": "2026-12-29",
                "cikis_sehri": "Trabzon", "varis_sehri": "Antalya",
                "tasima_modu": "kara", "agirlik_kg": "5000", "mesafe_km": "1200",
                "ucret_tl": "28000.00", "teslim_suresi_saat": "18.5", "durum": "zamaninda",
                "arac_tipi": "kamyon",
            },
            {
                "sevkiyat_id": "SVK-V2-0003", "tarih": "2026-12-28",
                "cikis_sehri": "Istanbul", "varis_sehri": "Ankara",
                "tasima_modu": "kara", "agirlik_kg": "15000", "mesafe_km": "450",
                "ucret_tl": "18000.00", "teslim_suresi_saat": "7.0", "durum": "zamaninda",
                "arac_tipi": "kamyon",
            },
        ]
        return ajan1, sevkiyatlar, araclar

    def _ajan2_v2_paket(self, ajan1, sevkiyatlar, araclar):
        import ajan2_risk
        analiz = ajan2_risk.isle_risk_analizi(
            ajan1, sevkiyatlar, hesap_surumu="v2",
            analiz_gunu=date(2026, 12, 24), araclar=araclar,
        )
        return {
            "mesaj_id": "MSG-G3-20261224-A2-001",
            "uretim_zamani": "2026-12-24T09:30:00Z",
            "kaynak_ajan": "Ajan_2_RiskAnaliz",
            "hedef_ajan": "Ajan_3_Denetim",
            "referans_mesaj_id": ajan1["mesaj_id"],
            "durum": "onay",
            "kaynaklar": ajan2_risk._benzersiz_kaynaklar_cikar(ajan1),
            "ozet": analiz["ozet"],
            "yuksek_riskli_sevkiyatlar": analiz["yuksek_riskli_sevkiyatlar"],
        }

    def test_30_ajan3_ajan2_hesap_import_etmez(self):
        """Bağımsızlık: ajan3_denetim.py, ajan2_risk ve ajan2_hesap modüllerini import etmemelidir."""
        kaynak = (KOK_DIZIN / "src" / "ajan3_denetim.py").read_text(encoding="utf-8")
        self.assertNotIn("import ajan2_risk", kaynak)
        self.assertNotIn("from ajan2_risk", kaynak)
        self.assertNotIn("import ajan2_hesap", kaynak)
        self.assertNotIn("from ajan2_hesap", kaynak)

    def test_31_v2_tam_uyum_129_131_132_133(self):
        """v2 paketinde #129, #131, #132 ve #133 hesapları Ajan 3 bağımsız denetiminden geçmelidir."""
        ajan1, sevkiyatlar, araclar = self._v2_fixture(yol_verisi_yok=True)
        paket = self._ajan2_v2_paket(ajan1, sevkiyatlar, araclar)
        sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(
            paket, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24), araclar=araclar,
        )
        self.assertTrue(sonuc["yapildi"])
        self.assertEqual(sonuc["hesap_surumu"], "v2")
        self.assertEqual(sonuc["uyusmazlik_sayisi"], 0)
        self.assertEqual(paket["ozet"]["reddedilen_sevkiyat"], 1)

    def test_32_129_yanlis_gun_tahmini_red_ve_musteri_mesaji(self):
        """#129: Yanlış gün tahmini reddedilir; müşteri mesajı tahmin olduğunu yazar ve yol ifadesi kullanmaz."""
        ajan1, sevkiyatlar, araclar = self._v2_fixture(yol_verisi_yok=True)
        paket = self._ajan2_v2_paket(ajan1, sevkiyatlar, araclar)
        # Müşteri mesajı: tahmin notu olmalı, yol/karayolları ifadesi olmamalı
        mesaj = ajan3_denetim.musteri_mesaji_hazirla(paket["yuksek_riskli_sevkiyatlar"][0])
        metin = mesaj["musteri_mesaji_metni"].lower()
        self.assertIn("tahmin", metin)
        self.assertNotIn("karayolları", metin)
        self.assertNotIn("kgm", metin)
        # Yanlış varış günü tahmini -> red
        bozuk = copy.deepcopy(paket)
        bozuk["yuksek_riskli_sevkiyatlar"][0]["hava"]["varis_gunu"] = "2026-12-24"
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24), araclar=araclar,
            )
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

    def test_33_131_bozuk_yakit_litresi_ve_ucret_red(self):
        """#131: Ajan 2'nin yakıt litresi veya yakıt etkili ücreti bozulursa Ajan 3 red vermelidir."""
        ajan1, sevkiyatlar, araclar = self._v2_fixture()
        paket = self._ajan2_v2_paket(ajan1, sevkiyatlar, araclar)
        bozuk_litre = copy.deepcopy(paket)
        bozuk_litre["yuksek_riskli_sevkiyatlar"][0]["yakit"]["tuketim"]["yakit_litre"] += 15.0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_litre, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24), araclar=araclar,
            )
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        bozuk_ucret = copy.deepcopy(paket)
        bozuk_ucret["yuksek_riskli_sevkiyatlar"][0]["yakit_etkili_ucret_tl"] = "19999.00"
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx2:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_ucret, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24), araclar=araclar,
            )
        self.assertEqual(ctx2.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

    def test_34_132_bozuk_yakit_ortalamasi_red_ve_mesajda_sizinti_yok(self):
        """#132: Güzergâh yakıt ortalaması/ucuz-pahalı ayrımı bozulursa red; bilgi müşteri mesajına sızmaz."""
        ajan1, sevkiyatlar, araclar = self._v2_fixture()
        paket = self._ajan2_v2_paket(ajan1, sevkiyatlar, araclar)
        # Şirket içi yakıt fiyatı müşteri mesajında yer almamalı
        mesaj = ajan3_denetim.musteri_mesaji_hazirla(paket["yuksek_riskli_sevkiyatlar"][0])
        metin = mesaj["musteri_mesaji_metni"].lower()
        self.assertNotIn("akaryakit", metin)
        self.assertNotIn("motorin", metin)
        self.assertNotIn("ucuz", metin)
        self.assertNotIn("pahalı", metin)
        # Bozuk ortalama -> red
        bozuk = copy.deepcopy(paket)
        bozuk["yuksek_riskli_sevkiyatlar"][0]["yakit"]["normal_fiyat_tl"] = 85.0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24), araclar=araclar,
            )
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

    def test_35_133_mola_dinlenme_ve_bozuk_sure_red(self):
        """#133: Mola/dinlenme kuralları doğrulanır, bozuk süre reddedilir, müşteri mesajı bu süreyi kullanır."""
        self.assertEqual(ajan3_denetim._denetim_mola_dinlenme(240), (0, 0))    # 4 sa: mola yok
        self.assertEqual(ajan3_denetim._denetim_mola_dinlenme(300), (45, 0))   # 5 sa: 45 dk mola
        self.assertEqual(ajan3_denetim._denetim_mola_dinlenme(956), (90, 660)) # >9 sa: 11 sa dinlenme + 2x45 dk mola

        ajan1, sevkiyatlar, araclar = self._v2_fixture()
        paket = self._ajan2_v2_paket(ajan1, sevkiyatlar, araclar)
        uzun_sev = next(s for s in paket["yuksek_riskli_sevkiyatlar"] if s["sevkiyat_id"] == "SVK-V2-0002")
        mesaj = ajan3_denetim.musteri_mesaji_hazirla(uzun_sev)
        self.assertIn("32 sa 26 dk", mesaj["musteri_mesaji_metni"])
        self.assertIn(uzun_sev["sure_dokumu"]["tahmini_varis"], mesaj["musteri_mesaji_metni"])

        bozuk = copy.deepcopy(paket)
        bozuk["yuksek_riskli_sevkiyatlar"][0]["sure_dokumu"]["mola_dk"] = 0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24), araclar=araclar,
            )
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

    def test_36_v2_analiz_tarihi_ve_ajan1_uretim_gunu_farkli(self):
        """PR #142 inceleme: Ajan 1 uretim_zamani ile analiz günü farklıyken v2 denetimi geçmelidir."""
        # 1. Varsayılan analiz_gunu (None) Ajan 2'deki gibi date.today() olmalıdır.
        bugun = date.today()
        ajan1, sevkiyatlar, araclar = self._v2_fixture()
        # Ajan 1 uretim_zamani geçmiş bir gün (2026-12-24), analiz günü ise bugün:
        import ajan2_risk
        analiz = ajan2_risk.isle_risk_analizi(
            ajan1, sevkiyatlar, hesap_surumu="v2", analiz_gunu=bugun, araclar=araclar,
        )
        paket = {
            "mesaj_id": f"MSG-G3-{bugun.isoformat().replace('-', '')}-A2-001",
            "uretim_zamani": f"{bugun.isoformat()}T09:30:00Z",
            "kaynak_ajan": "Ajan_2_RiskAnaliz",
            "hedef_ajan": "Ajan_3_Denetim",
            "referans_mesaj_id": ajan1["mesaj_id"],
            "durum": "onay",
            "kaynaklar": ajan2_risk._benzersiz_kaynaklar_cikar(ajan1),
            "ozet": analiz["ozet"],
            "yuksek_riskli_sevkiyatlar": analiz["yuksek_riskli_sevkiyatlar"],
        }
        sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, sevkiyatlar, araclar=araclar)
        self.assertEqual(sonuc["uyusmazlik_sayisi"], 0)

        # 2. CLI: Ajan 1 (2026-12-02) + Ajan 2 (--hesap v2 --referans-tarih 2026-12-03) ->
        #    Ajan 3 --analiz-tarihi 2026-12-03 ile tazelik kontrolünü bozmadan geçmelidir.
        ajan1_yol = KOK_DIZIN / "data" / AJAN1_GERCEK_DOSYALAR[0]
        with tempfile.TemporaryDirectory() as tmpdir:
            kosu = Path(tmpdir)
            a2 = subprocess.run(
                [sys.executable, str(KOK_DIZIN / "src" / "ajan2_risk.py"),
                 "--ajan1-json", str(ajan1_yol), "--hesap", "v2",
                 "--referans-tarih", "2026-12-03", "--cikti", str(kosu / "ajan2.json")],
                capture_output=True, text=True,
            )
            self.assertEqual(a2.returncode, 0, msg=a2.stderr)
            a3 = subprocess.run(
                [sys.executable, str(KOK_DIZIN / "src" / "ajan3_denetim.py"),
                 "--ajan2-json", str(kosu / "ajan2.json"), "--ajan1-json", str(ajan1_yol),
                 "--analiz-tarihi", "2026-12-03", "--cikti", str(kosu / "ajan3.json")],
                capture_output=True, text=True,
            )
            self.assertEqual(a3.returncode, 0, msg=a3.stderr)
            cikti = json.loads((kosu / "ajan3.json").read_text(encoding="utf-8"))
            self.assertTrue(cikti["bagimsiz_dogrulama"]["yapildi"])
            self.assertEqual(cikti["bagimsiz_dogrulama"]["hesap_surumu"], "v2")
            self.assertEqual(cikti["bagimsiz_dogrulama"]["uyusmazlik_sayisi"], 0)

    def test_37_141_kapali_yol_rota_cizgisi_uzaklik_ve_rapor(self):
        """#141: Hadim-Alanya/Pozantı/bilinmeyen yol bağımsız uzaklık denetimi ve raporda gösterim."""
        import ajan2_risk
        cizgiler = json.loads((KOK_DIZIN / "tests" / "rota_cizgileri_ornek.json").read_text(encoding="utf-8"))
        ajan1 = {
            "mesaj_id": "MSG-G3-20261224-A1-141",
            "uretim_zamani": "2026-12-24T09:00:00Z",
            "kaynak_ajan": "Ajan_1_WebToplayici",
            "hedef_ajan": "Ajan_2_RiskAnaliz",
            "durum": "onay",
            "veri": {
                "mgm_uyarilari": [],
                "kgm_yol_durumu": [
                    {"guzergah": "Hadim-Alanya yolu", "durum": "kapali", "neden": "kar_ve_tipi",
                     "kaynak_url": "https://www.kgm.gov.tr/bulten", "erisim_tarihi": "2026-12-24"},
                    {"guzergah": "Pozantı-Adana Otoyolu", "durum": "kapali", "neden": "heyelan",
                     "kaynak_url": "https://www.kgm.gov.tr/bulten", "erisim_tarihi": "2026-12-24"},
                    {"guzergah": "Bilinmeyen Yayla Yolu", "durum": "kapali", "neden": "kar_ve_tipi",
                     "kaynak_url": "https://www.kgm.gov.tr/bulten", "erisim_tarihi": "2026-12-24"},
                ],
                "akaryakit_fiyatlari": [
                    {"il": il, "urun": "motorin", "fiyat_tl": 90.0, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"}
                    for il in ("Istanbul", "Ankara", "Izmir", "Antalya", "Adana", "Trabzon")
                ],
                "guzergah_sureleri": [
                    {"cikis": c, "varis": v, "mesafe_km": 500, "surus_dk": 360, "rota_cizgisi": cizgiler[f"{c}>{v}"]["rota_cizgisi"],
                     "kaynak_url": "https://valhalla1.openstreetmap.de/route", "erisim_tarihi": "2026-12-24"}
                    for c, v in (("Izmir", "Antalya"), ("Trabzon", "Antalya"), ("Ankara", "Adana"), ("Istanbul", "Izmir"))
                ],
                "hava_tahmini": [
                    {"il": il, "tarih": gun, "yagis_mm": 0.0, "kar_cm": 5.0 if il == "Adana" else 0.0,
                     "ruzgar_hamle_kmh": 20.0, "en_dusuk_sicaklik_c": 5.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"}
                    for il in ("Istanbul", "Ankara", "Izmir", "Antalya", "Adana", "Trabzon")
                    for gun in ("2026-12-24", "2026-12-25")
                ],
            },
        }
        sevkiyatlar = [
            {"sevkiyat_id": "SVK-R-0001", "tarih": "2026-12-24", "cikis_sehri": "Izmir", "varis_sehri": "Antalya",
             "tasima_modu": "kara", "agirlik_kg": "3000", "mesafe_km": "460", "ucret_tl": "12000.00",
             "teslim_suresi_saat": "7.0", "durum": "zamaninda"},
            {"sevkiyat_id": "SVK-R-0002", "tarih": "2026-12-24", "cikis_sehri": "Trabzon", "varis_sehri": "Antalya",
             "tasima_modu": "kara", "agirlik_kg": "3000", "mesafe_km": "1200", "ucret_tl": "24000.00",
             "teslim_suresi_saat": "18.0", "durum": "zamaninda"},
            {"sevkiyat_id": "SVK-R-0003", "tarih": "2026-12-24", "cikis_sehri": "Ankara", "varis_sehri": "Adana",
             "tasima_modu": "kara", "agirlik_kg": "3000", "mesafe_km": "490", "ucret_tl": "14000.00",
             "teslim_suresi_saat": "7.5", "durum": "zamaninda"},
            {"sevkiyat_id": "SVK-R-0004", "tarih": "2026-12-24", "cikis_sehri": "Istanbul", "varis_sehri": "Izmir",
             "tasima_modu": "kara", "agirlik_kg": "3000", "mesafe_km": "480", "ucret_tl": "13000.00",
             "teslim_suresi_saat": "7.5", "durum": "zamaninda"},
        ]
        analiz = ajan2_risk.isle_risk_analizi(ajan1, sevkiyatlar, hesap_surumu="v2", analiz_gunu=date(2026, 12, 24))
        paket = {
            "mesaj_id": "MSG-G3-20261224-A2-141", "uretim_zamani": "2026-12-24T09:30:00Z",
            "kaynak_ajan": "Ajan_2_RiskAnaliz", "hedef_ajan": "Ajan_3_Denetim",
            "referans_mesaj_id": ajan1["mesaj_id"], "durum": "onay",
            "kaynaklar": ajan2_risk._benzersiz_kaynaklar_cikar(ajan1),
            "ozet": analiz["ozet"], "yuksek_riskli_sevkiyatlar": analiz["yuksek_riskli_sevkiyatlar"],
        }
        # Bağımsız denetim geçmeli: yalnız Ankara -> Adana (Pozantı) yüksek riskli
        sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(paket, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24))
        self.assertEqual(sonuc["uyusmazlik_sayisi"], 0)
        self.assertEqual([s["sevkiyat_id"] for s in paket["yuksek_riskli_sevkiyatlar"]], ["SVK-R-0003"])
        # Raporda "bu yolun etkisi hesaplanamadı" satırı yer almalı
        denetim = ajan3_denetim.denetle_ve_suz(paket)
        teslim = ajan3_denetim.teslim_paketi_olustur(paket, denetim, [], zaman_damgasi="2026-12-24T10:00:00Z", bagimsiz_dogrulama=sonuc)
        md = ajan3_denetim.denetim_raporu_markdown_olustur(teslim)
        self.assertIn("Bilinmeyen Yayla Yolu", md)
        self.assertIn("bu yolun etkisi hesaplanamadı", md)
        # Yanlış ceza eklenmiş paket (eski şehir listesi hatası gibi) -> red
        bozuk = copy.deepcopy(paket)
        bozuk["yuksek_riskli_sevkiyatlar"][0]["risk_puani"] -= 35
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(bozuk, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24))
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

    def test_38_143_feribot_kara_bagimsiz_denetim_ve_ters_oneri_red(self):
        """#143: Feribot/kara iki toplam ve öneri bağımsız doğrulanır; ters öneri reddedilir; mesaja sızmaz."""
        import ajan2_risk
        rotalar = json.loads((KOK_DIZIN / "tests" / "feribot_rotalari_ornek.json").read_text(encoding="utf-8"))
        araclar = [
            {"arac_tipi": "kamyon", "bos_agirlik_kg": 8000.0, "kapasite_kg": 10000.0,
             "bos_tuketim_l100km": 20.0, "dolu_tuketim_l100km": 28.0, "aks_sayisi": 2},
        ]
        ucret_csv = (
            "gecis,arac_sinifi,aks_sayisi,ucret_tl,gecerlilik_tarihi,kaynak_url\n"
            "osmangazi_koprusu,2. sınıf,2,1870,2026-07-01,https://example.org/kgm\n"
            "altinova_cikisi,2. sınıf,2,105,2026-07-01,https://example.org/kgm\n"
            "eskihisar_topcular,Kamyon 2 Aks,2,1610,2026-07-01,https://example.org/ido\n"
        )
        with tempfile.TemporaryDirectory() as d:
            uyol = Path(d) / "gecis_ucretleri.csv"
            uyol.write_text(ucret_csv, encoding="utf-8")
            ucretler = ajan3_denetim._denetim_gecis_ucretleri_oku(uyol)

        ajan1 = {
            "mesaj_id": "MSG-G3-20261224-A1-143",
            "uretim_zamani": "2026-12-24T09:00:00Z",
            "kaynak_ajan": "Ajan_1_WebToplayici",
            "hedef_ajan": "Ajan_2_RiskAnaliz",
            "durum": "onay",
            "veri": {
                "mgm_uyarilari": [],
                "kgm_yol_durumu": [],
                "akaryakit_fiyatlari": [
                    {"il": il, "urun": "motorin", "fiyat_tl": 89.20, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"}
                    for il in ("Istanbul", "Bursa", "Antalya")
                ],
                "guzergah_sureleri": rotalar["kara"],
                "feribot_guzergahlari": rotalar["feribot"],
                "hava_tahmini": [
                    {"il": il, "tarih": gun, "yagis_mm": 0.0, "kar_cm": 16.0 if il in ("Bursa", "Antalya") else 0.0,
                     "ruzgar_hamle_kmh": 20.0, "en_dusuk_sicaklik_c": -2.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"}
                    for il in ("Istanbul", "Bursa", "Antalya")
                    for gun in ("2026-12-24", "2026-12-25")
                ],
            },
        }
        sevkiyatlar = [
            {"sevkiyat_id": "SVK-F-0001", "tarih": "2026-12-24", "cikis_sehri": "Istanbul", "varis_sehri": "Bursa",
             "tasima_modu": "kara", "agirlik_kg": "8000", "mesafe_km": "227", "ucret_tl": "15000.00",
             "teslim_suresi_saat": "4.0", "durum": "zamaninda", "arac_tipi": "kamyon"},
            {"sevkiyat_id": "SVK-F-0002", "tarih": "2026-12-24", "cikis_sehri": "Istanbul", "varis_sehri": "Antalya",
             "tasima_modu": "kara", "agirlik_kg": "8000", "mesafe_km": "778", "ucret_tl": "25000.00",
             "teslim_suresi_saat": "12.0", "durum": "zamaninda", "arac_tipi": "kamyon"},
        ]
        analiz = ajan2_risk.isle_risk_analizi(
            ajan1, sevkiyatlar, hesap_surumu="v2", analiz_gunu=date(2026, 12, 24),
            araclar=araclar, gecis_ucretleri=ucretler,
        )
        paket = {
            "mesaj_id": "MSG-G3-20261224-A2-143", "uretim_zamani": "2026-12-24T09:30:00Z",
            "kaynak_ajan": "Ajan_2_RiskAnaliz", "hedef_ajan": "Ajan_3_Denetim",
            "referans_mesaj_id": ajan1["mesaj_id"], "durum": "onay",
            "kaynaklar": ajan2_risk._benzersiz_kaynaklar_cikar(ajan1),
            "ozet": analiz["ozet"], "yuksek_riskli_sevkiyatlar": analiz["yuksek_riskli_sevkiyatlar"],
        }
        # Doğru paket geçmeli (Bursa -> feribot + feribot_gecis_dk, Antalya -> kara)
        sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(
            paket, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
            araclar=araclar, gecis_ucretleri=ucretler,
        )
        self.assertEqual(sonuc["uyusmazlik_sayisi"], 0)
        bursa = next(s for s in paket["yuksek_riskli_sevkiyatlar"] if s["sevkiyat_id"] == "SVK-F-0001")
        self.assertEqual(bursa["gecis_karsilastirma"]["oneri"], "feribot")
        self.assertEqual(bursa["sure_dokumu"]["feribot_gecis_dk"], 34)

        # Şirket içi feribot/köprü bilgisi müşteri mesajına sızmamalı
        mesaj_metni = ajan3_denetim.musteri_mesaji_hazirla(bursa)["musteri_mesaji_metni"].lower()
        self.assertNotIn("feribot", mesaj_metni)
        self.assertNotIn("köprü", mesaj_metni)
        self.assertNotIn("kâr farkı", mesaj_metni)

        # Öneri bilerek ters çevrilirse -> Ajan 3 red vermeli
        bozuk_oneri = copy.deepcopy(paket)
        bozuk_oneri["yuksek_riskli_sevkiyatlar"][0]["gecis_karsilastirma"]["oneri"] = (
            "kara" if bozuk_oneri["yuksek_riskli_sevkiyatlar"][0]["gecis_karsilastirma"]["oneri"] == "feribot" else "feribot"
        )
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_oneri, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, gecis_ucretleri=ucretler,
            )
        self.assertEqual(ctx.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # Toplam tutar bilerek bozulursa -> Ajan 3 red vermeli
        bozuk_tutar = copy.deepcopy(paket)
        bozuk_tutar["yuksek_riskli_sevkiyatlar"][0]["gecis_karsilastirma"]["feribot"]["toplam_tl"] += 500.0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx2:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_tutar, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, gecis_ucretleri=ucretler,
            )
        self.assertEqual(ctx2.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # PR #150 inceleme notu 1: gecis_karsilastirma tamamen silinirse -> red
        eksik_gecis = copy.deepcopy(paket)
        del eksik_gecis["yuksek_riskli_sevkiyatlar"][0]["gecis_karsilastirma"]
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx3:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                eksik_gecis, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, gecis_ucretleri=ucretler,
            )
        self.assertEqual(ctx3.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # PR #150 inceleme notu 2: yalnız gecis_ucreti_tl veya yakit_tl bozulursa -> red
        bozuk_ucret = copy.deepcopy(paket)
        bozuk_ucret["yuksek_riskli_sevkiyatlar"][0]["gecis_karsilastirma"]["feribot"]["gecis_ucreti_tl"] += 100.0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as ctx4:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_ucret, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, gecis_ucretleri=ucretler,
            )
        self.assertEqual(ctx4.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

    def test_39_168_alternatif_guzergah_bagimsiz_denetim_ve_musteri_mesaji(self):
        """#168: Alternatif rota >5 km uzaklık, ek süre/dinlenme, yakıt mesafesi ve yeni varış saati bağımsız doğrulanır."""
        araclar = [
            {"arac_tipi": "kamyon", "bos_agirlik_kg": 8000.0, "kapasite_kg": 10000.0,
             "bos_tuketim_l100km": 20.0, "dolu_tuketim_l100km": 28.0, "aks_sayisi": 2},
        ]
        yol_konumlari = [
            {"yol": "A", "anahtarlar": [frozenset({"kapaligecit"})], "noktalar": [(39.0, 30.5)]},
            {"yol": "B", "anahtarlar": [frozenset({"ikincigecit"})], "noktalar": [(39.5, 30.5)]},
        ]
        normal_rota = {
            "cikis": "Ankara", "varis": "Adana", "mesafe_km": 490.0, "surus_dk": 420,
            "rota_cizgisi": [[39.0, 30.0], [39.0, 31.0]],
            "kaynak_url": "https://valhalla1.openstreetmap.de/route", "erisim_tarihi": "2026-12-24",
        }
        alt_uygun = {
            "cikis": "Ankara", "varis": "Adana", "mesafe_km": 560.0, "surus_dk": 480,
            "rota_cizgisi": [[39.5, 30.0], [39.5, 31.0]],
            "kaynak_url": "https://valhalla1.openstreetmap.de/route", "erisim_tarihi": "2026-12-24",
        }
        ajan1 = {
            "mesaj_id": "MSG-G3-20261224-A1-168",
            "uretim_zamani": "2026-12-24T09:00:00Z",
            "kaynak_ajan": "Ajan_1_WebToplayici",
            "hedef_ajan": "Ajan_2_RiskAnaliz",
            "durum": "onay",
            "veri": {
                "mgm_uyarilari": [{"il": "Adana", "seviye": "turuncu", "tur": "firtina_bugun",
                                   "kaynak_url": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1",
                                   "erisim_tarihi": "2026-12-24"}],
                "kgm_yol_durumu": [{"guzergah": "KAPALIGECIT", "durum": "kapali",
                                    "kaynak_url": "https://yol.kgm.gov.tr/KGMBL/Root/KGMBL.aspx",
                                    "erisim_tarihi": "2026-12-24"}],
                "akaryakit_fiyatlari": [
                    {"il": "Ankara", "urun": "motorin", "fiyat_tl": 92.0, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                    {"il": "Adana", "urun": "motorin", "fiyat_tl": 90.0, "birim": "TL/LT",
                     "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari", "erisim_tarihi": "2026-12-24"},
                ],
                "guzergah_sureleri": [normal_rota],
                "alternatif_guzergahlar": [alt_uygun],
                "hava_tahmini": [
                    {"il": il, "tarih": gun, "yagis_mm": 0.0, "kar_cm": 0.0,
                     "ruzgar_hamle_kmh": 15.0, "en_dusuk_sicaklik_c": 10.0,
                     "kaynak_url": "https://api.open-meteo.com/v1/forecast", "erisim_tarihi": "2026-12-24"}
                    for il in ("Ankara", "Adana") for gun in ("2026-12-24", "2026-12-25")
                ],
            },
        }
        sevkiyatlar = [
            {"sevkiyat_id": "SVK-ALT-0001", "tarih": "2026-12-24", "cikis_sehri": "Ankara", "varis_sehri": "Adana",
             "tasima_modu": "kara", "agirlik_kg": "5000", "mesafe_km": "490", "ucret_tl": "10000.00",
             "teslim_suresi_saat": "7.0", "durum": "zamaninda", "arac_tipi": "kamyon"},
        ]

        # Bağımsız hesap: turuncu MGM (+50) + kapalı yol (+35) + pahalı yakıt (+5) = 90 puan;
        # alternatif 480 dk - normal 420 dk = +60 dk (+1.0 saat); yakıt mesafesi 560 km.
        hesap, ozet = ajan3_denetim.bagimsiz_risk_hesapla(
            ajan1, sevkiyatlar, hesap_surumu="v2", analiz_gunu=date(2026, 12, 24),
            araclar=araclar, yol_konumlari=yol_konumlari,
        )
        r = hesap["SVK-ALT-0001"]
        self.assertEqual(r["risk_puani"], 90)
        self.assertEqual(r["ek_gecikme_saat"], 1.0)
        self.assertEqual(r["sure_dokumu"]["gecikme_dk"], 60)
        self.assertEqual(r["sure_dokumu"]["tahmini_varis"], "2026-12-24T20:45")
        self.assertEqual(r["yakit"]["tuketim"]["mesafe_km"], 560.0)
        self.assertEqual(r["alternatif_guzergah"]["durum"], "kullanildi")
        self.assertEqual(r["alternatif_guzergah"]["ek_mesafe_km"], 70.0)
        self.assertEqual(r["alternatif_guzergah"]["ek_sure_dk"], 60)

        # Uyumlu Ajan 2 paketi onaylanmalı
        ajan2_paket = {
            "mesaj_id": "MSG-G3-20261224-A2-168", "uretim_zamani": "2026-12-24T09:30:00Z",
            "kaynak_ajan": "Ajan_2_RiskAnaliz", "hedef_ajan": "Ajan_3_Denetim",
            "referans_mesaj_id": ajan1["mesaj_id"], "durum": "onay",
            "kaynaklar": [
                {"kaynak": "KGM", "kaynak_url": "https://yol.kgm.gov.tr/KGMBL/Root/KGMBL.aspx", "erisim_tarihi": "2026-12-24"},
            ],
            "ozet": ozet,
            "yuksek_riskli_sevkiyatlar": [{
                "sevkiyat_id": "SVK-ALT-0001", "tarih": "2026-12-24", "rota": "Ankara -> Adana",
                "tasima_modu": "kara", "durum": "zamaninda",
                "baz_ucret_tl": "10000.00", "yakit_etkili_ucret_tl": f"{r['yakit_etkili_ucret_tl']:.2f}",
                "risk_puani": r["risk_puani"], "risk_seviyesi": "kritik",
                "ek_gecikme_saat": r["ek_gecikme_saat"],
                "tahmini_teslim_suresi_saat": f"{r['tahmini_teslim_suresi_saat']:.1f}",
                "sure_dokumu": r["sure_dokumu"], "hava": r["hava"], "yakit": r["yakit"],
                "alternatif_guzergah": {**r["alternatif_guzergah"], "kaynak_url": alt_uygun["kaynak_url"], "erisim_tarihi": "2026-12-24"},
                "risk_nedenleri": ["kgm_kapali_KAPALIGECIT", "mgm_turuncu_Adana", "yuksek_akaryakit_maliyeti"],
                "dayanak_kaynaklar": [
                    {"kaynak": "KGM", "detay": "KAPALIGECIT kapali",
                     "kaynak_url": "https://yol.kgm.gov.tr/KGMBL/Root/KGMBL.aspx", "erisim_tarihi": "2026-12-24"},
                ],
            }],
        }
        sonuc = ajan3_denetim.bagimsiz_yeniden_denetle(
            ajan2_paket, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
            araclar=araclar, yol_konumlari=yol_konumlari,
        )
        self.assertEqual(sonuc["uyusmazlik_sayisi"], 0)

        # Müşteri mesajında yeni tahmini varış saati ve alternatif güzergâh bilgisi yer almalı (iç maliyet sızmamalı)
        mesaj = ajan3_denetim.musteri_mesaji_hazirla(ajan2_paket["yuksek_riskli_sevkiyatlar"][0])["musteri_mesaji_metni"]
        self.assertIn("alternatif güzergâh", mesaj)
        self.assertIn("yeni tahmini varış: 2026-12-24T20:45", mesaj)
        self.assertNotIn("motorin", mesaj.lower())

        # Hata 1: Ajan 2 sabit 12 saat bırakıp alternatif_guzergah'ı silerse -> red
        bozuk_sil = copy.deepcopy(ajan2_paket)
        del bozuk_sil["yuksek_riskli_sevkiyatlar"][0]["alternatif_guzergah"]
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as c1:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_sil, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, yol_konumlari=yol_konumlari,
            )
        self.assertEqual(c1.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # Hata 2: Yakıt hâlâ eski 490 km ile hesaplanmışsa -> red
        bozuk_yakit = copy.deepcopy(ajan2_paket)
        bozuk_yakit["yuksek_riskli_sevkiyatlar"][0]["yakit"]["tuketim"]["mesafe_km"] = 490.0
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as c2:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_yakit, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, yol_konumlari=yol_konumlari,
            )
        self.assertEqual(c2.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # Hata 3: Alternatif kapalı yola <=5 km yakından geçiyorsa Ajan 2 "kullanildi" diyemez -> red
        ajan1_yakin = copy.deepcopy(ajan1)
        ajan1_yakin["veri"]["alternatif_guzergahlar"][0]["rota_cizgisi"] = [[39.01, 30.0], [39.01, 31.0]]
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as c3:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                ajan2_paket, ajan1_yakin, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, yol_konumlari=yol_konumlari,
            )
        self.assertEqual(c3.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # Hata 4: 9 saati aşan alternatifte 11 saat günlük dinlenme de eklenmeli (560 - 420 + 660 = 800 dk)
        ajan1_uzun = copy.deepcopy(ajan1)
        ajan1_uzun["veri"]["alternatif_guzergahlar"][0]["surus_dk"] = 560
        hesap_uzun, _ = ajan3_denetim.bagimsiz_risk_hesapla(
            ajan1_uzun, sevkiyatlar, hesap_surumu="v2", analiz_gunu=date(2026, 12, 24),
            araclar=araclar, yol_konumlari=yol_konumlari,
        )
        self.assertEqual(hesap_uzun["SVK-ALT-0001"]["sure_dokumu"]["gecikme_dk"], 560 - 420 + 660)

        # PR #170 inceleme notu: mesafe_km / ek_mesafe_km / surus_dk / ek_sure_dk silinirse -> red
        for silinecek in ("mesafe_km", "ek_mesafe_km", "surus_dk", "ek_sure_dk"):
            with self.subTest(silinecek=silinecek):
                eksik_alan = copy.deepcopy(ajan2_paket)
                del eksik_alan["yuksek_riskli_sevkiyatlar"][0]["alternatif_guzergah"][silinecek]
                with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as c_eksik:
                    ajan3_denetim.bagimsiz_yeniden_denetle(
                        eksik_alan, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                        araclar=araclar, yol_konumlari=yol_konumlari,
                    )
                self.assertEqual(c_eksik.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")

        # PR #170 inceleme notu: kapali_yollar silinirse veya değiştirilirse -> red
        bozuk_kapali = copy.deepcopy(ajan2_paket)
        bozuk_kapali["yuksek_riskli_sevkiyatlar"][0]["alternatif_guzergah"]["kapali_yollar"] = ["BASKA_YOL"]
        with self.assertRaises(ajan3_denetim.GeriGonderimHatasi) as c_kapali:
            ajan3_denetim.bagimsiz_yeniden_denetle(
                bozuk_kapali, ajan1, sevkiyatlar, analiz_gunu=date(2026, 12, 24),
                araclar=araclar, yol_konumlari=yol_konumlari,
            )
        self.assertEqual(c_kapali.exception.hata_kodu, "ERR_RECOMPUTE_MISMATCH")


if __name__ == "__main__":
    unittest.main()
