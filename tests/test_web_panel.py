"""
Issue #117: web/sunucu.py (şirket web paneli) birim ve HTTP testleri.
Panel verisi geçici klasöre yönlendirilir; gerçek panel_veri/ klasörüne dokunulmaz.
"""

import csv
import http.client
import json
import sys
import tempfile
import threading
import unittest
from datetime import date
from http.server import ThreadingHTTPServer
from pathlib import Path

KOK_DIZIN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK_DIZIN / "web"))
sys.path.insert(0, str(KOK_DIZIN / "src"))

import ajan2_risk  # noqa: E402
import sunucu  # noqa: E402


class TestSevkiyatKurallari(unittest.TestCase):
    def test_gecerli_sevkiyat_tahminle_tamamlanir(self):
        s = sunucu.sevkiyat_dogrula(
            {"tarih": "2026-12-19", "cikis_sehri": "Ankara", "varis_sehri": "Adana", "tasima_modu": "kara", "agirlik_kg": "2500"},
            "KUZEY", set(),
        )
        self.assertEqual(s["sevkiyat_id"], "SVK-KUZEY-0001")
        self.assertEqual(s["mesafe_km"], "490")
        self.assertRegex(s["ucret_tl"], r"^\d+\.\d{2}$")
        self.assertEqual(s["durum"], "zamaninda")

    def test_iptal_sevkiyatta_teslim_suresi_bos(self):
        s = sunucu.sevkiyat_dogrula(
            {"tarih": "2026-12-19", "cikis_sehri": "Izmir", "varis_sehri": "Bursa", "tasima_modu": "kara",
             "agirlik_kg": "800", "durum": "iptal", "teslim_suresi_saat": "9"},
            "KUZEY", set(),
        )
        self.assertEqual(s["teslim_suresi_saat"], "")

    def test_hatali_sevkiyat_reddedilir(self):
        with self.assertRaises(sunucu.IstekHatasi) as ctx:
            sunucu.sevkiyat_dogrula(
                {"tarih": "19.12.2026", "cikis_sehri": "Ankara", "varis_sehri": "Ankara", "tasima_modu": "uzay", "agirlik_kg": "0"},
                "KUZEY", set(),
            )
        mesaj = str(ctx.exception)
        for parca in ("tarih", "aynı olamaz", "taşıma modu", "ağırlık"):
            self.assertIn(parca, mesaj)

    def test_toplu_olusturulan_sevkiyatlar_ajan2_semasindan_gecer(self):
        """Panelin ürettiği CSV, Ajan 2'nin alma doğrulamasını (v3.0 şema) geçmelidir."""
        yeni = sunucu.toplu_olustur(
            {"adet": 60, "baslangic": "2026-12-08", "bitis": "2026-12-20", "sehirler": ["Ankara", "Adana", "Trabzon", "Izmir"],
             "gecikme_orani": 0.2, "iptal_orani": 0.05},
            "TEST", set(),
        )
        self.assertEqual(len(yeni), 60)
        self.assertEqual(len({s["sevkiyat_id"] for s in yeni}), 60)
        self.assertTrue(all(s["tasima_modu"] == "kara" for s in yeni))  # #130: yalnız karayolu
        with tempfile.TemporaryDirectory() as tmp:
            yol = Path(tmp) / "sevkiyatlar.csv"
            with yol.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=sunucu.SUTUNLAR, lineterminator="\n")
                w.writeheader()
                w.writerows(yeni)
            _, satirlar = ajan2_risk.al_ve_dogrula(
                str(KOK_DIZIN / "data" / "ajan1_gercek_ciktisi_7aralik.json"), str(yol), referans_tarih=date(2026, 12, 8)
            )
            self.assertEqual(len(satirlar), 60)

    def test_belirli_rota_ile_toplu_olusturma(self):
        yeni = sunucu.toplu_olustur(
            {"adet": 10, "baslangic": "2026-12-20", "bitis": "2026-12-21", "rotalar": [{"cikis": "Istanbul", "varis": "Trabzon"}],
             "gecikme_orani": 0, "iptal_orani": 0},
            "TEST", set(),
        )
        self.assertTrue(all(s["cikis_sehri"] == "Istanbul" and s["varis_sehri"] == "Trabzon" for s in yeni))

    def test_tasima_modu_yoksa_karayolu_sayilir(self):
        s = sunucu.sevkiyat_dogrula({"tarih": "2026-12-28", "cikis_sehri": "Bursa", "varis_sehri": "Ankara", "agirlik_kg": "900"}, "KUZEY", set())
        self.assertEqual(s["tasima_modu"], "kara")
        s = sunucu.sevkiyat_dogrula({"tarih": "2026-12-28", "cikis_sehri": "Bursa", "varis_sehri": "Ankara", "agirlik_kg": "900",
                                     "tasima_modu": ""}, "KUZEY", set())
        self.assertEqual(s["tasima_modu"], "kara")

    def test_karayolu_disi_mod_nedeniyle_reddedilir(self):
        for mod, ad in (("hava", "havayolu"), ("demiryolu", "demiryolu"), ("deniz", "denizyolu")):
            with self.assertRaises(sunucu.IstekHatasi) as ctx:
                sunucu.sevkiyat_dogrula({"tarih": "2026-12-28", "cikis_sehri": "Bursa", "varis_sehri": "Ankara",
                                         "agirlik_kg": "900", "tasima_modu": mod}, "KUZEY", set())
            mesaj = str(ctx.exception)
            self.assertIn(ad, mesaj)
            self.assertIn("yalnız karayolu", mesaj)

    def test_paneldeki_mod_secenekleri_yalniz_karayolu(self):
        self.assertEqual(sunucu.MODLAR, ["kara"])
        sayfa = (KOK_DIZIN / "web" / "statik" / "panel.js").read_text(encoding="utf-8")
        for eski in ('name="tasima_modu"', 'name="modlar"', "D.sabit.modlar", 'id="svMod"', 'id="rfMod"', '"Son risk"'):
            self.assertNotIn(eski, sayfa)

    def test_sablon_ice_aktarma_listesinden_uretilir(self):
        """#134: şablon yalnız başlık satırı; sütunlar içe aktarmanın kullandığı listeden gelir."""
        metin = sunucu.sablon_csv()
        self.assertTrue(metin.startswith("\ufeff"))
        satirlar = metin.lstrip("\ufeff").splitlines()
        self.assertEqual(len(satirlar), 1)
        self.assertEqual(satirlar[0].split(";"), [s["ad"] for s in sunucu.ICE_AKTARMA_SUTUNLARI])
        self.assertEqual(sunucu.ZORUNLU_SUTUNLAR, ["tarih", "cikis_sehri", "varis_sehri", "agirlik_kg"])
        self.assertNotIn("tasima_modu", satirlar[0])
        self.assertEqual(sunucu.csv_okuyucu(metin).fieldnames, [s["ad"] for s in sunucu.ICE_AKTARMA_SUTUNLARI])

    def test_csv_okuyucu_virgul_ve_noktali_virgul(self):
        for metin in ("tarih,cikis_sehri,varis_sehri,agirlik_kg\n2026-12-28,Bursa,Ankara,900\n",
                      "\ufefftarih;cikis_sehri;varis_sehri;agirlik_kg\r\n2026-12-28;Bursa;Ankara;900\r\n"):
            satirlar = list(sunucu.csv_okuyucu(metin))
            self.assertEqual(satirlar, [{"tarih": "2026-12-28", "cikis_sehri": "Bursa", "varis_sehri": "Ankara", "agirlik_kg": "900"}])

    def test_eski_analiz_karayolu_disi_kayitla_acilir(self):
        """#130: geçmişten açılan eski analizde karayolu dışı satır ekranı bozmamalı."""
        with tempfile.TemporaryDirectory() as tmp:
            eski_veri, eski_runs = sunucu.VERI, sunucu.RUNS
            sunucu.VERI, sunucu.RUNS = Path(tmp) / "veri", Path(tmp) / "runs"
            try:
                kosu = "2026-12-01T00-00-00Z-sahte"
                d = sunucu.RUNS / kosu
                d.mkdir(parents=True)
                sunucu.analizler_yaz("eski", [{"kosu": kosu}])
                with (d / "ajan2_risk.csv").open("w", encoding="utf-8", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["sevkiyat_id", "tarih", "rota", "tasima_modu", "durum", "baz_ucret_tl", "yakit_etkili_ucret_tl",
                                "risk_puani", "risk_seviyesi", "ek_gecikme_saat", "tahmini_teslim_suresi_saat", "risk_nedenleri"])
                    w.writerow(["SVK-G3-0001", "2026-12-01", "Ankara -> Istanbul", "hava", "zamaninda", "100.00", "101.20",
                                "64", "yuksek", "3.5", "9.1", "operasyonel_gecikme"])
                    w.writerow(["SVK-G3-0002", "2026-12-01", "Ankara -> Izmir", "kara", "iptal", "50.00", "50.00",
                                "0", "iptal", "", "", "sevkiyat_iptal"])
                p = sunucu.sonuc_paketi("eski", kosu)
            finally:
                sunucu.VERI, sunucu.RUNS = eski_veri, eski_runs
        self.assertEqual(p["risk_tablosu"][0]["tasima_modu"], "hava")
        self.assertEqual(p["risk_tablosu"][0]["planlanan_teslim_suresi_saat"], 5.6)
        self.assertIsNone(p["risk_tablosu"][1]["planlanan_teslim_suresi_saat"])

    def test_sifre_ozeti_dogrulama(self):
        ozet, tuz = sunucu.sifre_ozeti("gizli-sifre-123")
        kayit = {"sifre_ozeti": ozet, "tuz": tuz}
        self.assertNotIn("gizli-sifre-123", ozet)
        self.assertTrue(sunucu.sifre_dogru("gizli-sifre-123", kayit))
        self.assertFalse(sunucu.sifre_dogru("yanlis", kayit))


class TestAracTipiVeHesapSurumu(unittest.TestCase):
    """#129, #131: araç tipi alanı ve 10 günlük hava tahmini (v2) ayarı."""

    TEMEL = {"tarih": "2026-12-28", "cikis_sehri": "Istanbul", "varis_sehri": "Ankara", "agirlik_kg": "4000"}

    def setUp(self):
        self._gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self._gecici.cleanup)
        self._eski_tablo = sunucu.ARAC_TABLOSU
        self.addCleanup(setattr, sunucu, "ARAC_TABLOSU", self._eski_tablo)
        tablo = Path(self._gecici.name) / "arac_tipleri.csv"
        tablo.write_text(
            "arac_tipi,bos_agirlik_kg,kapasite_kg,bos_tuketim_l100km,dolu_tuketim_l100km\n"
            "tir,15000,25000,28,38\nkamyonet,2500,3500,11,14\nkamyon,8000,10000,20,28\n",
            encoding="utf-8",
        )
        sunucu.ARAC_TABLOSU = tablo

    def test_arac_tipi_bos_birakilabilir(self):
        s = sunucu.sevkiyat_dogrula(dict(self.TEMEL), "KUZEY", set())
        self.assertEqual(s["arac_tipi"], "")

    def test_arac_tipleri_kapasiteye_gore_sirali(self):
        self.assertEqual([a["arac_tipi"] for a in sunucu.arac_tipleri()], ["kamyonet", "kamyon", "tir"])

    def test_arac_tipi_tablodaki_yaziyla_kaydedilir(self):
        s = sunucu.sevkiyat_dogrula({**self.TEMEL, "arac_tipi": "KAMYON"}, "KUZEY", set())
        self.assertEqual(s["arac_tipi"], "kamyon")

    def test_kapasiteyi_asan_yuk_reddedilir(self):
        with self.assertRaises(sunucu.IstekHatasi) as ctx:
            sunucu.sevkiyat_dogrula({**self.TEMEL, "arac_tipi": "kamyonet"}, "KUZEY", set())
        self.assertIn("kapasitesini", str(ctx.exception))

    def test_tanimsiz_arac_tipi_reddedilir(self):
        with self.assertRaises(sunucu.IstekHatasi) as ctx:
            sunucu.sevkiyat_dogrula({**self.TEMEL, "arac_tipi": "minibus"}, "KUZEY", set())
        self.assertIn("tanımsız", str(ctx.exception))

    def test_arac_tablosu_yoksa_yalniz_bos_kabul_edilir(self):
        sunucu.ARAC_TABLOSU = Path(self._gecici.name) / "yok.csv"
        self.assertEqual(sunucu.arac_tipleri(), [])
        self.assertEqual(sunucu.sevkiyat_dogrula(dict(self.TEMEL), "KUZEY", set())["arac_tipi"], "")
        with self.assertRaises(sunucu.IstekHatasi) as ctx:
            sunucu.sevkiyat_dogrula({**self.TEMEL, "arac_tipi": "kamyon"}, "KUZEY", set())
        self.assertIn("araç tablosu henüz yok", str(ctx.exception))

    def test_arac_tipli_csv_ajan2_semasindan_gecer(self):
        """arac_tipi sütunu Ajan 2'de isteğe bağlıdır; panel CSV'si alma doğrulamasını geçmelidir."""
        s = sunucu.sevkiyat_dogrula({**self.TEMEL, "arac_tipi": "kamyon"}, "TEST", set())
        self.assertIn("arac_tipi", sunucu.SUTUNLAR)
        self.assertIn("arac_tipi", [x["ad"] for x in sunucu.ICE_AKTARMA_SUTUNLARI])
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "sevkiyat.csv"
            with yol.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=sunucu.SUTUNLAR, lineterminator="\n")
                w.writeheader()
                w.writerow(s)
            ajan1 = KOK_DIZIN / "data" / "ajan1_gercek_ciktisi.json"
            _, sevkiyatlar = ajan2_risk.al_ve_dogrula(ajan1, yol, referans_tarih=date(2026, 12, 2), max_yas_gun=30)
        self.assertEqual(sevkiyatlar[0]["arac_tipi"], "kamyon")

    def test_v2_ajan2ye_hesap_ve_10_gunluk_ufuk_gecer(self):
        a = sunucu.varsayilan_ayarlar("Test")["analiz"]
        self.assertEqual(a["hesap_surumu"], "v2")
        # Ajan 2'nin varsayılanı v2 olduğu için v1 seçimi açıkça geçirilir.
        ek2, ek3 = sunucu.ajan_ek_argumanlari({**a, "hesap_surumu": "v1"}, "panel_veri/x.csv")
        self.assertIn("--hesap v1", ek2)
        self.assertIn("--ufuk-gun 3", ek2)
        ek2, ek3 = sunucu.ajan_ek_argumanlari(a, "panel_veri/x.csv")
        self.assertIn("--hesap v2", ek2)
        self.assertIn(f"--ufuk-gun {sunucu.V2_UFUK_GUN}", ek2)
        self.assertIn(f"--ufuk-gun {sunucu.V2_UFUK_GUN}", ek3)
        self.assertNotIn("--hesap", ek3)  # Ajan 3 sürümü Ajan 2 paketinden okur

    def test_sahte_kosuda_analiz_gunu_iki_ajana_ayni_gecer(self):
        """#142: Ajan 2'nin --referans-tarih'i Ajan 3'e --analiz-tarihi olarak gider; canlı koşuda ikisi de bugün."""
        a = sunucu.varsayilan_ayarlar("Test")["analiz"]
        ek2, ek3 = sunucu.ajan_ek_argumanlari({**a, "arac": "sahte", "hesap_surumu": "v2"}, "panel_veri/x.csv")
        self.assertIn(f"--referans-tarih {sunucu.ARSIV_REFERANS_TARIHI}", ek2)
        self.assertIn(f"--analiz-tarihi {sunucu.ARSIV_REFERANS_TARIHI}", ek3)
        self.assertNotIn("--referans-tarih", ek3)  # Ajan 3'ün tazelik kontrolü bugüne göre kalır
        ek2, ek3 = sunucu.ajan_ek_argumanlari({**a, "arac": "claude", "hesap_surumu": "v2"}, "panel_veri/x.csv")
        self.assertNotIn("--referans-tarih", ek2)
        self.assertNotIn("--analiz-tarihi", ek3)


class TestPanelHTTP(unittest.TestCase):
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

    def istek(self, yontem, yol, govde=None, cerez=None, lin=True):
        b = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        basliklar = {"Content-Type": "application/json"}
        if lin:
            basliklar["X-LIN"] = "1"
        if cerez:
            basliklar["Cookie"] = cerez
        b.request(yontem, yol, body=json.dumps(govde) if govde is not None else None, headers=basliklar)
        y = b.getresponse()
        ham = y.read()
        cerez_basligi = y.getheader("Set-Cookie")
        b.close()
        try:
            veri = json.loads(ham)
        except ValueError:
            veri = ham.decode("utf-8", errors="replace")
        return y.status, veri, cerez_basligi

    def test_sayfalar_ve_herkese_acik_uclar(self):
        for yol in ("/", "/giris", "/panel", "/cam.css"):
            durum, _, _ = self.istek("GET", yol)
            self.assertEqual(durum, 200, yol)
        durum, sabit, _ = self.istek("GET", "/api/sabitler")
        self.assertEqual(durum, 200)
        self.assertEqual(len(sabit["sehirler"]), 8)
        self.assertNotIn("modlar", sabit)
        self.assertEqual([s["ad"] for s in sabit["ice_aktarma_sutunlari"]], [s["ad"] for s in sunucu.ICE_AKTARMA_SUTUNLARI])
        durum, _, _ = self.istek("GET", "/../config.example.json")
        self.assertEqual(durum, 404)

    def test_oturumsuz_ve_csrf_korumasi(self):
        durum, _, _ = self.istek("GET", "/api/sevkiyatlar")
        self.assertEqual(durum, 401)
        durum, _, _ = self.istek("POST", "/api/giris", {"eposta": "x@y.z", "sifre": "x"}, lin=False)
        self.assertEqual(durum, 403)

    def test_kayit_sevkiyat_ve_ayar_akisi(self):
        durum, _, cerez = self.istek("POST", "/api/kayit", {"sirket_adi": "Test Lojistik", "eposta": "test@ornek.test", "sifre": "deneme1234"})
        self.assertEqual(durum, 201)
        self.assertIn("HttpOnly", cerez)
        oturum = cerez.split(";")[0]

        durum, _, _ = self.istek("POST", "/api/kayit", {"sirket_adi": "Kopya", "eposta": "test@ornek.test", "sifre": "deneme1234"})
        self.assertEqual(durum, 409)

        durum, s, _ = self.istek("POST", "/api/sevkiyatlar", {"tarih": "2026-12-19", "cikis_sehri": "Ankara", "varis_sehri": "Trabzon",
                                                              "tasima_modu": "kara", "agirlik_kg": 1200}, cerez=oturum)
        self.assertEqual(durum, 201)
        self.assertTrue(s["sevkiyat_id"].startswith("SVK-TESTL-"))

        durum, liste, _ = self.istek("GET", "/api/sevkiyatlar", cerez=oturum)
        self.assertEqual([x["sevkiyat_id"] for x in liste], [s["sevkiyat_id"]])

        durum, a, _ = self.istek("PUT", "/api/ayarlar", {"analiz": {"kritik_esik": 70, "zorunlu_kaynaklar": ["KGM", "XYZ"]}}, cerez=oturum)
        self.assertEqual(durum, 200)
        self.assertEqual(a["analiz"]["kritik_esik"], 70)
        self.assertEqual(a["analiz"]["zorunlu_kaynaklar"], ["KGM"])

        durum, _, _ = self.istek("PUT", "/api/ayarlar", {"analiz": {"kritik_esik": 500}}, cerez=oturum)
        self.assertEqual(durum, 400)

        durum, _, _ = self.istek("POST", "/api/giris", {"eposta": "test@ornek.test", "sifre": "yanlis-sifre"})
        self.assertEqual(durum, 401)
        durum, _, _ = self.istek("POST", "/api/giris", {"eposta": "test@ornek.test", "sifre": "deneme1234"})
        self.assertEqual(durum, 200)

    def test_baska_sirketin_analizine_erisilemez(self):
        _, _, cerez = self.istek("POST", "/api/demo")
        durum, _, _ = self.istek("GET", "/api/sonuc/2026-12-09T07-42-17Z-claude", cerez=cerez.split(";")[0])
        self.assertEqual(durum, 404)

    def test_demo_sirket_yalniz_karayolu_ile_acilir(self):
        _, _, cerez = self.istek("POST", "/api/demo")
        durum, liste, _ = self.istek("GET", "/api/sevkiyatlar", cerez=cerez.split(";")[0])
        self.assertEqual(durum, 200)
        with (KOK_DIZIN / "data" / "lojistik_sevkiyat_g3_ornek.csv").open(encoding="utf-8-sig", newline="") as f:
            kara = [r for r in csv.DictReader(f) if r["tasima_modu"] == "kara"]
        self.assertEqual(len(liste), len(kara))
        self.assertTrue(liste and all(s["tasima_modu"] == "kara" and not s["karayolu_disi"] for s in liste))
        # Demo tarihleri arşiv Ajan 1 verisinin (2 Aralık) etrafına kaydırılır: pencere görünür olsun.
        tarihler = sorted({s["tarih"] for s in liste})
        self.assertEqual((tarihler[0], tarihler[-1]), ("2026-12-01", "2026-12-07"))

    def _yeni_sirket(self, ad, eposta):
        _, _, cerez = self.istek("POST", "/api/kayit", {"sirket_adi": ad, "eposta": eposta, "sifre": "deneme1234"})
        return cerez.split(";")[0]

    def test_bos_sablon_indirilir_ve_geri_yuklenir(self):
        oturum = self._yeni_sirket("Sablon AS", "sablon@ornek.test")
        b = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        b.request("GET", "/api/sevkiyatlar/sablon", headers={"Cookie": oturum})
        y = b.getresponse()
        ham = y.read().decode("utf-8")
        b.close()
        self.assertEqual(y.status, 200)
        self.assertIn("sevkiyat-sablonu.csv", y.getheader("Content-Disposition"))
        self.assertEqual(ham, sunucu.sablon_csv())
        # Excel'de doldurulmuş gibi: şablon başlığı + noktalı virgüllü satırlar, taşıma modu sütunu yok.
        dolu = ham + "2026-12-28;Istanbul;Ankara;4500;3250.00;zamaninda\r\n2026-12-29;Izmir;Bursa;800;;\r\n"
        durum, r, _ = self.istek("POST", "/api/sevkiyatlar/ice-aktar", {"csv": dolu}, cerez=oturum)
        self.assertEqual((durum, r["eklenen"], r["atlanan"]), (201, 2, 0))
        _, liste, _ = self.istek("GET", "/api/sevkiyatlar", cerez=oturum)
        self.assertEqual([(s["cikis_sehri"], s["tasima_modu"], s["durum"]) for s in liste],
                         [("Istanbul", "kara", "zamaninda"), ("Izmir", "kara", "zamaninda")])
        self.assertEqual(liste[0]["ucret_tl"], "3250.00")

    def test_ice_aktarma_hatalari_satir_numarasiyla(self):
        oturum = self._yeni_sirket("Hata AS", "hata@ornek.test")
        durum, r, _ = self.istek("POST", "/api/sevkiyatlar/ice-aktar", {"csv": "tarih;cikis_sehri\n2026-12-28;Bursa\n"}, cerez=oturum)
        self.assertEqual(durum, 400)
        self.assertIn("varis_sehri, agirlik_kg", r["hata"])
        self.assertIn("şablon", r["hata"])
        metin = "tarih,cikis_sehri,varis_sehri,agirlik_kg,tasima_modu\n2026-12-28,Bursa,Ankara,900,kara\n2026-12-28,Bursa,Ankara,900,hava\n"
        durum, r, _ = self.istek("POST", "/api/sevkiyatlar/ice-aktar", {"csv": metin}, cerez=oturum)
        self.assertEqual(durum, 400)
        self.assertIn("satır 3", r["hata"])
        self.assertIn("havayolu", r["hata"])
        durum, r, _ = self.istek("POST", "/api/sevkiyatlar/ice-aktar", {"csv": metin, "hatalilari_atla": True}, cerez=oturum)
        self.assertEqual((durum, r["eklenen"], r["atlanan"]), (201, 1, 1))

    def test_karayolu_disi_eski_kayit_bildirilir_ve_analize_alinmaz(self):
        oturum = self._yeni_sirket("Eski Kayit AS", "eski@ornek.test")
        _, oturum_bilgi, _ = self.istek("GET", "/api/oturum", cerez=oturum)
        sid = oturum_bilgi["sirket"]["id"]
        eski = [
            {"sevkiyat_id": "SVK-ESKIK-0001", "tarih": "2026-12-28", "cikis_sehri": "Ankara", "varis_sehri": "Izmir", "tasima_modu": "kara",
             "agirlik_kg": "900", "mesafe_km": "590", "ucret_tl": "1000.00", "teslim_suresi_saat": "12.0", "durum": "zamaninda"},
            {"sevkiyat_id": "SVK-ESKIK-0002", "tarih": "2026-12-28", "cikis_sehri": "Ankara", "varis_sehri": "Izmir", "tasima_modu": "hava",
             "agirlik_kg": "900", "mesafe_km": "480", "ucret_tl": "3000.00", "teslim_suresi_saat": "5.0", "durum": "zamaninda"},
        ]
        sunucu.sevkiyatlar_yaz(sid, eski)
        _, liste, _ = self.istek("GET", "/api/sevkiyatlar", cerez=oturum)
        self.assertEqual([(s["tasima_modu"], s["karayolu_disi"]) for s in liste], [("kara", False), ("hava", True)])
        _, ozet, _ = self.istek("GET", "/api/ozet", cerez=oturum)
        self.assertEqual((ozet["sevkiyat"]["karayolu_disi"], ozet["sevkiyat"]["aktif"]), (1, 1))
        yol, dahil, haric = sunucu.analiz_girdisi_yaz(sid)
        self.assertEqual(([s["sevkiyat_id"] for s in dahil], haric), (["SVK-ESKIK-0001"], 1))
        with yol.open(encoding="utf-8", newline="") as f:
            self.assertEqual([r["sevkiyat_id"] for r in csv.DictReader(f)], ["SVK-ESKIK-0001"])
        # Kayıt sessizce çevrilmez: saklanan liste değişmeden kalır.
        self.assertEqual(sunucu.sevkiyatlar_oku(sid)[1]["tasima_modu"], "hava")
        # Yalnız karayolu dışı kayıt varsa analiz başlamaz ve nedeni söylenir.
        sunucu.sevkiyatlar_yaz(sid, eski[1:])
        durum, r, _ = self.istek("POST", "/api/analiz", cerez=oturum)  # panel gibi gövdesiz
        self.assertEqual(durum, 400)
        self.assertIn("karayolu dışı", r["hata"])
        # Kullanıcı düzenleyip kaydederse karayolu sevkiyatı olur (formda mod alanı yok).
        g = {k: v for k, v in eski[1].items() if k != "tasima_modu"}
        durum, s, _ = self.istek("PUT", "/api/sevkiyatlar/SVK-ESKIK-0002", g, cerez=oturum)
        self.assertEqual((durum, s["tasima_modu"]), (200, "kara"))

    def test_tahmin_penceresi_ayari(self):
        _, _, cerez = self.istek("POST", "/api/kayit", {"sirket_adi": "Pencere AS", "eposta": "pencere@ornek.test", "sifre": "deneme1234"})
        oturum = cerez.split(";")[0]
        _, a, _ = self.istek("GET", "/api/ayarlar", cerez=oturum)
        self.assertEqual(a["analiz"]["tarih_ufku_gun"], 3)
        durum, a, _ = self.istek("PUT", "/api/ayarlar", {"analiz": {"tarih_ufku_gun": 0}}, cerez=oturum)
        self.assertEqual((durum, a["analiz"]["tarih_ufku_gun"]), (200, 0))
        durum, _, _ = self.istek("PUT", "/api/ayarlar", {"analiz": {"tarih_ufku_gun": 30}}, cerez=oturum)
        self.assertEqual(durum, 400)
        durum, a, _ = self.istek("PUT", "/api/ayarlar", {"analiz": {"hesap_surumu": "v2"}}, cerez=oturum)
        self.assertEqual((durum, a["analiz"]["hesap_surumu"]), (200, "v2"))
        durum, _, _ = self.istek("PUT", "/api/ayarlar", {"analiz": {"hesap_surumu": "v9"}}, cerez=oturum)
        self.assertEqual(durum, 400)


class TestGecisKarsilastirmaPaneli(unittest.TestCase):
    """#143: kara ve feribot yan yana; sayılar Ajan 2'den gelir, panel yalnız gösterir."""

    BETIK = r"""
const fs = require("fs");
const js = fs.readFileSync(process.argv[1], "utf8");
const parca = js.slice(js.indexOf("const GECIS_SECENEK"), js.indexOf("function analizAyrintisi"));
const LIN = {
  esc: (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]),
  sayi: (v, b = 0) => Number(v).toLocaleString("tr-TR", { minimumFractionDigits: b, maximumFractionDigits: b }),
  tarih: (t) => String(t),
};
const esc = LIN.esc;
const rozet = ([m, r]) => `<span class="rozet ${r}">${esc(m)}</span>`;
const gecisKarsilastirma = new Function("LIN", "esc", "rozet", parca + "; return gecisKarsilastirma;")(LIN, esc, rozet);
const girdiler = JSON.parse(fs.readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(girdiler.map((g) => gecisKarsilastirma(g).replace(/\s+/g, " "))));
"""

    def _ciz(self, girdiler):
        import shutil
        import subprocess

        node = shutil.which("node")
        if not node:
            self.skipTest("node yok")
        sonuc = subprocess.run(
            [node, "-e", self.BETIK, str(KOK_DIZIN / "web" / "statik" / "panel.js")],
            input=json.dumps(girdiler), capture_output=True, text=True, encoding="utf-8", check=True,
        )
        return json.loads(sonuc.stdout)

    def test_feribot_ve_kara_onerisi(self):
        kara = {"mesafe_km": 227, "yakit_tl": 5347, "gecis_ucreti_tl": 1975, "toplam_tl": 7322, "sure_dk": 170}
        feribot = {"mesafe_km": 213, "yakit_tl": 5010, "gecis_ucreti_tl": 1610, "toplam_tl": 6620, "sure_dk": 202}
        bursa, antalya, eksik = self._ciz([
            {"kara": kara, "feribot": feribot, "kar_farki_tl": 702, "sure_farki_dk": 32, "oneri": "feribot",
             "ucret_tarihi": "2026-07-01"},
            {"kara": kara, "feribot": feribot, "kar_farki_tl": -891, "sure_farki_dk": 44, "oneri": "kara"},
            {"kara": kara, "feribot": None, "eksik": "tır sınıfı <yok>", "oneri": "kara"},
        ])
        self.assertIn("Feribot 702 ₺ ucuz, ancak en az 32 dk daha geç.", bursa)
        self.assertIn('class="gecis-oneri"> <div><b>Feribotlu</b>', bursa)
        self.assertIn("2026-07-01 tarihli", bursa)
        self.assertIn("Kara 891 ₺ ucuz ve 44 dk daha erken.", antalya)
        self.assertIn("hesaplanamadı: tır sınıfı &lt;yok&gt;", eksik)
        self.assertNotIn("ucuz", eksik)
        # #147: hiçbir taraf hesaplanamazsa tablo yerine tek satır; öneri null
        hic, = self._ciz([{"kara": None, "feribot": None, "oneri": None, "eksik": "ücret tablosu yok",
                           "arac_sinifi": {"kopru": None, "feribot": None}}])
        self.assertIn("Karşılaştırma yapılamadı: ücret tablosu yok.", hic)
        self.assertNotIn("gecis-tablo", hic)
        self.assertNotIn("araç sınıfı", hic)
        self.assertNotIn("önerilen", hic)
        for html in (bursa, antalya, eksik, hic):
            self.assertIn("müşteriye gönderilmez", html)

    def test_openstreetmap_atfi_panelde_ve_tanitimda(self):
        """#133: Valhalla süreleri OSM verisine dayanır; atıf ve telif bağlantısı görünmeli."""
        for ad in ("panel.html", "index.html"):
            sayfa = (KOK_DIZIN / "web" / "statik" / ad).read_text(encoding="utf-8")
            self.assertIn("© OpenStreetMap katkıcıları", sayfa, ad)
            self.assertIn('href="https://www.openstreetmap.org/copyright"', sayfa, ad)

    def test_riskli_olmayan_seferde_csv_onerisi_gosterilir(self):
        """#147 CSV'ye gecis_onerisi yazıyor; ayrıntısı olmayan satırda panel bu cümleyi gösterir."""
        sayfa = (KOK_DIZIN / "web" / "statik" / "panel.js").read_text(encoding="utf-8")
        self.assertIn("r.gecis_onerisi", sayfa)
        kaynak = (KOK_DIZIN / "web" / "sunucu.py").read_text(encoding="utf-8")
        self.assertIn('"gecis_onerisi": r.get("gecis_onerisi") or None', kaynak)


if __name__ == "__main__":
    unittest.main()
