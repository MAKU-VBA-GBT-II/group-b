"""
Ajan 1 (Web Veri Toplayıcı) birim ve sözleşme testleri — İnşa Haftası 2 (#86).
"""

import datetime
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "src"))

import ajan1_alma  # noqa: E402
import ajan2_risk  # noqa: E402


def _ornek_toplayici(basarili=True, hata_kodu="ERR_EMPTY_RESULT"):
    """Canlı tarayıcı çağrısını deterministik olarak taklit eden test toplayıcısı."""
    cagrilar = []

    def _fn(hedef_kaynaklar, bugun_str, **kwargs):
        cagrilar.append(sorted(hedef_kaynaklar))
        if not basarili:
            raise ajan1_alma.ToplamaHatasi(
                "Test: hedef kaynak boş döndü",
                sorunlu_alanlar=["veri.kgm_yol_durumu"],
                hata_kodu=hata_kodu,
            )
        sonuc = {}
        ham = {}
        if "mgm" in hedef_kaynaklar:
            sonuc["mgm_uyarilari"] = [
                {
                    "il": "Bursa",
                    "seviye": "sari",
                    "tur": "renk_sari_bugun",
                    "kaynak": "MGM",
                    "kaynak_url": ajan1_alma.MGM_URLS["bugun"],
                    "erisim_tarihi": bugun_str,
                }
            ]
            ham["mgm"] = {"bugun": {"url": ajan1_alma.MGM_URLS["bugun"], "erisim_tarihi": bugun_str, "renkler": {"Bursa": "rgb(247, 247, 57)"}}}
        if "kgm" in hedef_kaynaklar:
            sonuc["kgm_yol_durumu"] = [
                {
                    "guzergah": "Ovit Dağı Geçidi (53-35)",
                    "durum": "kapali",
                    "neden": "kar_ve_tipi",
                    "kaynak": "KGM",
                    "kaynak_url": ajan1_alma.KGM_URL,
                    "erisim_tarihi": bugun_str,
                }
            ]
            ham["kgm"] = {"tablo": [{"yol_adi": "Ovit Dağı Geçidi"}], "bulten": []}
        if "akaryakit" in hedef_kaynaklar:
            sonuc["akaryakit_fiyatlari"] = [
                {
                    "il": il,
                    "urun": "motorin",
                    "fiyat_tl": 92.5,
                    "birim": "TL/LT",
                    "kaynak": "AKARYAKIT",
                    "kaynak_url": ajan1_alma.AKARYAKIT_URL,
                    "erisim_tarihi": bugun_str,
                }
                for il in ajan1_alma.HEDEF_AKARYAKIT_ILLERI.values()
            ]
            ham["akaryakit"] = [{"sehir": "ANKARA", "fiyat_metin": "92.50"}]
        return sonuc, ham

    return _fn, cagrilar


class Ajan1AyristirmaTestleri(unittest.TestCase):
    def test_mgm_renk_esleme(self):
        self.assertIsNone(ajan1_alma.mgm_renk_esle("rgb(29, 206, 125)"))
        self.assertEqual(ajan1_alma.mgm_renk_esle("rgb(247, 247, 57)"), "sari")
        self.assertEqual(ajan1_alma.mgm_renk_esle("rgb(255, 165, 0)"), "turuncu")
        self.assertEqual(ajan1_alma.mgm_renk_esle("rgb(230, 30, 30)"), "kirmizi")

    def test_kgm_bulten_siniflandirma(self):
        kapali = ajan1_alma.kgm_bulten_siniflandir(
            "Tosya-İskilip yolu 18-22. km arasında köprü yapımı nedeniyle ulaşım trafiğe kapatılmıştır."
        )
        self.assertEqual(kapali[0], "kapali")

        tek_serit = ajan1_alma.kgm_bulten_siniflandir(
            "İzmir-Aydın Otoyolunun Torbalı Köprüsü Aydın istikametinde sağ ve emniyet şeridi trafiğe kapatılarak ulaşım sol ve orta şeritten sağlanmaktadır."
        )
        self.assertEqual(tek_serit[0], "tek_serit")

        dikkat = ajan1_alma.kgm_bulten_siniflandir(
            "Niğde-Pozantı Otoyolunun 2-3. km arasında derz onarım çalışması nedeniyle sürücülerin trafik işaret ve işaretçilerine dikkat etmeleri gerekmektedir."
        )
        self.assertIsNone(dikkat)

    def test_petrol_ofisi_fiyat_ayristir(self):
        self.assertEqual(ajan1_alma.petrol_ofisi_fiyat_ayristir("91.50\n TL/LT"), 91.5)
        self.assertEqual(ajan1_alma.petrol_ofisi_fiyat_ayristir("92,60"), 92.6)
        self.assertIsNone(ajan1_alma.petrol_ofisi_fiyat_ayristir("0.00"))


class Ajan1CekirdekVeRedTestleri(unittest.TestCase):
    def test_kaynak_sec_redden_hedefli_secim(self):
        self.assertEqual(
            ajan1_alma.kaynak_sec_redden({
                "hata_kodu": "ERR_UNIT_MISMATCH",
                "sorunlu_alanlar": ["veri.akaryakit_fiyatlari[0].birim"],
                "gerekce": "Birim uyumsuzluğu: TL/LT bekleniyor.",
            }),
            {"akaryakit"},
        )
        self.assertEqual(
            ajan1_alma.kaynak_sec_redden({
                "hata_kodu": "ERR_INVALID_URL",
                "sorunlu_alanlar": ["veri.kgm_yol_durumu[0].kaynak_url"],
                "gerekce": "KGM kaynak_url geçersiz.",
            }),
            {"kgm"},
        )
        self.assertEqual(
            ajan1_alma.kaynak_sec_redden({
                "hata_kodu": "ERR_STALE_DATA",
                "sorunlu_alanlar": ["uretim_zamani"],
                "gerekce": "Ajan 1 verisi bayat.",
            }),
            {"mgm", "kgm", "akaryakit"},
        )

    def test_basarili_paket_ve_ajan2_dogrulama_uyumu(self):
        toplayici, cagrilar = _ornek_toplayici(basarili=True)
        bugun = datetime.date(2026, 12, 7)
        with tempfile.TemporaryDirectory() as tmp:
            cikti = Path(tmp) / "runs" / "oturum-1" / "ajan1.json"
            ham = Path(tmp) / "ajan1_ham.json"
            kod, paket = ajan1_alma.calistir(
                cikti_yolu=cikti,
                ham_cikti_yolu=ham,
                ekran_cikti_yolu=None,
                bugun=bugun,
                toplayici_fn=toplayici,
            )
            self.assertEqual(kod, 0)
            self.assertEqual(cagrilar, [["akaryakit", "kgm", "mgm"]])
            self.assertTrue(cikti.exists())
            self.assertEqual(paket["durum"], "onay")
            self.assertEqual(paket["kaynak_ajan"], "Ajan_1_WebToplayici")
            self.assertEqual(paket["hedef_ajan"], "Ajan_2_RiskAnaliz")

            # Ajan 2 sözleşme/alma doğrulamasından sorunsuz geçmeli
            ajan1_veri, _ = ajan2_risk.al_ve_dogrula(
                str(cikti),
                str(KOK / "data" / "lojistik_sevkiyat_g3_ornek.csv"),
                referans_tarih=bugun,
            )
            self.assertEqual(ajan1_veri["mesaj_id"], paket["mesaj_id"])

    def test_toplama_hatasinda_red_zarfi_ve_cikis_2(self):
        toplayici, _ = _ornek_toplayici(basarili=False, hata_kodu="ERR_SCRAPE_TIMEOUT")
        with tempfile.TemporaryDirectory() as tmp:
            cikti = Path(tmp) / "runs" / "oturum-hata" / "ajan1.json"
            kod, zarf = ajan1_alma.calistir(
                cikti_yolu=cikti,
                ham_cikti_yolu=None,
                ekran_cikti_yolu=None,
                bugun=datetime.date(2026, 12, 7),
                toplayici_fn=toplayici,
            )
            self.assertEqual(kod, 2)
            self.assertFalse(cikti.exists())
            beklenen_red = cikti.parent / "ajan1_red.json"
            self.assertTrue(beklenen_red.exists())
            self.assertEqual(zarf["durum"], "red")
            self.assertEqual(zarf["hata_kodu"], "ERR_SCRAPE_TIMEOUT")

    def test_red_json_yalnizca_ilgili_kaynagi_yeniden_toplar(self):
        bugun = datetime.date(2026, 12, 7)
        with tempfile.TemporaryDirectory() as tmp:
            onceki_yol = Path(tmp) / "onceki_ajan1.json"
            onceki_paket = {
                "mesaj_id": "MSG-G3-20261207-A1-001",
                "uretim_zamani": "2026-12-07T08:00:00Z",
                "kaynak_ajan": "Ajan_1_WebToplayici",
                "hedef_ajan": "Ajan_2_RiskAnaliz",
                "durum": "onay",
                "veri": {
                    "mgm_uyarilari": [
                        {
                            "il": "Edirne",
                            "seviye": "sari",
                            "tur": "renk_sari_bugun",
                            "kaynak": "MGM",
                            "kaynak_url": ajan1_alma.MGM_URLS["bugun"],
                            "erisim_tarihi": "2026-12-07",
                        }
                    ],
                    "kgm_yol_durumu": [
                        {
                            "guzergah": "Test Geçidi",
                            "durum": "kapali",
                            "neden": "kar_ve_tipi",
                            "kaynak": "KGM",
                            "kaynak_url": ajan1_alma.KGM_URL,
                            "erisim_tarihi": "2026-12-07",
                        }
                    ],
                    "akaryakit_fiyatlari": [
                        {
                            "il": "Ankara",
                            "urun": "motorin",
                            "fiyat_tl": 90.0,
                            "birim": "USD/GAL",
                            "kaynak": "AKARYAKIT",
                            "kaynak_url": ajan1_alma.AKARYAKIT_URL,
                            "erisim_tarihi": "2026-12-07",
                        }
                    ],
                },
            }
            onceki_yol.write_text(json.dumps(onceki_paket), encoding="utf-8")

            red_yol = Path(tmp) / "red-1.json"
            red_yol.write_text(
                json.dumps({
                    "mesaj_id": "MSG-G3-20261207-RED-001",
                    "durum": "red",
                    "hedef_ajan": "Ajan_1_WebToplayici",
                    "gerekce": "Akaryakıt birim uyumsuzluğu: USD/GAL bulundu.",
                    "sorunlu_alanlar": ["veri.akaryakit_fiyatlari[0].birim"],
                    "hata_kodu": "ERR_UNIT_MISMATCH",
                }),
                encoding="utf-8",
            )

            cikti_yol = Path(tmp) / "ajan1_yeni.json"
            toplayici, cagrilar = _ornek_toplayici(basarili=True)
            kod, yeni_paket = ajan1_alma.calistir(
                cikti_yolu=cikti_yol,
                ham_cikti_yolu=None,
                ekran_cikti_yolu=None,
                red_json_yolu=red_yol,
                onceki_cikti_yolu=onceki_yol,
                bugun=bugun,
                toplayici_fn=toplayici,
            )
            self.assertEqual(kod, 0)
            self.assertEqual(cagrilar, [["akaryakit"]])
            self.assertEqual(yeni_paket["mesaj_id"], "MSG-G3-20261207-A1-002")
            self.assertEqual(yeni_paket["veri"]["mgm_uyarilari"][0]["il"], "Edirne")
            self.assertEqual(yeni_paket["veri"]["kgm_yol_durumu"][0]["guzergah"], "Test Geçidi")
            self.assertEqual(len(yeni_paket["veri"]["akaryakit_fiyatlari"]), 8)
            self.assertEqual(yeni_paket["veri"]["akaryakit_fiyatlari"][0]["birim"], "TL/LT")

    def test_red_sonrasi_bayat_korunan_veri_de_yenilenir(self):
        bugun = datetime.date(2026, 12, 7)
        with tempfile.TemporaryDirectory() as tmp:
            onceki_yol = Path(tmp) / "onceki_bayat.json"
            onceki_yol.write_text(
                json.dumps({
                    "mesaj_id": "MSG-G3-20261201-A1-001",
                    "uretim_zamani": "2026-12-01T20:00:00Z",
                    "durum": "onay",
                    "veri": {
                        "mgm_uyarilari": [
                            {"il": "Bursa", "seviye": "sari", "tur": "renk_sari_bugun", "kaynak": "MGM", "kaynak_url": ajan1_alma.MGM_URLS["bugun"], "erisim_tarihi": "2026-12-01"}
                        ],
                        "kgm_yol_durumu": [],
                        "akaryakit_fiyatlari": [],
                    },
                }),
                encoding="utf-8",
            )
            red_yol = Path(tmp) / "red-1.json"
            red_yol.write_text(
                json.dumps({
                    "mesaj_id": "MSG-G3-20261207-RED-001",
                    "durum": "red",
                    "gerekce": "Akaryakıt listesi boş.",
                    "sorunlu_alanlar": ["veri.akaryakit_fiyatlari"],
                    "hata_kodu": "ERR_EMPTY_RESULT",
                }),
                encoding="utf-8",
            )
            toplayici, cagrilar = _ornek_toplayici(basarili=True)
            kod, _ = ajan1_alma.calistir(
                cikti_yolu=Path(tmp) / "ajan1.json",
                ham_cikti_yolu=None,
                ekran_cikti_yolu=None,
                red_json_yolu=red_yol,
                onceki_cikti_yolu=onceki_yol,
                bugun=bugun,
                toplayici_fn=toplayici,
            )
            self.assertEqual(kod, 0)
            self.assertEqual(cagrilar, [["akaryakit", "kgm", "mgm"]])

    def test_goreceli_yol_repo_kokunden_cozulur(self):
        cozulen = ajan1_alma.repo_yolu_coz("runs/test-123/ajan1.json")
        self.assertEqual(cozulen, KOK / "runs" / "test-123" / "ajan1.json")

    def test_yeniden_deneme_gecici_hatayi_asar(self):
        sayac = {"n": 0}

        def _gecici_hata():
            sayac["n"] += 1
            if sayac["n"] < 2:
                raise TimeoutError("sayfa zaman asimi")
            return "basarili"

        sonuc = ajan1_alma._yeniden_dene("Test", "veri.mgm_uyarilari", _gecici_hata, deneme_sayisi=3, bekleme_sn=0.01)
        self.assertEqual(sonuc, "basarili")
        self.assertEqual(sayac["n"], 2)


class Ajan1TarayiciYokTestleri(unittest.TestCase):
    """Chromium kurulu değilken Ajan 1 çökmemeli; standart red zarfı + anlaşılır çözüm vermeli."""

    def test_chromium_baslatilamazsa_toplama_hatasi(self):
        from unittest import mock
        import sys
        import types

        class SahteChromium:
            def launch(self, **_):
                raise RuntimeError("BrowserType.launch: Executable doesn't exist at X\nsatir2")

        class SahtePlaywright:
            chromium = SahteChromium()

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

        sahte_modul = types.ModuleType("playwright.sync_api")
        sahte_modul.sync_playwright = lambda: SahtePlaywright()
        sahte_paket = types.ModuleType("playwright")
        with mock.patch.dict(sys.modules, {"playwright": sahte_paket, "playwright.sync_api": sahte_modul}):
            with self.assertRaises(ajan1_alma.ToplamaHatasi) as baglam:
                ajan1_alma.canli_kaynaklari_topla({"mgm"}, "2026-12-14")
        self.assertIn("playwright install chromium", baglam.exception.gerekce)
        self.assertEqual(baglam.exception.hata_kodu, "ERR_SCRAPE_FAILED")


class Ajan1KarSinifiTestleri(unittest.TestCase):
    """#118: "kar" alt dizesi (An-kar-a, Kar-aman, Kar-abük...) kış uyarısı sayılmamalı."""

    def test_sehir_ve_karayolu_adlari_kar_degildir(self):
        metinler = {
            "Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle tek şerit": "yol_yapim_calismasi",
            "Karayolu bakım onarım çalışması": "bakim_onarim",
            "Karabük Safranbolu yapım çalışması": "yol_yapim_calismasi",
            "Karaman-Ereğli yolu asfalt çalışması": "asfalt_yenileme",
            "Kars-Sarıkamış yolunda yapım çalışması": "yol_yapim_calismasi",
        }
        for metin, beklenen in metinler.items():
            with self.subTest(metin=metin):
                self.assertEqual(ajan1_alma._neden_slug_yap(metin), beklenen)
                self.assertNotIn("kar_ve_tipi", ajan1_alma._neden_slug_yap(metin))

    def test_gercek_kar_ve_tipi_maddeleri_yakalanir(self):
        self.assertEqual(ajan1_alma._neden_slug_yap("Kar ve Tipi"), "kar_ve_tipi")
        self.assertEqual(ajan1_alma._neden_slug_yap("Kars-Sarıkamış kar ve tipi nedeniyle kapalı"), "kar_ve_tipi")
        self.assertEqual(ajan1_alma._neden_slug_yap("Kar yağışı nedeniyle ulaşım aksıyor"), "kar_ve_tipi")
        self.assertEqual(ajan1_alma._neden_slug_yap("Karlı yol, buzlanma var"), "kar_ve_tipi")
        self.assertEqual(
            ajan1_alma._neden_slug_yap("Bolu Dağı kar ve tipi nedeniyle tır ve çekicilere kapalı"),
            "kar_ve_tipi_tir_ve_cekici",
        )

    def test_ankara_otoyol_maddesi_kgm_siniflandirmasinda_kar_olmaz(self):
        sonuc = ajan1_alma.kgm_bulten_siniflandir(
            "Ankara-Kırıkkale-Delice Otoyolu yapım çalışmaları nedeniyle sol şeritten trafiğe kapatılmıştır."
        )
        self.assertEqual(sonuc, ("tek_serit", "yol_yapim_calismasi"))


if __name__ == "__main__":
    unittest.main()
