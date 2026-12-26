"""Issue #134: CSV içe aktarma — ayraç, Türkçe şehir adları ve tarih biçimleri."""

import http.client
import json
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

KOK_DIZIN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK_DIZIN / "web"))
sys.path.insert(0, str(KOK_DIZIN / "src"))

import csv_oku  # noqa: E402
import sunucu  # noqa: E402

SEHIRLER = ["Istanbul", "Ankara", "Izmir", "Bursa", "Antalya", "Adana", "Trabzon", "Gaziantep"]


class TestAyracVeBaslik(unittest.TestCase):
    def test_virgul_ve_noktali_virgul_ayraci_bulunur(self):
        self.assertEqual(csv_oku.ayrac_bul("tarih,cikis_sehri,varis_sehri\n2026-12-28,Ankara,Izmir"), ",")
        self.assertEqual(csv_oku.ayrac_bul("tarih;cikis_sehri;varis_sehri\n28.12.2026;Ankara;İzmir"), ";")
        self.assertEqual(csv_oku.ayrac_bul("\n\ntarih;agirlik_kg"), ";")

    def test_bom_ve_buyuk_harfli_basliklar_temizlenir(self):
        o = csv_oku.okuyucu_olustur("﻿Tarih; Cikis_Sehri ;varis_sehri\n28.12.2026;Ankara;Bursa\n")
        self.assertEqual(o.fieldnames, ["tarih", "cikis_sehri", "varis_sehri"])
        self.assertEqual(next(o)["cikis_sehri"], "Ankara")


class TestSehirVeTarih(unittest.TestCase):
    def test_turkce_sehir_adlari_ayni_sehir_sayilir(self):
        for yazilis in ("İstanbul", "istanbul", "ISTANBUL", "Istanbul", " İSTANBUL "):
            with self.subTest(yazilis=yazilis):
                self.assertEqual(csv_oku.sehir_duzelt(yazilis, SEHIRLER), "Istanbul")
        for yazilis in ("İzmir", "Izmir", "IZMIR", "izmir"):
            with self.subTest(yazilis=yazilis):
                self.assertEqual(csv_oku.sehir_duzelt(yazilis, SEHIRLER), "Izmir")
        self.assertEqual(csv_oku.sehir_duzelt("Gaziantep", SEHIRLER), "Gaziantep")

    def test_taninmayan_sehir_oldugu_gibi_kalir(self):
        self.assertEqual(csv_oku.sehir_duzelt("Konya", SEHIRLER), "Konya")
        self.assertEqual(csv_oku.sehir_duzelt("", SEHIRLER), "")

    def test_iki_tarih_bicimi_kabul_edilir(self):
        self.assertEqual(csv_oku.tarih_duzelt("2026-12-28"), "2026-12-28")
        self.assertEqual(csv_oku.tarih_duzelt("28.12.2026"), "2026-12-28")
        self.assertEqual(csv_oku.tarih_duzelt("5.1.2027"), "2027-01-05")
        self.assertEqual(csv_oku.tarih_duzelt("28/12/2026"), "2026-12-28")

    def test_gecersiz_tarih_oldugu_gibi_kalir(self):
        self.assertEqual(csv_oku.tarih_duzelt("31.02.2026"), "31.02.2026")
        self.assertEqual(csv_oku.tarih_duzelt("yarin"), "yarin")
        self.assertEqual(csv_oku.tarih_duzelt(""), "")


class TestExcelDosyasiSevkiyataDonusur(unittest.TestCase):
    EXCEL_CSV = (
        "﻿tarih;cikis_sehri;varis_sehri;tasima_modu;agirlik_kg\r\n"
        "28.12.2026;İstanbul;İzmir;kara;1500\r\n"
        "2026-12-29;ANKARA;Gaziantep;kara;2200\r\n"
    )

    def test_noktali_virgullu_excel_dosyasi_dogrulamadan_gecer(self):
        idler = set()
        sonuc = []
        for satir in csv_oku.okuyucu_olustur(self.EXCEL_CSV):
            s = sunucu.sevkiyat_dogrula(csv_oku.satir_duzelt(satir, sunucu.SEHIRLER), "TEST", idler)
            idler.add(s["sevkiyat_id"])
            sonuc.append(s)
        self.assertEqual([(s["tarih"], s["cikis_sehri"], s["varis_sehri"]) for s in sonuc],
                         [("2026-12-28", "Istanbul", "Izmir"), ("2026-12-29", "Ankara", "Gaziantep")])

    def test_hatali_tarih_mesaji_ne_yapilacagini_soyler(self):
        satir = {"tarih": "31.02.2026", "cikis_sehri": "Ankara", "varis_sehri": "Izmir", "tasima_modu": "kara", "agirlik_kg": "100"}
        with self.assertRaises(sunucu.IstekHatasi) as b:
            sunucu.sevkiyat_dogrula(csv_oku.satir_duzelt(satir, sunucu.SEHIRLER), "TEST", set())
        self.assertIn("GG.AA.YYYY", str(b.exception))


class TestIceAktarHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls._eski_veri = sunucu.VERI
        sunucu.VERI = Path(cls._tmp.name) / "panel_veri"
        cls.sunucu = ThreadingHTTPServer(("127.0.0.1", 0), sunucu.Isleyici)
        cls.port = cls.sunucu.server_address[1]
        threading.Thread(target=cls.sunucu.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.sunucu.shutdown()
        cls.sunucu.server_close()
        sunucu.VERI = cls._eski_veri
        cls._tmp.cleanup()

    def istek(self, yontem, yol, govde=None, cerez=None):
        b = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        basliklar = {"Content-Type": "application/json", "X-LIN": "1"}
        if cerez:
            basliklar["Cookie"] = cerez
        b.request(yontem, yol, body=json.dumps(govde) if govde is not None else None, headers=basliklar)
        y = b.getresponse()
        ham = y.read()
        cerez_basligi = y.getheader("Set-Cookie")
        b.close()
        return y.status, json.loads(ham), cerez_basligi

    def test_panel_noktali_virgullu_excel_dosyasini_ice_aktarir(self):
        _, _, cerez = self.istek("POST", "/api/kayit", {"sirket_adi": "Excel AS", "eposta": "excel@ornek.test", "sifre": "deneme1234"})
        oturum = cerez.split(";")[0]
        csv_metni = TestExcelDosyasiSevkiyataDonusur.EXCEL_CSV
        durum, s, _ = self.istek("POST", "/api/sevkiyatlar/ice-aktar", {"csv": csv_metni}, cerez=oturum)
        self.assertEqual((durum, s["eklenen"], s["atlanan"]), (201, 2, 0))
        _, liste, _ = self.istek("GET", "/api/sevkiyatlar", cerez=oturum)
        self.assertEqual({(x["cikis_sehri"], x["varis_sehri"]) for x in liste}, {("Istanbul", "Izmir"), ("Ankara", "Gaziantep")})

    def test_hatali_satirda_satir_numarasi_yazar(self):
        _, _, cerez = self.istek("POST", "/api/kayit", {"sirket_adi": "Hata AS", "eposta": "hata@ornek.test", "sifre": "deneme1234"})
        oturum = cerez.split(";")[0]
        metin = "tarih;cikis_sehri;varis_sehri;tasima_modu;agirlik_kg\n28.12.2026;Konya;Izmir;kara;100\n"
        durum, s, _ = self.istek("POST", "/api/sevkiyatlar/ice-aktar", {"csv": metin}, cerez=oturum)
        self.assertEqual(durum, 400)
        self.assertIn("satır 2", json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
