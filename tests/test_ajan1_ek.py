import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "src"))

import ajan1_alma  # noqa: E402
import ajan1_ek  # noqa: E402


def _hava(url, govde=None):
    return {"daily": {
        "time": ["2026-12-25", "2026-12-26"],
        "precipitation_sum": [1.0, None],
        "snowfall_sum": [0.0, 0.0],
        "wind_gusts_10m_max": [30.0, 30.0],
        "temperature_2m_min": [-2.0, -2.0],
    }}


def _rota(url, govde=None):
    # "_p~iF~ps|U_ulLnnqC": polyline biçiminin bilinen örneği (iki nokta)
    return {"trip": {"summary": {"length": 450.4, "time": 21600, "has_ferry": False}, "legs": [{"shape": "_p~iF~ps|U_ulLnnqC"}]}}


def _kapali(url, govde=None):
    raise OSError("kapalı")


def _yakit_listesi():
    return [{"il": "Ankara", "urun": "motorin", "fiyat_tl": 80.0, "birim": "TL/LT", "kaynak": "AKARYAKIT",
             "kaynak_url": "https://ornek.test", "erisim_tarihi": "2026-12-25"}]


class Ajan1EkTestleri(unittest.TestCase):
    def test_hava_eksik_olcumlu_gunu_yazmaz(self):
        kayitlar = ajan1_ek.hava_tahmini_topla("2026-12-25", iste=_hava)
        self.assertEqual(len(kayitlar), 8)
        self.assertEqual(kayitlar[0]["en_dusuk_sicaklik_c"], -2.0)

    def test_guzergah_kaydi_servis_kapaliyken_eski_tarihiyle_kullanilir(self):
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "onbellek.json"
            ilk = ajan1_ek.guzergah_sureleri_topla("2026-12-24", yol, _rota, 0)
            sonra = ajan1_ek.guzergah_sureleri_topla("2026-12-25", yol, _kapali, 0)
        self.assertEqual(len(ilk), 56)
        self.assertEqual(sonra, ilk)
        self.assertEqual((sonra[0]["surus_dk"], sonra[0]["erisim_tarihi"]), (360, "2026-12-24"))

    def test_rota_istegi_kamyon_ayarlarini_gonderir(self):
        govdeler = []

        def kaydet(url, govde=None):
            govdeler.append(govde)
            return _rota(url)

        with tempfile.TemporaryDirectory() as d:
            ajan1_ek.guzergah_sureleri_topla("2026-12-25", Path(d) / "o.json", kaydet, 0)
        self.assertEqual(govdeler[0]["costing_options"]["truck"],
                         {"top_speed": 90, "weight": 16, "height": 3.8, "length": 10, "width": 2.5, "use_ferry": 0})

    def test_kayitli_guzergahlarda_ortalama_hiz_90i_gecmez(self):
        kayitli = json.loads(ajan1_ek.ONBELLEK.read_text(encoding="utf-8"))
        self.assertEqual(len(kayitli), 56)
        for ad, k in kayitli.items():
            with self.subTest(guzergah=ad):
                self.assertLessEqual(k["mesafe_km"] / (k["surus_dk"] / 60), 90)

    def test_kayitli_guzergahlarda_feribot_yok(self):
        kayitli = json.loads(ajan1_ek.ONBELLEK.read_text(encoding="utf-8"))
        self.assertEqual(len(kayitli), 56)
        for ad, k in kayitli.items():
            with self.subTest(guzergah=ad):
                self.assertIs(k.get("has_ferry"), False)

    def test_feribot_istekleri_iki_parcali_ve_gecis_suresi_ekli(self):
        istekler = []

        def kaydet(url, govde=None):
            istekler.append(govde["locations"])
            return _rota(url)

        with tempfile.TemporaryDirectory() as d:
            kayitlar = ajan1_ek.feribot_guzergahlari_topla("2026-12-26", Path(d) / "f.json", kaydet, 0)
        self.assertEqual((len(kayitlar), len(istekler)), (14, 28))
        for k in kayitlar:
            self.assertIn("Istanbul", (k["cikis"], k["varis"]))
            self.assertEqual((k["mesafe_km"], k["surus_dk"], k["sure_dk"]), (901, 720, 754))
        iskele = ajan1_ek.ISKELELER
        for i, k in enumerate(kayitlar):
            ilk, son = istekler[2 * i][1], istekler[2 * i + 1][0]
            beklenen = ("Topcular", "Eskihisar") if k["varis"] == "Istanbul" else ("Eskihisar", "Topcular")
            self.assertEqual((ilk["lat"], son["lat"]), (iskele[beklenen[0]][0], iskele[beklenen[1]][0]))

    def test_kayitli_feribot_guzergahlari_14_tane(self):
        kayitli = json.loads(ajan1_ek.FERIBOT_ONBELLEK.read_text(encoding="utf-8"))
        self.assertEqual(len(kayitli), 14)
        for ad, k in kayitli.items():
            with self.subTest(guzergah=ad):
                self.assertEqual(k["sure_dk"], k["surus_dk"] + 34)
                self.assertGreater(len(k["rota_cizgisi"]), 2)

    def test_rota_cizgisi_cozulur(self):
        self.assertEqual(ajan1_ek.cizgi_coz("_p~iF~ps|U_ulLnnqC"), [[3.85, -12.02], [4.07, -12.095]])

    def test_kayitli_guzergahlarda_rota_cizgisi_var(self):
        kayitli = json.loads(ajan1_ek.ONBELLEK.read_text(encoding="utf-8"))
        for ad, k in kayitli.items():
            with self.subTest(guzergah=ad):
                cizgi = k.get("rota_cizgisi", [])
                self.assertGreater(len(cizgi), 2)
                # uçlar il merkezlerine yakın olmalı (yanlış ölçekli çözümü yakalar)
                for nokta, il in ((cizgi[0], k["cikis"]), (cizgi[-1], k["varis"])):
                    self.assertLess(abs(nokta[0] - ajan1_ek.MERKEZLER[il][0]), 0.1)
                    self.assertLess(abs(nokta[1] - ajan1_ek.MERKEZLER[il][1]), 0.1)

    def test_yol_verisi_yoksa_paket_reddedilmez_ve_isaretlenir(self):
        def toplayici(hedefler, bugun_str, **_):
            return {"mgm_uyarilari": [], "kgm_yol_durumu": [], "yol_verisi_durumu": "alinamadi",
                    "akaryakit_fiyatlari": _yakit_listesi()}, {}

        with tempfile.TemporaryDirectory() as d:
            cikti = Path(d) / "a1.json"
            kod, _ = ajan1_alma.calistir(cikti, ham_cikti_yolu=None, toplayici_fn=toplayici,
                                         ek_toplayici_fn=lambda t: {"hava_tahmini": []})
            paket = json.loads(cikti.read_text(encoding="utf-8"))
        self.assertEqual(kod, 0)
        self.assertEqual(paket["veri"]["yol_verisi_durumu"], "alinamadi")

    def test_kgm_atla_ile_yol_verisi_toplanmaz_ve_rapor_bunu_yazar(self):
        gelen = []

        def toplayici(hedefler, bugun_str, **_):
            gelen.append(set(hedefler))
            return {"mgm_uyarilari": [], "akaryakit_fiyatlari": [
                {**_yakit_listesi()[0], "erisim_tarihi": bugun_str}]}, {}

        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            kod, _ = ajan1_alma.calistir(d / "a1.json", ham_cikti_yolu=d / "ham.json", toplayici_fn=toplayici,
                                         kgm_atla=True)
            paket = json.loads((d / "a1.json").read_text(encoding="utf-8"))
            ham = json.loads((d / "ham.json").read_text(encoding="utf-8"))
            for komut in (
                ["src/ajan2_risk.py", "--ajan1-json", str(d / "a1.json"), "--cikti-json", str(d / "a2.json"),
                 "--cikti-csv", str(d / "a2.csv")],
                ["src/ajan3_denetim.py", "--ajan2-json", str(d / "a2.json"), "--ajan1-json", str(d / "a1.json"),
                 "--cikti", str(d / "a3.json")],
            ):
                sonuc = subprocess.run([sys.executable, *komut], cwd=KOK, capture_output=True, text=True,
                                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                self.assertEqual(sonuc.returncode, 0, msg=sonuc.stdout + sonuc.stderr)
            rapor = (d / "ajan3_rapor.md").read_text(encoding="utf-8")
        self.assertEqual((kod, gelen), (0, [{"mgm", "akaryakit"}]))
        self.assertEqual(paket["veri"]["kgm_yol_durumu"], [])
        self.assertEqual(paket["veri"]["yol_verisi_durumu"], "alinamadi")
        self.assertTrue(ham["kgm_atlandi"])
        self.assertIn("Yol verisi kullanılmadı", rapor)
        self.assertNotIn("hava/yol uyarısı", rapor)
        self.assertIn("kapalı yol kontrolü yapılmadı", rapor)
        self.assertNotIn("rota tutarlılığı teyit edildi", rapor)

    def test_kgm_atla_red_turunda_eski_bulteni_korumaz(self):
        bugun = ajan1_alma.datetime.date.today().isoformat()
        eski = {"mesaj_id": "MSG-G3-1-A1-001", "uretim_zamani": f"{bugun}T00:00:00Z", "veri": {
            "mgm_uyarilari": [], "akaryakit_fiyatlari": [],
            "kgm_yol_durumu": [{"guzergah": "Eski yol", "erisim_tarihi": bugun}]}}
        red = {"durum": "red", "gerekce": "MGM verisi eksik", "sorunlu_alanlar": ["veri.mgm_uyarilari"]}
        gelen = []

        def toplayici(hedefler, bugun_str, **_):
            gelen.append(set(hedefler))
            return {"mgm_uyarilari": [], "akaryakit_fiyatlari": [
                {**_yakit_listesi()[0], "erisim_tarihi": bugun_str}]}, {}

        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "a1.json").write_text(json.dumps(eski), encoding="utf-8")
            (d / "red.json").write_text(json.dumps(red), encoding="utf-8")
            kod, paket = ajan1_alma.calistir(d / "a1.json", ham_cikti_yolu=None, red_json_yolu=d / "red.json",
                                             onceki_cikti_yolu=d / "a1.json", toplayici_fn=toplayici, kgm_atla=True)
        self.assertEqual(kod, 0)
        self.assertNotIn("kgm", gelen[0])
        self.assertEqual(paket["veri"]["kgm_yol_durumu"], [])
        self.assertEqual(paket["veri"]["yol_verisi_durumu"], "alinamadi")

    def test_yakit_alinamazsa_rapor_bunu_yazar(self):
        def toplayici(hedefler, bugun_str, **_):
            return {"mgm_uyarilari": [], "kgm_yol_durumu": [], "akaryakit_fiyatlari": [],
                    "yakit_verisi_durumu": "alinamadi"}, {}

        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            kod, _ = ajan1_alma.calistir(d / "a1.json", ham_cikti_yolu=None, toplayici_fn=toplayici)
            self.assertEqual(kod, 0)
            for komut in (
                ["src/ajan2_risk.py", "--ajan1-json", str(d / "a1.json"), "--cikti-json", str(d / "a2.json"),
                 "--cikti-csv", str(d / "a2.csv")],
                ["src/ajan3_denetim.py", "--ajan2-json", str(d / "a2.json"), "--ajan1-json", str(d / "a1.json"),
                 "--cikti", str(d / "a3.json")],
            ):
                sonuc = subprocess.run([sys.executable, *komut], cwd=KOK, capture_output=True, text=True,
                                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                self.assertEqual(sonuc.returncode, 0, msg=sonuc.stdout + sonuc.stderr)
            rapor = (d / "ajan3_rapor.md").read_text(encoding="utf-8")
        self.assertIn("Bugünkü yakıt fiyatı alınamadı", rapor)


if __name__ == "__main__":
    unittest.main()
