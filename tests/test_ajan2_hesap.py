"""
Ajan 2 açıklanabilir hesap testleri: süre (#133), yakıt (#131, #132), hava tahmini (#129), kapalı yol (#141).
Sorumlu: Aykut Çakıcı (@Aykuutt). Canlı servise bağlanmaz; örnek değerler Issue'lardaki
tablolardan alınmıştır, araç değerleri yalnız hesabı sınamak içindir.
"""

import csv
import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "src"))

import ajan2_hesap as h  # noqa: E402
import ajan2_risk  # noqa: E402

BUGUN = date(2026, 12, 24)
URL = "https://example.org/kaynak"
norm = ajan2_risk.metin_normallestir

ARACLAR = [
    {"arac_tipi": "kamyonet", "bos_agirlik_kg": 2000.0, "kapasite_kg": 1500.0,
     "bos_tuketim_l100km": 9.0, "dolu_tuketim_l100km": 12.0},
    {"arac_tipi": "kamyon", "bos_agirlik_kg": 8000.0, "kapasite_kg": 10000.0,
     "bos_tuketim_l100km": 20.0, "dolu_tuketim_l100km": 28.0},
]
IST_ANK = {"Istanbul": 89.20, "Kocaeli": 89.50, "Sakarya": 89.80, "Duzce": 90.00, "Bolu": 90.20, "Ankara": 90.30}


def yakitlar(fiyatlar, gun=BUGUN):
    return [{"il": il, "urun": "motorin", "fiyat_tl": f, "birim": "TL/LT", "kaynak_url": URL,
             "erisim_tarihi": gun.isoformat()} for il, f in fiyatlar.items()]


def tahmin(il, gun, yagis=0, kar=0, ruzgar=10, sicaklik=5):
    return {"il": il, "tarih": gun.isoformat(), "yagis_mm": yagis, "kar_cm": kar, "ruzgar_hamle_kmh": ruzgar,
            "en_dusuk_sicaklik_c": sicaklik, "kaynak_url": URL, "erisim_tarihi": BUGUN.isoformat()}


def acik_hava(*iller):
    return [tahmin(il, BUGUN + timedelta(days=g)) for il in iller for g in range(13)]


def guzergah(cikis, varis, km, dk, **ek):
    return {"cikis": cikis, "varis": varis, "mesafe_km": km, "surus_dk": dk, "kaynak_url": URL,
            "erisim_tarihi": BUGUN.isoformat(), **ek}


def paket(mgm=(), kgm=(), fiyatlar=None, **ek):
    return {
        "mesaj_id": "MSG-G3-TEST-A1", "uretim_zamani": f"{BUGUN.isoformat()}T09:00:00Z",
        "kaynak_ajan": "Ajan_1_WebToplayici", "hedef_ajan": "Ajan_2_RiskAnaliz", "durum": "onay",
        "veri": {"mgm_uyarilari": list(mgm), "kgm_yol_durumu": list(kgm),
                 "akaryakit_fiyatlari": yakitlar(fiyatlar or IST_ANK), **ek},
    }


def sevkiyat(gun=BUGUN, cikis="Istanbul", varis="Ankara", yuk=8000, sure="10.9", **ek):
    return {"sevkiyat_id": "SVK-T-0001", "tarih": gun.isoformat(), "cikis_sehri": cikis, "varis_sehri": varis,
            "tasima_modu": "kara", "agirlik_kg": str(yuk), "mesafe_km": "450", "ucret_tl": "10000.00",
            "teslim_suresi_saat": sure, "durum": "zamaninda", **ek}


def v2(p, *sevkiyatlar, **ek):
    return ajan2_risk.isle_risk_analizi(p, list(sevkiyatlar), hesap_surumu="v2", **ek)


def tek(p, s, **ek):
    return v2(p, s, **ek)["sevkiyat_riskleri"][0]


class SureTestleri(unittest.TestCase):
    def test_mola_ve_dinlenme_sinirlari(self):
        for dakika, beklenen in (
            (4 * 60, (0, 0)), (270, (0, 0)), (271, (45, 0)), (5 * 60, (45, 0)),
            (9 * 60, (45, 0)), (9 * 60 + 1, (45, 660)), (18 * 60 + 1, (90, 1320)),
        ):
            with self.subTest(dakika=dakika):
                self.assertEqual(h.mola_ve_dinlenme(dakika), beklenen)

    def test_issue_133_ornek_tablosu(self):
        for km, surus, yolda in ((476, 7 * 60 + 17, 8 * 60 + 2), (452, 5 * 60 + 54, 6 * 60 + 39),
                                 (1245, 15 * 60 + 56, 28 * 60 + 26)):
            with self.subTest(km=km):
                d = h.sure_dokumu("2026-12-24", guzergah("A", "B", km, surus), 0, 1)
                self.assertEqual(d["yolda_gecen_dk"], yolda)
                self.assertEqual(d["toplam_dk"], yolda + 240)

    def test_parcalarin_toplami_ve_varis(self):
        d = h.sure_dokumu("2026-12-24", guzergah("Trabzon", "Antalya", 1245, 956), 12, 1)
        self.assertEqual(d["toplam_dk"], sum(d[k] for k in (
            "surus_dk", "mola_dk", "dinlenme_dk", "yukleme_bosaltma_dk", "gecikme_dk")))
        self.assertEqual(d["tahmini_varis"], "2026-12-26T04:26")
        for parca in ("sürüş 15 sa 56 dk", "zorunlu mola 1 sa 30 dk", "günlük dinlenme 11 sa 00 dk",
                      "varsayım", "hava/yol gecikmesi 12 sa 00 dk"):
            self.assertIn(parca, d["aciklama"])

    def test_harita_verisi_yoksa_surus_uydurulmaz(self):
        r = ajan2_risk.isle_risk_analizi(paket(), [sevkiyat()])["sevkiyat_riskleri"][0]
        self.assertEqual(r["sure_dokumu"]["yontem"], "planlanan_sure")
        self.assertNotIn("surus_dk", r["sure_dokumu"])
        self.assertEqual(r["tahmini_teslim_suresi_saat"], "10.9")

    def test_v1_de_sure_haritadan_gelir_puan_degismez(self):
        s = sevkiyat()
        once = ajan2_risk.isle_risk_analizi(paket(), [s])["sevkiyat_riskleri"][0]
        sonra = ajan2_risk.isle_risk_analizi(
            paket(guzergah_sureleri=[guzergah("İstanbul", "Ankara", 476, 437)]), [s])["sevkiyat_riskleri"][0]
        self.assertEqual(sonra["tahmini_teslim_suresi_saat"], "12.0")
        self.assertEqual(once["risk_puani"], sonra["risk_puani"])

    def test_zaten_gecikmeli_sevkiyatta_bilinmeyen_gecikme_belirtilir(self):
        p = paket(guzergah_sureleri=[guzergah("Istanbul", "Ankara", 476, 437)])
        for durum, beklenen in (("gecikmeli", True), ("zamaninda", False)):
            r = ajan2_risk.isle_risk_analizi(p, [sevkiyat(durum=durum)])["sevkiyat_riskleri"][0]
            self.assertEqual("zaten gecikmeli" in r["sure_dokumu"]["aciklama"], beklenen)

    def test_karayolu_disi_modda_kamyon_guzergahi_kullanilmaz(self):
        p = paket(guzergah_sureleri=[guzergah("Istanbul", "Ankara", 476, 437)])
        r = ajan2_risk.isle_risk_analizi(p, [sevkiyat(tasima_modu="hava")])["sevkiyat_riskleri"][0]
        self.assertEqual(r["sure_dokumu"]["yontem"], "planlanan_sure")


class YakitTestleri(unittest.TestCase):
    def test_issue_131_ornek_tablosu(self):
        for yuk, toplam, tuketim, litre, maliyet, fark in (
            (1000, 9000, 20.8, 104, 9093.76, 253.76), (8000, 16000, 26.4, 132, 11542.08, 322.08)):
            with self.subTest(yuk=yuk):
                y = h.yakit_tuketimi(yuk, 500, ARACLAR[1], 87.44, 85.0)
                self.assertEqual(
                    (y["toplam_agirlik_kg"], y["tuketim_l100km"], y["yakit_litre"], y["yakit_maliyeti_tl"],
                     y["ucrete_eklenen_tl"]), (toplam, tuketim, litre, maliyet, fark))

    def test_farkli_arac_farkli_sonuc(self):
        a, b = (h.yakit_tuketimi(1000, 500, arac, 90, 89)["yakit_litre"] for arac in ARACLAR)
        self.assertNotEqual(a, b)

    def test_arac_secimi_ve_kapasite(self):
        arac, otomatik, _ = h.arac_sec(1500, ARACLAR)
        self.assertEqual((arac["arac_tipi"], otomatik), ("kamyonet", True))
        self.assertEqual(h.arac_sec(1501, ARACLAR)[0]["arac_tipi"], "kamyon")
        self.assertFalse(h.arac_sec(100, ARACLAR, "Kamyon")[1])
        self.assertIn("aşıyor", h.arac_sec(1501, ARACLAR, "kamyonet")[2])
        self.assertIn("aşıyor", h.arac_sec(10001, ARACLAR)[2])
        self.assertIn("tabloda yok", h.arac_sec(1, ARACLAR, "uçak")[2])

    def test_kapasiteyi_asan_kayit_nedeniyle_reddedilir(self):
        fazla = sevkiyat(yuk=10001, sevkiyat_id="SVK-T-0002")
        ozet = v2(paket(), sevkiyat(), fazla, araclar=ARACLAR)["ozet"]
        self.assertEqual((ozet["toplam_sevkiyat"], ozet["aktif_sevkiyat"], ozet["reddedilen_sevkiyat"]), (1, 1, 1))
        self.assertEqual(ozet["reddedilenler"][0]["sevkiyat_id"], "SVK-T-0002")

    def test_issue_132_istanbul_ankara(self):
        y = h.guzergah_yakit_fiyatlari(list(IST_ANK), {norm(k): v for k, v in IST_ANK.items()}, norm)
        self.assertAlmostEqual(y["normal_fiyat_tl"], 89.83, places=2)
        self.assertEqual({i["il"]: i["sinif"] for i in y["iller"]}, {
            "Istanbul": "ucuz", "Kocaeli": "normal", "Sakarya": "normal", "Duzce": "normal",
            "Bolu": "normal", "Ankara": "pahali"})
        self.assertEqual((y["en_ucuz"]["il"], y["en_pahali"]["il"]), ("Istanbul", "Ankara"))
        self.assertAlmostEqual(120 * (y["en_pahali"]["fiyat_tl"] - y["en_ucuz"]["fiyat_tl"]), 132)

    def test_ayni_sehir_iki_guzergahta_farkli_sinif(self):
        fiyat = {"a": 90.0, "b": 90.0, "c": 86.0}
        sinif = [h.guzergah_yakit_fiyatlari(["a", x], fiyat, norm)["iller"][0]["sinif"] for x in "bc"]
        self.assertEqual(sinif, ["normal", "pahali"])

    def test_yakit_puani_yalniz_cikis_sehri_pahaliysa(self):
        tablo = {("istanbul", "ankara"): list(IST_ANK), ("ankara", "istanbul"): list(IST_ANK)[::-1]}
        p = paket(hava_tahmini=acik_hava("Istanbul", "Ankara"))
        ucuz = tek(p, sevkiyat(), guzergah_illeri=tablo, araclar=ARACLAR)
        pahali = tek(p, sevkiyat(cikis="Ankara", varis="Istanbul"), guzergah_illeri=tablo, araclar=ARACLAR)
        self.assertEqual((ucuz["risk_puani"], pahali["risk_puani"]), (0, 5))
        self.assertLess(float(ucuz["yakit_etkili_ucret_tl"]), 10000)
        self.assertGreater(float(pahali["yakit_etkili_ucret_tl"]), 10000)
        self.assertEqual(ucuz["yakit"]["guzergah_kapsami"], "tum_iller")

    def test_dunun_fiyati_kullanilmaz(self):
        p = paket(hava_tahmini=acik_hava("Istanbul", "Ankara"))
        p["veri"]["akaryakit_fiyatlari"] = yakitlar({"Istanbul": 99, "Ankara": 80}, BUGUN - timedelta(days=1))
        r = tek(p, sevkiyat(), araclar=ARACLAR)
        self.assertEqual(r["yakit"]["durum"], "bugunku_fiyat_alinamadi")
        self.assertEqual((r["risk_puani"], r["yakit_etkili_ucret_tl"]), (0, "10000.00"))


class HavaTahminiTestleri(unittest.TestCase):
    KAPALI = {"guzergah": "Ankara-Istanbul", "durum": "kapali", "kaynak_url": URL, "erisim_tarihi": "2026-12-24"}

    def test_esikler_ve_en_agir_olay(self):
        for alanlar, beklenen in (
            ({}, 0), ({"kar": 1, "sicaklik": 1}, 25), ({"kar": 5}, 50), ({"kar": 15, "yagis": 30}, 75),
            ({"yagis": 20}, 0), ({"yagis": 21}, 25), ({"ruzgar": 62}, 25), ({"ruzgar": 89}, 75),
            ({"sicaklik": 0}, 10), ({"sicaklik": -2, "yagis": 2}, 25)):
            with self.subTest(alanlar):
                self.assertEqual(h.tahmin_puani(tahmin("X", BUGUN, **alanlar))[0], beklenen)

    def _karli_paket(self, gun_farki, **ek):
        tahminler = [t for t in acik_hava("Istanbul", "Ankara")
                     if (t["il"], t["tarih"]) != ("Istanbul", (BUGUN + timedelta(days=gun_farki)).isoformat())]
        tahminler.append(tahmin("Istanbul", BUGUN + timedelta(days=gun_farki), kar=16))
        return paket(hava_tahmini=tahminler, **ek)

    def test_ayni_rota_farkli_gunde_farkli_risk(self):
        p = self._karli_paket(10)
        onuncu = tek(p, sevkiyat(BUGUN + timedelta(days=10)))
        self.assertEqual((onuncu["risk_puani"], onuncu["hava"]["guven"]), (75, "dusuk"))
        self.assertEqual(onuncu["hava"]["dayanak"], "yalniz_hava_tahmini")
        self.assertEqual(tek(p, sevkiyat(BUGUN + timedelta(days=9)))["risk_puani"], 0)

    def test_on_birinci_gun_pencere_disinda(self):
        r = tek(self._karli_paket(11), sevkiyat(BUGUN + timedelta(days=11)))
        self.assertEqual((r["risk_puani"], r["tahmin_penceresi"]), (0, "ufuk_disi"))

    def test_bugunku_yol_kapanmasi_ileri_gunu_etkilemez(self):
        duz = guzergah("Istanbul", "Ankara", 450, 400, rota_cizgisi=[[41.0, 29.0], [39.9, 32.9]])
        p = paket(kgm=[self.KAPALI], hava_tahmini=acik_hava("Istanbul", "Ankara"), guzergah_sureleri=[duz])
        yol = [{"yol": "Deneme", "anahtarlar": [frozenset({"ankara", "istanbul"})], "noktalar": [(40.45, 30.95)]}]
        bugun, ileri = (tek(p, sevkiyat(BUGUN + timedelta(days=g)), yol_konumlari=yol) for g in (0, 10))
        self.assertEqual((bugun["risk_puani"], bugun["ek_gecikme_saat"]), (35, 12.0))
        self.assertEqual(bugun["hava"]["dayanak"], "hava_ve_yol")
        self.assertEqual((ileri["risk_puani"], ileri["ek_gecikme_saat"]), (0, 0.0))

    def test_mgm_uyarisi_ve_tahmin_toplanmaz(self):
        uyari = {"il": "Istanbul", "seviye": "sari", "tur": "renk_sari_bugun", "kaynak_url": URL}
        self.assertEqual(tek(self._karli_paket(0, mgm=[uyari]), sevkiyat())["risk_puani"], 75)
        ertesi = tek(paket(mgm=[uyari], hava_tahmini=acik_hava("Istanbul", "Ankara")),
                     sevkiyat(BUGUN + timedelta(days=1)))
        self.assertEqual(ertesi["risk_puani"], 0)

    def test_varis_sehrinde_varis_gununun_tahmini_kullanilir(self):
        varis_gunu = BUGUN + timedelta(days=1)
        tahminler = [t for t in acik_hava("Trabzon", "Antalya")
                     if (t["il"], t["tarih"]) != ("Antalya", varis_gunu.isoformat())]
        tahminler.append(tahmin("Antalya", varis_gunu, yagis=60))
        p = paket(hava_tahmini=tahminler, guzergah_sureleri=[guzergah("Trabzon", "Antalya", 1245, 956)])
        r = tek(p, sevkiyat(cikis="Trabzon", varis="Antalya"))
        self.assertEqual((r["risk_puani"], r["hava"]["varis_gunu"]), (50, varis_gunu.isoformat()))

    def test_tahmin_yoksa_risk_yok_denmez(self):
        r = tek(paket(), sevkiyat(BUGUN + timedelta(days=5)))
        self.assertIn("hava_tahmini_eksik", r["risk_nedenleri"])
        self.assertEqual(r["hava"]["dayanak"], "hava_verisi_eksik")


class UctanUcaTestleri(unittest.TestCase):
    def _calistir(self, p, satirlar, **ek):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "a1.json").write_text(json.dumps(p), encoding="utf-8")
            with (tmp / "s.csv").open("w", newline="", encoding="utf-8") as f:
                y = csv.DictWriter(f, fieldnames=list(satirlar[0]))
                y.writeheader()
                y.writerows(satirlar)
            kod, sonuc = ajan2_risk.calistir(
                tmp / "a1.json", tmp / "s.csv", tmp / "ajan2.json", referans_tarih=BUGUN, **ek)
            tablo = []
            if kod == 0:
                with (tmp / "ajan2_risk.csv").open(encoding="utf-8", newline="") as f:
                    tablo = list(csv.DictReader(f))
            return kod, sonuc, tablo

    def test_yol_verisi_alinamadiginda_zincir_devam_eder(self):
        p = paket(hava_tahmini=acik_hava("Istanbul", "Ankara"), yol_verisi_durumu="alinamadi")
        del p["veri"]["kgm_yol_durumu"]
        kod, sonuc, _ = self._calistir(p, [sevkiyat()], hesap_surumu="v2")
        self.assertEqual((kod, sonuc["ozet"]["yol_verisi_durumu"]), (0, "alinamadi"))
        self.assertNotIn("KGM", {k["kaynak"] for k in sonuc["kaynaklar"]})

    def test_varsayilan_hesap_v2dir(self):
        kod, sonuc, _ = self._calistir(paket(hava_tahmini=acik_hava("Istanbul", "Ankara")), [sevkiyat()])
        self.assertEqual((kod, sonuc["ozet"]["hesap_surumu"]), (0, "v2"))

    def test_sabit_baz_yakit_fiyati_yoktur(self):
        """#132: Fiyat düzeyi tek başına puan ya da ücret değiştirmez; yalnız güzergâh içindeki fark önemlidir."""
        for surum in ("v1", "v2"):
            for fiyat in (60.0, 85.0, 200.0):
                with self.subTest(surum=surum, fiyat=fiyat):
                    p = paket(fiyatlar={"Istanbul": fiyat, "Ankara": fiyat},
                              hava_tahmini=acik_hava("Istanbul", "Ankara"))
                    r = ajan2_risk.isle_risk_analizi(p, [sevkiyat()], hesap_surumu=surum)["sevkiyat_riskleri"][0]
                    self.assertNotIn("yuksek_akaryakit_maliyeti", r["risk_nedenleri"])
                    self.assertEqual(float(r["yakit_etkili_ucret_tl"]), 10000.0)

    def test_yol_bolumu_isaretsiz_eksikse_yine_reddedilir(self):
        p = paket()
        del p["veri"]["kgm_yol_durumu"]
        self.assertEqual(self._calistir(p, [sevkiyat()])[0], 2)

    def test_csvde_sure_parcalari_ve_istege_bagli_arac_sutunu(self):
        p = paket(guzergah_sureleri=[guzergah("Istanbul", "Ankara", 476, 437)])
        kod, _, tablo = self._calistir(p, [sevkiyat(arac_tipi="")])
        self.assertEqual(kod, 0)
        self.assertEqual((tablo[0]["surus_dk"], tablo[0]["mola_dk"], tablo[0]["dinlenme_dk"]), ("437", "45", "0"))
        self.assertIn("Toplam 12 sa 02 dk", tablo[0]["sure_aciklamasi"])

    def test_bozuk_ek_bolum_reddedilir(self):
        for bolum, kayit in (("guzergah_sureleri", guzergah("A", "B", 476, 0)),
                             ("guzergah_sureleri", guzergah("A", "B", "nan", 10)),
                             ("hava_tahmini", {**tahmin("A", BUGUN), "kar_cm": None})):
            with self.subTest(bolum=bolum):
                kod, red, _ = self._calistir(paket(**{bolum: [kayit]}), [sevkiyat()])
                self.assertEqual((kod, red["durum"]), (2, "red"))
                self.assertIn(bolum, red["sorunlu_alanlar"][0])


class KapaliYolTestleri(unittest.TestCase):
    """#141: kapalı yol yalnız o yoldan geçen sefere yazılır. Çizgiler PR #139 kayıtlarından seyreltildi."""

    ROTALAR = json.loads((KOK / "tests" / "rota_cizgileri_ornek.json").read_text(encoding="utf-8"))
    TABLO = h.yol_konumlari_oku(ajan2_risk.VARSAYILAN_YOL_KONUMLARI)

    def _analiz(self, yollar, *seferler, rotalar=None, durum="kapali"):
        kgm = [{"guzergah": y, "durum": durum, "kaynak_url": URL, "erisim_tarihi": BUGUN.isoformat()} for y in yollar]
        iller = {il for sefer in seferler for il in sefer}
        p = paket(kgm=kgm, hava_tahmini=acik_hava(*iller),
                  guzergah_sureleri=list(self.ROTALAR.values()) if rotalar is None else rotalar)
        return v2(p, *(sevkiyat(cikis=c, varis=v) for c, v in seferler))

    def _etkilenen(self, yol, *seferler):
        sonuclar = self._analiz([yol], *seferler)["sevkiyat_riskleri"]
        return [any(n.startswith("kgm_") for n in r["risk_nedenleri"]) for r in sonuclar]

    def test_hadim_alanya_ustunden_gecmeyen_seferi_etkilemez(self):
        seferler = (("Izmir", "Antalya"), ("Trabzon", "Antalya"), ("Adana", "Antalya"))
        self.assertEqual(self._etkilenen("Hadim-Alanya (42-65, Ermenek 37. Şube)", *seferler), [False] * 3)
        for r in self._analiz(["Hadim-Alanya (42-65)"], *seferler)["sevkiyat_riskleri"]:
            self.assertEqual((r["risk_puani"], r["ek_gecikme_saat"]), (0, 0.0))
            self.assertNotIn("KGM", [d["kaynak"] for d in r["dayanak_kaynaklar"]])

    def test_pozanti_yalniz_ustunden_gecen_seferi_etkiler(self):
        self.assertEqual(self._etkilenen("Pozantı Kavşağı (Ankara-Niğde Otoyolu)",
                                         ("Ankara", "Adana"), ("Adana", "Ankara"), ("Istanbul", "Izmir")),
                         [True, True, False])

    def test_alacabel_ankara_antalya_seferini_etkilemez(self):
        self.assertEqual(self._etkilenen("SEYDİŞEHİR-AKSEKİ (ALACABEL GEÇİDİ) (695-08)", ("Ankara", "Antalya")), [False])

    def test_ayni_yolun_iki_kesimi_bir_kez_puanlanir(self):
        r = self._analiz(["AKŞEHİR-BAĞKONAK (695-04)", "AKŞEHİR-BAĞKONAK (695-05)"],
                         ("Ankara", "Antalya"))["sevkiyat_riskleri"][0]
        self.assertEqual((r["risk_puani"], r["ek_gecikme_saat"]), (35, 12.0))
        self.assertEqual(sum(d["kaynak"] == "KGM" for d in r["dayanak_kaynaklar"]), 2)

    def test_koordinati_bilinmeyen_yolda_tahmin_yapilmaz(self):
        a = self._analiz(["Ankara-Bilinmeyen Yolu"], ("Ankara", "Adana"))
        self.assertEqual(a["sevkiyat_riskleri"][0]["risk_puani"], 0)
        yazilan = a["ozet"]["etkisi_hesaplanamayan_yollar"]
        self.assertEqual([y["guzergah"] for y in yazilan], ["Ankara-Bilinmeyen Yolu"])
        self.assertIn("etkisi hesaplanamadı", yazilan[0]["neden"])

    def test_rota_cizgisi_yoksa_sehir_adindan_tahmin_yapilmaz(self):
        r = self._analiz(["Pozantı Kavşağı"], ("Ankara", "Adana"), rotalar=[])["sevkiyat_riskleri"][0]
        self.assertEqual((r["risk_puani"], r["yol_kontrolu"]["yontem"]), (0, "rota_cizgisi_yok"))

    def test_yolun_bir_kismi_rotadaysa_belirsiz_yazilir(self):
        cizgi = [[39.0, 30.0], [39.0, 31.0]]
        self.assertEqual(h.kapali_yol_etkisi([(39.0, 30.5), (39.01, 30.6)], cizgi)[0], "etkilenir")
        self.assertEqual(h.kapali_yol_etkisi([(39.0, 30.5), (39.5, 30.5)], cizgi)[0], "belirsiz")
        self.assertEqual(h.kapali_yol_etkisi([(39.5, 30.5)], cizgi)[0], "etkilenmez")

    def test_uzaklik_iki_nokta_arasindaki_parcaya_olculur(self):
        self.assertAlmostEqual(h.cizgiye_uzaklik_km((39.02, 30.5), [[39.0, 30.0], [39.0, 31.0]]), 2.2, places=1)

    def test_bozuk_rota_cizgisi_reddedilir(self):
        for bozuk in ([], [[39.0, 30.0]], [[39.0, 30.0], ["x", 31.0]], [[39.0, 30.0], [139.0, 31.0]]):
            with self.subTest(bozuk=bozuk), self.assertRaises(ajan2_risk.GeriGonderimHatasi):
                ajan2_risk._rota_cizgisi_dogrula(bozuk, "rota_cizgisi")

    def test_ekli_yol_adi_da_bulunur(self):
        kayit = h.yol_konumu_bul("Aydın-Denizli Otoyolunun 0-1 ile 16-17.km.leri", self.TABLO, norm)
        self.assertEqual(kayit["yol"], "Aydın-Denizli Otoyolu")

    def test_tablodaki_yollar_kendi_adiyla_bulunur(self):
        for satir in self.TABLO:
            with self.subTest(yol=satir["yol"]):
                self.assertIs(h.yol_konumu_bul(satir["yol"], self.TABLO, norm), satir)


class AlternatifGuzergahTestleri(unittest.TestCase):
    """#168: kapalı yolda sabit 12 saat yerine alternatif yolun gerçek farkı."""

    YOLLAR = [
        {"yol": "A", "anahtarlar": [frozenset({"kapaligecit"})], "noktalar": [(39.0, 30.5)]},
        {"yol": "B", "anahtarlar": [frozenset({"ikincigecit"})], "noktalar": [(39.5, 30.5)]},
    ]
    NORMAL = guzergah("Ankara", "Adana", 490, 420, rota_cizgisi=[[39.0, 30.0], [39.0, 31.0]])
    FIYATLAR = {"Ankara": 92.0, "Adana": 90.0}

    def _alternatif(self, km=560, dk=480, enlem=39.5, **ek):
        return guzergah("Ankara", "Adana", km, dk, **{"rota_cizgisi": [[enlem, 30.0], [enlem, 31.0]], **ek})

    def _sonuc(self, alternatifler, yollar=(("KAPALIGECIT", "kapali"),), **sefer):
        kgm = [{"guzergah": y, "durum": d, "kaynak_url": URL, "erisim_tarihi": BUGUN.isoformat()} for y, d in yollar]
        p = paket(kgm=kgm, fiyatlar=self.FIYATLAR, hava_tahmini=acik_hava("Ankara", "Adana"),
                  guzergah_sureleri=[self.NORMAL], alternatif_guzergahlar=alternatifler)
        s = sevkiyat(**{"cikis": "Ankara", "varis": "Adana", **sefer})
        return tek(p, s, yol_konumlari=self.YOLLAR, araclar=ARACLAR)

    def test_ek_sure_iki_yolun_farkidir_puan_degismez(self):
        r, eski = self._sonuc([self._alternatif()]), self._sonuc([])
        self.assertEqual((r["ek_gecikme_saat"], r["sure_dokumu"]["gecikme_dk"]), (1.0, 60))
        self.assertEqual((eski["ek_gecikme_saat"], r["risk_puani"]), (12.0, eski["risk_puani"]))
        self.assertEqual(r["alternatif_guzergah"]["durum"], "kullanildi")
        self.assertEqual((r["alternatif_guzergah"]["ek_mesafe_km"], r["alternatif_guzergah"]["ek_sure_dk"]), (70, 60))

    def test_dokuz_saati_asan_alternatifte_dinlenme_de_eklenir(self):
        r = self._sonuc([self._alternatif(dk=560)])
        self.assertEqual(r["sure_dokumu"]["gecikme_dk"], 560 - 420 + 660)
        self.assertEqual(r["sure_dokumu"]["toplam_dk"], 560 + 45 + 660 + 240)

    def test_yakit_alternatif_mesafeyle_hesaplanir(self):
        r, eski = self._sonuc([self._alternatif()]), self._sonuc([])
        self.assertEqual((r["yakit"]["tuketim"]["mesafe_km"], eski["yakit"]["tuketim"]["mesafe_km"]), (560, 490))
        self.assertAlmostEqual(
            r["yakit"]["tuketim"]["yakit_litre"] / eski["yakit"]["tuketim"]["yakit_litre"], 560 / 490, places=3)
        self.assertEqual(float(r["yakit_etkili_ucret_tl"]), 10000 + r["yakit"]["tuketim"]["ucrete_eklenen_tl"])

    def test_alternatif_kullanilamazsa_12_saat_ve_neden_yazilir(self):
        durumlar = {
            "alternatif yok": [],
            "rota çizgisi yok": [self._alternatif(rota_cizgisi=None)],
            "km'den yakın": [self._alternatif(enlem=39.01)],
        }
        for neden, alternatifler in durumlar.items():
            with self.subTest(neden=neden):
                r = self._sonuc(alternatifler)
                self.assertEqual((r["ek_gecikme_saat"], r["alternatif_guzergah"]["durum"]), (12.0, "bulunamadi"))
                self.assertIn(neden, r["alternatif_guzergah"]["neden"])
                self.assertEqual(r["yakit"]["tuketim"]["mesafe_km"], 490)

    def test_alternatif_baska_kapali_yola_girmez_tek_serit_eklenir(self):
        kapali = self._sonuc([self._alternatif()], (("KAPALIGECIT", "kapali"), ("IKINCIGECIT", "kapali")))
        self.assertEqual(kapali["ek_gecikme_saat"], 12.0)
        serit = self._sonuc([self._alternatif()], (("KAPALIGECIT", "kapali"), ("IKINCIGECIT", "tek_serit")))
        self.assertEqual(serit["ek_gecikme_saat"], 5.0)

    def test_en_kisa_uygun_alternatif_secilir_ve_sure_eksiye_dusmez(self):
        r = self._sonuc([self._alternatif(dk=500), self._alternatif(dk=450), self._alternatif(dk=430, enlem=39.0)])
        self.assertEqual(r["alternatif_guzergah"]["surus_dk"], 450)
        self.assertEqual(self._sonuc([self._alternatif(dk=400)])["ek_gecikme_saat"], 0.0)

    def test_ters_yon_ve_yalniz_bultenin_gunu(self):
        ters = self._sonuc([self._alternatif()], cikis="Adana", varis="Ankara")
        self.assertEqual(ters["ek_gecikme_saat"], 1.0)
        for r in (self._sonuc([self._alternatif()], gun=BUGUN + timedelta(days=1)),
                  self._sonuc([self._alternatif()], yollar=())):
            self.assertEqual(r["ek_gecikme_saat"], 0.0)
            self.assertNotIn("alternatif_guzergah", r)

    def test_eksik_alanli_alternatif_reddedilir(self):
        bozuk = self._alternatif()
        del bozuk["surus_dk"]
        with self.assertRaises(ajan2_risk.GeriGonderimHatasi):
            ajan2_risk._ek_bolumleri_dogrula({"alternatif_guzergahlar": [bozuk]})


class FeribotKaraTestleri(unittest.TestCase):
    """#143: rota çizgileri Issue'daki yöntemle Valhalla'dan alınıp seyreltildi; ücretler Issue'daki tarifedir."""

    ROTALAR = json.loads((KOK / "tests" / "feribot_rotalari_ornek.json").read_text(encoding="utf-8"))
    ARACLAR = [
        {**ARACLAR[1], "aks_sayisi": 2},  # 8 ton yükle toplam 16 ton, 26,4 L/100 km (Issue örneği)
        {"arac_tipi": "tir", "bos_agirlik_kg": 14000.0, "kapasite_kg": 26000.0,
         "bos_tuketim_l100km": 24.0, "dolu_tuketim_l100km": 34.0, "aks_sayisi": 5},
    ]
    CSV = """gecis,arac_sinifi,aks_sayisi,ucret_tl,gecerlilik_tarihi,kaynak_url
osmangazi_koprusu,2. sınıf,2,1870,2026-07-01,https://example.org/kgm
osmangazi_koprusu,2. sınıf,2,9999,2027-01-01,https://example.org/kgm
osmangazi_koprusu,4. sınıf,5,2950,2026-07-01,https://example.org/kgm
altinova_cikisi,2. sınıf,2,105,2026-07-01,https://example.org/kgm
altinova_cikisi,4. sınıf,5,165,2026-07-01,https://example.org/kgm
eskihisar_topcular,Kamyon 2 Aks,2,1610,2026-07-01,https://example.org/ido
eskihisar_topcular,Tır,5,2250,2026-07-01,https://example.org/ido
"""

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "ucret.csv"
            yol.write_text(cls.CSV, encoding="utf-8")
            cls.UCRETLER = h.gecis_ucretleri_oku(yol)

    def _sonuc(self, varis, ucretler=None, araclar=None, feribot=True, kgm=(), cikis="Istanbul", **ek):
        bolumler = {"guzergah_sureleri": self.ROTALAR["kara"]}
        if feribot:
            bolumler["feribot_guzergahlari"] = self.ROTALAR["feribot"]
        p = paket(kgm=kgm, hava_tahmini=acik_hava("Istanbul", "Ankara", varis), **bolumler)
        return tek(p, sevkiyat(cikis=cikis, varis=varis, **ek), analiz_gunu=BUGUN,
                   araclar=self.ARACLAR if araclar is None else araclar,
                   gecis_ucretleri=self.UCRETLER if ucretler is None else ucretler)

    def test_issue_143_ornek_tablosu(self):
        beklenen = {"Bursa": (7322, 6620, 702, 32, "feribot"), "Izmir": (14946, 14245, 702, 32, "feribot"),
                    "Antalya": (18328, 19219, -891, 44, "kara")}
        for varis, (kara, feribot, fark, sure, oneri) in beklenen.items():
            with self.subTest(varis=varis):
                g = self._sonuc(varis)["gecis_karsilastirma"]
                # Tablo yuvarlanmamış km ile hesaplanmış; tam km ile fark en çok ±15 TL.
                self.assertAlmostEqual(g["kara"]["toplam_tl"], kara, delta=15)
                self.assertAlmostEqual(g["feribot"]["toplam_tl"], feribot, delta=15)
                self.assertAlmostEqual(g["kar_farki_tl"], fark, delta=15)
                self.assertEqual((g["sure_farki_dk"], g["oneri"]), (sure, oneri))

    def test_kopru_rota_cizgisinden_bulunur(self):
        self.assertEqual(self._sonuc("Bursa")["gecis_karsilastirma"]["kara"]["gecisler"],
                         ["Osmangazi Köprüsü", "Altınova çıkışı"])
        self.assertEqual(self._sonuc("Antalya")["gecis_karsilastirma"]["kara"]["gecis_ucreti_tl"], 0)

    def test_kamyon_ve_tir_farkli_ucret_oder(self):
        kamyon, tir = (self._sonuc("Bursa", arac_tipi=t)["gecis_karsilastirma"] for t in ("kamyon", "tir"))
        self.assertEqual((kamyon["kara"]["gecis_ucreti_tl"], kamyon["feribot"]["gecis_ucreti_tl"]), (1975, 1610))
        self.assertEqual((tir["kara"]["gecis_ucreti_tl"], tir["feribot"]["gecis_ucreti_tl"]), (3115, 2250))
        self.assertEqual(tir["arac_sinifi"], {"kopru": "4. sınıf", "feribot": "Tır"})

    def test_oneri_cumlesi_ve_ucret_tarihi(self):
        g = self._sonuc("Bursa")["gecis_karsilastirma"]
        self.assertRegex(g["oneri_aciklamasi"], r"^Feribot 695 TL ucuz, ancak en az 32 dakika daha geç\.$")
        self.assertEqual(g["ucret_tarihi"], "2026-07-01")  # 2027 tarifesi henüz geçerli değil
        self.assertRegex(self._sonuc("Antalya")["gecis_karsilastirma"]["oneri_aciklamasi"], r"^Kara \d+ TL ucuz")

    def test_feribot_onerilirse_sure_feribotlu_guzergahla_hesaplanir(self):
        sure = self._sonuc("Bursa")["sure_dokumu"]
        self.assertEqual((sure["mesafe_km"], sure["surus_dk"], sure["feribot_gecis_dk"]), (213, 197, 34))
        self.assertEqual(sure["toplam_dk"], 197 + 34 + 240)
        self.assertIn("feribot geçişi", sure["aciklama"])
        self.assertNotIn("feribot_gecis_dk", self._sonuc("Antalya")["sure_dokumu"])

    def test_gecis_suresi_ajan1_kaydindan_alinir(self):
        feribot = {**self.ROTALAR["feribot"][0], "gecis_dk": 50}
        kara = next(k for k in self.ROTALAR["kara"] if k["varis"] == feribot["varis"])
        g = h.gecis_karsilastir(kara, feribot, self.ARACLAR[0], 8000, 89.2, self.UCRETLER, BUGUN)
        self.assertEqual(g["feribot"]["sure_dk"], feribot["surus_dk"] + 50)

    def test_kapali_yol_onerilen_guzergaha_gore_kontrol_edilir(self):
        kopru = {"guzergah": "Osmangazi Köprüsü", "durum": "kapali", "kaynak_url": URL,
                 "erisim_tarihi": BUGUN.isoformat()}
        yol = [{"yol": "Köprü", "anahtarlar": [frozenset({"osmangazi"})], "noktalar": [h.OSMANGAZI_KOPRUSU]}]
        p = paket(kgm=[kopru], hava_tahmini=acik_hava("Istanbul", "Bursa"), guzergah_sureleri=self.ROTALAR["kara"],
                  feribot_guzergahlari=self.ROTALAR["feribot"])
        ortak = {"analiz_gunu": BUGUN, "araclar": self.ARACLAR, "yol_konumlari": yol}
        self.assertEqual(tek(p, sevkiyat(varis="Bursa"), gecis_ucretleri=self.UCRETLER, **ortak)["ek_gecikme_saat"], 0)
        self.assertEqual(tek(p, sevkiyat(varis="Bursa"), **ortak)["ek_gecikme_saat"], 12)

    def test_hesaplanamayan_taraf_null_ve_oneri_yok(self):
        g = self._sonuc("Bursa", feribot=False)["gecis_karsilastirma"]
        self.assertEqual((g["feribot"], g["oneri"], g["kar_farki_tl"]), (None, None, None))
        self.assertIsNotNone(g["kara"])
        self.assertIn("Feribot güzergâhı", g["eksik"])
        ucretsiz = self._sonuc("Bursa", ucretler=[])["gecis_karsilastirma"]
        self.assertIn("ücreti kamyon için tabloda yok", ucretsiz["eksik"])
        akssiz = self._sonuc("Bursa", araclar=[ARACLAR[1]])["gecis_karsilastirma"]
        self.assertIn("aks sayısı yok", akssiz["eksik"])

    def test_istanbul_disinda_ve_v1de_alan_yok(self):
        self.assertNotIn("gecis_karsilastirma", self._sonuc("Antalya", cikis="Ankara"))
        p = paket(guzergah_sureleri=self.ROTALAR["kara"], feribot_guzergahlari=self.ROTALAR["feribot"])
        r = ajan2_risk.isle_risk_analizi(p, [sevkiyat(varis="Bursa")])["sevkiyat_riskleri"][0]
        self.assertNotIn("gecis_karsilastirma", r)

    def test_arac_tipine_ozel_tarife_once_gelir(self):
        ozel = {**self.UCRETLER[0], "arac_tipi": "kamyonet", "ucret_tl": 1000.0}
        arac = {"arac_tipi": "kamyonet", "aks_sayisi": 2}
        self.assertEqual(h.gecis_ucreti_bul([ozel] + self.UCRETLER, "osmangazi_koprusu", arac, BUGUN)["ucret_tl"], 1000)


if __name__ == "__main__":
    unittest.main()
