#!/usr/bin/env python3
"""LIN Web Paneli — yerel sunucu (Issue #117 taslağı).

Yalnızca Python standart kütüphanesiyle çalışır ve sadece bu bilgisayardan (127.0.0.1)
erişilebilir:

    python web/sunucu.py              # http://127.0.0.1:8765
    python web/sunucu.py --port 9000

- Tanıtım sayfası, şirket hesabı (kayıt/giriş) ve şirket paneli sunar.
- Her şirketin sevkiyatları, ayarları ve analiz geçmişi `panel_veri/` altında (gitignore'lu)
  ayrı klasörde tutulur; şifreler PBKDF2-SHA256 ile tuzlanıp saklanır.
- "Analizi başlat" gerçek Çekirdek'i (cekirdek/cekirdek.mjs) çalıştırır: şirketin sevkiyat
  CSV'si `--ek ajan2/ajan3="--sevkiyat-csv …"` ile Ajan 2 ve Ajan 3'e geçer; ilerleme
  runs/<oturum-id>/oturum.jsonl'dan okunur, izin istekleri panelde onaylanır.
"""

import argparse
import csv
import hashlib
import hmac
import io
import json
import os
import random
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import date, datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

KOK = Path(__file__).resolve().parent.parent
STATIK = Path(__file__).resolve().parent / "statik"
VERI = KOK / "panel_veri"
RUNS = KOK / "runs"
CEKIRDEK = KOK / "cekirdek" / "cekirdek.mjs"
AYAR = KOK / "cekirdek" / "config.json"
ARAC_TABLOSU = KOK / "data" / "arac_tipleri.csv"  # #131: Ajan 2 ile aynı tablo
VENV_BIN = KOK / ".venv" / ("Scripts" if os.name == "nt" else "bin")

sys.path.insert(0, str(KOK / "src"))
import csv_oku  # noqa: E402
from simulasyon import MESAFE_MATRISI, MOD_CARPANI, MOD_HIZ_KMH, VARSAYILAN_SEHIRLER, mesafe_getir  # noqa: E402

SEHIRLER = list(VARSAYILAN_SEHIRLER)
SEHIR_ETIKET = {
    "Istanbul": "İstanbul", "Ankara": "Ankara", "Izmir": "İzmir", "Bursa": "Bursa",
    "Antalya": "Antalya", "Adana": "Adana", "Trabzon": "Trabzon", "Gaziantep": "Gaziantep",
}
# Program yalnız karayolu sevkiyatlarıyla çalışır (#130): yol kapanması riski yalnız karayoluna uygulanır.
# Ajan 2'nin v3.0 şeması tasima_modu sütununu beklediği için saklanan CSV'de bu sütun "kara" olarak kalır.
KARAYOLU = "kara"
MODLAR = [KARAYOLU]
ESKI_MOD_ADLARI = {"kara": "karayolu", "demiryolu": "demiryolu", "deniz": "denizyolu", "hava": "havayolu"}
DURUMLAR = ["zamaninda", "gecikmeli", "iptal"]
SUTUNLAR = [
    "sevkiyat_id", "tarih", "cikis_sehri", "varis_sehri", "tasima_modu",
    "agirlik_kg", "mesafe_km", "ucret_tl", "teslim_suresi_saat", "durum",
    "arac_tipi",  # #131: isteğe bağlı; boşsa Ajan 2 yükü taşıyan en küçük aracı seçer
]
# İçe aktarmanın kabul ettiği sütunlar (#134). Boş CSV şablonu, zorunlu sütun denetimi ve paneldeki
# açıklama tablosu bu tek listeden üretilir; yeni bir sütun yalnız buraya eklenir.
ICE_AKTARMA_SUTUNLARI = [
    {"ad": "tarih", "zorunlu": True, "aciklama": "Planlanan sevkiyat tarihi (YYYY-AA-GG)", "ornek": "2026-12-28"},
    {"ad": "cikis_sehri", "zorunlu": True, "aciklama": "Çıkış şehri; kabul edilen 8 merkezden biri", "ornek": "Istanbul"},
    {"ad": "varis_sehri", "zorunlu": True, "aciklama": "Varış şehri; 8 merkezden biri, çıkıştan farklı", "ornek": "Ankara"},
    {"ad": "agirlik_kg", "zorunlu": True, "aciklama": "Yük ağırlığı, kg (1–60000 arası tam sayı)", "ornek": "4500"},
    {"ad": "ucret_tl", "zorunlu": False, "aciklama": "Planlanan ücret, TL. Boş bırakılırsa rota ve ağırlığa göre önerilir", "ornek": "3250.00"},
    {"ad": "durum", "zorunlu": False, "aciklama": "zamaninda, gecikmeli ya da iptal. Boş bırakılırsa zamaninda", "ornek": "zamaninda"},
    {"ad": "arac_tipi", "zorunlu": False, "aciklama": "Araç tablosundaki tiplerden biri. Boş bırakılırsa yükü taşıyan en küçük araç seçilir", "ornek": "kamyon"},
]
ZORUNLU_SUTUNLAR = [s["ad"] for s in ICE_AKTARMA_SUTUNLARI if s["zorunlu"]]
SABLON_DOSYA_ADI = "sevkiyat-sablonu.csv"
MAX_SEVKIYAT = 2000
DEMO_ID = "demo"
OTURUM_SURESI_SN = 12 * 3600
ARSIV_REFERANS_TARIHI = "2026-12-03"  # sahte Ajan 1'in kopyaladığı 2 Aralık verisi için
# Demo sevkiyatları (20–26 Kasım) arşiv verisinin (2 Aralık) etrafına kaydırılır: 1 Aralık
# geçmiş, 2–4 Aralık tahmin penceresi içinde, 5–7 Aralık ufuk dışında kalır.
DEMO_TARIH_KAYMASI_GUN = 11
VARSAYILAN_UFUK_GUN = 3
# #129: v2 hesabı bugün + sonraki 10 günün hava tahminini kullanır (Ajan 2 `--hesap v2`).
HESAP_SURUMLERI = ("v1", "v2")
V2_UFUK_GUN = 11

KILIT = threading.RLock()
OTURUMLAR = {}  # token -> (sirket_id, bitis)
KOSULAR = {}  # kosu_no -> Kosu


class IstekHatasi(Exception):
    def __init__(self, mesaj, durum=HTTPStatus.BAD_REQUEST):
        super().__init__(mesaj)
        self.durum = durum


# ---------------------------------------------------------------- depolama
def _json_oku(yol, varsayilan):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return varsayilan


def _json_yaz(yol, veri):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)


def hesaplar():
    return _json_oku(VERI / "hesaplar.json", {})


def hesaplari_yaz(h):
    _json_yaz(VERI / "hesaplar.json", h)


def sirket_dizini(sid):
    return VERI / "sirketler" / sid


def varsayilan_ayarlar(ad, sektor=""):
    return {
        "profil": {
            "ad": ad, "sektor": sektor, "merkez_sehir": "Ankara", "telefon": "",
            "eposta_iletisim": "", "imza": f"{ad} — Müşteri Hizmetleri",
        },
        "sehirler": list(SEHIRLER),
        "analiz": {
            "arac": "sahte", "izin_modu": "sor", "kritik_esik": 65, "max_ort_risk": None,
            "zorunlu_kaynaklar": [], "max_red_turu": 2, "max_yas_gun": 7,
            "tarih_ufku_gun": VARSAYILAN_UFUK_GUN, "hesap_surumu": "v2",
        },
    }


def ayarlar_oku(sid):
    a = _json_oku(sirket_dizini(sid) / "ayarlar.json", None)
    if a is None:
        a = varsayilan_ayarlar(hesaplar().get(sid, {}).get("ad", "Şirket"))
    return a


def sevkiyatlar_oku(sid):
    yol = sirket_dizini(sid) / "sevkiyatlar.csv"
    if not yol.exists():
        return []
    with yol.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def karayolu_disi(s):
    """Karayolu dışı eski kayıt mı? (#130 öncesi panelde havayolu/demiryolu/denizyolu seçilebiliyordu.)"""
    return (s.get("tasima_modu") or KARAYOLU) != KARAYOLU


def analiz_girdisi_yaz(sid):
    """Analize yalnız karayolu kayıtları girer; karayolu dışı eski kayıtlar sessizce çevrilmez, dışarıda kalır."""
    liste = sevkiyatlar_oku(sid)
    dahil = [s for s in liste if not karayolu_disi(s)]
    yol = sirket_dizini(sid) / "analiz_girdisi.csv"
    with yol.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR, lineterminator="\n")
        w.writeheader()
        for s in dahil:
            w.writerow({**{k: s.get(k, "") for k in SUTUNLAR}, "tasima_modu": KARAYOLU})
    return yol, dahil, len(liste) - len(dahil)


def sablon_csv():
    """Boş sevkiyat şablonu: yalnız başlık satırı. Türkçe Excel'in açıp aynı biçimde kaydedebilmesi için
    noktalı virgül ayraçlı ve UTF-8 BOM'lu yazılır."""
    return "﻿" + ";".join(s["ad"] for s in ICE_AKTARMA_SUTUNLARI) + "\r\n"


def csv_okuyucu(metin):
    """Virgüllü ya da noktalı virgüllü CSV okuyucusu (asıl okuma: web/csv_oku.py)."""
    return csv_oku.okuyucu_olustur(metin)


def sevkiyatlar_yaz(sid, satirlar):
    yol = sirket_dizini(sid) / "sevkiyatlar.csv"
    yol.parent.mkdir(parents=True, exist_ok=True)
    satirlar = sorted(satirlar, key=lambda s: (s["tarih"], s["sevkiyat_id"]))
    with yol.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR, lineterminator="\n")
        w.writeheader()
        for s in satirlar:
            w.writerow({k: s.get(k, "") for k in SUTUNLAR})


def analizler_oku(sid):
    return _json_oku(sirket_dizini(sid) / "analizler.json", [])


def analizler_yaz(sid, liste):
    _json_yaz(sirket_dizini(sid) / "analizler.json", liste)


# ---------------------------------------------------------------- güvenlik
def sifre_ozeti(sifre, tuz=None):
    tuz = tuz or secrets.token_hex(16)
    ozet = hashlib.pbkdf2_hmac("sha256", sifre.encode(), bytes.fromhex(tuz), 200_000).hex()
    return ozet, tuz


def sifre_dogru(sifre, kayit):
    if "tuz" not in kayit:
        return False
    ozet, _ = sifre_ozeti(sifre, kayit["tuz"])
    return hmac.compare_digest(ozet, kayit["sifre_ozeti"])


def oturum_ac(sid):
    token = secrets.token_urlsafe(32)
    with KILIT:
        OTURUMLAR[token] = (sid, time.time() + OTURUM_SURESI_SN)
    return token


def sirket_kodu(ad, mevcut):
    harf = re.sub(r"[^A-Z0-9]", "", ad.upper().translate(str.maketrans("ÇĞİÖŞÜ", "CGIOSU")))
    taban = (harf or "SRK")[:5]
    kod = taban
    n = 2
    kodlar = {h.get("kod") for h in mevcut.values()}
    while kod in kodlar or kod == "G3":
        kod = f"{taban[:4]}{n}"
        n += 1
    return kod


# ---------------------------------------------------------------- sevkiyat kuralları
def arac_tipleri():
    """data/arac_tipleri.csv (#131) varsa araç tipleri, kapasiteye göre küçükten büyüğe; yoksa boş liste."""
    if not ARAC_TABLOSU.exists():
        return []
    araclar = []
    with ARAC_TABLOSU.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            try:
                araclar.append({"arac_tipi": r["arac_tipi"].strip(), "kapasite_kg": float(r["kapasite_kg"])})
            except (KeyError, TypeError, ValueError):
                continue
    return sorted(araclar, key=lambda a: a["kapasite_kg"])


def tahmin(cikis, varis, agirlik):
    mesafe = mesafe_getir(cikis, varis)
    ucret = round(agirlik * 0.50 + mesafe * MOD_CARPANI[KARAYOLU] * 1.60, 2)
    sure = round(mesafe / MOD_HIZ_KMH[KARAYOLU] + 4.0, 1)
    return {"mesafe_km": mesafe, "ucret_tl": ucret, "teslim_suresi_saat": sure}


def sevkiyat_dogrula(g, kod, mevcut_idler, sevkiyat_id=None):
    """Formdan veya CSV'den gelen bir satırı Ajan 2'nin v3.0 şemasına çevirir ve doğrular."""
    def al(k):
        return str(g.get(k, "") or "").strip()

    hatalar = []
    tarih = al("tarih")
    try:
        date.fromisoformat(tarih)
    except ValueError:
        hatalar.append("tarih YYYY-AA-GG (2026-12-28) ya da GG.AA.YYYY (28.12.2026) biçiminde olmalı")
    cikis, varis, durum = al("cikis_sehri"), al("varis_sehri"), al("durum") or "zamaninda"
    mod = al("tasima_modu") or KARAYOLU  # sütun yoksa ya da boşsa kayıt karayolu sayılır
    if mod != KARAYOLU:
        hatalar.append(
            f"taşıma modu '{mod}' ({ESKI_MOD_ADLARI.get(mod, 'tanımsız')}) desteklenmiyor; program yalnız karayolu "
            "sevkiyatlarıyla çalışır — tasima_modu sütununu kaldırın, boş bırakın ya da 'kara' yazın")
    if cikis not in SEHIRLER:
        hatalar.append(f"çıkış şehri ağdaki 8 merkezden biri olmalı ({cikis or 'boş'})")
    if varis not in SEHIRLER:
        hatalar.append(f"varış şehri ağdaki 8 merkezden biri olmalı ({varis or 'boş'})")
    if cikis and cikis == varis:
        hatalar.append("çıkış ve varış aynı olamaz")
    if durum not in DURUMLAR:
        hatalar.append("durum zamaninda / gecikmeli / iptal olmalı")
    try:
        agirlik = int(float(al("agirlik_kg") or 0))
        if not 1 <= agirlik <= 60000:
            raise ValueError
    except ValueError:
        hatalar.append("ağırlık 1–60000 kg arası tam sayı olmalı")
        agirlik = 0
    arac_tipi = al("arac_tipi")
    if arac_tipi:
        araclar = arac_tipleri()
        arac = next((a for a in araclar if a["arac_tipi"].lower() == arac_tipi.lower()), None)
        if arac is None:
            secenek = ", ".join(a["arac_tipi"] for a in araclar)
            hatalar.append(f"araç tipi '{arac_tipi}' tanımsız; " + (
                f"{secenek} ya da boş" if secenek else "araç tablosu henüz yok, boş bırakın"))
        else:
            arac_tipi = arac["arac_tipi"]
            if agirlik and agirlik > arac["kapasite_kg"]:
                hatalar.append(f"yük {agirlik} kg, {arac_tipi} kapasitesini ({arac['kapasite_kg']:.0f} kg) aşıyor")
    if hatalar:
        raise IstekHatasi("; ".join(hatalar))

    t = tahmin(cikis, varis, agirlik)
    try:
        mesafe = int(float(al("mesafe_km") or t["mesafe_km"]))
        ucret = float(al("ucret_tl").replace(",", ".") or t["ucret_tl"])
        if mesafe <= 0 or ucret <= 0:
            raise ValueError
    except ValueError as exc:
        raise IstekHatasi("mesafe ve ücret pozitif sayı olmalı") from exc
    if durum == "iptal":
        sure = ""
    else:
        try:
            sure_f = float(al("teslim_suresi_saat").replace(",", ".") or t["teslim_suresi_saat"])
            if sure_f <= 0:
                raise ValueError
        except ValueError as exc:
            raise IstekHatasi("teslim süresi pozitif sayı olmalı") from exc
        sure = f"{sure_f:.1f}"

    sid = sevkiyat_id or al("sevkiyat_id")
    if not sid or not re.fullmatch(r"SVK-[A-Z0-9]+-\d{4,}", sid) or (sevkiyat_id is None and sid in mevcut_idler):
        sid = yeni_id(kod, mevcut_idler)
    return {
        "sevkiyat_id": sid, "tarih": tarih, "cikis_sehri": cikis, "varis_sehri": varis,
        "tasima_modu": KARAYOLU, "agirlik_kg": str(agirlik), "mesafe_km": str(mesafe),
        "ucret_tl": f"{ucret:.2f}", "teslim_suresi_saat": sure, "durum": durum, "arac_tipi": arac_tipi,
    }


def yeni_id(kod, mevcut_idler):
    en_buyuk = 0
    for i in mevcut_idler:
        m = re.fullmatch(rf"SVK-{re.escape(kod)}-(\d+)", i)
        if m:
            en_buyuk = max(en_buyuk, int(m.group(1)))
    yeni = f"SVK-{kod}-{en_buyuk + 1:04d}"
    mevcut_idler.add(yeni)
    return yeni


def toplu_olustur(g, kod, mevcut_idler):
    try:
        adet = int(g.get("adet", 0))
        bas = date.fromisoformat(g.get("baslangic"))
        bit = date.fromisoformat(g.get("bitis"))
        gecikme = float(g.get("gecikme_orani", 0.15))
        iptal = float(g.get("iptal_orani", 0.03))
        min_a = int(g.get("min_agirlik", 100))
        max_a = int(g.get("max_agirlik", 8000))
    except (TypeError, ValueError) as exc:
        raise IstekHatasi("adet, tarih aralığı ve oranlar geçerli olmalı") from exc
    sehirler = [s for s in g.get("sehirler", []) if s in SEHIRLER]
    rotalar = [
        r for r in g.get("rotalar", [])
        if r.get("cikis") in SEHIRLER and r.get("varis") in SEHIRLER and r["cikis"] != r["varis"]
    ]
    if not 1 <= adet <= 500:
        raise IstekHatasi("tek seferde 1–500 sevkiyat oluşturulabilir")
    if bit < bas or (bit - bas).days > 366:
        raise IstekHatasi("tarih aralığı geçersiz (en fazla 1 yıl)")
    if not rotalar and len(sehirler) < 2:
        raise IstekHatasi("en az 2 şehir ya da 1 rota seçin")
    if not (0 <= gecikme < 1 and 0 <= iptal < 1 and gecikme + iptal < 1) or not 1 <= min_a <= max_a <= 60000:
        raise IstekHatasi("oran veya ağırlık aralığı geçersiz")

    rng = random.Random()
    gun = (bit - bas).days + 1
    yeni = []
    for _ in range(adet):
        if rotalar:
            r = rng.choice(rotalar)
            cikis, varis = r["cikis"], r["varis"]
        else:
            cikis = rng.choice(sehirler)
            varis = rng.choice([s for s in sehirler if s != cikis])
        agirlik = rng.randint(min_a, max_a)
        t = tahmin(cikis, varis, agirlik)
        durum = rng.choices(DURUMLAR, weights=[1 - gecikme - iptal, gecikme, iptal])[0]
        ek = rng.uniform(-2, 2) if durum == "zamaninda" else rng.uniform(6, 24)
        sure = "" if durum == "iptal" else f"{max(1.0, t['teslim_suresi_saat'] + ek):.1f}"
        yeni.append({
            "sevkiyat_id": yeni_id(kod, mevcut_idler),
            "tarih": (bas + timedelta(days=rng.randrange(gun))).isoformat(),
            "cikis_sehri": cikis, "varis_sehri": varis, "tasima_modu": KARAYOLU,
            "agirlik_kg": str(agirlik), "mesafe_km": str(t["mesafe_km"]),
            "ucret_tl": f"{t['ucret_tl']:.2f}", "teslim_suresi_saat": sure, "durum": durum,
        })
    return yeni


# ---------------------------------------------------------------- demo şirket
def demo_hazirla():
    with KILIT:
        h = hesaplar()
        if DEMO_ID in h and (sirket_dizini(DEMO_ID) / "sevkiyatlar.csv").exists():
            return
        h[DEMO_ID] = {
            "ad": "Anadolu Ekspres Lojistik (Demo)", "eposta": "demo", "kod": "G3",
            "sektor": "Parsiyel ve komple taşımacılık", "demo": True,
            "olusturma": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        hesaplari_yaz(h)
        ayar = varsayilan_ayarlar(h[DEMO_ID]["ad"], h[DEMO_ID]["sektor"])
        ayar["profil"]["imza"] = "Anadolu Ekspres Lojistik — Operasyon Merkezi"
        _json_yaz(sirket_dizini(DEMO_ID) / "ayarlar.json", ayar)
        kaynak = KOK / "data" / "lojistik_sevkiyat_g3_ornek.csv"
        with kaynak.open(encoding="utf-8-sig", newline="") as f:
            # Demo şirketi yalnız karayolu kayıtlarıyla açılır (#130); örnek veri yenilenene kadar
            # dosyadaki karayolu dışı satırlar demoya alınmaz.
            satirlar = [s for s in csv.DictReader(f) if not karayolu_disi(s)]
        for satir in satirlar:
            satir["tarih"] = (date.fromisoformat(satir["tarih"]) + timedelta(days=DEMO_TARIH_KAYMASI_GUN)).isoformat()
        sevkiyatlar_yaz(DEMO_ID, satirlar)


# ---------------------------------------------------------------- dış koşullar (Ajan 1)
def son_ajan1_paketi():
    """En yeni gerçek Ajan 1 çıktısı: runs/*/ajan1.json (sahte koşular hariç) ve data/ajan1_gercek_ciktisi*.json."""
    adaylar = []
    for desen, kok in (("*/ajan1.json", RUNS), ("ajan1_gercek_ciktisi*.json", KOK / "data")):
        for yol in kok.glob(desen) if kok.exists() else []:
            if yol.parent.name.endswith("-sahte"):
                continue  # sahte koşu eski arşiv verisini kopyalar
            p = _json_oku(yol, None)
            if isinstance(p, dict) and isinstance(p.get("veri"), dict) and p.get("uretim_zamani"):
                adaylar.append((p["uretim_zamani"], str(yol), p))
    if not adaylar:
        return None
    return max(adaylar, key=lambda x: x[0])[2]


def kosullar_ozeti():
    p = son_ajan1_paketi()
    if not p:
        return {"var": False}
    v = p["veri"]
    yakit = []
    for y in v.get("akaryakit_fiyatlari", []):
        try:
            yakit.append(float(y["fiyat_tl"]))
        except (KeyError, TypeError, ValueError):
            pass
    seviye = {}
    for u in v.get("mgm_uyarilari", []):
        seviye[u.get("seviye", "?")] = seviye.get(u.get("seviye", "?"), 0) + 1
    kgm = v.get("kgm_yol_durumu", [])
    return {
        "var": True,
        "mesaj_id": p.get("mesaj_id"),
        "uretim_zamani": p.get("uretim_zamani"),
        "mgm_uyari_sayisi": len(v.get("mgm_uyarilari", [])),
        "mgm_seviyeler": seviye,
        "mgm_iller": sorted({u.get("il") for u in v.get("mgm_uyarilari", []) if u.get("il")})[:12],
        "kgm_kayit_sayisi": len(kgm),
        "kgm_kapali": sum(1 for k in kgm if str(k.get("durum", "")).lower() == "kapali"),
        "kgm_ornekler": [f"{k.get('guzergah')} ({k.get('durum')})" for k in kgm[:5]],
        "ortalama_motorin": round(sum(yakit) / len(yakit), 2) if yakit else None,
        "akaryakit_il_sayisi": len(yakit),
    }


# ---------------------------------------------------------------- analiz koşusu
def alt_surec_ortami():
    ortam = dict(os.environ)
    anahtar = next((k for k in ortam if k.upper() == "PATH"), "PATH")
    if VENV_BIN.exists():
        ortam[anahtar] = os.pathsep.join([str(VENV_BIN), ortam.get(anahtar, "")])
        ortam["VIRTUAL_ENV"] = str(KOK / ".venv")
    ortam["PYTHONUTF8"] = "1"
    ortam["PYTHONIOENCODING"] = "utf-8"
    return ortam


AJAN_AD = {"ajan1": "Ajan 1 · Veri toplama", "ajan2": "Ajan 2 · Risk analizi", "ajan3": "Ajan 3 · Denetim"}


def olay_ozeti(o):
    tur = o.get("olay")
    ajan = o.get("ajan")
    zaman = str(o.get("zaman", ""))  # ISO (UTC); panel yerel saate çevirir
    if tur == "arac_izi" and o.get("islem") == "arac_cagrisi":
        return {"zaman": zaman, "tur": "komut", "ajan": ajan, "metin": f"Komut: {str(o.get('baslik', ''))[:160]}"}
    metinler = {
        "baslangic": lambda: f"Zincir başladı · araç: {o.get('arac')}",
        "ajan_basladi": lambda: f"{AJAN_AD.get(ajan, ajan)} çalışmaya başladı",
        "ajan_bitti": lambda: f"{AJAN_AD.get(ajan, ajan)} işini bitirdi ({o.get('sure_sn')} sn)",
        "ajan_onay": lambda: f"Çıktı sözleşmeye uygun: {Path(str(o.get('cikti'))).name} ({o.get('mesaj_id', '')})",
        "red": lambda: f"Red zarfı: {o.get('gerekce') or (o.get('zarf') or {}).get('gerekce', '')}",
        "geri_gonderme": lambda: f"İş geri gönderildi → {o.get('hedef') or o.get('hedef_ajan') or ''}",
        "izin_karari": lambda: (
            f"İzin {'verildi' if str(o.get('karar', '')).startswith('allow') else 'reddedildi'}: "
            f"{str(o.get('baslik', ''))[:100]}"
        ),
        "sonuc": lambda: f"Sonuç: {o.get('durum')}",
        "hata": lambda: f"Hata: {o.get('mesaj') or o.get('hata') or ''}",
    }
    if tur in metinler:
        return {"zaman": zaman, "tur": tur, "ajan": ajan, "metin": str(metinler[tur]())[:300]}
    return None


def adim_durumlari(olaylar, bitti, kod):
    sira = ("ajan1", "ajan2", "ajan3")
    adimlar = {a: "bekliyor" for a in sira}
    for o in olaylar:
        a = o.get("ajan")
        if a not in adimlar:
            continue
        if o["tur"] == "ajan_basladi":
            adimlar[a] = "calisiyor"
            for sonra in sira[sira.index(a) + 1:]:
                adimlar[sonra] = "bekliyor"
        elif o["tur"] == "ajan_onay":
            adimlar[a] = "tamam"
        elif o["tur"] in ("red", "geri_gonderme"):
            adimlar[a] = "red"
    if bitti and kod != 0:
        for a, d in adimlar.items():
            if d == "calisiyor":
                adimlar[a] = "hata"
    return adimlar


def sonuc_etiketi(kod, iptal):
    if iptal or kod == 130:
        return "iptal"
    return {0: "onay", 3: "durdu"}.get(kod, "hata")


def ajan_ek_argumanlari(a, csv_goreli):
    """Analiz ayarlarından Ajan 2 ve Ajan 3'e `--ek` ile geçen argümanlar."""
    ek2 = f"--sevkiyat-csv {csv_goreli}"
    if a["arac"] == "sahte":
        ek2 += f" --referans-tarih {ARSIV_REFERANS_TARIHI}"
    ek3 = f"--sevkiyat-csv {csv_goreli} --esik {int(a['kritik_esik'])} --max-yas-gun {int(a['max_yas_gun'])}"
    if a["arac"] == "sahte":  # #142: Ajan 3 de günlük yakıt fiyatını Ajan 2 ile aynı günden alsın (tazelik kontrolü ayrı)
        ek3 += f" --analiz-tarihi {ARSIV_REFERANS_TARIHI}"
    ufuk = int(a.get("tarih_ufku_gun", VARSAYILAN_UFUK_GUN) or 0)
    if a.get("hesap_surumu") == "v2":  # #129: 10 günlük hava tahmini, güzergâh yakıtı, araç ağırlığı
        ek2 += " --hesap v2"
        ufuk = V2_UFUK_GUN
    else:  # Ajan 2'nin varsayılanı v2'dir; kayıtlı v1 seçimi açıkça geçirilir
        ek2 += " --hesap v1"
    if ufuk > 0:  # tarih penceresi: Ajan 2 ve Ajan 3 aynı kuralla hesaplar
        ek2 += f" --ufuk-gun {ufuk}"
        ek3 += f" --ufuk-gun {ufuk}"
    if a.get("max_ort_risk") not in (None, ""):
        ek3 += f" --max-ort-risk {float(a['max_ort_risk'])}"
    if a.get("zorunlu_kaynaklar"):
        ek3 += f" --zorunlu-kaynaklar {','.join(a['zorunlu_kaynaklar'])}"
    return ek2, ek3


class Kosu:
    """Tek bir Çekirdek koşusu: süreç, stdout tamponu, jsonl olayları ve bekleyen izin."""

    def __init__(self, sid, kosu_no, ayar, csv_goreli):
        self.sid = sid
        self.no = kosu_no
        self.ayar = ayar
        self.baslangic = time.time()
        self.satirlar = []
        self.kosu_dizini = None
        self.olaylar = []
        self._ofset = 0
        self.izin_bekleyen = {}
        self.bitti = False
        self.cikis_kodu = None
        self.iptal = False
        a = ayar["analiz"]
        node = shutil.which("node")
        if not node:
            raise IstekHatasi("Node.js bulunamadı; Çekirdek çalıştırılamıyor.", HTTPStatus.SERVICE_UNAVAILABLE)
        ek2, ek3 = ajan_ek_argumanlari(a, csv_goreli)
        sehirler = ", ".join(SEHIR_ETIKET[s] for s in ayar.get("sehirler", SEHIRLER))
        is_metni = (
            f"{ayar['profil']['ad']} için bugünkü MGM hava uyarıları, KGM yol durumu ve akaryakıt "
            f"fiyatlarına göre şirketin kendi sevkiyatlarını ({sehirler}) risk açısından analiz et, "
            f"denetle ve müşterilere gönderilecek bilgilendirme mesajlarını hazırla."
        )
        # İsteğe bağlı yerel Çekirdek ayarı (ör. npx'in takıldığı makinede ACP aracını doğrudan
        # node ile başlatmak için): LIN_CEKIRDEK_AYAR=<yol>. Verilmezse cekirdek/config.json kullanılır.
        yerel_ayar = os.environ.get("LIN_CEKIRDEK_AYAR")
        ayar_arg = ["--ayar", str(Path(yerel_ayar).resolve())] if yerel_ayar else []
        self.komut = [
            node, str(CEKIRDEK), *ayar_arg, "--arac", a["arac"], "--izin", a["izin_modu"],
            "--max-red", str(int(a["max_red_turu"])),
            "--ek", f"ajan2={ek2}", "--ek", f"ajan3={ek3}", is_metni,
        ]
        self.surec = subprocess.Popen(
            self.komut, cwd=KOK, env=alt_surec_ortami(), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
            errors="replace", bufsize=1,
        )
        threading.Thread(target=self._oku, daemon=True).start()

    def _oku(self):
        for satir in self.surec.stdout:
            satir = satir.rstrip("\n")
            with KILIT:
                self.satirlar.append(satir)
                del self.satirlar[:-400]
                if self.kosu_dizini is None:
                    m = re.search(r"koşu klasörü: (\S+)", satir)
                    if m:
                        self.kosu_dizini = KOK / m.group(1)
        kod = self.surec.wait()
        self._olaylari_tazele()
        with KILIT:
            self.bitti = True
            self.cikis_kodu = kod
        self._kaydet()

    def _olaylari_tazele(self):
        if not self.kosu_dizini:
            return
        yol = self.kosu_dizini / "oturum.jsonl"
        if not yol.exists():
            return
        with KILIT:
            with yol.open("rb") as f:
                f.seek(self._ofset)
                ham = f.read()
            son = ham.rfind(b"\n")
            if son < 0:
                return
            self._ofset += son + 1
            for satir in ham[: son + 1].decode("utf-8", errors="replace").splitlines():
                try:
                    o = json.loads(satir)
                except ValueError:
                    continue
                self._olay_isle(o)

    def _olay_isle(self, o):
        tur = o.get("olay")
        mesaj = o.get("mesaj")
        if tur == "gelen" and isinstance(mesaj, dict) and mesaj.get("method") == "session/request_permission":
            p = mesaj.get("params", {})
            tc = p.get("toolCall", {})
            girdi = tc.get("rawInput") or {}
            self.izin_bekleyen[tc.get("toolCallId")] = {
                "ajan": o.get("ajan"),
                "ajan_ad": AJAN_AD.get(o.get("ajan"), o.get("ajan")),
                "baslik": tc.get("title") or tc.get("kind") or "işlem",
                "komut": girdi.get("command") or girdi.get("file_path") or girdi.get("url") or "",
            }
            return
        if tur == "izin_karari":
            self.izin_bekleyen.pop(o.get("arac_id"), None)
        ozet = olay_ozeti(o)
        if ozet:
            self.olaylar.append(ozet)

    def izin_ver(self, karar):
        self._olaylari_tazele()
        with KILIT:
            if not self.izin_bekleyen or self.bitti:
                raise IstekHatasi("Bekleyen izin isteği yok.", HTTPStatus.CONFLICT)
            self.izin_bekleyen.clear()
            self.surec.stdin.write(("e" if karar else "h") + "\n")
            self.surec.stdin.flush()

    def durdur(self):
        with KILIT:
            if self.bitti:
                return
            self.iptal = True
        try:
            self.surec.terminate()
        except OSError:
            pass

    def durum(self):
        self._olaylari_tazele()
        with KILIT:
            return {
                "kosu_no": self.no,
                "bitti": self.bitti,
                "cikis_kodu": self.cikis_kodu,
                "sonuc": sonuc_etiketi(self.cikis_kodu, self.iptal) if self.bitti else "calisiyor",
                "sure_sn": round(time.time() - self.baslangic, 1),
                "kosu": self.kosu_dizini.name if self.kosu_dizini else None,
                "adimlar": adim_durumlari(self.olaylar, self.bitti, self.cikis_kodu),
                "olaylar": self.olaylar[-80:],
                "izin": next(iter(self.izin_bekleyen.values()), None),
                "terminal": self.satirlar[-60:],
                "arac": self.ayar["analiz"]["arac"],
            }

    def _kaydet(self):
        if not self.kosu_dizini:
            return
        with KILIT:
            liste = analizler_oku(self.sid)
            kayit = analiz_kaydi(self)
            liste = [k for k in liste if k["kosu"] != kayit["kosu"]]
            liste.insert(0, kayit)
            analizler_yaz(self.sid, liste[:100])


def analiz_kaydi(k):
    ozet = {}
    d = k.kosu_dizini
    a2 = _json_oku(d / "ajan2.json", None) if d else None
    a3 = _json_oku(d / "ajan3.json", None) if d else None
    if isinstance(a2, dict):
        o = a2.get("ozet", {})
        ozet = {
            "toplam": o.get("toplam_sevkiyat"), "ortalama_risk": o.get("ortalama_risk_puani"),
            "yuksek_riskli": o.get("yuksek_ve_kritik_risk_sayisi"),
        }
    if isinstance(a3, dict) and k.bitti and k.cikis_kodu == 0:
        ozet["mesaj_sayisi"] = len(a3.get("musteri_bildirim_mesajlari", []))
    return {
        "kosu": d.name,
        "baslangic": datetime.fromtimestamp(k.baslangic, timezone.utc).isoformat(timespec="seconds"),
        "sure_sn": round(time.time() - k.baslangic, 1),
        "arac": k.ayar["analiz"]["arac"],
        "sonuc": sonuc_etiketi(k.cikis_kodu, k.iptal) if k.bitti else "calisiyor",
        "red_turu": sum(1 for o in k.olaylar if o["tur"] == "geri_gonderme"),
        "ozet": ozet,
    }


# ---------------------------------------------------------------- sonuç okuma
def kosu_dizini_guvenli(sid, kosu):
    if not re.fullmatch(r"[0-9A-Za-z\-]+", kosu or ""):
        raise IstekHatasi("Geçersiz koşu kimliği.", HTTPStatus.NOT_FOUND)
    if not any(k["kosu"] == kosu for k in analizler_oku(sid)):
        raise IstekHatasi("Bu analiz bu şirkete ait değil.", HTTPStatus.NOT_FOUND)
    d = RUNS / kosu
    if not d.is_dir():
        raise IstekHatasi("Koşu klasörü bulunamadı.", HTTPStatus.NOT_FOUND)
    return d


def _sayi(deger):
    try:
        return float(deger)
    except (TypeError, ValueError):
        return None


def sonuc_paketi(sid, kosu):
    d = kosu_dizini_guvenli(sid, kosu)
    a1 = _json_oku(d / "ajan1.json", None)
    a2 = _json_oku(d / "ajan2.json", None)
    a3 = _json_oku(d / "ajan3.json", None)
    redler = []
    for ad in ("ajan1_red.json", "ajan2_red.json", "ajan3_red.json"):
        r = _json_oku(d / ad, None)
        if isinstance(r, dict) and r.get("durum") == "red":
            redler.append({"dosya": ad, **{k: r.get(k) for k in ("kaynak_ajan", "hedef_ajan", "gerekce", "hata_kodu", "sorunlu_alanlar")}})
    seviye = {}
    tablo = []
    if (d / "ajan2_risk.csv").exists():
        with (d / "ajan2_risk.csv").open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                seviye[r["risk_seviyesi"]] = seviye.get(r["risk_seviyesi"], 0) + 1
                tahmini = _sayi(r.get("tahmini_teslim_suresi_saat"))
                ek = _sayi(r.get("ek_gecikme_saat")) or 0.0
                tablo.append({
                    "sevkiyat_id": r["sevkiyat_id"], "tarih": r["tarih"], "rota": r["rota"],
                    # Eski analizlerde karayolu dışı kayıt olabilir; geçmişten açıldığında ekran bozulmasın.
                    "tasima_modu": r.get("tasima_modu") or KARAYOLU, "durum": r["durum"],
                    "planlanan_teslim_suresi_saat": round(tahmini - ek, 1) if tahmini is not None else None,
                    "risk_puani": int(float(r["risk_puani"] or 0)), "risk_seviyesi": r["risk_seviyesi"],
                    "ek_gecikme_saat": r["ek_gecikme_saat"], "tahmini_teslim_suresi_saat": r["tahmini_teslim_suresi_saat"],
                    "yakit_etkili_ucret_tl": r["yakit_etkili_ucret_tl"], "baz_ucret_tl": r["baz_ucret_tl"],
                    "risk_nedenleri": [x for x in r["risk_nedenleri"].split(";") if x],
                    # #133 süre dökümü (eski analizlerde bu sütunlar yoktur)
                    "tahmini_varis": r.get("tahmini_varis") or None, "sure_aciklamasi": r.get("sure_aciklamasi") or None,
                    "gecis_onerisi": r.get("gecis_onerisi") or None,  # #143: İstanbul seferlerinde kara/feribot önerisi
                })
    kayit = next((k for k in analizler_oku(sid) if k["kosu"] == kosu), {})
    return {
        "kosu": kosu,
        "kayit": kayit,
        "ajan1": {"mesaj_id": a1.get("mesaj_id"), "uretim_zamani": a1.get("uretim_zamani")} if isinstance(a1, dict) else None,
        "ajan2": {
            "ozet": a2.get("ozet"), "kaynaklar": a2.get("kaynaklar"), "mesaj_id": a2.get("mesaj_id"),
            "yuksek_riskli_sevkiyatlar": a2.get("yuksek_riskli_sevkiyatlar", []),
        } if isinstance(a2, dict) else None,
        "ajan3": a3 if isinstance(a3, dict) else None,
        "seviye_dagilimi": seviye,
        "risk_tablosu": tablo,
        "redler": redler,
        "dosyalar": [p.name for p in sorted(d.iterdir()) if p.suffix in (".md", ".csv", ".json", ".jsonl")],
    }


# ---------------------------------------------------------------- HTTP
STATIK_TURLER = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
    ".ico": "image/x-icon", ".json": "application/json",
}


class Isleyici(BaseHTTPRequestHandler):
    server_version = "LINPanel/1.0"

    def log_message(self, fmt, *args):  # yalnızca sunucu hataları yazılır
        if len(args) > 1 and str(args[1]).startswith("5"):
            sys.stderr.write("[panel] " + (fmt % args) + "\n")

    def _gonder(self, durum, govde, tur="application/json; charset=utf-8", basliklar=None):
        if isinstance(govde, (dict, list)) or govde is None:
            govde = json.dumps(govde, ensure_ascii=False).encode("utf-8")
        elif isinstance(govde, str):
            govde = govde.encode("utf-8")
        self.send_response(durum)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "same-origin")
        for k, v in (basliklar or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(govde)

    def _govde(self):
        uzunluk = int(self.headers.get("Content-Length") or 0)
        if uzunluk > 5 * 1024 * 1024:
            raise IstekHatasi("İstek çok büyük (en fazla 5 MB).", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        if not uzunluk:
            return {}
        try:
            g = json.loads(self.rfile.read(uzunluk).decode("utf-8"))
        except ValueError as exc:
            raise IstekHatasi("Geçersiz JSON.") from exc
        if not isinstance(g, dict):
            raise IstekHatasi("JSON nesnesi bekleniyor.")
        return g

    def _token(self):
        for parca in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = parca.strip().partition("=")
            if k == "lin_oturum":
                return v
        return None

    def _sirket(self, zorunlu=True):
        token = self._token()
        with KILIT:
            kayit = OTURUMLAR.get(token) if token else None
            if kayit and kayit[1] > time.time() and kayit[0] in hesaplar():
                return kayit[0]
            if kayit:
                OTURUMLAR.pop(token, None)
        if zorunlu:
            raise IstekHatasi("Oturum açmanız gerekiyor.", HTTPStatus.UNAUTHORIZED)
        return None

    @staticmethod
    def _cerez(token, sil=False):
        if sil:
            return {"Set-Cookie": "lin_oturum=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict"}
        return {"Set-Cookie": f"lin_oturum={token}; Path=/; Max-Age={OTURUM_SURESI_SN}; HttpOnly; SameSite=Strict"}

    def do_GET(self):
        self._yonlendir("GET")

    def do_POST(self):
        self._yonlendir("POST")

    def do_PUT(self):
        self._yonlendir("PUT")

    def do_DELETE(self):
        self._yonlendir("DELETE")

    def _yonlendir(self, yontem):
        yol = unquote(urlparse(self.path).path)
        try:
            if yol.startswith("/api/"):
                # CSRF: tarayıcı formları bu başlığı ekleyemez; yalnızca panelin fetch'i ekler.
                if yontem != "GET" and self.headers.get("X-LIN") != "1":
                    raise IstekHatasi("Geçersiz istek kaynağı.", HTTPStatus.FORBIDDEN)
                return self._api(yontem, yol[5:])
            if yontem != "GET":
                raise IstekHatasi("Yöntem desteklenmiyor.", HTTPStatus.METHOD_NOT_ALLOWED)
            return self._statik(yol)
        except IstekHatasi as h:
            self._gonder(h.durum, {"hata": str(h)})
        except Exception as h:  # noqa: BLE001 — panel çökmesin, hatayı göster
            sys.stderr.write(f"[panel] beklenmeyen hata: {h!r}\n")
            self._gonder(HTTPStatus.INTERNAL_SERVER_ERROR, {"hata": f"Sunucu hatası: {h}"})

    def _statik(self, yol):
        sayfalar = {"/": "index.html", "/giris": "giris.html", "/panel": "panel.html"}
        ad = sayfalar.get(yol.rstrip("/") or "/", yol.lstrip("/"))
        dosya = (STATIK / ad).resolve()
        if STATIK.resolve() not in dosya.parents or not dosya.is_file():
            raise IstekHatasi("Sayfa bulunamadı.", HTTPStatus.NOT_FOUND)
        self._gonder(HTTPStatus.OK, dosya.read_bytes(), STATIK_TURLER.get(dosya.suffix, "application/octet-stream"))

    def _api(self, yontem, yol):
        parca = yol.strip("/").split("/")
        r = (yontem, parca[0])

        # --- herkese açık
        if r == ("GET", "kosullar"):
            return self._gonder(200, kosullar_ozeti())
        if r == ("GET", "sabitler"):
            return self._gonder(200, {
                "sehirler": [{"kod": s, "ad": SEHIR_ETIKET[s]} for s in SEHIRLER],
                "ice_aktarma_sutunlari": ICE_AKTARMA_SUTUNLARI, "sablon_dosyasi": SABLON_DOSYA_ADI,
                "durumlar": DURUMLAR, "araclar": list(_json_oku(AYAR, {}).get("araclar", {}).keys()),
                "arac_tipleri": arac_tipleri(),
            })
        if r == ("GET", "oturum"):
            sid = self._sirket(zorunlu=False)
            if not sid:
                return self._gonder(200, {"giris": False})
            h = hesaplar()[sid]
            return self._gonder(200, {"giris": True, "sirket": {
                "id": sid, "ad": h["ad"], "eposta": h["eposta"], "kod": h["kod"], "demo": h.get("demo", False),
            }})
        if r == ("POST", "kayit"):
            return self._kayit(self._govde())
        if r == ("POST", "giris"):
            g = self._govde()
            eposta = str(g.get("eposta", "")).strip().lower()
            with KILIT:
                for sid, h in hesaplar().items():
                    if h.get("eposta") == eposta and not h.get("demo") and sifre_dogru(str(g.get("sifre", "")), h):
                        return self._gonder(200, {"tamam": True}, basliklar=self._cerez(oturum_ac(sid)))
            time.sleep(0.4)
            raise IstekHatasi("E-posta veya şifre hatalı.", HTTPStatus.UNAUTHORIZED)
        if r == ("POST", "demo"):
            demo_hazirla()
            return self._gonder(200, {"tamam": True}, basliklar=self._cerez(oturum_ac(DEMO_ID)))
        if r == ("POST", "cikis"):
            with KILIT:
                OTURUMLAR.pop(self._token(), None)
            return self._gonder(200, {"tamam": True}, basliklar=self._cerez(None, sil=True))

        # --- oturum gerekli
        sid = self._sirket()
        if parca[0] == "ayarlar":
            return self._ayarlar(yontem, sid)
        if r == ("POST", "sifre"):
            return self._sifre(sid, self._govde())
        if r == ("POST", "hesap-sil"):
            return self._hesap_sil(sid, self._govde())
        if r == ("POST", "demo-sifirla"):
            return self._demo_sifirla(sid)
        if parca[0] == "sevkiyatlar":
            return self._sevkiyatlar(yontem, parca[1:], sid)
        if parca[0] == "analiz":
            return self._analiz(yontem, parca[1:], sid)
        if r == ("GET", "analizler"):
            liste = analizler_oku(sid)
            with KILIT:
                for k in KOSULAR.values():
                    if k.sid == sid and not k.bitti and k.kosu_dizini and not any(x["kosu"] == k.kosu_dizini.name for x in liste):
                        liste.insert(0, analiz_kaydi(k))
            return self._gonder(200, liste)
        if r == ("GET", "sonuc") and len(parca) == 2:
            return self._gonder(200, sonuc_paketi(sid, parca[1]))
        if r == ("GET", "dosya") and len(parca) == 3:
            d = kosu_dizini_guvenli(sid, parca[1])
            dosya = (d / parca[2]).resolve()
            if dosya.parent != d.resolve() or not dosya.is_file() or dosya.suffix not in (".md", ".csv", ".json", ".jsonl"):
                raise IstekHatasi("Dosya bulunamadı.", HTTPStatus.NOT_FOUND)
            return self._gonder(200, dosya.read_bytes(), "text/plain; charset=utf-8",
                                {"Content-Disposition": f'attachment; filename="{dosya.name}"'})
        if r == ("GET", "ozet"):
            return self._gonder(200, self._genel_ozet(sid))
        raise IstekHatasi("Uç nokta bulunamadı.", HTTPStatus.NOT_FOUND)

    # --- hesap
    def _kayit(self, g):
        ad = str(g.get("sirket_adi", "")).strip()
        eposta = str(g.get("eposta", "")).strip().lower()
        sifre = str(g.get("sifre", ""))
        if not 2 <= len(ad) <= 80:
            raise IstekHatasi("Şirket adı 2–80 karakter olmalı.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", eposta):
            raise IstekHatasi("Geçerli bir e-posta girin.")
        if len(sifre) < 8:
            raise IstekHatasi("Şifre en az 8 karakter olmalı.")
        with KILIT:
            h = hesaplar()
            if any(x.get("eposta") == eposta for x in h.values()):
                raise IstekHatasi("Bu e-posta ile kayıtlı bir şirket var.", HTTPStatus.CONFLICT)
            sid = secrets.token_hex(6)
            ozet, tuz = sifre_ozeti(sifre)
            h[sid] = {
                "ad": ad, "eposta": eposta, "sifre_ozeti": ozet, "tuz": tuz, "kod": sirket_kodu(ad, h),
                "sektor": str(g.get("sektor", "")).strip()[:80],
                "olusturma": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            hesaplari_yaz(h)
            ayar = varsayilan_ayarlar(ad, h[sid]["sektor"])
            if g.get("merkez_sehir") in SEHIRLER:
                ayar["profil"]["merkez_sehir"] = g["merkez_sehir"]
            _json_yaz(sirket_dizini(sid) / "ayarlar.json", ayar)
            sevkiyatlar_yaz(sid, [])
        return self._gonder(201, {"tamam": True}, basliklar=self._cerez(oturum_ac(sid)))

    def _sifre(self, sid, g):
        with KILIT:
            h = hesaplar()
            if h[sid].get("demo"):
                raise IstekHatasi("Demo hesabının şifresi yok.")
            if not sifre_dogru(str(g.get("eski", "")), h[sid]):
                raise IstekHatasi("Mevcut şifre hatalı.", HTTPStatus.FORBIDDEN)
            if len(str(g.get("yeni", ""))) < 8:
                raise IstekHatasi("Yeni şifre en az 8 karakter olmalı.")
            h[sid]["sifre_ozeti"], h[sid]["tuz"] = sifre_ozeti(str(g["yeni"]))
            hesaplari_yaz(h)
        return self._gonder(200, {"tamam": True})

    def _hesap_sil(self, sid, g):
        with KILIT:
            h = hesaplar()
            if h[sid].get("demo"):
                raise IstekHatasi("Demo hesabı silinemez; 'Demoyu sıfırla'yı kullanın.")
            if not sifre_dogru(str(g.get("sifre", "")), h[sid]):
                raise IstekHatasi("Şifre hatalı.", HTTPStatus.FORBIDDEN)
            if any(k.sid == sid and not k.bitti for k in KOSULAR.values()):
                raise IstekHatasi("Önce çalışan analizi durdurun.", HTTPStatus.CONFLICT)
            h.pop(sid)
            hesaplari_yaz(h)
            shutil.rmtree(sirket_dizini(sid), ignore_errors=True)
            for t in [t for t, (s, _) in OTURUMLAR.items() if s == sid]:
                OTURUMLAR.pop(t)
        return self._gonder(200, {"tamam": True}, basliklar=self._cerez(None, sil=True))

    def _demo_sifirla(self, sid):
        if sid != DEMO_ID:
            raise IstekHatasi("Yalnızca demo hesabı sıfırlanabilir.")
        with KILIT:
            if any(k.sid == sid and not k.bitti for k in KOSULAR.values()):
                raise IstekHatasi("Önce çalışan analizi durdurun.", HTTPStatus.CONFLICT)
            (sirket_dizini(DEMO_ID) / "sevkiyatlar.csv").unlink(missing_ok=True)
            (sirket_dizini(DEMO_ID) / "analizler.json").unlink(missing_ok=True)
            demo_hazirla()
        return self._gonder(200, {"tamam": True})

    def _ayarlar(self, yontem, sid):
        if yontem == "GET":
            h = hesaplar()[sid]
            return self._gonder(200, {**ayarlar_oku(sid), "hesap": {"eposta": h["eposta"], "kod": h["kod"], "demo": h.get("demo", False)}})
        if yontem != "PUT":
            raise IstekHatasi("Yöntem desteklenmiyor.", HTTPStatus.METHOD_NOT_ALLOWED)
        g = self._govde()
        with KILIT:
            a = ayarlar_oku(sid)
            p = g.get("profil", {})
            for k, sinir in (("ad", 80), ("sektor", 80), ("telefon", 30), ("eposta_iletisim", 120), ("imza", 160)):
                if k in p:
                    a["profil"][k] = str(p[k]).strip()[:sinir]
            if not a["profil"]["ad"]:
                raise IstekHatasi("Şirket adı boş olamaz.")
            if p.get("merkez_sehir") in SEHIRLER:
                a["profil"]["merkez_sehir"] = p["merkez_sehir"]
            if "sehirler" in g:
                s = [x for x in SEHIRLER if x in g["sehirler"]]
                if len(s) < 2:
                    raise IstekHatasi("En az 2 hizmet şehri seçin.")
                a["sehirler"] = s
            an = g.get("analiz", {})
            araclar = _json_oku(AYAR, {}).get("araclar", {})
            if "arac" in an:
                if an["arac"] not in araclar:
                    raise IstekHatasi("Tanımsız ajan aracı.")
                a["analiz"]["arac"] = an["arac"]
            if an.get("izin_modu") in ("sor", "evet"):
                a["analiz"]["izin_modu"] = an["izin_modu"]
            if "hesap_surumu" in an:
                if an["hesap_surumu"] not in HESAP_SURUMLERI:
                    raise IstekHatasi("Tanımsız hesap sürümü.")
                a["analiz"]["hesap_surumu"] = an["hesap_surumu"]
            try:
                for alan, alt, ust in (("kritik_esik", 1, 100), ("max_red_turu", 0, 5), ("max_yas_gun", 1, 30), ("tarih_ufku_gun", 0, 14)):
                    if alan in an:
                        v = int(an[alan])
                        if not alt <= v <= ust:
                            raise ValueError
                        a["analiz"][alan] = v
                if "max_ort_risk" in an:
                    v = an["max_ort_risk"]
                    v = None if v in (None, "") else float(v)
                    if v is not None and not 0 <= v <= 100:
                        raise ValueError
                    a["analiz"]["max_ort_risk"] = v
            except (TypeError, ValueError) as exc:
                raise IstekHatasi("Analiz ayarlarında geçersiz sayı.") from exc
            if "zorunlu_kaynaklar" in an:
                a["analiz"]["zorunlu_kaynaklar"] = [k for k in ("MGM", "KGM", "AKARYAKIT") if k in an["zorunlu_kaynaklar"]]
            _json_yaz(sirket_dizini(sid) / "ayarlar.json", a)
            h = hesaplar()
            h[sid]["ad"] = a["profil"]["ad"]
            h[sid]["sektor"] = a["profil"]["sektor"]
            hesaplari_yaz(h)
        return self._gonder(200, a)

    # --- sevkiyatlar
    def _sevkiyatlar(self, yontem, parca, sid):
        kod = hesaplar()[sid]["kod"]
        alt = parca[0] if parca else ""
        if yontem == "GET" and alt == "":
            return self._gonder(200, [{**s, "karayolu_disi": karayolu_disi(s)} for s in sevkiyatlar_oku(sid)])
        if yontem == "GET" and alt == "sablon":
            return self._gonder(200, sablon_csv(), "text/csv; charset=utf-8",
                                {"Content-Disposition": f'attachment; filename="{SABLON_DOSYA_ADI}"'})
        if yontem == "GET" and alt == "csv":
            tampon = io.StringIO()
            w = csv.DictWriter(tampon, fieldnames=SUTUNLAR, lineterminator="\n")
            w.writeheader()
            w.writerows(sevkiyatlar_oku(sid))
            return self._gonder(200, tampon.getvalue(), "text/csv; charset=utf-8",
                                {"Content-Disposition": 'attachment; filename="sevkiyatlar.csv"'})
        if yontem == "POST" and alt == "tahmin":
            g = self._govde()
            try:
                if g["cikis"] not in SEHIRLER or g["varis"] not in SEHIRLER or g["cikis"] == g["varis"]:
                    raise ValueError
                return self._gonder(200, tahmin(g["cikis"], g["varis"], int(float(g.get("agirlik") or 1000))))
            except (KeyError, ValueError) as exc:
                raise IstekHatasi("Tahmin için iki farklı şehir ve ağırlık gerekli.") from exc
        g = self._govde()
        with KILIT:
            liste = sevkiyatlar_oku(sid)
            idler = {s["sevkiyat_id"] for s in liste}
            if yontem == "POST" and alt == "":
                if len(liste) >= MAX_SEVKIYAT:
                    raise IstekHatasi(f"En fazla {MAX_SEVKIYAT} sevkiyat tutulabilir.")
                yeni = sevkiyat_dogrula(g, kod, idler)
                liste.append(yeni)
                sevkiyatlar_yaz(sid, liste)
                return self._gonder(201, yeni)
            if yontem == "PUT" and alt:
                i = next((n for n, s in enumerate(liste) if s["sevkiyat_id"] == alt), None)
                if i is None:
                    raise IstekHatasi("Sevkiyat bulunamadı.", HTTPStatus.NOT_FOUND)
                liste[i] = sevkiyat_dogrula(g, kod, idler, sevkiyat_id=alt)
                sevkiyatlar_yaz(sid, liste)
                return self._gonder(200, liste[i])
            if yontem == "POST" and alt == "sil":
                silinecek = set(g.get("idler", []))
                kalan = [s for s in liste if s["sevkiyat_id"] not in silinecek]
                sevkiyatlar_yaz(sid, kalan)
                return self._gonder(200, {"silinen": len(liste) - len(kalan)})
            if yontem == "POST" and alt == "olustur":
                if g.get("degistir"):
                    liste, idler = [], set()
                yeni = toplu_olustur(g, kod, idler)
                if len(liste) + len(yeni) > MAX_SEVKIYAT:
                    raise IstekHatasi(f"En fazla {MAX_SEVKIYAT} sevkiyat tutulabilir.")
                sevkiyatlar_yaz(sid, liste + yeni)
                return self._gonder(201, {"eklenen": len(yeni)})
            if yontem == "POST" and alt == "ice-aktar":
                okuyucu = csv_oku.okuyucu_olustur(g.get("csv", ""))
                eksik = [s for s in ZORUNLU_SUTUNLAR if s not in (okuyucu.fieldnames or [])]
                if eksik:
                    raise IstekHatasi(
                        "CSV'de zorunlu sütun eksik: " + ", ".join(eksik) + ". Zorunlu sütunlar: "
                        + ", ".join(ZORUNLU_SUTUNLAR) + ". Doğru başlıklar için 'Boş şablon indir' ile şablonu kullanın.")
                if g.get("degistir"):
                    liste, idler = [], set()
                eklenen, hatalar = [], []
                for no, satir in enumerate(okuyucu, start=2):
                    try:
                        eklenen.append(sevkiyat_dogrula(csv_oku.satir_duzelt(satir, SEHIRLER), kod, idler))
                        idler.add(eklenen[-1]["sevkiyat_id"])
                    except IstekHatasi as h:
                        hatalar.append(f"satır {no}: {h}")
                if hatalar and not g.get("hatalilari_atla"):
                    raise IstekHatasi(f"{len(hatalar)} satır hatalı — " + " | ".join(hatalar[:5]))
                if len(liste) + len(eklenen) > MAX_SEVKIYAT:
                    raise IstekHatasi(f"En fazla {MAX_SEVKIYAT} sevkiyat tutulabilir.")
                sevkiyatlar_yaz(sid, liste + eklenen)
                return self._gonder(201, {"eklenen": len(eklenen), "atlanan": len(hatalar), "hatalar": hatalar[:20]})
        raise IstekHatasi("Uç nokta bulunamadı.", HTTPStatus.NOT_FOUND)

    # --- analiz
    def _analiz(self, yontem, parca, sid):
        if yontem == "POST" and not parca:
            with KILIT:
                if any(k.sid == sid and not k.bitti for k in KOSULAR.values()):
                    raise IstekHatasi("Bu şirket için zaten çalışan bir analiz var.", HTTPStatus.CONFLICT)
                girdi, dahil, haric = analiz_girdisi_yaz(sid)
                if not [s for s in dahil if s["durum"] != "iptal"]:
                    raise IstekHatasi("Analiz için en az 1 aktif (iptal olmayan) karayolu sevkiyatı ekleyin."
                                      + (f" {haric} karayolu dışı kayıt analize alınmaz." if haric else ""))
                csv_goreli = girdi.relative_to(KOK).as_posix()
                no = secrets.token_hex(4)
                KOSULAR[no] = Kosu(sid, no, ayarlar_oku(sid), csv_goreli)
            return self._gonder(201, {"kosu_no": no, "analiz_disi": haric})
        if yontem == "GET" and parca == ["aktif"]:
            with KILIT:
                aktif = sorted((k for k in KOSULAR.values() if k.sid == sid), key=lambda k: k.baslangic, reverse=True)
            return self._gonder(200, aktif[0].durum() if aktif else None)
        k = KOSULAR.get(parca[0]) if parca else None
        if not k or k.sid != sid:
            raise IstekHatasi("Analiz bulunamadı.", HTTPStatus.NOT_FOUND)
        if yontem == "GET" and len(parca) == 1:
            return self._gonder(200, k.durum())
        if yontem == "POST" and parca[1:] == ["izin"]:
            k.izin_ver(bool(self._govde().get("izin")))
            return self._gonder(200, {"tamam": True})
        if yontem == "POST" and parca[1:] == ["durdur"]:
            k.durdur()
            return self._gonder(200, {"tamam": True})
        raise IstekHatasi("Uç nokta bulunamadı.", HTTPStatus.NOT_FOUND)

    def _genel_ozet(self, sid):
        liste = sevkiyatlar_oku(sid)
        bugun = date.today().isoformat()
        rota = {}
        for s in liste:
            if s["durum"] == "iptal":
                continue
            anahtar = f"{s['cikis_sehri']}|{s['varis_sehri']}"
            rota[anahtar] = rota.get(anahtar, 0) + 1
        analizler = analizler_oku(sid)
        son = next((a for a in analizler if a.get("sonuc") == "onay"), None)
        return {
            "sevkiyat": {
                "toplam": len(liste),
                "aktif": sum(1 for s in liste if s["durum"] != "iptal" and not karayolu_disi(s)),
                "gecikmeli": sum(1 for s in liste if s["durum"] == "gecikmeli"),
                "iptal": sum(1 for s in liste if s["durum"] == "iptal"),
                "yaklasan": sum(1 for s in liste if s["tarih"] >= bugun and s["durum"] != "iptal"),
                "karayolu_disi": sum(1 for s in liste if karayolu_disi(s)),
                "en_yogun_rotalar": sorted(rota.items(), key=lambda x: -x[1])[:5],
                "tarih_araligi": [min((s["tarih"] for s in liste), default=None), max((s["tarih"] for s in liste), default=None)],
            },
            "son_analiz": son,
            "analiz_sayisi": len(analizler),
            "kosullar": kosullar_ozeti(),
        }


def main():
    ap = argparse.ArgumentParser(description="LIN Web Paneli (yerel)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--tarayici-acma", action="store_true", help="Tarayıcıyı otomatik açma")
    a = ap.parse_args()
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    demo_hazirla()
    sunucu = ThreadingHTTPServer(("127.0.0.1", a.port), Isleyici)
    adres = f"http://127.0.0.1:{a.port}"
    print(f"[panel] LIN Web Paneli hazır: {adres}  (durdurmak için Ctrl+C)", flush=True)
    if not a.tarayici_acma:
        threading.Timer(0.8, lambda: webbrowser.open(adres)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for k in list(KOSULAR.values()):
            k.durdur()
        sunucu.server_close()


if __name__ == "__main__":
    main()
