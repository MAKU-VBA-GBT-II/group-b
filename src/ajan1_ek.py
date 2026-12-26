"""Ajan 1 ek kaynakları: 10 günlük hava tahmini (#129) ve karayolu mesafe/süresi (#133)."""

import datetime
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
ONBELLEK = KOK / "data" / "guzergah_onbellek.json"
HAVA_URL = "https://api.open-meteo.com/v1/forecast"
ROTA_URL = "https://valhalla1.openstreetmap.de/route"
# Feribotlu seçenek (#143): yol iki parça istenir, geçiş süresi ayrıca eklenir.
FERIBOT_ONBELLEK = KOK / "data" / "feribot_guzergah_onbellek.json"
ISKELELER = {"Eskihisar": (40.7662, 29.4229), "Topcular": (40.6913, 29.4342)}
FERIBOT_GECIS_DK = 34  # #143'teki geçiş süresi; bekleme hariç
TAHMIN_GUNU = 11  # bugün + sonraki 10 gün
# Kamyon: hız (km/s), ağırlık (ton), yükseklik, uzunluk, genişlik (m). Araç tablosu (#131) gelince ağırlık oradan alınır.
KAMYON_AYARLARI = {"top_speed": 90, "weight": 16, "height": 3.8, "length": 10, "width": 2.5, "use_ferry": 0}
NOKTA_ARALIGI_KM = 1.0  # rota çizgisi dosya büyümesin diye seyrekleştirilir (#141)
ROTA_BEKLEME_SN = 1.1  # ortak sunucuya saniyede birden fazla istek gönderilmez

# Yaklaşık il merkezi koordinatları (enlem, boylam)
MERKEZLER = {
    "Adana": (37.000, 35.321),
    "Ankara": (39.920, 32.854),
    "Antalya": (36.897, 30.713),
    "Bursa": (40.183, 29.067),
    "Gaziantep": (37.066, 37.383),
    "Istanbul": (41.008, 28.978),
    "Izmir": (38.423, 27.143),
    "Trabzon": (41.005, 39.717),
}

_HAVA_ALANLARI = {
    "yagis_mm": "precipitation_sum",
    "kar_cm": "snowfall_sum",
    "ruzgar_hamle_kmh": "wind_gusts_10m_max",
    "en_dusuk_sicaklik_c": "temperature_2m_min",
}


def _json_iste(url, govde=None):
    istek = urllib.request.Request(
        url,
        data=json.dumps(govde).encode("utf-8") if govde is not None else None,
        headers={"User-Agent": "LIN-group-b-ders-projesi", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(istek, timeout=30) as yanit:
        return json.load(yanit)


def hava_tahmini_topla(bugun_str, iste=_json_iste):
    """İl ve gün başına bir kayıt. Ölçümü eksik gün yazılmaz (0 kabul edilmez)."""
    kayitlar = []
    for il, (enlem, boylam) in MERKEZLER.items():
        sorgu = urllib.parse.urlencode({
            "latitude": enlem,
            "longitude": boylam,
            "daily": ",".join(_HAVA_ALANLARI.values()),
            "forecast_days": TAHMIN_GUNU,
            "timezone": "Europe/Istanbul",
        })
        url = f"{HAVA_URL}?{sorgu}"
        try:
            gunluk = iste(url)["daily"]
            for i, tarih in enumerate(gunluk["time"]):
                olcum = {ad: gunluk[kaynak][i] for ad, kaynak in _HAVA_ALANLARI.items()}
                if any(v is None for v in olcum.values()):
                    continue
                kayitlar.append({"il": il, "tarih": tarih, **olcum, "kaynak_url": url, "erisim_tarihi": bugun_str})
        except (OSError, ValueError, KeyError, IndexError, TypeError) as hata:
            print(f"[UYARI - AJAN 1] {il} hava tahmini alınamadı: {hata}", file=sys.stderr)
    return kayitlar


def cizgi_coz(kodlu):
    """Valhalla "shape" metnini (6 basamaklı polyline) [enlem, boylam] listesine çevirir."""
    degerler, sayi, kaydirma = [], 0, 0
    for harf in kodlu:
        parca = ord(harf) - 63
        sayi |= (parca & 0x1F) << kaydirma
        kaydirma += 5
        if parca < 0x20:
            degerler.append(~(sayi >> 1) if sayi & 1 else sayi >> 1)
            sayi, kaydirma = 0, 0
    enlem, boylam, noktalar = 0, 0, []
    for i in range(0, len(degerler) - 1, 2):
        enlem += degerler[i]
        boylam += degerler[i + 1]
        noktalar.append([enlem / 1e6, boylam / 1e6])
    return noktalar


def seyrekles(noktalar, aralik_km=NOKTA_ARALIGI_KM):
    """Ardışık noktalar arasında yaklaşık aralik_km bırakır; ilk ve son nokta korunur."""
    if len(noktalar) < 2:
        raise ValueError("rota çizgisi boş")
    secilen = [noktalar[0]]
    for enlem, boylam in noktalar[1:-1]:
        son_enlem, son_boylam = secilen[-1]
        dx = (boylam - son_boylam) * 111.32 * math.cos(math.radians(enlem))
        if math.hypot(dx, (enlem - son_enlem) * 110.57) >= aralik_km:
            secilen.append([enlem, boylam])
    secilen.append(noktalar[-1])
    return [[round(e, 4), round(b, 4)] for e, b in secilen]


def guzergah_sureleri_topla(bugun_str, onbellek=ONBELLEK, iste=_json_iste, bekleme_sn=ROTA_BEKLEME_SN):
    """
    Kayıtlı güzergâh için yeniden istek gönderilmez; kaydın alındığı tarih korunur.
    Servis ilk hatasında bu koşuda başka istek denenmez, yalnız kayıtlı sonuçlar kullanılır.
    """
    onbellek = Path(onbellek)
    try:
        kayitli = json.loads(onbellek.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kayitli = {}

    servis_acik, yeni = True, False
    for cikis, a in MERKEZLER.items():
        for varis, b in MERKEZLER.items():
            anahtar = f"{cikis}>{varis}"
            if cikis == varis or anahtar in kayitli or not servis_acik:
                continue
            try:
                yolculuk = iste(ROTA_URL, {
                    "locations": [{"lat": a[0], "lon": a[1]}, {"lat": b[0], "lon": b[1]}],
                    "costing": "truck",
                    "costing_options": {"truck": KAMYON_AYARLARI},
                    "units": "kilometers",
                })["trip"]
                ozet = yolculuk["summary"]
                cizgi = seyrekles([n for ayak in yolculuk["legs"] for n in cizgi_coz(ayak["shape"])])
                mesafe, dakika = round(ozet["length"]), round(ozet["time"] / 60)
                if mesafe <= 0 or dakika <= 0:
                    raise ValueError("sıfır mesafe/süre")
                kayitli[anahtar] = {
                    "cikis": cikis, "varis": varis, "mesafe_km": mesafe, "surus_dk": dakika,
                    "kaynak_url": ROTA_URL, "erisim_tarihi": bugun_str, "rota_cizgisi": cizgi,
                    "has_ferry": bool(ozet["has_ferry"]),
                }
                yeni = True
            except (OSError, ValueError, KeyError, IndexError, TypeError) as hata:
                print(f"[UYARI - AJAN 1] Güzergâh servisi yanıt vermedi ({anahtar}): {hata}", file=sys.stderr)
                servis_acik = False
            time.sleep(bekleme_sn)

    if yeni:
        onbellek.parent.mkdir(parents=True, exist_ok=True)
        onbellek.write_text(json.dumps(kayitli, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return list(kayitli.values())


def _kara_parcasi(a, b, iste):
    """İki nokta arasında feribotsuz kamyon yolu: (km, saniye, çizgi)."""
    yolculuk = iste(ROTA_URL, {
        "locations": [{"lat": a[0], "lon": a[1]}, {"lat": b[0], "lon": b[1]}],
        "costing": "truck",
        "costing_options": {"truck": KAMYON_AYARLARI},
        "units": "kilometers",
    })["trip"]
    ozet = yolculuk["summary"]
    if ozet["has_ferry"]:
        raise ValueError("yol parçasında feribot var")
    if ozet["length"] <= 0 or ozet["time"] <= 0:
        raise ValueError("sıfır mesafe/süre")
    cizgi = seyrekles([n for ayak in yolculuk["legs"] for n in cizgi_coz(ayak["shape"])])
    return ozet["length"], ozet["time"], cizgi


def feribot_guzergahlari_topla(bugun_str, onbellek=FERIBOT_ONBELLEK, iste=_json_iste, bekleme_sn=ROTA_BEKLEME_SN):
    """İstanbul'un 14 güzergâhının Eskihisar-Topçular arabalı vapurlu hali."""
    onbellek = Path(onbellek)
    try:
        kayitli = json.loads(onbellek.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kayitli = {}

    servis_acik, yeni = True, False
    for cikis, a in MERKEZLER.items():
        for varis, b in MERKEZLER.items():
            anahtar = f"{cikis}>{varis}"
            if cikis == varis or "Istanbul" not in (cikis, varis) or anahtar in kayitli or not servis_acik:
                continue
            ilk, son = ISKELELER["Eskihisar"], ISKELELER["Topcular"]
            if varis == "Istanbul":
                ilk, son = son, ilk
            try:
                km1, sn1, cizgi1 = _kara_parcasi(a, ilk, iste)
                time.sleep(bekleme_sn)
                km2, sn2, cizgi2 = _kara_parcasi(son, b, iste)
                surus_dk = round((sn1 + sn2) / 60)
                kayitli[anahtar] = {
                    "cikis": cikis, "varis": varis, "mesafe_km": round(km1 + km2), "surus_dk": surus_dk,
                    "gecis_dk": FERIBOT_GECIS_DK, "sure_dk": surus_dk + FERIBOT_GECIS_DK,
                    "feribot_hatti": "Eskihisar-Topçular", "kaynak_url": ROTA_URL,
                    "erisim_tarihi": bugun_str, "rota_cizgisi": cizgi1 + cizgi2,
                }
                yeni = True
            except (OSError, ValueError, KeyError, IndexError, TypeError) as hata:
                print(f"[UYARI - AJAN 1] Feribotlu güzergâh alınamadı ({anahtar}): {hata}", file=sys.stderr)
                servis_acik = False
            time.sleep(bekleme_sn)

    if yeni:
        onbellek.parent.mkdir(parents=True, exist_ok=True)
        onbellek.write_text(json.dumps(kayitli, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return list(kayitli.values())


def ek_bolumleri_topla(bugun_str):
    bolumler = {
        "hava_tahmini": hava_tahmini_topla(bugun_str),
        "guzergah_sureleri": guzergah_sureleri_topla(bugun_str),
        "feribot_guzergahlari": feribot_guzergahlari_topla(bugun_str),
    }
    return {ad: liste for ad, liste in bolumler.items() if liste}
