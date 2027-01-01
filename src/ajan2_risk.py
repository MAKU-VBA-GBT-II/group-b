"""
Logistics Intelligence Network (LIN) - Ajan 2 (Sevkiyat & Rota Risk Motoru)
Görev 3: Çok Ajanlı Şirket Programı (Duyuru 10 & docs/veri-sozlugu.md v3.0 uyumlu)
Sorumlu: Aykut Çakıcı (@Aykuutt)
"""

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ajan2_hesap as hesap  # noqa: E402

KOK_DIZIN = Path(__file__).resolve().parent.parent
VERI_DIZINI = KOK_DIZIN / "data"

# #131 ve #132 tabloları; dosya yoksa ilgili hesap yapılmaz ve çıktıda belirtilir.
VARSAYILAN_GUZERGAH_ILLERI = VERI_DIZINI / "guzergah_illeri.csv"
VARSAYILAN_ARAC_TABLOSU = VERI_DIZINI / "arac_tipleri.csv"
# #143: köprü ve feribot ücretleri (v2 feribot/kara karşılaştırması).
VARSAYILAN_GECIS_UCRETLERI = VERI_DIZINI / "gecis_ucretleri.csv"
# #141: bültende geçen yolların koordinatları (v2 kapalı yol kontrolü).
VARSAYILAN_YOL_KONUMLARI = VERI_DIZINI / "kgm_yol_koordinatlari.csv"
HESAP_SURUMLERI = ("v1", "v2")

BEKLENEN_SEVKIYAT_SUTUNLARI = [
    "sevkiyat_id",
    "tarih",
    "cikis_sehri",
    "varis_sehri",
    "tasima_modu",
    "agirlik_kg",
    "mesafe_km",
    "ucret_tl",
    "teslim_suresi_saat",
    "durum",
]

# İsteğe bağlı sütun (#131): yoksa yükü taşıyabilen en küçük araç seçilir.
ISTEGE_BAGLI_SEVKIYAT_SUTUNLARI = ["arac_tipi"]

MGM_RISK_PUANI = {
    "sari": 25,
    "turuncu": 50,
    "kirmizi": 75,
}

KGM_ETKI = {
    "kapali": {"risk": 35, "gecikme_saat": 12.0},
    "tek_serit": {"risk": 15, "gecikme_saat": 4.0},
}

# Yalnız v1; v2 rota çizgisine uzaklığı kullanır (#141).
# KGM bültenlerindeki bilinen geçit/otoyol koridorlarının etkilediği lojistik merkezler
KORIDOR_SEHIR_HARITASI = {
    "pozanti": {"Ankara", "Adana", "Gaziantep"},
    "ankara-nigde": {"Ankara", "Adana", "Gaziantep"},
    "ilgar": {"Trabzon"},
    "soganli": {"Trabzon"},
    "of-caykara": {"Trabzon"},
    "ovit": {"Trabzon"},
    "sahara": {"Trabzon"},
    "bornova": {"Izmir"},
    "izmir": {"Izmir"},
    "edirne": {"Istanbul"},
    "balikesir": {"Bursa", "Izmir"},
    # 7 Aralık KGM bülteni (#95) geçitleri; yalnızca ağdaki 8 merkezin
    # arasındaki karayolu koridorlarına düşenler eşlenir.
    "alacabel": {"Ankara", "Antalya"},  # D695 Konya-Seydişehir-Akseki-Manavgat
    "seydisehir-akseki": {"Ankara", "Antalya"},
    "hadim-alanya": {"Antalya"},
    "inegol-domanic": {"Bursa"},
    "salmankas": {"Trabzon"},  # Trabzon-Gümüşhane-Bayburt
}


class GeriGonderimHatasi(ValueError):
    """Ajan 1 girdisi veya sevkiyat verisi şema/tazelik/birim kuralını ihlal ettiğinde fırlatılır."""

    def __init__(self, gerekce, sorunlu_alanlar=None, hata_kodu="ERR_VALIDATION_FAILED"):
        super().__init__(gerekce)
        self.gerekce = gerekce
        self.sorunlu_alanlar = sorunlu_alanlar or []
        self.hata_kodu = hata_kodu
        # Reddedilen Ajan 1 paketinin mesaj_id'si; al_ve_dogrula doldurur.
        self.referans_mesaj_id = None

    def red_zarfi_olustur(self, referans_mesaj_id=None, hedef_ajan="Ajan_1_WebToplayici"):
        referans_mesaj_id = referans_mesaj_id or self.referans_mesaj_id or "BILINMIYOR"
        zaman_damgasi = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        tarih_kisa = zaman_damgasi[:10].replace("-", "")
        return {
            "mesaj_id": f"MSG-G3-{tarih_kisa}-RED-001",
            "uretim_zamani": zaman_damgasi,
            "kaynak_ajan": "Ajan_2_RiskAnaliz",
            "hedef_ajan": hedef_ajan,
            "referans_mesaj_id": referans_mesaj_id,
            "durum": "red",
            "gerekce": self.gerekce,
            "sorunlu_alanlar": self.sorunlu_alanlar,
            "hata_kodu": self.hata_kodu,
        }


def metin_normallestir(metin):
    """Türkçe karakterleri ASCII karşılıklarına dönüştürür ve küçük harfe çevirir."""
    if not metin:
        return ""
    donusum = str.maketrans("çğıİöşüÇĞÖŞÜ", "cgiiosuCGOSU")
    return str(metin).translate(donusum).lower().strip()


def _tarih_cozumle(tarih_str):
    """ISO tarih veya tarih-saat metninden date nesnesi döndürür."""
    if not isinstance(tarih_str, str) or not tarih_str.strip():
        raise GeriGonderimHatasi("Tarih alanı boş olamaz.")
    parca = tarih_str.strip()[:10]
    try:
        return date.fromisoformat(parca)
    except ValueError as exc:
        raise GeriGonderimHatasi(f"Geçersiz ISO tarih formatı: '{tarih_str}'") from exc


def _url_gecerli_mi(url):
    return isinstance(url, str) and (url.startswith("https://") or url.startswith("http://"))


def _risk_seviyesi_belirle(puan):
    if puan >= 80:
        return "kritik"
    if puan >= 60:
        return "yuksek"
    if puan >= 30:
        return "orta"
    return "dusuk"


def _ajan1_mesaj_id_oku(ajan1_yolu):
    """Red zarfı için Ajan 1 paketinin mesaj_id'sini okur; okunamazsa None döner."""
    try:
        paket = json.loads(Path(ajan1_yolu).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    mesaj_id = paket.get("mesaj_id") if isinstance(paket, dict) else None
    return mesaj_id if isinstance(mesaj_id, str) and mesaj_id.strip() else None


def al_ve_dogrula(ajan1_yolu, sevkiyat_yolu, referans_tarih=None, max_yas_gun=3):
    """
    Alma Skill'i: Ajan 1 JSON paketini ve şirket sevkiyat CSV dosyasını okur,
    şema, tazelik, birim ve kaynak URL zorunluluklarını doğrular.
    Geri gönderimde hata, red zarfı için Ajan 1 mesaj_id'sini taşır.
    """
    try:
        return _al_ve_dogrula(ajan1_yolu, sevkiyat_yolu, referans_tarih, max_yas_gun)
    except GeriGonderimHatasi as hata:
        if not hata.referans_mesaj_id:
            hata.referans_mesaj_id = _ajan1_mesaj_id_oku(ajan1_yolu)
        raise


def _al_ve_dogrula(ajan1_yolu, sevkiyat_yolu, referans_tarih, max_yas_gun):
    if not Path(ajan1_yolu).exists():
        raise GeriGonderimHatasi(f"Ajan 1 mesaj dosyası bulunamadı: {ajan1_yolu}")
    if not Path(sevkiyat_yolu).exists():
        raise GeriGonderimHatasi(f"Sevkiyat CSV dosyası bulunamadı: {sevkiyat_yolu}")

    try:
        ajan1_veri = json.loads(Path(ajan1_yolu).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise GeriGonderimHatasi(f"Ajan 1 JSON ayrıştırılamadı: {exc}") from exc

    for zorunlu in ("mesaj_id", "uretim_zamani", "kaynak_ajan", "hedef_ajan", "veri"):
        if not ajan1_veri.get(zorunlu):
            raise GeriGonderimHatasi(
                f"Ajan 1 mesajında eksik zorunlu alan: '{zorunlu}'",
                sorunlu_alanlar=[zorunlu],
                hata_kodu="ERR_MISSING_FIELD",
            )

    bugun = referans_tarih if referans_tarih is not None else date.today()
    uretim_tarihi = _tarih_cozumle(ajan1_veri["uretim_zamani"])
    if (bugun - uretim_tarihi).days > max_yas_gun:
        raise GeriGonderimHatasi(
            f"Ajan 1 verisi bayat: üretim tarihi {uretim_tarihi.isoformat()}, "
            f"referans tarih {bugun.isoformat()} (> {max_yas_gun} gün).",
            sorunlu_alanlar=["uretim_zamani"],
            hata_kodu="ERR_STALE_DATA",
        )

    veri = ajan1_veri["veri"]
    if not isinstance(veri, dict):
        raise GeriGonderimHatasi("Ajan 1 mesajındaki 'veri' alanı nesne (dict) olmalıdır.")

    # KGM bülteni alınamadıysa paket bunu açıkça söyler (#129); "kapalı yol yok" sayılmaz.
    if veri.get("yol_verisi_durumu") == YOL_VERISI_ALINAMADI:
        if veri.get("kgm_yol_durumu"):
            raise GeriGonderimHatasi(
                "Ajan 1 yol verisini 'alinamadi' işaretlemiş ama 'kgm_yol_durumu' dolu.",
                sorunlu_alanlar=["veri.yol_verisi_durumu", "veri.kgm_yol_durumu"],
            )
        veri["kgm_yol_durumu"] = []

    for bolum in ("mgm_uyarilari", "kgm_yol_durumu", "akaryakit_fiyatlari"):
        if bolum not in veri or not isinstance(veri[bolum], list):
            raise GeriGonderimHatasi(f"Ajan 1 'veri' içinde eksik veya hatalı liste: '{bolum}'")

    for idx, uyari in enumerate(veri["mgm_uyarilari"], start=1):
        if not uyari.get("il") or not uyari.get("seviye"):
            raise GeriGonderimHatasi(f"MGM uyarısı #{idx} içinde 'il' veya 'seviye' eksik.")
        if not _url_gecerli_mi(uyari.get("kaynak_url")):
            raise GeriGonderimHatasi(f"MGM uyarısı #{idx} geçerli 'kaynak_url' içermiyor.")
        if "erisim_tarihi" in uyari:
            erisim = _tarih_cozumle(uyari["erisim_tarihi"])
            if (bugun - erisim).days > max_yas_gun:
                raise GeriGonderimHatasi(f"MGM uyarısı #{idx} erişim tarihi bayat: {erisim.isoformat()}")

    for idx, yol in enumerate(veri["kgm_yol_durumu"], start=1):
        if not yol.get("guzergah") or not yol.get("durum"):
            raise GeriGonderimHatasi(f"KGM yol kaydı #{idx} içinde 'guzergah' veya 'durum' eksik.")
        if not _url_gecerli_mi(yol.get("kaynak_url")):
            raise GeriGonderimHatasi(f"KGM yol kaydı #{idx} geçerli 'kaynak_url' içermiyor.")
        if "erisim_tarihi" in yol:
            erisim = _tarih_cozumle(yol["erisim_tarihi"])
            if (bugun - erisim).days > max_yas_gun:
                raise GeriGonderimHatasi(f"KGM yol kaydı #{idx} erişim tarihi bayat: {erisim.isoformat()}")

    if veri.get("yakit_verisi_durumu") == "alinamadi":
        if veri["akaryakit_fiyatlari"]:
            raise GeriGonderimHatasi(
                "Ajan 1 yakıt verisini 'alinamadi' işaretlemiş ama 'akaryakit_fiyatlari' dolu.",
                sorunlu_alanlar=["veri.yakit_verisi_durumu", "veri.akaryakit_fiyatlari"],
            )
    elif not veri["akaryakit_fiyatlari"]:
        raise GeriGonderimHatasi("Ajan 1 'akaryakit_fiyatlari' listesi boş olamaz.")

    for idx, yakit in enumerate(veri["akaryakit_fiyatlari"], start=1):
        if not yakit.get("il"):
            raise GeriGonderimHatasi(f"Akaryakıt kaydı #{idx} içinde 'il' eksik.")
        if yakit.get("birim") != "TL/LT":
            raise GeriGonderimHatasi(
                f"Akaryakıt kaydı #{idx} uyumsuz birim: '{yakit.get('birim')}' (beklenen: 'TL/LT').",
                sorunlu_alanlar=[f"veri.akaryakit_fiyatlari[{idx-1}].birim"],
                hata_kodu="ERR_UNIT_MISMATCH",
            )
        try:
            fiyat = float(yakit.get("fiyat_tl", 0))
        except (TypeError, ValueError) as exc:
            raise GeriGonderimHatasi(f"Akaryakıt kaydı #{idx} geçersiz fiyat_tl.") from exc
        if fiyat <= 0:
            raise GeriGonderimHatasi(f"Akaryakıt kaydı #{idx} fiyatı pozitif olmalıdır: {fiyat}")
        if not _url_gecerli_mi(yakit.get("kaynak_url")):
            raise GeriGonderimHatasi(f"Akaryakıt kaydı #{idx} geçerli 'kaynak_url' içermiyor.")
        if "erisim_tarihi" in yakit:
            erisim = _tarih_cozumle(yakit["erisim_tarihi"])
            if (bugun - erisim).days > max_yas_gun:
                raise GeriGonderimHatasi(f"Akaryakıt kaydı #{idx} erişim tarihi bayat: {erisim.isoformat()}")

    _ek_bolumleri_dogrula(veri)

    with Path(sevkiyat_yolu).open("r", encoding="utf-8-sig", newline="") as f:
        okuyucu = csv.DictReader(f)
        zorunlu_sutunlar = [
            a for a in okuyucu.fieldnames or [] if a not in ISTEGE_BAGLI_SEVKIYAT_SUTUNLARI
        ]
        if zorunlu_sutunlar != BEKLENEN_SEVKIYAT_SUTUNLARI:
            raise GeriGonderimHatasi(
                f"Sevkiyat CSV sütunları v3.0 şemasıyla uyuşmuyor: {okuyucu.fieldnames}"
            )
        sevkiyatlar = list(okuyucu)

    if not sevkiyatlar:
        raise GeriGonderimHatasi("Sevkiyat CSV dosyası boş olamaz.")

    for i, s in enumerate(sevkiyatlar, start=1):
        if s["cikis_sehri"] == s["varis_sehri"]:
            raise GeriGonderimHatasi(f"Sevkiyat satırı #{i}: çıkış ve varış şehri aynı ({s['cikis_sehri']}).")
        if "," in s["ucret_tl"]:
            raise GeriGonderimHatasi(f"Sevkiyat satırı #{i}: ücret virgül ondalık içeremez ({s['ucret_tl']}).")
        if s["durum"] == "iptal" and s["teslim_suresi_saat"] != "":
            raise GeriGonderimHatasi(f"Sevkiyat satırı #{i}: iptal kaydında teslim süresi boş olmalıdır.")
        if s["durum"] != "iptal":
            if not re.fullmatch(r"\d+(\.\d+)?", s["teslim_suresi_saat"]):
                raise GeriGonderimHatasi(
                    f"Sevkiyat satırı #{i}: geçersiz teslim_suresi_saat değeri '{s['teslim_suresi_saat']}'."
                )

    return ajan1_veri, sevkiyatlar


YOL_VERISI_ALINAMADI = "alinamadi"

# Ajan 1'in isteğe bağlı bölümleri: (zorunlu metin alanları, sayısal alanlar, tarih alanları)
EK_BOLUMLER = {
    "guzergah_sureleri": (("cikis", "varis"), ("mesafe_km", "surus_dk"), ("erisim_tarihi",)),
    "feribot_guzergahlari": (("cikis", "varis"), ("mesafe_km", "surus_dk"), ("erisim_tarihi",)),
    "alternatif_guzergahlar": (("cikis", "varis"), ("mesafe_km", "surus_dk"), ("erisim_tarihi",)),
    "hava_tahmini": (
        ("il",),
        ("yagis_mm", "kar_cm", "ruzgar_hamle_kmh", "en_dusuk_sicaklik_c"),
        ("tarih", "erisim_tarihi"),
    ),
}


GUZERGAH_BOLUMLERI = ("guzergah_sureleri", "feribot_guzergahlari", "alternatif_guzergahlar")


def _ek_bolumleri_dogrula(veri):
    """Güzergâh süreleri (#133), feribotlu güzergâh (#143) ve hava tahmini (#129) bölümlerini, varsa, doğrular."""
    for bolum, (metinler, sayilar, tarihler) in EK_BOLUMLER.items():
        kayitlar = veri.get(bolum)
        if kayitlar is None:
            continue
        if not isinstance(kayitlar, list):
            raise GeriGonderimHatasi(f"Ajan 1 'veri.{bolum}' liste olmalıdır.", [f"veri.{bolum}"])
        for i, k in enumerate(kayitlar):
            yer = f"veri.{bolum}[{i}]"
            for alan in metinler + sayilar + tarihler:
                if k.get(alan) in (None, ""):
                    raise GeriGonderimHatasi(
                        f"{yer} içinde '{alan}' eksik.", [f"{yer}.{alan}"], "ERR_MISSING_FIELD"
                    )
            for alan in sayilar:
                try:
                    deger = float(k[alan])
                except (TypeError, ValueError) as exc:
                    raise GeriGonderimHatasi(f"{yer}.{alan} sayı değil: {k[alan]!r}", [f"{yer}.{alan}"]) from exc
                if not math.isfinite(deger) or (deger < 0 and alan != "en_dusuk_sicaklik_c") or (
                    bolum in GUZERGAH_BOLUMLERI and deger == 0
                ):
                    raise GeriGonderimHatasi(f"{yer}.{alan} geçersiz değer: {deger}", [f"{yer}.{alan}"])
            for alan in tarihler:
                _tarih_cozumle(k[alan])
            if not _url_gecerli_mi(k.get("kaynak_url")):
                raise GeriGonderimHatasi(f"{yer} geçerli 'kaynak_url' içermiyor.", [f"{yer}.kaynak_url"])
            if bolum in GUZERGAH_BOLUMLERI and k.get("rota_cizgisi") is not None:
                _rota_cizgisi_dogrula(k["rota_cizgisi"], f"{yer}.rota_cizgisi")


def _rota_cizgisi_dogrula(cizgi, yer):
    """Rota çizgisi (#141): en az iki [enlem, boylam] noktası."""
    gecerli = isinstance(cizgi, list) and len(cizgi) >= 2 and all(
        isinstance(n, (list, tuple)) and len(n) == 2
        and all(isinstance(x, (int, float)) and math.isfinite(x) for x in n)
        and abs(n[0]) <= 90 and abs(n[1]) <= 180
        for n in cizgi
    )
    if not gecerli:
        raise GeriGonderimHatasi(f"{yer} en az iki [enlem, boylam] noktası içermelidir.", [yer])


def _kapali_yollar_v2(kgm_yollari, guzergah):
    """
    v2 kapalı yol kontrolü (#141): bültendeki her yolun rota çizgisine uzaklığına bakar.
    `kgm_yollari`: (KGM kaydı, tablo kaydı veya None). Koordinatı olmayan yol için tahmin
    yapılmaz. Dönüş: (etkileyen kayıtlar, puanlananlar, çıktıya yazılacak özet).
    """
    cizgi = (guzergah or {}).get("rota_cizgisi")
    bilgi = {"yontem": "rota_cizgisi", "esik_km": hesap.YOL_YAKINLIK_KM, "hesaplanamayan": []}
    if not cizgi:
        bilgi["yontem"] = "rota_cizgisi_yok"
        return [], [], bilgi
    etkileyen, yol_basina, sonuclar = [], {}, {}
    for kayit, konum in kgm_yollari:
        if konum is None:
            continue  # özet.etkisi_hesaplanamayan_yollar içinde bir kez yazılır
        yol = konum["yol"]
        if yol not in sonuclar:
            sonuclar[yol] = hesap.kapali_yol_etkisi(konum["noktalar"], cizgi)[0]
        if sonuclar[yol] == "belirsiz":
            if kayit["guzergah"] not in bilgi["hesaplanamayan"]:
                bilgi["hesaplanamayan"].append(kayit["guzergah"])
        elif sonuclar[yol] == "etkilenir":
            etkileyen.append(kayit)
            # Aynı yolun iki kesimi tek engeldir: yol başına en ağır kayıt puanlanır.
            onceki = yol_basina.get(yol)
            if onceki is None or _kgm_etkisi(kayit)["risk"] > _kgm_etkisi(onceki)["risk"]:
                yol_basina[yol] = kayit
    return etkileyen, list(yol_basina.values()), bilgi


def _alternatif_guzergah_v2(alternatifler, cikis, varis, guzergah, sayilanlar, kgm_yollari):
    """
    Kapalı yol için alternatif güzergâh (#168). Kapalı yol yoksa (None, None) döner.
    Ajan 1'in verdiği alternatif, bültendeki başka bir kapalı yola yaklaşıyorsa kullanılmaz;
    uygun olanların en kısa süreni seçilir. Ek süre = iki yolun (sürüş + mola + dinlenme)
    farkı + alternatifin üstündeki tek şerit gibi engellerin gecikmesi.
    Dönüş: (ek gecikme saati veya None, çıktıya yazılacak özet).
    """
    kapali_mi = lambda k: metin_normallestir(k.get("durum", "")) == "kapali"  # noqa: E731
    kapalilar = [k["guzergah"] for k in sayilanlar if kapali_mi(k)]
    if not kapalilar:
        return None, None

    def bulunamadi(neden):
        saat = sum(_kgm_etkisi(k)["gecikme_saat"] for k in sayilanlar)
        return None, {
            "durum": "bulunamadi",
            "kapali_yollar": kapalilar,
            "neden": neden,
            "aciklama": f"Alternatif güzergâh kullanılamadı: {neden} Sabit gecikme varsayımı uygulandı (+{saat:g} saat).",
        }

    if guzergah.get("feribot_gecis_dk"):
        return bulunamadi("Sefer feribotlu planlandı; feribotlu yol için alternatif hesaplanmıyor.")
    uclar = {metin_normallestir(cikis), metin_normallestir(varis)}
    adaylar = [
        a for a in alternatifler or [] if {metin_normallestir(a["cikis"]), metin_normallestir(a["varis"])} == uclar
    ]
    if not adaylar:
        return bulunamadi("Ajan 1 paketinde bu güzergâh için alternatif yok.")
    cizgililer = [a for a in adaylar if a.get("rota_cizgisi")]
    if not cizgililer:
        return bulunamadi("Alternatifin rota çizgisi yok; kapalı yoldan kaçındığı doğrulanamadı.")
    kapali_konumlar = [konum for k, konum in kgm_yollari if konum and kapali_mi(k)]
    uygunlar = [
        a for a in cizgililer
        if all(hesap.kapali_yol_etkisi(y["noktalar"], a["rota_cizgisi"])[0] == "etkilenmez" for y in kapali_konumlar)
    ]
    if not uygunlar:
        return bulunamadi(f"Alternatif de kapalı bir yola {hesap.YOL_YAKINLIK_KM:g} km'den yakın geçiyor.")

    alternatif = min(uygunlar, key=lambda a: float(a["surus_dk"]))
    yolda = [hesap.yolda_gecen_dk(g["surus_dk"]) for g in (alternatif, guzergah)]
    engeller = _kapali_yollar_v2(kgm_yollari, alternatif)[1]
    ek_dk = max(0, yolda[0] - yolda[1]) + sum(_kgm_etkisi(k)["gecikme_saat"] * 60 for k in engeller)
    mesafe = float(alternatif["mesafe_km"])
    ek_km = round(mesafe - float(guzergah["mesafe_km"]), 1)
    return ek_dk / 60, {
        "durum": "kullanildi",
        "kapali_yollar": kapalilar,
        "mesafe_km": mesafe,
        "surus_dk": int(round(float(alternatif["surus_dk"]))),
        "ek_mesafe_km": ek_km,
        "ek_sure_dk": int(round(ek_dk)),
        "kaynak_url": alternatif["kaynak_url"],
        "erisim_tarihi": alternatif["erisim_tarihi"],
        "aciklama": (
            f"Kapalı yol yerine alternatif güzergâh: {ek_km:+g} km, +{hesap.dakika_metni(int(round(ek_dk)))} "
            "(zorunlu mola ve dinlenme farkı dahil)."
        ),
    }


def _kgm_etkilenen_sehirler(guzergah_metni):
    """KGM güzergah metninden etkilenen merkez iller kümesini çıkarır."""
    norm = metin_normallestir(guzergah_metni)
    sehirler = set()
    for anahtar, il_kumesi in KORIDOR_SEHIR_HARITASI.items():
        if anahtar in norm:
            sehirler.update(il_kumesi)
    for merkez in ("Istanbul", "Ankara", "Izmir", "Bursa", "Antalya", "Adana", "Trabzon", "Gaziantep"):
        if metin_normallestir(merkez) in norm:
            sehirler.add(merkez)
    return sehirler


def _mgm_puani(uyari):
    return MGM_RISK_PUANI.get(metin_normallestir(uyari.get("seviye", "")), 15)


def _kgm_etkisi(kayit):
    return KGM_ETKI.get(metin_normallestir(kayit.get("durum", "")), {"risk": 10, "gecikme_saat": 2.0})


def tahmin_penceresi(sevkiyat_tarihi, referans, ufuk_gun):
    """
    Tarih penceresi (#117): MGM/KGM uyarıları Ajan 1 verisinin toplandığı gün ve sonraki
    `ufuk_gun - 1` gün için geçerlidir. Dönüş: 'ufuk_ici', 'ufuk_disi' veya 'gecmis'.
    """
    fark = (_tarih_cozumle(sevkiyat_tarihi) - referans).days
    if fark < 0:
        return "gecmis"
    return "ufuk_ici" if fark < ufuk_gun else "ufuk_disi"


PENCERE_NEDENI = {"gecmis": "gecmis_tarihli_sevkiyat", "ufuk_disi": "tahmin_ufku_disinda"}


def _yakit_hesabi_v2(sevkiyat, veri, guzergah, guzergah_illeri, araclar, analiz_gunu, genel_erisim):
    """
    Yakıt hesabı (#131, #132): normal fiyat güzergâhtaki illerin o günkü ortalamasıdır, sabit
    baz fiyat yoktur. Yakıtın çıkış şehrinde alındığı varsayılır.
    Dönüş: (yakıt bilgisi, +5 puan verilsin mi, ücrete eklenen TL, red nedeni).
    """
    cikis, varis = sevkiyat["cikis_sehri"], sevkiyat["varis_sehri"]
    gunluk = [
        y for y in veri["akaryakit_fiyatlari"]
        if _tarih_cozumle(y.get("erisim_tarihi", genel_erisim)) == analiz_gunu
    ]
    arac, otomatik, red = None, False, None
    if sevkiyat["tasima_modu"] == "kara" and araclar:
        arac, otomatik, red = hesap.arac_sec(
            float(sevkiyat["agirlik_kg"]), araclar, sevkiyat.get("arac_tipi", "")
        )
        if red:
            return None, False, 0.0, red
    if not gunluk:
        return {"durum": "bugunku_fiyat_alinamadi", "aciklama": "Bugünkü yakıt fiyatı alınamadı."}, False, 0.0, None

    iller = (guzergah or {}).get("iller") or guzergah_illeri.get(
        (metin_normallestir(cikis), metin_normallestir(varis))
    )
    tablo_var = bool(iller)
    fiyatlar = {metin_normallestir(y["il"]): float(y["fiyat_tl"]) for y in gunluk}
    bilgi = hesap.guzergah_yakit_fiyatlari(iller or [cikis, varis], fiyatlar, metin_normallestir)
    if bilgi is None:
        return {"durum": "guzergah_fiyati_yok", "aciklama": "Güzergâhtaki illerin yakıt fiyatı yok."}, False, 0.0, None

    bilgi["durum"] = "hesaplandi"
    bilgi["fiyat_tarihi"] = analiz_gunu.isoformat()
    bilgi["guzergah_kapsami"] = "tum_iller" if tablo_var else "yalniz_cikis_ve_varis"
    ucuz, pahali = bilgi["en_ucuz"], bilgi["en_pahali"]
    bilgi["aciklama"] = (
        f"Güzergâh ortalaması {hesap.sayi_metni(bilgi['normal_fiyat_tl'])} TL/L. En ucuz {ucuz['il']} "
        f"({hesap.sayi_metni(ucuz['fiyat_tl'])} TL), en pahalı {pahali['il']} "
        f"({hesap.sayi_metni(pahali['fiyat_tl'])} TL). Fiyat tarihi: {analiz_gunu.isoformat()}."
    )
    cikis_satiri = next(
        (i for i in bilgi["iller"] if metin_normallestir(i["il"]) == metin_normallestir(cikis)), None
    )
    eklenen = 0.0
    if arac and cikis_satiri:
        mesafe = float((guzergah or sevkiyat)["mesafe_km"])
        tuketim = hesap.yakit_tuketimi(
            float(sevkiyat["agirlik_kg"]), mesafe, arac, cikis_satiri["fiyat_tl"], bilgi["normal_fiyat_tl"]
        )
        tuketim["arac_otomatik_secildi"] = otomatik
        bilgi["tuketim"] = tuketim
        eklenen = tuketim["ucrete_eklenen_tl"]
    return bilgi, bool(cikis_satiri and cikis_satiri["sinif"] == "pahali"), eklenen, None


def _gecis_karsilastirma_v2(sevkiyat, veri, guzergah, araclar, gecis_ucretleri, analiz_gunu, genel_erisim):
    """
    İstanbul karayolu seferinde feribot/kara karşılaştırması (#143). Feribot önerilirse sefer
    feribotlu güzergâhla planlanır. Dönüş: (karşılaştırma veya None, planlanan güzergâh).
    """
    cikis, varis = metin_normallestir(sevkiyat["cikis_sehri"]), metin_normallestir(sevkiyat["varis_sehri"])
    if sevkiyat["tasima_modu"] != "kara" or (cikis == hesap.FERIBOT_SEHRI) == (varis == hesap.FERIBOT_SEHRI):
        return None, guzergah
    yuk = float(sevkiyat["agirlik_kg"])
    arac = hesap.arac_sec(yuk, araclar, sevkiyat.get("arac_tipi", ""))[0] if araclar else None
    fiyat = next(
        (float(y["fiyat_tl"]) for y in veri["akaryakit_fiyatlari"]
         if metin_normallestir(y["il"]) == cikis
         and _tarih_cozumle(y.get("erisim_tarihi", genel_erisim)) == analiz_gunu),
        None,
    )
    feribotlu, _ = hesap.guzergah_bul(
        veri.get("feribot_guzergahlari"), sevkiyat["cikis_sehri"], sevkiyat["varis_sehri"], metin_normallestir
    )
    sonuc = hesap.gecis_karsilastir(
        guzergah, feribotlu, arac, yuk, fiyat, gecis_ucretleri, _tarih_cozumle(sevkiyat["tarih"])
    )
    if sonuc["oneri"] == "feribot":
        guzergah = {**feribotlu, "feribot_gecis_dk": hesap.feribot_gecis_dk(feribotlu)}
    return sonuc, guzergah


def _hava_etkisi_v2(il, gun, referans_gunu, mgm_il_uyarilari, tahminler, genel_erisim):
    """
    Bir ilin belirli bir gündeki hava riski (#129). MGM uyarısı ile tahmin aynı havayı
    anlatır; toplanmaz, ağır olan puanlanır. Dönüş: (puan, neden, dayanaklar, veri_var_mi).
    """
    il_norm = metin_normallestir(il)
    fark = (gun - referans_gunu).days
    adaylar, dayanaklar = [], []
    for u in mgm_il_uyarilari.get(il_norm, []):
        if hesap.mgm_uyarisi_gecerli(u, fark):
            seviye = metin_normallestir(u.get("seviye", ""))
            adaylar.append((_mgm_puani(u), f"mgm_{seviye}_{u['il']}"))
            dayanaklar.append({
                "kaynak": "MGM",
                "detay": f"{u['il']} {seviye} ({u.get('tur', 'uyari')})",
                "kaynak_url": u["kaynak_url"],
                "erisim_tarihi": u.get("erisim_tarihi", genel_erisim),
            })
    tahmin = tahminler.get((il_norm, gun))
    if tahmin:
        puan, tur, detay = hesap.tahmin_puani(tahmin)
        if puan:
            adaylar.append((puan, f"tahmin_{tur}_{il}_{gun.isoformat()}"))
            dayanaklar.append({
                "kaynak": "HAVA_TAHMINI",
                "detay": f"{il} {gun.isoformat()} tahmini: {detay}",
                "kaynak_url": tahmin["kaynak_url"],
                "erisim_tarihi": tahmin["erisim_tarihi"],
            })
    puan, neden = max(adaylar, key=lambda a: a[0]) if adaylar else (0, None)
    return puan, neden, dayanaklar, bool(tahmin or adaylar)


def isle_risk_analizi(
    ajan1_veri,
    sevkiyatlar,
    ufuk_gun=None,
    hesap_surumu="v1",
    analiz_gunu=None,
    guzergah_illeri=None,
    araclar=None,
    yol_konumlari=None,
    gecis_ucretleri=None,
):
    """
    İşleme Skill'i: Ajan 1 dış verilerini şirket içi sentetik sevkiyatlarla birleştirir,
    0-100 arası rota risk puanı, tahmini gecikme ve yakıt etkili maliyet hesaplar.

    `ufuk_gun` verilirse (ör. 3) sevkiyat tarihi puana girer: yalnız Ajan 1 veri günü ile
    sonraki ufuk_gun-1 gün içindeki sevkiyatlara MGM/KGM etkisi uygulanır; daha ileri
    tarihliler 'tahmin_ufku_disinda', veri gününden önceki tarihliler 'gecmis_tarihli_sevkiyat'
    olarak işaretlenir (akaryakıt ve operasyonel gecikme puanı kalır).

    Süre dökümü (#133) her sürümde üretilir. Puanı değiştiren kurallar (#129, #131, #132,
    #141, #143) `hesap_surumu="v2"` ile açılır. `calistir()` ve komut satırı v2 kullanır; v1
    yalnız eski koşuları karşılaştırmak içindir ve yakıt fiyatını puana ya da ücrete katmaz.
    """
    if hesap_surumu not in HESAP_SURUMLERI:
        raise ValueError(f"Bilinmeyen hesap sürümü: {hesap_surumu!r}")
    v2 = hesap_surumu == "v2"
    if v2 and ufuk_gun is None:
        ufuk_gun = hesap.HAVA_UFUK_GUN
    veri = ajan1_veri["veri"]
    genel_erisim = ajan1_veri["uretim_zamani"][:10]
    if ufuk_gun is not None and int(ufuk_gun) < 1:
        raise GeriGonderimHatasi(f"Tahmin ufku en az 1 gün olmalıdır: {ufuk_gun}")
    referans_gunu = _tarih_cozumle(genel_erisim)
    pencere_sayaci = {"ufuk_ici": 0, "ufuk_disi": 0, "gecmis": 0}
    analiz_gunu = analiz_gunu or referans_gunu
    yol_verisi_var = veri.get("yol_verisi_durumu") != YOL_VERISI_ALINAMADI
    tahminler = {
        (metin_normallestir(t["il"]), _tarih_cozumle(t["tarih"])): t for t in veri.get("hava_tahmini") or []
    }
    reddedilenler = []

    # 1. Yakıt fiyatları haritası
    yakit_haritasi = {}
    for y in veri["akaryakit_fiyatlari"]:
        yakit_haritasi[metin_normallestir(y["il"])] = y
    # Bugünkü fiyat alınamadıysa ücret değiştirilmez ve yakıt puanı eklenmez.
    fiyatlar_listesi = [float(y["fiyat_tl"]) for y in veri["akaryakit_fiyatlari"]]
    ort_motorin = sum(fiyatlar_listesi) / len(fiyatlar_listesi) if fiyatlar_listesi else None

    # 2. MGM uyarıları il bazlı indeksleme
    mgm_il_uyarilari = defaultdict(list)
    for u in veri["mgm_uyarilari"]:
        mgm_il_uyarilari[metin_normallestir(u["il"])].append(u)

    # 3. KGM yol kayıtlarını etkilenen şehirlere bağlama
    kgm_kayitlari = []
    for k in veri["kgm_yol_durumu"]:
        etkilenen = _kgm_etkilenen_sehirler(k["guzergah"])
        kgm_kayitlari.append((k, {metin_normallestir(s) for s in etkilenen}))
    kgm_yollari, yol_onbellegi = [], {}
    if v2:
        if yol_konumlari is None:
            yol_konumlari = hesap.yol_konumlari_oku(VARSAYILAN_YOL_KONUMLARI)
        kgm_yollari = [
            (k, hesap.yol_konumu_bul(k["guzergah"], yol_konumlari, metin_normallestir))
            for k in veri["kgm_yol_durumu"]
        ]

    sevkiyat_sonuclari = []
    rota_istatistik = defaultdict(lambda: {"adet": 0, "toplam_risk": 0, "yuksek_risk_adet": 0})

    for s in sevkiyatlar:
        cikis = s["cikis_sehri"]
        varis = s["varis_sehri"]
        cikis_norm = metin_normallestir(cikis)
        varis_norm = metin_normallestir(varis)
        mod = s["tasima_modu"]
        durum = s["durum"]
        baz_ucret = float(s["ucret_tl"])

        yakit_kaydi = yakit_haritasi.get(cikis_norm) or yakit_haritasi.get(varis_norm)
        # #132: Sabit baz fiyat yoktur. Yakıt yalnız v2'de, güzergâh ortalamasına göre etki eder.
        guncel_ucret = baz_ucret
        yakit_pahali = False

        # Harita verisi kamyon içindir; diğer modlarda şirketin planladığı süre kalır.
        guzergah, ters_yon = (
            hesap.guzergah_bul(veri.get("guzergah_sureleri"), cikis, varis, metin_normallestir)
            if mod == "kara" else (None, False)
        )
        gecis_bilgisi = None
        if v2 and durum != "iptal":
            gecis_bilgisi, guzergah = _gecis_karsilastirma_v2(
                s, veri, guzergah, araclar or [], gecis_ucretleri or [], analiz_gunu, genel_erisim
            )
        yakit_bilgisi = None
        if v2 and durum != "iptal":
            yakit_bilgisi, yakit_pahali, eklenen, red_nedeni = _yakit_hesabi_v2(
                s, veri, guzergah, guzergah_illeri or {}, araclar or [], analiz_gunu, genel_erisim
            )
            if red_nedeni:
                reddedilenler.append({"sevkiyat_id": s["sevkiyat_id"], "neden": red_nedeni})
                continue
            guncel_ucret = round(baz_ucret + eklenen, 2)

        dayanaklar = []
        if yakit_kaydi:
            dayanaklar.append({
                "kaynak": "AKARYAKIT",
                "detay": f"{yakit_kaydi['il']} motorin {yakit_kaydi['fiyat_tl']} {yakit_kaydi['birim']}",
                "kaynak_url": yakit_kaydi["kaynak_url"],
                "erisim_tarihi": yakit_kaydi.get("erisim_tarihi", genel_erisim),
            })

        if durum == "iptal":
            sevkiyat_sonuclari.append({
                "sevkiyat_id": s["sevkiyat_id"],
                "tarih": s["tarih"],
                "rota": f"{cikis} -> {varis}",
                "tasima_modu": mod,
                "durum": durum,
                "baz_ucret_tl": f"{baz_ucret:.2f}",
                "yakit_etkili_ucret_tl": f"{guncel_ucret:.2f}",
                "risk_puani": 0,
                "risk_seviyesi": "iptal",
                "ek_gecikme_saat": None,
                "tahmini_teslim_suresi_saat": "",
                "risk_nedenleri": ["sevkiyat_iptal"],
                "dayanak_kaynaklar": dayanaklar,
            })
            continue

        risk_puani = 0
        ek_gecikme = 0.0
        nedenler = []

        if durum == "gecikmeli":
            risk_puani += 20
            nedenler.append("operasyonel_gecikme")

        # Yakıt baskısı
        if yakit_pahali:
            risk_puani += hesap.YAKIT_RISK_PUANI
            nedenler.append("yuksek_akaryakit_maliyeti")

        # Tarih penceresi: veri gününün dışındaki sevkiyatlara hava/yol uyarısı uygulanmaz.
        pencere = None
        uyari_uygula = True
        if ufuk_gun is not None:
            pencere = tahmin_penceresi(s["tarih"], referans_gunu, int(ufuk_gun))
            pencere_sayaci[pencere] += 1
            uyari_uygula = pencere == "ufuk_ici"
            if not uyari_uygula:
                nedenler.append(PENCERE_NEDENI[pencere])

        hava_bilgisi = None
        yol_gecerli = True
        if v2:
            sevkiyat_gunu = _tarih_cozumle(s["tarih"])
            fark = (sevkiyat_gunu - referans_gunu).days
            yol_gecerli = yol_verisi_var and 0 <= fark < hesap.KGM_GECERLI_GUN
            if uyari_uygula:
                # Yol ertesi güne sarkıyorsa varış şehrinde varış gününün havası kullanılır.
                temel = hesap.sure_dokumu(s["tarih"], guzergah, 0, float(s["teslim_suresi_saat"]))
                varis_gunu = (
                    datetime.combine(sevkiyat_gunu, datetime.min.time())
                    + timedelta(hours=hesap.KALKIS_SAATI, minutes=temel["toplam_dk"])
                ).date()
                eksikler = []
                for il, gun in ((cikis, sevkiyat_gunu), (varis, varis_gunu)):
                    puan, neden, hava_dayanaklari, veri_var = _hava_etkisi_v2(
                        il, gun, referans_gunu, mgm_il_uyarilari, tahminler, genel_erisim
                    )
                    risk_puani += puan
                    if neden:
                        nedenler.append(neden)
                    dayanaklar.extend(hava_dayanaklari)
                    if not veri_var:
                        eksikler.append(f"{il} {gun.isoformat()}")
                if eksikler:
                    nedenler.append("hava_tahmini_eksik")
                yol_dahil = yol_gecerli and mod == "kara"
                hava_bilgisi = {
                    "dayanak": (
                        "hava_verisi_eksik" if eksikler else "hava_ve_yol" if yol_dahil else "yalniz_hava_tahmini"
                    ),
                    "yol_verisi_kullanildi": yol_dahil,
                    "guven": hesap.guven_duzeyi((varis_gunu - referans_gunu).days),
                    "cikis_gunu": sevkiyat_gunu.isoformat(),
                    "varis_gunu": varis_gunu.isoformat(),
                    "eksik_tahminler": eksikler,
                }

        # MGM uyarısı kontrolü (çıkış veya varış ili).
        # Bir ilin bugün/yarın uyarıları tek olaydır: il başına yalnızca en yüksek seviye
        # puanlanır; tüm uyarılar dayanak olarak kalır.
        for sehir_norm in dict.fromkeys((cikis_norm, varis_norm)) if uyari_uygula and not v2 else ():
            uyarilar = mgm_il_uyarilari.get(sehir_norm, [])
            if not uyarilar:
                continue
            en_agir = max(uyarilar, key=lambda u: _mgm_puani(u))
            seviye = metin_normallestir(en_agir.get("seviye", ""))
            risk_puani += _mgm_puani(en_agir)
            nedenler.append(f"mgm_{seviye}_{en_agir['il']}")
            for u in uyarilar:
                u_seviye = metin_normallestir(u.get("seviye", ""))
                dayanaklar.append({
                    "kaynak": "MGM",
                    "detay": f"{u['il']} {u_seviye} ({u.get('tur', 'uyari')})",
                    "kaynak_url": u["kaynak_url"],
                    "erisim_tarihi": u.get("erisim_tarihi", genel_erisim),
                })

        # KGM yol durumu kontrolü (karayolu sevkiyatları için güzergah/koridor eşleşmesi).
        # Aynı şehre bağlanan kapanışlar alternatif güzergahlardır, gecikmeleri üst üste
        # binmez: rotanın her ucu için yalnızca en ağır kayıt puanlanır; iki ucu birden
        # etkileyen tek kayıt bir kez sayılır. Eşleşen tüm kayıtlar dayanak olarak kalır.
        # v2 şehir eşleşmesi yerine rota çizgisine uzaklığı kullanır (#141).
        yol_kontrolu = alternatif_bilgisi = alternatif_gecikme = None
        if mod == "kara" and uyari_uygula and yol_gecerli:
            if v2:
                rota_anahtari = (cikis_norm, varis_norm, bool((guzergah or {}).get("feribot_gecis_dk")))
                if rota_anahtari not in yol_onbellegi:
                    yol_onbellegi[rota_anahtari] = _kapali_yollar_v2(kgm_yollari, guzergah)
                eslesenler, sayilanlar, yol_kontrolu = yol_onbellegi[rota_anahtari]
                alternatif_gecikme, alternatif_bilgisi = _alternatif_guzergah_v2(
                    veri.get("alternatif_guzergahlar"), cikis, varis, guzergah, sayilanlar, kgm_yollari
                )
            else:
                eslesenler = [
                    k for k, etkilenen_normlar in kgm_kayitlari
                    if cikis_norm in etkilenen_normlar or varis_norm in etkilenen_normlar
                ]
                sayilanlar = []
                for sehir_norm in dict.fromkeys((cikis_norm, varis_norm)):
                    uc_kayitlari = [k for k, normlar in kgm_kayitlari if sehir_norm in normlar]
                    if uc_kayitlari:
                        en_agir = max(uc_kayitlari, key=lambda k: _kgm_etkisi(k)["risk"])
                        if not any(en_agir is k for k in sayilanlar):
                            sayilanlar.append(en_agir)
            for k in sayilanlar:
                yol_durumu = metin_normallestir(k.get("durum", ""))
                etki = _kgm_etkisi(k)
                risk_puani += etki["risk"]
                ek_gecikme += etki["gecikme_saat"]
                nedenler.append(f"kgm_{yol_durumu}_{k['guzergah']}")
            if alternatif_gecikme is not None:
                # #168: Puan değişmez; sabit 12 saat yerine alternatif yolun farkı yazılır. Yakıt
                # alternatifin mesafesiyle hesaplanır, fiyat ortalaması asıl güzergâhtan kalır.
                ek_gecikme = alternatif_gecikme
                yakit_bilgisi, _, eklenen, _ = _yakit_hesabi_v2(
                    s, veri, {**guzergah, "mesafe_km": alternatif_bilgisi["mesafe_km"]},
                    guzergah_illeri or {}, araclar or [], analiz_gunu, genel_erisim,
                )
                guncel_ucret = round(baz_ucret + eklenen, 2)
            for k in eslesenler:
                yol_durumu = metin_normallestir(k.get("durum", ""))
                puanlandi = any(k is s for s in sayilanlar)
                dayanaklar.append({
                    "kaynak": "KGM",
                    # Iç not detay metnine yazılmaz; Ajan 3 detay'ı müşteri mesajına koyar.
                    "detay": f"{k['guzergah']} ({yol_durumu})",
                    "puana_eklendi": puanlandi,
                    "kaynak_url": k["kaynak_url"],
                    "erisim_tarihi": k.get("erisim_tarihi", genel_erisim),
                })

        risk_puani = min(100, risk_puani)
        risk_seviyesi = _risk_seviyesi_belirle(risk_puani)
        sure = hesap.sure_dokumu(
            s["tarih"], guzergah, ek_gecikme, float(s["teslim_suresi_saat"]),
            ters_yon=ters_yon, zaten_gecikmeli=durum == "gecikmeli",
        )
        yeni_sure = round(sure["toplam_dk"] / 60, 1)

        rota_adi = f"{cikis} -> {varis}"
        rota_istatistik[rota_adi]["adet"] += 1
        rota_istatistik[rota_adi]["toplam_risk"] += risk_puani
        if risk_puani >= 60:
            rota_istatistik[rota_adi]["yuksek_risk_adet"] += 1

        sonuc = {
            "sevkiyat_id": s["sevkiyat_id"],
            "tarih": s["tarih"],
            "rota": rota_adi,
            "tasima_modu": mod,
            "durum": durum,
            "baz_ucret_tl": f"{baz_ucret:.2f}",
            "yakit_etkili_ucret_tl": f"{guncel_ucret:.2f}",
            "risk_puani": risk_puani,
            "risk_seviyesi": risk_seviyesi,
            "ek_gecikme_saat": round(ek_gecikme, 1),
            "tahmini_teslim_suresi_saat": f"{yeni_sure:.1f}",
            "risk_nedenleri": nedenler if nedenler else ["normal_akıs"],
            "dayanak_kaynaklar": dayanaklar,
        }
        sonuc["planlanan_teslim_suresi_saat"] = s["teslim_suresi_saat"]
        sonuc["sure_dokumu"] = sure
        if pencere:
            sonuc["tahmin_penceresi"] = pencere
        if yakit_bilgisi:
            sonuc["yakit"] = yakit_bilgisi
        if hava_bilgisi:
            sonuc["hava"] = hava_bilgisi
        if gecis_bilgisi:
            sonuc["gecis_karsilastirma"] = gecis_bilgisi
        if yol_kontrolu:
            sonuc["yol_kontrolu"] = yol_kontrolu
        if alternatif_bilgisi:
            sonuc["alternatif_guzergah"] = alternatif_bilgisi
        sevkiyat_sonuclari.append(sonuc)

    aktifler = [r for r in sevkiyat_sonuclari if r["durum"] != "iptal"]
    yuksek_riskliler = [r for r in aktifler if r["risk_puani"] >= 60]
    ort_risk = round(sum(r["risk_puani"] for r in aktifler) / len(aktifler), 2) if aktifler else 0.0

    top_rotalar = sorted(
        [
            {
                "rota": rota,
                "aktif_sevkiyat": st["adet"],
                "ortalama_risk_puani": round(st["toplam_risk"] / st["adet"], 2),
                "yuksek_riskli_adet": st["yuksek_risk_adet"],
            }
            for rota, st in rota_istatistik.items()
        ],
        key=lambda x: (-x["ortalama_risk_puani"], -x["yuksek_riskli_adet"], x["rota"]),
    )[:5]

    ozet = {
        "toplam_sevkiyat": len(sevkiyat_sonuclari),
        "aktif_sevkiyat": len(aktifler),
        "iptal_sevkiyat": len(sevkiyat_sonuclari) - len(aktifler),
        "yuksek_ve_kritik_risk_sayisi": len(yuksek_riskliler),
        "ortalama_risk_puani": ort_risk,
        "ortalama_motorin_tl": round(ort_motorin, 2) if ort_motorin is not None else None,
        "en_riskli_rotalar": top_rotalar,
    }
    if ufuk_gun is not None:
        ozet["tarih_penceresi"] = {
            "ufuk_gun": int(ufuk_gun),
            "referans_tarih": referans_gunu.isoformat(),
            "son_gecerli_tarih": (referans_gunu + timedelta(days=int(ufuk_gun) - 1)).isoformat(),
            **pencere_sayaci,
        }

    if not yol_verisi_var:
        ozet["yol_verisi_durumu"] = YOL_VERISI_ALINAMADI
    if veri.get("yakit_verisi_durumu") == "alinamadi":
        ozet["yakit_verisi_durumu"] = "alinamadi"
    if v2:
        ozet["hesap_surumu"] = "v2"
        ozet["reddedilen_sevkiyat"] = len(reddedilenler)
        ozet["reddedilenler"] = reddedilenler
        ozet["etkisi_hesaplanamayan_yollar"] = [
            {"guzergah": g, "neden": "Yolun koordinatı bilinmiyor; bu yolun etkisi hesaplanamadı."}
            for g in dict.fromkeys(k["guzergah"] for k, konum in kgm_yollari if konum is None)
        ]

    return {
        "ozet": ozet,
        "sevkiyat_riskleri": sevkiyat_sonuclari,
        "yuksek_riskli_sevkiyatlar": sorted(
            yuksek_riskliler, key=lambda x: (-x["risk_puani"], x["sevkiyat_id"])
        ),
    }


def _benzersiz_kaynaklar_cikar(ajan1_veri):
    """Ajan 1 verisinden kullanılan benzersiz kaynak URL ve erişim tarihlerini derler."""
    kaynaklar = []
    gorulen = set()
    genel_tarih = ajan1_veri["uretim_zamani"][:10]
    for bolum, ad in (
        ("mgm_uyarilari", "MGM"),
        ("kgm_yol_durumu", "KGM"),
        ("akaryakit_fiyatlari", "AKARYAKIT"),
        ("hava_tahmini", "HAVA_TAHMINI"),
        ("guzergah_sureleri", "GUZERGAH"),
        ("alternatif_guzergahlar", "GUZERGAH"),
    ):
        if bolum in EK_BOLUMLER and not ajan1_veri["veri"].get(bolum):
            continue
        if ad == "AKARYAKIT" and ajan1_veri["veri"].get("yakit_verisi_durumu") == "alinamadi":
            continue
        if ad == "KGM" and ajan1_veri["veri"].get("yol_verisi_durumu") == YOL_VERISI_ALINAMADI:
            continue  # alınamayan kaynak "kontrol edildi" gibi listelenmez
        ogeler = ajan1_veri["veri"].get(bolum, [])
        for oge in ogeler:
            url = oge.get("kaynak_url", "")
            tarih = oge.get("erisim_tarihi", genel_tarih)
            if url and (ad, url, tarih) not in gorulen:
                gorulen.add((ad, url, tarih))
                kaynaklar.append({"kaynak": ad, "kaynak_url": url, "erisim_tarihi": tarih})
        # Ajan 1 bölümü kontrol edip boş bulduysa (ör. MGM haritası yemyeşil) kaynak yine
        # "kontrol edildi" olarak listelenir: "uyarı yok" ile "kaynak eksik" karışmasın.
        # al_ve_dogrula bu üç bölümün liste olarak var olduğunu zaten doğrulamıştır.
        if not ogeler:
            kaynaklar.append({
                "kaynak": ad,
                "kaynak_url": BOS_BOLUM_KAYNAK_URL[ad],
                "erisim_tarihi": genel_tarih,
                "kayit_sayisi": 0,
                "not": "Ajan 1 kaynağı kontrol etti; güncel uyarı/kayıt yok.",
            })
    return kaynaklar


# Ajan 1'in kontrol ettiği resmî sayfalar (src/ajan1_alma.py ile aynı adresler).
BOS_BOLUM_KAYNAK_URL = {
    "MGM": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1",
    "KGM": "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx",
    "AKARYAKIT": "https://www.petrolofisi.com.tr/akaryakit-fiyatlari",
}


def teslim_paketi_hazirla(
    analiz_sonucu,
    ajan1_veri,
    cikti_json_yolu,
    cikti_csv_yolu,
    uretim_zamani=None,
    mesaj_sira=1,
    geri_gonderme=None,
):
    """
    Teslim Skill'i: Risk analiz sonucunu Ajan 3'ün beklediği ortak JSON mesaj biçimine
    ve CSV raporuna dönüştürür, kaynak ve zaman damgası doğrulaması yaparak diske yazar.
    """
    zaman_damgasi = uretim_zamani or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tarih_kisa = zaman_damgasi[:10].replace("-", "")

    for r in analiz_sonucu["yuksek_riskli_sevkiyatlar"]:
        if not r["dayanak_kaynaklar"]:
            raise GeriGonderimHatasi(
                f"Teslim doğrulama hatası: {r['sevkiyat_id']} kaydında kaynak URL kanıtı eksik."
            )

    # İzlenebilirlik: her sayı hangi Ajan 1 paketinden ve ne zaman üretildiğini taşır.
    ajan1_mesaj_id = ajan1_veri["mesaj_id"]
    analiz_sonucu["ozet"]["ajan1_mesaj_id"] = ajan1_mesaj_id
    analiz_sonucu["ozet"]["ajan1_uretim_zamani"] = ajan1_veri["uretim_zamani"]
    analiz_sonucu["ozet"]["uretim_zamani"] = zaman_damgasi
    for r in analiz_sonucu["sevkiyat_riskleri"]:
        r["ajan1_mesaj_id"] = ajan1_mesaj_id
        r["uretim_zamani"] = zaman_damgasi

    paket = {
        "mesaj_id": f"MSG-G3-{tarih_kisa}-A2-{mesaj_sira:03d}",
        "uretim_zamani": zaman_damgasi,
        "kaynak_ajan": "Ajan_2_RiskAnaliz",
        "hedef_ajan": "Ajan_3_Denetim",
        "referans_mesaj_id": ajan1_mesaj_id,
        "durum": "onay",
        "kaynaklar": _benzersiz_kaynaklar_cikar(ajan1_veri),
        "ozet": analiz_sonucu["ozet"],
        "yuksek_riskli_sevkiyatlar": analiz_sonucu["yuksek_riskli_sevkiyatlar"],
    }
    if geri_gonderme:
        paket["geri_gonderme"] = geri_gonderme

    _json_yaz(cikti_json_yolu, paket)

    cikti_csv_yolu = Path(cikti_csv_yolu)
    cikti_csv_yolu.parent.mkdir(parents=True, exist_ok=True)
    csv_alanlari = [
        "sevkiyat_id",
        "tarih",
        "rota",
        "tasima_modu",
        "durum",
        "baz_ucret_tl",
        "yakit_etkili_ucret_tl",
        "risk_puani",
        "risk_seviyesi",
        "ek_gecikme_saat",
        "tahmini_teslim_suresi_saat",
        "risk_nedenleri",
        "kaynak_sayisi",
        "kaynak_url_listesi",
        "ajan1_mesaj_id",
        "uretim_zamani",
        "planlanan_teslim_suresi_saat",
        "surus_dk",
        "mola_dk",
        "dinlenme_dk",
        "yukleme_bosaltma_dk",
        "gecikme_dk",
        "tahmini_varis",
        "sure_aciklamasi",
        "gecis_onerisi",
        "alternatif_guzergah",
    ]
    with cikti_csv_yolu.open("w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=csv_alanlari)
        yazici.writeheader()
        for r in analiz_sonucu["sevkiyat_riskleri"]:
            sure = r.get("sure_dokumu", {})
            yazici.writerow({
                "sevkiyat_id": r["sevkiyat_id"],
                "tarih": r["tarih"],
                "rota": r["rota"],
                "tasima_modu": r["tasima_modu"],
                "durum": r["durum"],
                "baz_ucret_tl": r["baz_ucret_tl"],
                "yakit_etkili_ucret_tl": r["yakit_etkili_ucret_tl"],
                "risk_puani": r["risk_puani"],
                "risk_seviyesi": r["risk_seviyesi"],
                "ek_gecikme_saat": "" if r["ek_gecikme_saat"] is None else r["ek_gecikme_saat"],
                "tahmini_teslim_suresi_saat": r["tahmini_teslim_suresi_saat"],
                "risk_nedenleri": ";".join(r["risk_nedenleri"]),
                "kaynak_sayisi": len(r["dayanak_kaynaklar"]),
                "kaynak_url_listesi": ";".join(
                    dict.fromkeys(d["kaynak_url"] for d in r["dayanak_kaynaklar"])
                ),
                "ajan1_mesaj_id": r["ajan1_mesaj_id"],
                "uretim_zamani": r["uretim_zamani"],
                "planlanan_teslim_suresi_saat": r.get("planlanan_teslim_suresi_saat", ""),
                **{a: sure.get(a, "") for a in (
                    "surus_dk", "mola_dk", "dinlenme_dk", "yukleme_bosaltma_dk", "gecikme_dk", "tahmini_varis",
                )},
                "sure_aciklamasi": sure.get("aciklama", ""),
                "gecis_onerisi": (r.get("gecis_karsilastirma") or {}).get("oneri_aciklamasi", ""),
                "alternatif_guzergah": (r.get("alternatif_guzergah") or {}).get("aciklama", ""),
            })

    return paket


AJAN1_KAYNAKLI_ALAN_ISARETLERI = ("kaynak_url", "erisim_tarihi", "kaynaklar", "veri.")


def red_zarfi_oku(red_json_yolu):
    """
    Ajan 3'ten (veya Çekirdek'ten) gelen red zarfını okur. Zarf `durum: red` olmalı ve
    Ajan 2'ye hitap etmelidir; değilse ValueError fırlatılır.
    """
    red = json.loads(Path(red_json_yolu).read_text(encoding="utf-8-sig"))
    if not isinstance(red, dict) or red.get("durum") != "red":
        raise ValueError(f"Red zarfı değil (durum != 'red'): {red_json_yolu}")
    if red.get("hedef_ajan") != "Ajan_2_RiskAnaliz":
        raise ValueError(
            f"Red zarfı Ajan 2'ye hitap etmiyor (hedef_ajan: {red.get('hedef_ajan')!r}): {red_json_yolu}"
        )
    for alan in ("mesaj_id", "gerekce", "sorunlu_alanlar"):
        if not red.get(alan):
            raise ValueError(f"Red zarfında zorunlu alan eksik: '{alan}'")
    return red


def _red_ajan1_verisine_mi_dayaniyor(red):
    """Sorunlu alan Ajan 1'in getirdiği kaynak/tarih verisiyse düzeltme Ajan 1'dedir."""
    return any(
        isaret in str(alan)
        for alan in red.get("sorunlu_alanlar", [])
        for isaret in AJAN1_KAYNAKLI_ALAN_ISARETLERI
    )


def _json_yaz(yol, icerik):
    """UTF-8 (BOM'suz) JSON yazar; üst klasörü gerekirse oluşturur."""
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(icerik, ensure_ascii=False, indent=2), encoding="utf-8")


def calistir(
    ajan1_json,
    sevkiyat_csv,
    cikti_json,
    cikti_csv=None,
    cikti_red_json=None,
    red_json=None,
    referans_tarih=None,
    max_yas_gun=3,
    ufuk_gun=None,
    hesap_surumu="v2",
    guzergah_illeri_csv=VARSAYILAN_GUZERGAH_ILLERI,
    arac_csv=VARSAYILAN_ARAC_TABLOSU,
    gecis_ucretleri_csv=VARSAYILAN_GECIS_UCRETLERI,
):
    """
    Ajan 2'nin Çekirdek akışı: alma → işleme → teslim.

    - Çıktılar `cikti_json` ile aynı klasöre yazılır (Çekirdek: runs/<oturum-id>/ajan2.json):
      CSV varsayılanı `ajan2_risk.csv`, red zarfı varsayılanı `ajan2_red.json`.
    - `red_json` verilirse Ajan 3'ün red zarfına yanıt verilir: red Ajan 1 verisine
      dayanıyorsa gerekçesiyle Ajan 1'e aktarılır, değilse yeniden hesaplanıp pakete
      `geri_gonderme` bilgisi eklenir.

    Dönüş: (0, onay_paketi) veya (2, red_zarfi).
    """
    cikti_dizini = Path(cikti_json).resolve().parent
    cikti_csv = cikti_csv or str(cikti_dizini / "ajan2_risk.csv")
    cikti_red_json = cikti_red_json or str(cikti_dizini / "ajan2_red.json")
    gelen_red = red_zarfi_oku(red_json) if red_json else None

    try:
        ajan1_veri, sevkiyatlar = al_ve_dogrula(
            ajan1_json, sevkiyat_csv, referans_tarih=referans_tarih, max_yas_gun=max_yas_gun
        )
        if gelen_red and _red_ajan1_verisine_mi_dayaniyor(gelen_red):
            hata = GeriGonderimHatasi(
                f"Ajan 3 reddi ({gelen_red['mesaj_id']}) Ajan 1 verisine dayanıyor: "
                f"{gelen_red['gerekce']}",
                sorunlu_alanlar=list(gelen_red["sorunlu_alanlar"]),
                hata_kodu=gelen_red.get("hata_kodu", "ERR_VALIDATION_FAILED"),
            )
            hata.referans_mesaj_id = ajan1_veri["mesaj_id"]
            raise hata
        analiz = isle_risk_analizi(
            ajan1_veri,
            sevkiyatlar,
            ufuk_gun=ufuk_gun,
            hesap_surumu=hesap_surumu,
            analiz_gunu=referans_tarih or date.today(),
            guzergah_illeri=hesap.guzergah_illeri_oku(guzergah_illeri_csv, metin_normallestir),
            araclar=hesap.arac_tablosu_oku(arac_csv),
            gecis_ucretleri=hesap.gecis_ucretleri_oku(gecis_ucretleri_csv),
        )
        geri_gonderme = None
        if gelen_red:
            geri_gonderme = {
                "red_mesaj_id": gelen_red["mesaj_id"],
                "kaynak_ajan": gelen_red.get("kaynak_ajan", ""),
                "gerekce": gelen_red["gerekce"],
                "sorunlu_alanlar": gelen_red["sorunlu_alanlar"],
            }
        paket = teslim_paketi_hazirla(
            analiz,
            ajan1_veri,
            cikti_json,
            cikti_csv,
            mesaj_sira=2 if gelen_red else 1,
            geri_gonderme=geri_gonderme,
        )
    except GeriGonderimHatasi as hata:
        red_zarfi = hata.red_zarfi_olustur()
        _json_yaz(cikti_red_json, red_zarfi)
        print(f"[GERI GONDERIM - AJAN 2] {hata}", file=sys.stderr)
        print(f"[BILGI] Standart red zarfı kaydedildi -> {cikti_red_json}", file=sys.stderr)
        return 2, red_zarfi

    return 0, paket


def varsayilan_ajan1_yolu(veri_dizini):
    """
    Ajan 1'in en güncel gerçek çıktısını (data/ajan1_gercek_ciktisi*.json, en yeni
    uretim_zamani) döndürür. Hiç gerçek çıktı yoksa eski data/ajan1_mesaj.json'a düşer.
    """
    veri_dizini = Path(veri_dizini)
    adaylar = []
    for yol in sorted(veri_dizini.glob("ajan1_gercek_ciktisi*.json")) if veri_dizini.is_dir() else []:
        try:
            paket = json.loads(yol.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        if isinstance(paket, dict) and paket.get("durum", "onay") == "onay":
            adaylar.append((str(paket.get("uretim_zamani", "")), str(yol)))
    if adaylar:
        return max(adaylar)[1]
    return str(veri_dizini / "ajan1_mesaj.json")


def main():
    parser = argparse.ArgumentParser(
        description="Görev 3 - Ajan 2: Sevkiyat & Rota Risk Analiz Motoru (LIN Group-B)"
    )
    parser.add_argument(
        "--ajan1-json",
        type=str,
        default=None,
        help="Ajan 1'den gelen JSON girdi dosyası (varsayılan: en güncel data/ajan1_gercek_ciktisi*.json)",
    )
    parser.add_argument(
        "--sevkiyat-csv",
        type=str,
        default=str(VERI_DIZINI / "lojistik_sevkiyat_g3_ornek.csv"),
        help="Şirket içi sentetik sevkiyat CSV dosyası",
    )
    parser.add_argument(
        "--cikti",
        "--cikti-json",
        dest="cikti_json",
        type=str,
        default=None,
        help="Ajan 3'e iletilecek JSON çıktı (Çekirdek: runs/<oturum-id>/ajan2.json; "
        "varsayılan: data/ajan2_mesaj.json)",
    )
    parser.add_argument(
        "--cikti-csv",
        type=str,
        default=None,
        help="Sevkiyat risk tablosu CSV (varsayılan: --cikti verildiyse yanına ajan2_risk.csv, "
        "yoksa data/ajan2_risk_analizi.csv)",
    )
    parser.add_argument(
        "--cikti-red-json",
        type=str,
        default=None,
        help="Red zarfı yolu (varsayılan: --cikti ile aynı klasörde ajan2_red.json)",
    )
    parser.add_argument(
        "--red-json",
        type=str,
        default=None,
        help="Ajan 3'ten gelen red zarfı; verilirse gerekçesine göre yeniden çalışılır",
    )
    parser.add_argument(
        "--max-yas-gun",
        type=int,
        default=3,
        help="Dış veri tazelik eşiği (gün, varsayılan: 3)",
    )
    parser.add_argument(
        "--ufuk-gun",
        type=int,
        default=None,
        help="Tarih penceresi: yalnız Ajan 1 veri günü ve sonraki N-1 gündeki sevkiyatlara MGM/KGM "
        "etkisi uygulanır (ör. 3; verilmezse tarih puana girmez)",
    )
    parser.add_argument(
        "--hesap",
        choices=HESAP_SURUMLERI,
        default="v2",
        help="Puan kuralları (varsayılan: v2): v2 10 günlük hava tahmini, araç ağırlığı ve güzergâh yakıt "
        "ortalaması (#129, #131, #132); v1 yalnız MGM uyarısı ve KGM bülteni, yakıt etkisi yok",
    )
    parser.add_argument(
        "--referans-tarih",
        type=str,
        default=None,
        help="Tazelik kontrolü için referans tarih YYYY-MM-DD (varsayılan: bugün)",
    )

    args = parser.parse_args()
    if not args.ajan1_json:
        args.ajan1_json = varsayilan_ajan1_yolu(VERI_DIZINI)
    print(f"[BILGI] Ajan 1 girdisi: {args.ajan1_json}")
    ref_tarih = date.fromisoformat(args.referans_tarih) if args.referans_tarih else None

    if not args.cikti_json:
        args.cikti_json = str(VERI_DIZINI / "ajan2_mesaj.json")
        if not args.cikti_csv:
            args.cikti_csv = str(VERI_DIZINI / "ajan2_risk_analizi.csv")

    try:
        kod, sonuc = calistir(
            args.ajan1_json,
            args.sevkiyat_csv,
            args.cikti_json,
            cikti_csv=args.cikti_csv,
            cikti_red_json=args.cikti_red_json,
            red_json=args.red_json,
            referans_tarih=ref_tarih,
            max_yas_gun=args.max_yas_gun,
            ufuk_gun=args.ufuk_gun,
            hesap_surumu=args.hesap,
        )
    except (OSError, ValueError) as hata:
        print(f"[HATA - AJAN 2] {hata}", file=sys.stderr)
        sys.exit(1)
    if kod != 0:
        sys.exit(kod)

    paket = sonuc
    if args.red_json:
        print(f"[BILGI] Ajan 3 reddine yanıt: {paket['geri_gonderme']['red_mesaj_id']}")
    ozet = paket["ozet"]
    print(
        f"[OK] Ajan 2 Risk Analizi tamamlandi: {ozet['toplam_sevkiyat']} sevkiyat incelendi, "
        f"{ozet['yuksek_ve_kritik_risk_sayisi']} yuksek/kritik riskli sevkiyat -> {args.cikti_json}"
    )


if __name__ == "__main__":
    main()
