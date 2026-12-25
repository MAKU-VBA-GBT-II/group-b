"""Ajan 1 ek kaynakları: 10 günlük hava tahmini (#129) ve karayolu mesafe/süresi (#133)."""

import datetime
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
ONBELLEK = KOK / "data" / "guzergah_onbellek.json"
HAVA_URL = "https://api.open-meteo.com/v1/forecast"
ROTA_URL = "https://valhalla1.openstreetmap.de/route"
TAHMIN_GUNU = 11  # bugün + sonraki 10 gün
AZAMI_HIZ_KMH = 90  # kamyon için üst hız sınırı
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
                ozet = iste(ROTA_URL, {
                    "locations": [{"lat": a[0], "lon": a[1]}, {"lat": b[0], "lon": b[1]}],
                    "costing": "truck",
                    "costing_options": {"truck": {"top_speed": AZAMI_HIZ_KMH}},
                    "units": "kilometers",
                })["trip"]["summary"]
                mesafe, dakika = round(ozet["length"]), round(ozet["time"] / 60)
                if mesafe <= 0 or dakika <= 0:
                    raise ValueError("sıfır mesafe/süre")
                kayitli[anahtar] = {
                    "cikis": cikis, "varis": varis, "mesafe_km": mesafe, "surus_dk": dakika,
                    "kaynak_url": ROTA_URL, "erisim_tarihi": bugun_str,
                }
                yeni = True
            except (OSError, ValueError, KeyError, TypeError) as hata:
                print(f"[UYARI - AJAN 1] Güzergâh servisi yanıt vermedi ({anahtar}): {hata}", file=sys.stderr)
                servis_acik = False
            time.sleep(bekleme_sn)

    if yeni:
        onbellek.parent.mkdir(parents=True, exist_ok=True)
        onbellek.write_text(json.dumps(kayitli, ensure_ascii=False, indent=1), encoding="utf-8")
    return list(kayitli.values())


def ek_bolumleri_topla(bugun_str):
    bolumler = {
        "hava_tahmini": hava_tahmini_topla(bugun_str),
        "guzergah_sureleri": guzergah_sureleri_topla(bugun_str),
    }
    return {ad: liste for ad, liste in bolumler.items() if liste}
