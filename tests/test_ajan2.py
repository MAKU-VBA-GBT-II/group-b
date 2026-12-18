"""
Görev 3: src/simulasyon.py ve src/ajan2_risk.py Birim ve Entegrasyon Testleri
Sorumlu: Aykut Çakıcı (@Aykuutt)
"""

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date

KOK_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK_DIZIN, "src"))

import ajan2_risk
import simulasyon


def _ornek_ajan1_paketi(uretim_zamani="2026-11-26T09:00:00Z", mgm=None, kgm=None, birim="TL/LT"):
    return {
        "mesaj_id": "MSG-G3-TEST-001",
        "uretim_zamani": uretim_zamani,
        "kaynak_ajan": "Ajan_1_WebToplayici",
        "hedef_ajan": "Ajan_2_RiskAnaliz",
        "veri": {
            "mgm_uyarilari": mgm if mgm is not None else [
                {
                    "il": "Trabzon",
                    "seviye": "turuncu",
                    "tur": "yogun_kar",
                    "kaynak_url": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1",
                    "erisim_tarihi": uretim_zamani[:10],
                }
            ],
            "kgm_yol_durumu": kgm if kgm is not None else [
                {
                    "guzergah": "Ilgar Geçidi",
                    "durum": "kapali",
                    "neden": "kar_ve_tipi",
                    "kaynak_url": "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx",
                    "erisim_tarihi": uretim_zamani[:10],
                },
                {
                    "guzergah": "Pozantı Kavşağı (Ankara-Niğde Otoyolu)",
                    "durum": "tek_serit",
                    "neden": "ust_yapi_calismasi",
                    "kaynak_url": "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx",
                    "erisim_tarihi": uretim_zamani[:10],
                },
            ],
            "akaryakit_fiyatlari": [
                {
                    "il": "Trabzon",
                    "urun": "motorin",
                    "fiyat_tl": 86.50,
                    "birim": birim,
                    "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari",
                    "erisim_tarihi": uretim_zamani[:10],
                },
                {
                    "il": "Istanbul",
                    "urun": "motorin",
                    "fiyat_tl": 84.60,
                    "birim": birim,
                    "kaynak_url": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari",
                    "erisim_tarihi": uretim_zamani[:10],
                },
            ],
        },
    }


class SimulasyonG3Testleri(unittest.TestCase):
    def test_varsayilan_8_sehir_ve_tekrarlanabilirlik(self):
        v1 = simulasyon.simule_et(
            tohum=42, gun_sayisi=7, gunluk_sevkiyat=20, baslangic_tarihi_str="2026-11-20"
        )
        v2 = simulasyon.simule_et(
            tohum=42, gun_sayisi=7, gunluk_sevkiyat=20, baslangic_tarihi_str="2026-11-20"
        )
        self.assertEqual(v1, v2)
        self.assertEqual(len(v1), 140)
        simulasyon.dogrula(v1)
        sehirler = {r[2] for r in v1} | {r[3] for r in v1}
        self.assertEqual(sehirler, set(simulasyon.VARSAYILAN_SEHIRLER))

    def test_cli_dinamik_sehir_ve_agirlik_araligi(self):
        with tempfile.TemporaryDirectory() as tmp:
            cikti = os.path.join(tmp, "ozel.csv")
            sonuc = subprocess.run(
                [
                    sys.executable,
                    os.path.join(KOK_DIZIN, "src", "simulasyon.py"),
                    "--tohum", "7",
                    "--gun-sayisi", "3",
                    "--gunluk-sevkiyat", "5",
                    "--sehirler", "Istanbul,Ankara,Trabzon",
                    "--baslangic-tarihi", "2027-01-05",
                    "--fiyat-carpani", "1.15",
                    "--min-agirlik", "500",
                    "--max-agirlik", "800",
                    "--cikti-dosyasi", cikti,
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("15 satir basariyla yazildi", sonuc.stdout)
            with open(cikti, "r", encoding="utf-8") as f:
                satirlar = list(csv.DictReader(f))
            self.assertEqual(len(satirlar), 15)
            for s in satirlar:
                self.assertIn(s["cikis_sehri"], {"Istanbul", "Ankara", "Trabzon"})
                self.assertIn(s["varis_sehri"], {"Istanbul", "Ankara", "Trabzon"})
                self.assertNotEqual(s["cikis_sehri"], s["varis_sehri"])
                self.assertTrue(500 <= int(s["agirlik_kg"]) <= 800)
                self.assertNotIn(",", s["ucret_tl"])

    def test_gecersiz_parametre_hatalari(self):
        with self.assertRaises(ValueError):
            simulasyon.simule_et(fiyat_carpani=0)
        with self.assertRaises(ValueError):
            simulasyon.simule_et(min_agirlik=500, max_agirlik=100)
        with self.assertRaises(ValueError):
            simulasyon.simule_et(sehirler=["Istanbul", "Istanbul"])


class Ajan2RiskTestleri(unittest.TestCase):
    def setUp(self):
        self.csv_yolu = os.path.join(KOK_DIZIN, "data", "lojistik_sevkiyat_g3_ornek.csv")

    def test_bayat_veri_geri_gonderilir(self):
        with tempfile.TemporaryDirectory() as tmp:
            ajan1_yolu = os.path.join(tmp, "bayat.json")
            with open(ajan1_yolu, "w", encoding="utf-8") as f:
                json.dump(_ornek_ajan1_paketi(uretim_zamani="2026-11-10T09:00:00Z"), f)
            with self.assertRaises(ajan2_risk.GeriGonderimHatasi) as ctx:
                ajan2_risk.al_ve_dogrula(
                    ajan1_yolu, self.csv_yolu, referans_tarih=date(2026, 11, 26), max_yas_gun=3
                )
            self.assertIn("bayat", str(ctx.exception).lower())

    def test_red_zarfi_ajan1_mesaj_idsini_tasir(self):
        with tempfile.TemporaryDirectory() as tmp:
            ajan1_yolu = os.path.join(tmp, "bayat.json")
            with open(ajan1_yolu, "w", encoding="utf-8") as f:
                json.dump(_ornek_ajan1_paketi(uretim_zamani="2026-11-10T09:00:00Z"), f)
            with self.assertRaises(ajan2_risk.GeriGonderimHatasi) as ctx:
                ajan2_risk.al_ve_dogrula(
                    ajan1_yolu, self.csv_yolu, referans_tarih=date(2026, 11, 26), max_yas_gun=3
                )
            zarf = ctx.exception.red_zarfi_olustur()
            self.assertEqual(zarf["referans_mesaj_id"], "MSG-G3-TEST-001")
            self.assertEqual(zarf["durum"], "red")
            self.assertEqual(zarf["hata_kodu"], "ERR_STALE_DATA")

    def test_okunamayan_json_red_zarfi_bilinmiyor(self):
        with tempfile.TemporaryDirectory() as tmp:
            ajan1_yolu = os.path.join(tmp, "bozuk.json")
            with open(ajan1_yolu, "w", encoding="utf-8") as f:
                f.write("{bozuk")
            with self.assertRaises(ajan2_risk.GeriGonderimHatasi) as ctx:
                ajan2_risk.al_ve_dogrula(ajan1_yolu, self.csv_yolu)
            self.assertEqual(ctx.exception.red_zarfi_olustur()["referans_mesaj_id"], "BILINMIYOR")

    def test_uyumsuz_birim_geri_gonderilir(self):
        with tempfile.TemporaryDirectory() as tmp:
            ajan1_yolu = os.path.join(tmp, "birim.json")
            with open(ajan1_yolu, "w", encoding="utf-8") as f:
                json.dump(_ornek_ajan1_paketi(birim="USD/GAL"), f)
            with self.assertRaises(ajan2_risk.GeriGonderimHatasi) as ctx:
                ajan2_risk.al_ve_dogrula(
                    ajan1_yolu, self.csv_yolu, referans_tarih=date(2026, 11, 26)
                )
            self.assertIn("uyumsuz birim", str(ctx.exception).lower())

    def test_mgm_kgm_risk_puanlama_ve_teslim_paketi(self):
        with tempfile.TemporaryDirectory() as tmp:
            ajan1_yolu = os.path.join(tmp, "ajan1.json")
            cikti_json = os.path.join(tmp, "ajan2.json")
            cikti_csv = os.path.join(tmp, "ajan2.csv")
            with open(ajan1_yolu, "w", encoding="utf-8") as f:
                json.dump(_ornek_ajan1_paketi(), f)

            ajan1_veri, sevkiyatlar = ajan2_risk.al_ve_dogrula(
                ajan1_yolu, self.csv_yolu, referans_tarih=date(2026, 11, 26)
            )
            analiz = ajan2_risk.isle_risk_analizi(ajan1_veri, sevkiyatlar)
            paket = ajan2_risk.teslim_paketi_hazirla(
                analiz, ajan1_veri, cikti_json, cikti_csv, uretim_zamani="2026-11-26T10:00:00Z"
            )

            self.assertEqual(paket["hedef_ajan"], "Ajan_3_Denetim")
            self.assertEqual(paket["durum"], "onay")
            self.assertGreater(paket["ozet"]["yuksek_ve_kritik_risk_sayisi"], 0)

            # İptal sevkiyatlarda teslim süresi kesinlikle boş kalmalı
            iptaller = [r for r in analiz["sevkiyat_riskleri"] if r["durum"] == "iptal"]
            self.assertGreater(len(iptaller), 0)
            for r in iptaller:
                self.assertEqual(r["tahmini_teslim_suresi_saat"], "")

            # Trabzon karayolu sevkiyatlarında MGM turuncu (+50) + KGM kapali (+35, +12 saat) yansımalı
            trabzon_kara = [
                r for r in analiz["sevkiyat_riskleri"]
                if r["durum"] != "iptal" and r["tasima_modu"] == "kara" and "Trabzon" in r["rota"]
            ]
            self.assertGreater(len(trabzon_kara), 0)
            for r in trabzon_kara:
                self.assertGreaterEqual(r["risk_puani"], 85)
                self.assertGreaterEqual(r["ek_gecikme_saat"], 12.0)
                self.assertTrue(len(r["dayanak_kaynaklar"]) >= 2)


def _sevkiyat(cikis, varis, mod="kara", durum="zamaninda"):
    return {
        "sevkiyat_id": "SVK-G3-9001",
        "tarih": "2026-12-02",
        "cikis_sehri": cikis,
        "varis_sehri": varis,
        "tasima_modu": mod,
        "agirlik_kg": "1000",
        "mesafe_km": "500",
        "ucret_tl": "1000.00",
        "teslim_suresi_saat": "10.0",
        "durum": durum,
    }


def _mgm(il, seviye, gun):
    return {
        "il": il,
        "seviye": seviye,
        "tur": f"renk_{seviye}_{gun}",
        "kaynak_url": f"https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun={1 if gun == 'bugun' else 2}",
        "erisim_tarihi": "2026-12-02",
    }


def _kgm(guzergah, durum="kapali"):
    return {
        "guzergah": guzergah,
        "durum": durum,
        "kaynak_url": "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx",
        "erisim_tarihi": "2026-12-02",
    }


class Ajan2CekirdekAkisiTestleri(unittest.TestCase):
    """İnşa Haftası 2 (#87): runs/<oturum-id>/ yolları, red zarfı ve --red-json akışı."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.oturum = os.path.join(self.tmp.name, "runs", "oturum-1")
        os.makedirs(self.oturum)
        self.ajan1 = os.path.join(self.oturum, "ajan1.json")
        with open(self.ajan1, "w", encoding="utf-8") as f:
            json.dump(_ornek_ajan1_paketi(), f)
        self.csv_yolu = os.path.join(KOK_DIZIN, "data", "lojistik_sevkiyat_g3_ornek.csv")
        self.cikti = os.path.join(self.oturum, "ajan2.json")

    def tearDown(self):
        self.tmp.cleanup()

    def _calistir(self, **ek):
        return ajan2_risk.calistir(
            self.ajan1, self.csv_yolu, self.cikti, referans_tarih=date(2026, 11, 26), **ek
        )

    def _red_yaz(self, sorunlu_alanlar, hedef="Ajan_2_RiskAnaliz"):
        yol = os.path.join(self.oturum, "ajan3_red.json")
        with open(yol, "w", encoding="utf-8") as f:
            json.dump({
                "mesaj_id": "MSG-G3-20261126-RED-003",
                "uretim_zamani": "2026-11-26T11:00:00Z",
                "kaynak_ajan": "Ajan_3_Denetim",
                "hedef_ajan": hedef,
                "referans_mesaj_id": "MSG-G3-20261126-A2-001",
                "durum": "red",
                "gerekce": "Test gerekçesi",
                "sorunlu_alanlar": sorunlu_alanlar,
                "hata_kodu": "ERR_TEST",
            }, f)
        return yol

    def test_cikti_klasorune_json_ve_csv_yazilir(self):
        kod, paket = self._calistir()
        self.assertEqual(kod, 0)
        self.assertTrue(os.path.exists(self.cikti))
        self.assertTrue(os.path.exists(os.path.join(self.oturum, "ajan2_risk.csv")))
        self.assertFalse(os.path.exists(os.path.join(self.oturum, "ajan2_red.json")))
        self.assertEqual(paket["durum"], "onay")

    def test_her_sayi_kaynak_ve_uretim_zamani_tasir(self):
        _, paket = self._calistir()
        self.assertEqual(paket["ozet"]["ajan1_mesaj_id"], "MSG-G3-TEST-001")
        self.assertEqual(paket["ozet"]["uretim_zamani"], paket["uretim_zamani"])
        for s in paket["yuksek_riskli_sevkiyatlar"]:
            self.assertEqual(s["ajan1_mesaj_id"], "MSG-G3-TEST-001")
            self.assertEqual(s["uretim_zamani"], paket["uretim_zamani"])
            self.assertTrue(s["dayanak_kaynaklar"])
        with open(os.path.join(self.oturum, "ajan2_risk.csv"), encoding="utf-8") as f:
            satirlar = list(csv.DictReader(f))
        self.assertTrue(all(r["ajan1_mesaj_id"] == "MSG-G3-TEST-001" and r["uretim_zamani"] for r in satirlar))

    def test_bayat_girdide_red_zarfi_cikti_klasorune_yazilir(self):
        with open(self.ajan1, "w", encoding="utf-8") as f:
            json.dump(_ornek_ajan1_paketi(uretim_zamani="2026-11-10T09:00:00Z"), f)
        kod, red = self._calistir()
        self.assertEqual(kod, 2)
        with open(os.path.join(self.oturum, "ajan2_red.json"), encoding="utf-8") as f:
            diskteki = json.load(f)
        self.assertEqual(diskteki, red)
        self.assertEqual(red["durum"], "red")
        self.assertEqual(red["hedef_ajan"], "Ajan_1_WebToplayici")
        self.assertEqual(red["referans_mesaj_id"], "MSG-G3-TEST-001")
        self.assertFalse(os.path.exists(self.cikti))

    def test_ajan3_reddiyle_yeniden_calisir_ve_yanit_verdigi_redi_yazar(self):
        red_yolu = self._red_yaz(["ozet.toplam_sevkiyat"])
        kod, paket = self._calistir(red_json=red_yolu)
        self.assertEqual(kod, 0)
        self.assertEqual(paket["durum"], "onay")
        self.assertEqual(paket["geri_gonderme"]["red_mesaj_id"], "MSG-G3-20261126-RED-003")
        self.assertEqual(paket["geri_gonderme"]["gerekce"], "Test gerekçesi")
        self.assertNotEqual(paket["mesaj_id"].split("-")[-1], "001")

    def test_ajan1_verisine_dayanan_ajan3_reddi_ajan1e_aktarilir(self):
        red_yolu = self._red_yaz(["yuksek_riskli_sevkiyatlar[0].dayanak_kaynaklar[0].kaynak_url"])
        kod, red = self._calistir(red_json=red_yolu)
        self.assertEqual(kod, 2)
        self.assertEqual(red["hedef_ajan"], "Ajan_1_WebToplayici")
        self.assertEqual(red["referans_mesaj_id"], "MSG-G3-TEST-001")
        self.assertIn("Test gerekçesi", red["gerekce"])
        self.assertIn("MSG-G3-20261126-RED-003", red["gerekce"])
        self.assertFalse(os.path.exists(self.cikti))

    def test_ajan2ye_hitap_etmeyen_red_reddedilir(self):
        red_yolu = self._red_yaz(["ozet"], hedef="Ajan_1_WebToplayici")
        with self.assertRaises(ValueError):
            self._calistir(red_json=red_yolu)


class Ajan2GirdiSecimiTestleri(unittest.TestCase):
    def test_en_guncel_gercek_ajan1_ciktisi_secilir(self):
        with tempfile.TemporaryDirectory() as tmp:
            for ad, zaman, durum in (
                ("ajan1_gercek_ciktisi.json", "2026-11-30T10:00:00Z", "onay"),
                ("ajan1_gercek_ciktisi_2aralik.json", "2026-12-02T18:37:00Z", "onay"),
                ("ajan1_gercek_ciktisi_red.json", "2026-12-03T10:00:00Z", "red"),
                ("ajan1_mesaj.json", "2026-11-26T09:00:00Z", "onay"),
            ):
                with open(os.path.join(tmp, ad), "w", encoding="utf-8") as f:
                    json.dump({"uretim_zamani": zaman, "durum": durum}, f)
            self.assertEqual(
                os.path.basename(ajan2_risk.varsayilan_ajan1_yolu(tmp)),
                "ajan1_gercek_ciktisi_2aralik.json",
            )

    def test_gercek_cikti_yoksa_ajan1_mesaj_kullanilir(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                ajan2_risk.varsayilan_ajan1_yolu(tmp), os.path.join(tmp, "ajan1_mesaj.json")
            )


class Ajan2CiftSaymaTestleri(unittest.TestCase):
    """İnşa Haftası 2: aynı ile/şehre bağlanan kayıtlar puanı şişirmemeli (#83 inceleme notu)."""

    def _analiz(self, mgm=None, kgm=None, sevkiyat=None):
        paket = _ornek_ajan1_paketi(uretim_zamani="2026-12-02T09:00:00Z", mgm=mgm or [], kgm=kgm or [])
        # Yakıt etkisini sıfırla: tüm iller baz fiyatta
        for y in paket["veri"]["akaryakit_fiyatlari"]:
            y["fiyat_tl"] = 85.0
        return ajan2_risk.isle_risk_analizi(paket, [sevkiyat])["sevkiyat_riskleri"][0]

    def test_mgm_bugun_ve_yarin_ayni_il_bir_kez_puanlanir(self):
        r = self._analiz(
            mgm=[_mgm("Bursa", "sari", "bugun"), _mgm("Bursa", "sari", "yarin")],
            sevkiyat=_sevkiyat("Bursa", "Ankara", mod="hava"),
        )
        self.assertEqual(r["risk_puani"], 25)
        self.assertEqual([n for n in r["risk_nedenleri"] if n.startswith("mgm_")], ["mgm_sari_Bursa"])
        mgm_dayanak = [d for d in r["dayanak_kaynaklar"] if d["kaynak"] == "MGM"]
        self.assertEqual(len(mgm_dayanak), 2)

    def test_mgm_ayni_ilde_en_yuksek_seviye_sayilir(self):
        r = self._analiz(
            mgm=[_mgm("Bursa", "sari", "bugun"), _mgm("Bursa", "turuncu", "yarin")],
            sevkiyat=_sevkiyat("Bursa", "Ankara", mod="hava"),
        )
        self.assertEqual(r["risk_puani"], 50)

    def test_mgm_cikis_ve_varis_illeri_ayri_sayilir(self):
        r = self._analiz(
            mgm=[_mgm("Bursa", "sari", "bugun"), _mgm("Ankara", "sari", "yarin")],
            sevkiyat=_sevkiyat("Bursa", "Ankara", mod="hava"),
        )
        self.assertEqual(r["risk_puani"], 50)

    def test_ayni_sehre_bagli_kgm_kapanislari_toplanmaz(self):
        r = self._analiz(
            kgm=[_kgm("Ovit Dağı Geçidi"), _kgm("Soğanlı Geçidi"), _kgm("Ilgar Geçidi", "tek_serit")],
            sevkiyat=_sevkiyat("Trabzon", "Bursa"),
        )
        self.assertEqual(r["risk_puani"], 35)
        self.assertEqual(r["ek_gecikme_saat"], 12.0)
        kgm_dayanak = [d for d in r["dayanak_kaynaklar"] if d["kaynak"] == "KGM"]
        self.assertEqual(len(kgm_dayanak), 3)

    def test_kgm_iki_uctaki_sehirler_ayri_sayilir(self):
        r = self._analiz(
            kgm=[_kgm("Ovit Dağı Geçidi"), _kgm("Pozantı Kavşağı", "tek_serit")],
            sevkiyat=_sevkiyat("Trabzon", "Adana"),
        )
        self.assertEqual(r["risk_puani"], 35 + 15)
        self.assertEqual(r["ek_gecikme_saat"], 16.0)

    def test_iki_ucu_etkileyen_tek_kgm_kaydi_bir_kez_sayilir(self):
        r = self._analiz(
            kgm=[_kgm("Pozantı Kavşağı (Ankara-Niğde Otoyolu)")],
            sevkiyat=_sevkiyat("Ankara", "Adana"),
        )
        self.assertEqual(r["risk_puani"], 35)
        self.assertEqual(r["ek_gecikme_saat"], 12.0)


class Ajan2KoridorHaritasiTestleri(unittest.TestCase):
    """7 Aralık KGM bülteni geçitleri ağdaki merkezlere bağlanmalı (#92 Sema inceleme notu)."""

    def test_guncel_gecitler_merkezlere_eslenir(self):
        beklenen = {
            "SEYDİŞEHİR-AKSEKİ (ALACABEL GEÇİDİ) (695-08)": {"Ankara", "Antalya"},
            "Hadim-Alanya (42-65)": {"Antalya"},
            "İNEGÖL-DOMANİÇ (595-05)": {"Bursa"},
            "Salmankaş Geçidi-Arpalı-Bayburt (69-75)": {"Trabzon"},
        }
        for guzergah, sehirler in beklenen.items():
            with self.subTest(guzergah=guzergah):
                self.assertEqual(ajan2_risk._kgm_etkilenen_sehirler(guzergah), sehirler)

    def test_ag_disindaki_gecit_eslenmez(self):
        self.assertEqual(ajan2_risk._kgm_etkilenen_sehirler("MUT-SERTAVUL GEÇİDİ (715-06)"), set())

    def test_artvin_gecitleri_trabzona_baglanmaz(self):
        # 9 Aralık koşusu (Ajan 3 notu): Bülbülan Geçidi Trabzon çıkışlı rotalarda değil.
        self.assertEqual(
            ajan2_risk._kgm_etkilenen_sehirler("Artvin-Ardanuç-Yalnızçam (Bülbülan Geçidi) (08-05)"), set()
        )

    def test_ic_not_dayanak_detayina_yazilmaz(self):
        # 9 Aralık koşusu (Ajan 3 notu): detay müşteri mesajına gider, iç not ayrı alanda taşınır.
        r = Ajan2CiftSaymaTestleri._analiz(
            self,
            kgm=[_kgm("Ovit Dağı Geçidi"), _kgm("Soğanlı Geçidi")],
            sevkiyat=_sevkiyat("Trabzon", "Bursa"),
        )
        kgm_dayanak = [d for d in r["dayanak_kaynaklar"] if d["kaynak"] == "KGM"]
        self.assertEqual(len(kgm_dayanak), 2)
        self.assertEqual(sorted(d["puana_eklendi"] for d in kgm_dayanak), [False, True])
        for d in kgm_dayanak:
            self.assertNotIn("puana eklenmedi", d["detay"])

    def test_alacabel_kapanisi_ankara_antalya_rotasini_bir_kez_etkiler(self):
        r = Ajan2CiftSaymaTestleri._analiz(
            self,
            kgm=[_kgm("SEYDİŞEHİR-AKSEKİ (ALACABEL GEÇİDİ) (695-08)")],
            sevkiyat=_sevkiyat("Ankara", "Antalya"),
        )
        self.assertEqual(r["risk_puani"], 35)
        self.assertEqual(r["ek_gecikme_saat"], 12.0)


class Ajan2TarihPenceresiTestleri(unittest.TestCase):
    """#117 / PR #126: sevkiyat tarihi risk puanına girer (Ajan 1 veri günü + ufuk)."""

    def _analiz(self, tarihler, ufuk_gun=3):
        ajan1 = _ornek_ajan1_paketi(
            uretim_zamani="2026-12-02T09:00:00Z",
            mgm=[_mgm("Trabzon", "turuncu", "bugun")],
            kgm=[_kgm("Ilgar Geçidi")],
        )
        sevkiyatlar = []
        for i, t in enumerate(tarihler, start=1):
            s = _sevkiyat("Ankara", "Trabzon")
            s["sevkiyat_id"] = f"SVK-G3-{9100 + i}"
            s["tarih"] = t
            sevkiyatlar.append(s)
        return ajan2_risk.isle_risk_analizi(ajan1, sevkiyatlar, ufuk_gun=ufuk_gun)

    def test_pencere_icinde_uyarilar_tam_etki_eder(self):
        r = self._analiz(["2026-12-02", "2026-12-04"])["sevkiyat_riskleri"]
        for x in r:
            self.assertEqual(x["tahmin_penceresi"], "ufuk_ici")
            self.assertEqual(x["risk_puani"], 85)  # MGM turuncu 50 + KGM kapalı 35
            self.assertEqual(x["ek_gecikme_saat"], 12.0)

    def test_ufuk_disi_ve_gecmis_tarihliler_uyari_almaz(self):
        sonuc = self._analiz(["2026-12-01", "2026-12-05", "2027-02-01"])
        pencere = {x["tarih"]: x for x in sonuc["sevkiyat_riskleri"]}
        self.assertEqual(pencere["2026-12-01"]["tahmin_penceresi"], "gecmis")
        self.assertIn("gecmis_tarihli_sevkiyat", pencere["2026-12-01"]["risk_nedenleri"])
        for t in ("2026-12-05", "2027-02-01"):
            self.assertEqual(pencere[t]["tahmin_penceresi"], "ufuk_disi")
            self.assertIn("tahmin_ufku_disinda", pencere[t]["risk_nedenleri"])
        for x in sonuc["sevkiyat_riskleri"]:
            self.assertEqual(x["risk_puani"], 0)
            self.assertEqual(x["ek_gecikme_saat"], 0.0)
            self.assertFalse([d for d in x["dayanak_kaynaklar"] if d["kaynak"] in ("MGM", "KGM")])
        self.assertEqual(
            sonuc["ozet"]["tarih_penceresi"],
            {"ufuk_gun": 3, "referans_tarih": "2026-12-02", "son_gecerli_tarih": "2026-12-04",
             "ufuk_ici": 0, "ufuk_disi": 2, "gecmis": 1},
        )

    def test_tarih_degisince_sonuc_degisir(self):
        bugun = self._analiz(["2026-12-03"])["ozet"]["ortalama_risk_puani"]
        iki_ay_sonra = self._analiz(["2027-02-03"])["ozet"]["ortalama_risk_puani"]
        self.assertGreater(bugun, iki_ay_sonra)

    def test_pencere_verilmezse_eski_davranis_korunur(self):
        sonuc = self._analiz(["2026-12-01", "2027-02-01"], ufuk_gun=None)
        self.assertNotIn("tarih_penceresi", sonuc["ozet"])
        self.assertTrue(all(x["risk_puani"] == 85 and "tahmin_penceresi" not in x for x in sonuc["sevkiyat_riskleri"]))

    def test_bos_mgm_bolumu_kontrol_edilmis_kaynak_olarak_listelenir(self):
        """MGM haritası yemyeşilse (0 uyarı) kaynak 'eksik' değil 'kontrol edildi' olarak geçmeli."""
        ajan1 = _ornek_ajan1_paketi(uretim_zamani="2026-12-02T09:00:00Z", mgm=[])
        kaynaklar = ajan2_risk._benzersiz_kaynaklar_cikar(ajan1)
        mgm = [k for k in kaynaklar if k["kaynak"] == "MGM"]
        self.assertEqual(len(mgm), 1)
        self.assertEqual(mgm[0]["kayit_sayisi"], 0)
        self.assertTrue(mgm[0]["kaynak_url"].startswith("https://www.mgm.gov.tr/"))
        self.assertEqual(mgm[0]["erisim_tarihi"], "2026-12-02")

    def test_gecersiz_ufuk_reddedilir(self):
        with self.assertRaises(ajan2_risk.GeriGonderimHatasi):
            self._analiz(["2026-12-02"], ufuk_gun=0)


if __name__ == "__main__":
    unittest.main()
