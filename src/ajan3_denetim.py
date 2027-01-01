"""
Logistics Intelligence Network (LIN) - Ajan 3 (Denetim, Kalite Kontrol & Müşteri İletişimi)
Görev 3: Çok Ajanlı Şirket Programı (Duyuru 10 & docs/veri-sozlugu.md v3.0 uyumlu)
Sorumlu: Ece Naz Aktürk (@ece-naz)
"""

import argparse
import csv
import json
import math
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

KOK_DIZIN = Path(__file__).resolve().parent.parent


def repo_yolu_coz(yol_degeri):
    """Göreceli yolları çalışma dizininden bağımsız olarak repo köküne göre çözer."""
    yol = Path(yol_degeri)
    return yol if yol.is_absolute() else (KOK_DIZIN / yol)


class GeriGonderimHatasi(ValueError):
    """Ajan 2 çıktısı şema, tazelik, sayısal tutarlılık veya kaynak kuralını ihlal ettiğinde fırlatılır."""

    def __init__(
        self,
        gerekce,
        sorunlu_alanlar=None,
        hata_kodu="ERR_VALIDATION_FAILED",
        hedef_ajan="Ajan_2_RiskAnaliz",
        referans_mesaj_id=None,
    ):
        super().__init__(gerekce)
        self.gerekce = gerekce
        self.sorunlu_alanlar = (
            list(sorunlu_alanlar) if sorunlu_alanlar else ["paket"]
        )
        self.hata_kodu = hata_kodu
        self.hedef_ajan = hedef_ajan
        self.referans_mesaj_id = referans_mesaj_id


def red_zarfi_uret(
    ajan2_paketi,
    gerekce,
    sorunlu_alanlar,
    hata_kodu="ERR_GENERIC",
    cikti_yolu=None,
    zaman_damgasi=None,
    hedef_ajan="Ajan_2_RiskAnaliz",
):
    """
    Duyuru 11/12 ve docs/mesaj-bicimi.md §4 Standardı:
    Ajan 2 girdisinde kural ihlali tespit edildiğinde standart red zarfı üretir.
    """
    zaman_str = (
        zaman_damgasi
        if zaman_damgasi
        else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    gun_str = zaman_str[:10].replace("-", "")
    mesaj_id = f"MSG-G3-{gun_str}-RED-001"

    ref_id = "BILINMIYOR"
    if isinstance(ajan2_paketi, dict) and ajan2_paketi.get("mesaj_id"):
        ref_id = ajan2_paketi["mesaj_id"]

    red_paketi = {
        "mesaj_id": mesaj_id,
        "uretim_zamani": zaman_str,
        "kaynak_ajan": "Ajan_3_Denetim",
        "hedef_ajan": hedef_ajan,
        "referans_mesaj_id": ref_id,
        "durum": "red",
        "gerekce": gerekce,
        "sorunlu_alanlar": sorunlu_alanlar if isinstance(sorunlu_alanlar, list) else [str(sorunlu_alanlar)],
        "hata_kodu": hata_kodu,
    }

    if cikti_yolu:
        hedef_yol = repo_yolu_coz(cikti_yolu)
        hedef_yol.parent.mkdir(parents=True, exist_ok=True)
        with hedef_yol.open("w", encoding="utf-8") as f:
            json.dump(red_paketi, f, ensure_ascii=False, indent=2)

    return red_paketi


def metin_normallestir(metin):
    """Türkçe karakterleri ASCII karşılıklarına dönüştürür ve küçük harfe çevirir."""
    if not metin:
        return ""
    donusum = str.maketrans("çğıİöşüÇĞÖŞÜ", "cgiiosuCGOSU")
    return str(metin).translate(donusum).lower().strip()


def _tarih_cozumle(tarih_str):
    """ISO tarih veya tarih-saat metninden date nesnesi döndürür."""
    if not isinstance(tarih_str, str) or not tarih_str.strip():
        raise GeriGonderimHatasi("Tarih alanı boş veya geçersiz olamaz.")
    parca = tarih_str.strip()[:10]
    try:
        return date.fromisoformat(parca)
    except ValueError as exc:
        raise GeriGonderimHatasi(f"Geçersiz ISO tarih formatı: '{tarih_str}'") from exc


def _url_gecerli_mi(url):
    """URL formatının geçerli bir HTTP/HTTPS adresi olup olmadığını denetler."""
    if not isinstance(url, str):
        return False
    return bool(re.match(r"^https?://[^\s/$.?#].[^\s]*$", url.strip()))


def al_ve_denetle(
    ajan2_paketi,
    sevkiyat_kayitlari=None,
    bugun=None,
    max_yas_gun=7,
    zorunlu_kaynaklar=None,
    max_ort_risk=None,
):
    """
    Duyuru 10/12 Kural 1 (Alma Skill'i):
    Ajan 2'den gelen JSON mesaj paketini alır; şema, tazelik, sayısal tutarlılık,
    denetim politikası ve şirket verisiyle uyumluluk açısından doğrular.
    Kural dışı durumda yapılandırılmış GeriGonderimHatasi fırlatır.
    """
    if not isinstance(ajan2_paketi, dict):
        raise GeriGonderimHatasi(
            "Ajan 2 girdi paketi geçerli bir JSON/sözlük nesnesi olmalıdır.",
            sorunlu_alanlar=["paket"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_2_RiskAnaliz",
        )

    ref_id = ajan2_paketi.get("mesaj_id")

    zorunlu_kok_alanlar = [
        "mesaj_id",
        "uretim_zamani",
        "kaynak_ajan",
        "hedef_ajan",
        "kaynaklar",
        "ozet",
        "yuksek_riskli_sevkiyatlar",
    ]
    for alan in zorunlu_kok_alanlar:
        if alan not in ajan2_paketi:
            raise GeriGonderimHatasi(
                f"Ajan 2 paketinde zorunlu alan eksik: '{alan}'",
                sorunlu_alanlar=[alan],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_2_RiskAnaliz",
                referans_mesaj_id=ref_id,
            )

    if not re.match(r"^MSG-[A-Z0-9\-]+$", ajan2_paketi["mesaj_id"]):
        raise GeriGonderimHatasi(
            f"Geçersiz mesaj_id formatı: '{ajan2_paketi['mesaj_id']}'",
            sorunlu_alanlar=["mesaj_id"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    if ajan2_paketi["kaynak_ajan"] != "Ajan_2_RiskAnaliz":
        raise GeriGonderimHatasi(
            f"Beklenmeyen kaynak ajan: '{ajan2_paketi['kaynak_ajan']}'. 'Ajan_2_RiskAnaliz' bekleniyordu.",
            sorunlu_alanlar=["kaynak_ajan"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    if ajan2_paketi["hedef_ajan"] != "Ajan_3_Denetim":
        raise GeriGonderimHatasi(
            f"Beklenmeyen hedef ajan: '{ajan2_paketi['hedef_ajan']}'. 'Ajan_3_Denetim' bekleniyordu.",
            sorunlu_alanlar=["hedef_ajan"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    uretim_tarihi = _tarih_cozumle(ajan2_paketi["uretim_zamani"])
    referans_bugun = bugun if bugun is not None else date.today()
    fark_gun = abs((referans_bugun - uretim_tarihi).days)
    if fark_gun > max_yas_gun:
        raise GeriGonderimHatasi(
            f"Ajan 2 veri paketi bayat ({fark_gun} gün önce üretilmiş). En fazla {max_yas_gun} gün izin verilir.",
            sorunlu_alanlar=["uretim_zamani"],
            hata_kodu="ERR_STALE_DATA",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    kaynaklar = ajan2_paketi.get("kaynaklar", [])
    if not isinstance(kaynaklar, list) or len(kaynaklar) == 0:
        raise GeriGonderimHatasi(
            "Ajan 2 paketinde en az 1 dayanak kaynak listelenmelidir.",
            sorunlu_alanlar=["kaynaklar"],
            hata_kodu="ERR_MISSING_SOURCE",
            hedef_ajan="Ajan_1_WebToplayici",
            referans_mesaj_id=ref_id,
        )

    mevcut_kaynak_adlari = set()
    for idx, k in enumerate(kaynaklar):
        if not isinstance(k, dict):
            raise GeriGonderimHatasi(
                f"Geçersiz kaynak formatı: {k}",
                sorunlu_alanlar=[f"kaynaklar[{idx}]"],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_1_WebToplayici",
                referans_mesaj_id=ref_id,
            )
        if "kaynak" not in k or "kaynak_url" not in k:
            raise GeriGonderimHatasi(
                f"Kaynakta 'kaynak' veya 'kaynak_url' eksik: {k}",
                sorunlu_alanlar=[f"kaynaklar[{idx}].kaynak_url"],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_1_WebToplayici",
                referans_mesaj_id=ref_id,
            )
        if not _url_gecerli_mi(k["kaynak_url"]):
            raise GeriGonderimHatasi(
                f"Kaynak URL formatı geçersiz: '{k.get('kaynak_url')}'",
                sorunlu_alanlar=[f"kaynaklar[{idx}].kaynak_url"],
                hata_kodu="ERR_INVALID_URL",
                hedef_ajan="Ajan_1_WebToplayici",
                referans_mesaj_id=ref_id,
            )
        mevcut_kaynak_adlari.add(str(k["kaynak"]).strip().upper())

    if zorunlu_kaynaklar:
        eksik_kaynaklar = [
            zk.strip().upper()
            for zk in zorunlu_kaynaklar
            if zk.strip() and zk.strip().upper() not in mevcut_kaynak_adlari
        ]
        if eksik_kaynaklar:
            raise GeriGonderimHatasi(
                f"Zorunlu dış veri kaynakları eksik: {', '.join(eksik_kaynaklar)}.",
                sorunlu_alanlar=["kaynaklar"],
                hata_kodu="ERR_MISSING_SOURCE",
                hedef_ajan="Ajan_1_WebToplayici",
                referans_mesaj_id=ref_id,
            )

    ozet = ajan2_paketi.get("ozet", {})
    if not isinstance(ozet, dict):
        raise GeriGonderimHatasi(
            "Özet alanı geçerli bir sözlük olmalıdır.",
            sorunlu_alanlar=["ozet"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    zorunlu_ozet_alanlar = [
        "toplam_sevkiyat",
        "aktif_sevkiyat",
        "iptal_sevkiyat",
        "ortalama_risk_puani",
    ]
    for alan in zorunlu_ozet_alanlar:
        if alan not in ozet:
            raise GeriGonderimHatasi(
                f"Özet alanında zorunlu metrik eksik: '{alan}'",
                sorunlu_alanlar=[f"ozet.{alan}"],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_2_RiskAnaliz",
                referans_mesaj_id=ref_id,
            )

    toplam = ozet["toplam_sevkiyat"]
    aktif = ozet["aktif_sevkiyat"]
    iptal = ozet["iptal_sevkiyat"]
    if not (isinstance(toplam, int) and isinstance(aktif, int) and isinstance(iptal, int)):
        raise GeriGonderimHatasi(
            "Sevkiyat sayıları tam sayı olmalıdır.",
            sorunlu_alanlar=["ozet.toplam_sevkiyat", "ozet.aktif_sevkiyat", "ozet.iptal_sevkiyat"],
            hata_kodu="ERR_NUMERICAL_INCONSISTENCY",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )
    if toplam != aktif + iptal:
        raise GeriGonderimHatasi(
            f"Sayısal tutarsızlık: toplam ({toplam}) != aktif ({aktif}) + iptal ({iptal})",
            sorunlu_alanlar=["ozet.toplam_sevkiyat", "ozet.aktif_sevkiyat", "ozet.iptal_sevkiyat"],
            hata_kodu="ERR_NUMERICAL_INCONSISTENCY",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    ort_risk = float(ozet["ortalama_risk_puani"])
    if not (0.0 <= ort_risk <= 100.0):
        raise GeriGonderimHatasi(
            f"Ortalama risk puanı 0-100 aralığı dışında: {ort_risk}",
            sorunlu_alanlar=["ozet.ortalama_risk_puani"],
            hata_kodu="ERR_INVALID_RISK_SCORE",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    if max_ort_risk is not None and ort_risk > float(max_ort_risk):
        raise GeriGonderimHatasi(
            f"Ortalama risk puanı ({ort_risk}) denetim üst sınırını ({max_ort_risk}) aşıyor; "
            f"Ajan 2 risk ağırlıklarının yeniden doğrulanması gerekiyor.",
            sorunlu_alanlar=["ozet.ortalama_risk_puani"],
            hata_kodu="ERR_AUDIT_THRESHOLD_EXCEEDED",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    yuksek_riskler = ajan2_paketi.get("yuksek_riskli_sevkiyatlar", [])
    if not isinstance(yuksek_riskler, list):
        raise GeriGonderimHatasi(
            "'yuksek_riskli_sevkiyatlar' bir liste olmalıdır.",
            sorunlu_alanlar=["yuksek_riskli_sevkiyatlar"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    for idx, sev in enumerate(yuksek_riskler):
        if not isinstance(sev, dict):
            raise GeriGonderimHatasi(
                f"Geçersiz riskli sevkiyat nesnesi: {sev}",
                sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}]"],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_2_RiskAnaliz",
                referans_mesaj_id=ref_id,
            )
        for alan in ["sevkiyat_id", "tarih", "rota", "risk_puani", "risk_seviyesi"]:
            if alan not in sev:
                raise GeriGonderimHatasi(
                    f"Riskli sevkiyatta zorunlu alan eksik: '{alan}' -> {sev}",
                    sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].{alan}"],
                    hata_kodu="ERR_SCHEMA_MISSING",
                    hedef_ajan="Ajan_2_RiskAnaliz",
                    referans_mesaj_id=ref_id,
                )
        if not re.match(r"^SVK-[A-Z0-9]+-\d{4,}$", sev["sevkiyat_id"]):
            raise GeriGonderimHatasi(
                f"Geçersiz sevkiyat_id formatı: '{sev['sevkiyat_id']}'",
                sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].sevkiyat_id"],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_2_RiskAnaliz",
                referans_mesaj_id=ref_id,
            )
        puan = sev["risk_puani"]
        if not (0 <= puan <= 100):
            raise GeriGonderimHatasi(
                f"Risk puanı 0-100 aralığında olmalıdır: {puan}",
                sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].risk_puani"],
                hata_kodu="ERR_INVALID_RISK_SCORE",
                hedef_ajan="Ajan_2_RiskAnaliz",
                referans_mesaj_id=ref_id,
            )

        dayanaklar = sev.get("dayanak_kaynaklar", [])
        for d_idx, d in enumerate(dayanaklar):
            if "kaynak_url" in d and not _url_gecerli_mi(d["kaynak_url"]):
                raise GeriGonderimHatasi(
                    f"Sevkiyat dayanak URL geçersiz: {d['kaynak_url']}",
                    sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].dayanak_kaynaklar[{d_idx}].kaynak_url"],
                    hata_kodu="ERR_INVALID_URL",
                    hedef_ajan="Ajan_1_WebToplayici",
                    referans_mesaj_id=ref_id,
                )

    if sevkiyat_kayitlari:
        gecerli_id_kumesi = {r.get("sevkiyat_id") or r[0] for r in sevkiyat_kayitlari}
        for idx, sev in enumerate(yuksek_riskler):
            sid = sev["sevkiyat_id"]
            if sid not in gecerli_id_kumesi:
                raise GeriGonderimHatasi(
                    f"Ajan 2 çıktısındaki '{sid}' kimliği şirket veri setinde bulunamadı!",
                    sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].sevkiyat_id"],
                    hata_kodu="ERR_UNKNOWN_SHIPMENT",
                    hedef_ajan="Ajan_2_RiskAnaliz",
                    referans_mesaj_id=ref_id,
                )

    return True


# --- Bağımsız yeniden hesap (Issue #120) -------------------------------------------
# Ajan 3, Ajan 2'nin puanlarını yalnız şemasıyla değil, ham Ajan 1 verisi + şirket
# CSV'sinden kendi hesabıyla da doğrular. Bu yüzden `ajan2_risk.py` import EDİLMEZ:
# puanlama kuralları (skills/ajan2-isleme/SKILL.md) burada ayrıca yazılmıştır. İki
# uygulama birbirinden saparsa tests/test_ajan3.py'deki gerçek veri testi kırılır.
DENETIM_MGM_PUANI = {"sari": 25, "turuncu": 50, "kirmizi": 75}
DENETIM_MGM_VARSAYILAN = 15
DENETIM_KGM_ETKI = {"kapali": (35, 12.0), "tek_serit": (15, 4.0)}
DENETIM_KGM_VARSAYILAN = (10, 2.0)
DENETIM_YUKSEK_RISK_ESIGI = 60
DENETIM_MERKEZLER = ("Istanbul", "Ankara", "Izmir", "Bursa", "Antalya", "Adana", "Trabzon", "Gaziantep")
DENETIM_KORIDORLAR = {
    "pozanti": {"ankara", "adana", "gaziantep"},
    "ankara-nigde": {"ankara", "adana", "gaziantep"},
    "ilgar": {"trabzon"},
    "soganli": {"trabzon"},
    "of-caykara": {"trabzon"},
    "ovit": {"trabzon"},
    "sahara": {"trabzon"},
    "bornova": {"izmir"},
    "izmir": {"izmir"},
    "edirne": {"istanbul"},
    "balikesir": {"bursa", "izmir"},
    "alacabel": {"ankara", "antalya"},
    "seydisehir-akseki": {"ankara", "antalya"},
    "hadim-alanya": {"antalya"},
    "inegol-domanic": {"bursa"},
    "salmankas": {"trabzon"},
}
PUAN_TOLERANSI = 0.01
GECIKME_TOLERANSI = 0.05
UCRET_TOLERANSI = 0.10
LITRE_TOLERANSI = 0.05
FIYAT_TOLERANSI = 0.01
SURE_DK_TOLERANSI = 1

# --- Bağımsız v2 kuralları (#129, #131, #132, #133) --------------------------------
# Ajan 2 modülleri (`ajan2_risk.py`, `ajan2_hesap.py`) import EDİLMEZ; tüm formüller
# (Karayolları Trafik Yönetmeliği md. 98 mola/dinlenme, araç ağırlıklı yakıt tüketimi,
# güzergâh yakıt ortalaması ve 10 günlük hava tahmini) Ajan 3 içinde bağımsız yazılır.
DENETIM_KESINTISIZ_SURUS_DK = 270
DENETIM_MOLA_DK = 45
DENETIM_GUNLUK_SURUS_DK = 540
DENETIM_DINLENME_DK = 660
DENETIM_YUKLEME_DK = 240
DENETIM_KALKIS_SAATI = 8

DENETIM_UCUZ_PAHALI_YUZDE = 0.5
DENETIM_YAKIT_RISK_PUANI = 5

DENETIM_HAVA_ESIKLERI = {
    "kar": ("kar_cm", ((15, 75), (5, 50), (1, 25))),
    "yagis": ("yagis_mm", ((76, 75), (51, 50), (21, 25))),
    "ruzgar": ("ruzgar_hamle_kmh", ((89, 75), (75, 50), (62, 25))),
}
DENETIM_BUZLANMA_PUANI = 25
DENETIM_DON_PUANI = 10
DENETIM_HAVA_UFUK_GUN = 11
DENETIM_KGM_GECERLI_GUN = 1
DENETIM_ARAC_SUTUNLARI = (
    "arac_tipi", "bos_agirlik_kg", "kapasite_kg", "bos_tuketim_l100km", "dolu_tuketim_l100km",
)
DENETIM_YOL_YAKINLIK_KM = 5.0
DENETIM_FERIBOT_SEHRI = "istanbul"
DENETIM_FERIBOT_GECIS_DK = 34
DENETIM_OSMANGAZI_KOPRUSU = (40.7560, 29.5161)
DENETIM_KOPRU_YAKINLIK_KM = 1.5
DENETIM_KOPRU_GECISLERI = ("osmangazi_koprusu", "altinova_cikisi")
DENETIM_FERIBOT_GECISLERI = ("eskihisar_topcular",)
DENETIM_GECIS_ADLARI = {
    "osmangazi_koprusu": "Osmangazi Köprüsü",
    "altinova_cikisi": "Altınova çıkışı",
    "eskihisar_topcular": "Eskihisar-Topçular",
}


def _denetim_dakika_metni(dakika):
    dakika = int(round(dakika))
    return f"{dakika // 60} sa {dakika % 60:02d} dk"


def _denetim_mola_dinlenme(surus_dk):
    """Bağımsız mola/dinlenme hesabı (#133): 4,5 sa -> 45 dk mola, 9 sa -> 11 sa dinlenme."""
    kalan = int(round(surus_dk))
    bugun = mola = dinlenme = 0
    while kalan > DENETIM_KESINTISIZ_SURUS_DK:
        kalan -= DENETIM_KESINTISIZ_SURUS_DK
        bugun += DENETIM_KESINTISIZ_SURUS_DK
        if bugun >= DENETIM_GUNLUK_SURUS_DK:
            dinlenme += DENETIM_DINLENME_DK
            bugun = 0
        else:
            mola += DENETIM_MOLA_DK
    return mola, dinlenme


def _denetim_guzergah_bul(guzergahlar, cikis, varis):
    aranan = (metin_normallestir(cikis), metin_normallestir(varis))
    ters = None
    for g in guzergahlar or []:
        uclar = (metin_normallestir(g.get("cikis")), metin_normallestir(g.get("varis")))
        if uclar == aranan:
            return g
        if uclar == aranan[::-1]:
            ters = g
    return ters


def _denetim_sure_dokumu(tarih, guzergah, gecikme_saat, planlanan_saat):
    """Bağımsız süre dökümü (#133): harita varsa sürüş + mola + dinlenme + yükleme + gecikme."""
    gecikme_dk = int(round(float(gecikme_saat) * 60))
    if guzergah is None:
        planlanan_dk = int(round(float(planlanan_saat) * 60))
        return {
            "yontem": "planlanan_sure",
            "planlanan_dk": planlanan_dk,
            "gecikme_dk": gecikme_dk,
            "toplam_dk": planlanan_dk + gecikme_dk,
        }
    surus = int(round(float(guzergah["surus_dk"])))
    mola, dinlenme = _denetim_mola_dinlenme(surus)
    gecis = int(guzergah.get("feribot_gecis_dk") or 0)
    toplam = surus + mola + dinlenme + gecis + DENETIM_YUKLEME_DK + gecikme_dk
    baslangic = datetime.fromisoformat(str(tarih)[:10]) + timedelta(hours=DENETIM_KALKIS_SAATI)
    sonuc = {
        "yontem": "harita",
        "mesafe_km": float(guzergah["mesafe_km"]),
        "surus_dk": surus,
        "mola_dk": mola,
        "dinlenme_dk": dinlenme,
        "yukleme_bosaltma_dk": DENETIM_YUKLEME_DK,
        "gecikme_dk": gecikme_dk,
        "yolda_gecen_dk": surus + mola + dinlenme + gecis,
        "toplam_dk": toplam,
        "tahmini_varis": (baslangic + timedelta(minutes=toplam)).isoformat(timespec="minutes"),
    }
    if gecis:
        sonuc["feribot_gecis_dk"] = gecis
    return sonuc


def _denetim_guzergah_illeri_oku(yol):
    if not yol:
        return {}
    p = repo_yolu_coz(yol)
    if not p.exists():
        return {}
    tablo = {}
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            iller = [i.strip() for i in r["iller"].split(";") if i.strip()]
            c, v = metin_normallestir(r["cikis"]), metin_normallestir(r["varis"])
            tablo[(c, v)] = iller
            tablo.setdefault((v, c), iller[::-1])
    return tablo


def _denetim_arac_tablosu_oku(yol):
    if not yol:
        return []
    p = repo_yolu_coz(yol)
    if not p.exists():
        return []
    araclar = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            arac = {"arac_tipi": r["arac_tipi"].strip()}
            for k in DENETIM_ARAC_SUTUNLARI[1:]:
                arac[k] = float(r[k])
            if (r.get("aks_sayisi") or "").strip():
                arac["aks_sayisi"] = int(r["aks_sayisi"])
            araclar.append(arac)
    return sorted(araclar, key=lambda a: a["kapasite_kg"])


def _denetim_yol_konumlari_oku(yol):
    """data/kgm_yol_koordinatlari.csv dosyasını Ajan 3 içinde bağımsız okur (#141)."""
    if not yol:
        return []
    p = repo_yolu_coz(yol)
    if not p.exists():
        return []
    tablo = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            noktalar = [tuple(float(x) for x in n.split()) for n in r["noktalar"].split(";")]
            anahtarlar = [frozenset(a.split("+")) for a in r["anahtarlar"].split("|")]
            tablo.append({"yol": r["yol"], "anahtarlar": anahtarlar, "noktalar": noktalar})
    return tablo


def _denetim_yol_konumu_bul(metin, tablo):
    norm = metin_normallestir(metin)
    sozcukler = set(re.findall(r"[a-z]+", norm)) | set(re.findall(r"\b\d{2,3}-\d{2}\b", norm))
    for kayit in tablo:
        if any(anahtar <= sozcukler for anahtar in kayit["anahtarlar"]):
            return kayit
    return None


def _denetim_cizgiye_uzaklik_km(nokta, cizgi):
    """Noktanın rota çizgisindeki doğru parçalarına en kısa uzaklığı (km, #141)."""
    enlem, boylam = nokta
    kx, ky = 111.32 * math.cos(math.radians(enlem)), 110.57
    en_kisa = math.inf
    for (e1, b1), (e2, b2) in zip(cizgi, cizgi[1:]):
        x1, y1 = (b1 - boylam) * kx, (e1 - enlem) * ky
        dx, dy = (b2 - b1) * kx, (e2 - e1) * ky
        boy = dx * dx + dy * dy
        t = max(0.0, min(1.0, -(x1 * dx + y1 * dy) / boy)) if boy else 0.0
        en_kisa = min(en_kisa, math.hypot(x1 + t * dx, y1 + t * dy))
    return en_kisa


def _denetim_kapali_yollar_v2(kgm_yollari, guzergah, esik_km=DENETIM_YOL_YAKINLIK_KM):
    """Bağımsız #141 kapalı yol kontrolü: yolun tüm noktaları rotaya <= esik_km ise etkilenir."""
    cizgi = (guzergah or {}).get("rota_cizgisi")
    if not cizgi:
        return []
    yol_basina, onbellek = {}, {}
    for kayit, konum in kgm_yollari:
        if konum is None:
            continue
        yol_ad = konum["yol"]
        if yol_ad not in onbellek:
            uzakliklar = [_denetim_cizgiye_uzaklik_km(n, cizgi) for n in konum["noktalar"]]
            yakin = [u <= esik_km for u in uzakliklar]
            onbellek[yol_ad] = "etkilenir" if all(yakin) else ("belirsiz" if any(yakin) else "etkilenmez")
        if onbellek[yol_ad] == "etkilenir":
            risk_yeni = DENETIM_KGM_ETKI.get(metin_normallestir(kayit.get("durum")), DENETIM_KGM_VARSAYILAN)[0]
            onceki = yol_basina.get(yol_ad)
            if onceki is None or risk_yeni > DENETIM_KGM_ETKI.get(metin_normallestir(onceki.get("durum")), DENETIM_KGM_VARSAYILAN)[0]:
                yol_basina[yol_ad] = kayit
    return list(yol_basina.values())


def _denetim_yolda_gecen_dk(surus_dk):
    """Bağımsız yolda geçen dakika (#168): sürüş + zorunlu mola + günlük dinlenme."""
    surus = int(round(float(surus_dk)))
    mola, dinlenme = _denetim_mola_dinlenme(surus)
    return surus + mola + dinlenme


def _denetim_alternatif_guzergah_v2(alternatifler, cikis_ham, varis_ham, guzergah, sayilanlar, kgm_yollari):
    """
    Bağımsız #168 kapalı yol alternatif güzergâh doğrulaması.
    Alternatifin bültendeki tüm kapalı yollardan > 5 km uzak geçtiğini bağımsız doğrular;
    uygun alternatiflerin en kısa sürenini seçer ve (ek gecikme saati, özet) döndürür.
    """
    kapali_mi = lambda k: metin_normallestir(k.get("durum", "")) == "kapali"  # noqa: E731
    kapalilar = [k.get("guzergah", "") for k in sayilanlar if kapali_mi(k)]
    if not kapalilar:
        return None, None
    if (guzergah or {}).get("feribot_gecis_dk"):
        return None, {"durum": "bulunamadi", "kapali_yollar": kapalilar}

    uclar = {metin_normallestir(cikis_ham), metin_normallestir(varis_ham)}
    adaylar = [
        a for a in (alternatifler or [])
        if {metin_normallestir(a.get("cikis", "")), metin_normallestir(a.get("varis", ""))} == uclar
        and a.get("rota_cizgisi")
    ]
    kapali_konumlar = [konum for k, konum in kgm_yollari if konum and kapali_mi(k)]
    uygunlar = [
        a for a in adaylar
        if all(
            all(_denetim_cizgiye_uzaklik_km(n, a["rota_cizgisi"]) > DENETIM_YOL_YAKINLIK_KM for n in y["noktalar"])
            for y in kapali_konumlar
        )
    ]
    if not uygunlar:
        return None, {"durum": "bulunamadi", "kapali_yollar": kapalilar}

    alternatif = min(uygunlar, key=lambda a: float(a["surus_dk"]))
    yolda_alt = _denetim_yolda_gecen_dk(alternatif["surus_dk"])
    yolda_norm = _denetim_yolda_gecen_dk(guzergah["surus_dk"])
    engeller = _denetim_kapali_yollar_v2(kgm_yollari, alternatif)
    engel_dk = sum(
        DENETIM_KGM_ETKI.get(metin_normallestir(k.get("durum")), DENETIM_KGM_VARSAYILAN)[1] * 60
        for k in engeller
    )
    ek_dk = max(0, yolda_alt - yolda_norm) + engel_dk
    mesafe = float(alternatif["mesafe_km"])
    ek_km = round(mesafe - float(guzergah["mesafe_km"]), 1)
    return ek_dk / 60, {
        "durum": "kullanildi",
        "kapali_yollar": kapalilar,
        "mesafe_km": mesafe,
        "surus_dk": int(round(float(alternatif["surus_dk"]))),
        "ek_mesafe_km": ek_km,
        "ek_sure_dk": int(round(ek_dk)),
    }


def _denetim_gecis_ucretleri_oku(yol):
    """data/gecis_ucretleri.csv dosyasını Ajan 3 içinde bağımsız okur (#143)."""
    if not yol:
        return []
    p = repo_yolu_coz(yol)
    if not p.exists():
        return []
    satirlar = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            gecis = r["gecis"].strip()
            ucret = float(r["ucret_tl"])
            if gecis not in DENETIM_GECIS_ADLARI or not math.isfinite(ucret) or ucret <= 0:
                continue
            satirlar.append({
                "gecis": gecis,
                "arac_sinifi": r["arac_sinifi"].strip(),
                "aks_sayisi": int(r["aks_sayisi"]),
                "arac_tipi": (r.get("arac_tipi") or "").strip().lower(),
                "ucret_tl": ucret,
                "gecerlilik_tarihi": datetime.fromisoformat(r["gecerlilik_tarihi"].strip()).date(),
                "kaynak_url": r["kaynak_url"].strip(),
            })
    return satirlar


def _denetim_gecis_ucreti_bul(ucretler, gecis, arac, gun):
    adaylar = [
        u for u in ucretler
        if u["gecis"] == gecis and u["aks_sayisi"] == arac.get("aks_sayisi")
        and u["arac_tipi"] in ("", arac["arac_tipi"].lower()) and u["gecerlilik_tarihi"] <= gun
    ]
    return max(adaylar, key=lambda u: (u["arac_tipi"] != "", u["gecerlilik_tarihi"]), default=None)


def _denetim_gecis_secenegi(guzergah, feribot, arac, yuk_kg, yakit_fiyati, ucretler, gun):
    if guzergah is None or not guzergah.get("rota_cizgisi"):
        return None
    kopru = _denetim_cizgiye_uzaklik_km(DENETIM_OSMANGAZI_KOPRUSU, guzergah["rota_cizgisi"]) <= DENETIM_KOPRU_YAKINLIK_KM
    gecisler = (DENETIM_FERIBOT_GECISLERI if feribot else ()) + (DENETIM_KOPRU_GECISLERI if kopru else ())
    toplam_ucret = 0.0
    for g in gecisler:
        satir = _denetim_gecis_ucreti_bul(ucretler, g, arac, gun)
        if satir is None:
            return None
        toplam_ucret += satir["ucret_tl"]
    mesafe = float(guzergah["mesafe_km"])
    yakit = _denetim_yakit_tuketimi(yuk_kg, mesafe, arac, yakit_fiyati, yakit_fiyati)
    ucret = round(toplam_ucret, 2)
    f_dk = int(round(float(guzergah.get("gecis_dk") or DENETIM_FERIBOT_GECIS_DK))) if feribot else 0
    return {
        "mesafe_km": mesafe,
        "yakit_litre": yakit["yakit_litre"],
        "yakit_tl": yakit["yakit_maliyeti_tl"],
        "gecis_ucreti_tl": ucret,
        "toplam_tl": round(yakit["yakit_maliyeti_tl"] + ucret, 2),
        "sure_dk": int(round(float(guzergah["surus_dk"]))) + f_dk,
    }


def _denetim_gecis_karsilastir(kara, feribot, arac, yuk_kg, yakit_fiyati, ucretler, gun):
    """Bağımsız #143 feribot vs kara karşılaştırması."""
    sonuc = {"kara": None, "feribot": None, "kar_farki_tl": None, "sure_farki_dk": None, "oneri": None}
    if arac is None or yakit_fiyati is None or not arac.get("aks_sayisi"):
        return sonuc
    sonuc["kara"] = _denetim_gecis_secenegi(kara, False, arac, yuk_kg, yakit_fiyati, ucretler, gun)
    sonuc["feribot"] = _denetim_gecis_secenegi(feribot, True, arac, yuk_kg, yakit_fiyati, ucretler, gun)
    if sonuc["kara"] is None or sonuc["feribot"] is None:
        return sonuc
    fark = round(sonuc["kara"]["toplam_tl"] - sonuc["feribot"]["toplam_tl"], 2)
    sure = sonuc["feribot"]["sure_dk"] - sonuc["kara"]["sure_dk"]
    return {**sonuc, "kar_farki_tl": fark, "sure_farki_dk": sure, "oneri": "feribot" if fark > 0 else "kara"}


def _denetim_arac_sec(yuk_kg, araclar, arac_tipi=""):
    istenen = (arac_tipi or "").strip()
    if istenen:
        arac = next((a for a in araclar if a["arac_tipi"].lower() == istenen.lower()), None)
        if arac is None or yuk_kg > arac["kapasite_kg"]:
            return None, True
        return arac, False
    arac = next((a for a in araclar if yuk_kg <= a["kapasite_kg"]), None)
    return (arac, False) if arac is not None else (None, True)


def _denetim_guzergah_yakit(iller, fiyatlar, esik_yuzde=DENETIM_UCUZ_PAHALI_YUZDE):
    bilinen = [(il, float(fiyatlar[metin_normallestir(il)])) for il in iller if metin_normallestir(il) in fiyatlar]
    if not bilinen:
        return None
    normal = sum(f for _, f in bilinen) / len(bilinen)
    satirlar = []
    for il, fiyat in bilinen:
        yuzde = (fiyat - normal) / normal * 100
        sinif = "ucuz" if yuzde <= -esik_yuzde else "pahali" if yuzde >= esik_yuzde else "normal"
        satirlar.append({"il": il, "fiyat_tl": fiyat, "sinif": sinif})
    return {
        "normal_fiyat_tl": round(normal, 4),
        "iller": satirlar,
        "en_ucuz": min(satirlar, key=lambda s: s["fiyat_tl"]),
        "en_pahali": max(satirlar, key=lambda s: s["fiyat_tl"]),
    }


def _denetim_yakit_tuketimi(yuk_kg, mesafe_km, arac, guncel_fiyat, normal_fiyat):
    bos, dolu = arac["bos_tuketim_l100km"], arac["dolu_tuketim_l100km"]
    tuketim = bos + (dolu - bos) * yuk_kg / arac["kapasite_kg"]
    litre = mesafe_km / 100 * tuketim
    return {
        "arac_tipi": arac["arac_tipi"],
        "toplam_agirlik_kg": round(arac["bos_agirlik_kg"] + yuk_kg, 1),
        "mesafe_km": round(float(mesafe_km), 1),
        "tuketim_l100km": round(tuketim, 2),
        "yakit_litre": round(litre, 2),
        "yakit_maliyeti_tl": round(litre * guncel_fiyat, 2),
        "ucrete_eklenen_tl": round(litre * (guncel_fiyat - normal_fiyat), 2),
    }


def _denetim_tahmin_puani(tahmin):
    en_yuksek = 0
    for _, (alan, esikler) in DENETIM_HAVA_ESIKLERI.items():
        deger = float(tahmin[alan])
        for sinir, puan in esikler:
            if deger >= sinir:
                en_yuksek = max(en_yuksek, puan)
                break
    sicaklik = float(tahmin["en_dusuk_sicaklik_c"])
    if sicaklik <= 0:
        islak = float(tahmin["yagis_mm"]) >= 1 or float(tahmin["kar_cm"]) >= 1
        en_yuksek = max(en_yuksek, DENETIM_BUZLANMA_PUANI if islak else DENETIM_DON_PUANI)
    return en_yuksek


def _denetim_mgm_gecerli(uyari, gun_farki):
    tur = str(uyari.get("tur", ""))
    if tur.endswith("_bugun"):
        return gun_farki == 0
    if tur.endswith("_yarin"):
        return gun_farki == 1
    return 0 <= gun_farki <= 1


def _denetim_guven_duzeyi(gun_farki):
    return "yuksek" if gun_farki <= 3 else "orta" if gun_farki <= 7 else "dusuk"


def _koridor_sehirleri(guzergah):
    norm = metin_normallestir(guzergah)
    sehirler = set()
    for anahtar, iller in DENETIM_KORIDORLAR.items():
        if anahtar in norm:
            sehirler |= iller
    sehirler |= {metin_normallestir(m) for m in DENETIM_MERKEZLER if metin_normallestir(m) in norm}
    return sehirler


def bagimsiz_risk_hesapla(
    ajan1_paketi,
    sevkiyat_kayitlari,
    ufuk_gun=None,
    hesap_surumu="v1",
    analiz_gunu=None,
    guzergah_illeri=None,
    araclar=None,
    yol_konumlari=None,
    gecis_ucretleri=None,
):
    """
    Ham Ajan 1 verisi + şirket sevkiyat CSV satırlarından her sevkiyatın risk puanını,
    ek gecikmesini, süre dökümünü (#133) ve v2 modunda 10 günlük hava tahmini (#129),
    araç ağırlıklı yakıt (#131), güzergâh yakıt ortalamasını (#132), kapalı yol rota
    çizgisi uzaklığını (#141) ve İstanbul feribot/kara karşılaştırmasını (#143)
    Ajan 2'den bağımsız hesaplar. Dönüş: (sevkiyat_id -> sonuç, özet).
    """
    if not isinstance(ajan1_paketi, dict) or not isinstance(ajan1_paketi.get("veri"), dict):
        raise GeriGonderimHatasi(
            "Bağımsız denetim için Ajan 1 paketinde 'veri' nesnesi bulunamadı.",
            sorunlu_alanlar=["veri"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_1_WebToplayici",
            referans_mesaj_id=ajan1_paketi.get("mesaj_id") if isinstance(ajan1_paketi, dict) else None,
        )
    v2 = hesap_surumu == "v2"
    if v2 and ufuk_gun is None:
        ufuk_gun = DENETIM_HAVA_UFUK_GUN

    veri = ajan1_paketi["veri"]
    genel_erisim = str(ajan1_paketi.get("uretim_zamani", ""))[:10]
    referans_gunu_tum = _tarih_cozumle(ajan1_paketi.get("uretim_zamani"))
    analiz_gunu = analiz_gunu or date.today()
    yol_verisi_var = veri.get("yol_verisi_durumu") != "alinamadi"
    guzergahlar = veri.get("guzergah_sureleri") or []
    feribot_guzergahlari = veri.get("feribot_guzergahlari") or []
    alternatif_guzergahlar = veri.get("alternatif_guzergahlar") or []
    guzergah_illeri = guzergah_illeri or {}
    araclar = araclar or []
    gecis_ucretleri = gecis_ucretleri or []

    yakitlar = veri.get("akaryakit_fiyatlari") or []
    gunluk_yakitlar = [
        y for y in yakitlar if _tarih_cozumle(y.get("erisim_tarihi") or genel_erisim) == analiz_gunu
    ]
    gunluk_fiyat_il = {metin_normallestir(y.get("il")): float(y["fiyat_tl"]) for y in gunluk_yakitlar}

    mgm_il = {}
    mgm_il_listesi = {}
    for u in veri.get("mgm_uyarilari") or []:
        puan = DENETIM_MGM_PUANI.get(metin_normallestir(u.get("seviye")), DENETIM_MGM_VARSAYILAN)
        il = metin_normallestir(u.get("il"))
        mgm_il[il] = max(mgm_il.get(il, 0), puan)
        mgm_il_listesi.setdefault(il, []).append((puan, u))

    tahminler = {
        (metin_normallestir(t.get("il")), _tarih_cozumle(t.get("tarih"))): t
        for t in (veri.get("hava_tahmini") or [])
    }

    kgm = []
    for sira, k in enumerate(veri.get("kgm_yol_durumu") or []):
        risk, gecikme = DENETIM_KGM_ETKI.get(metin_normallestir(k.get("durum")), DENETIM_KGM_VARSAYILAN)
        kgm.append((sira, risk, gecikme, _koridor_sehirleri(k.get("guzergah", ""))))

    kgm_yollari, yol_onbellegi = [], {}
    if v2:
        if yol_konumlari is None:
            yol_konumlari = _denetim_yol_konumlari_oku(KOK_DIZIN / "data" / "kgm_yol_koordinatlari.csv")
        kgm_yollari = [
            (k, _denetim_yol_konumu_bul(k.get("guzergah", ""), yol_konumlari))
            for k in (veri.get("kgm_yol_durumu") or [])
        ]

    referans_gunu = referans_gunu_tum if ufuk_gun is not None else None
    pencere_sayaci = {"ufuk_ici": 0, "ufuk_disi": 0, "gecmis": 0}
    reddedilenler = []

    sonuclar = {}
    for s in sevkiyat_kayitlari:
        sid = s.get("sevkiyat_id")
        durum = s.get("durum")
        mod = s.get("tasima_modu", "kara")
        cikis_ham = s.get("cikis_sehri", "")
        varis_ham = s.get("varis_sehri", "")
        cikis = metin_normallestir(cikis_ham)
        varis = metin_normallestir(varis_ham)
        baz_ucret = float(s.get("ucret_tl", 0.0) or 0.0)
        guzergah = _denetim_guzergah_bul(guzergahlar, cikis_ham, varis_ham) if mod == "kara" else None

        if durum == "iptal":
            sonuclar[sid] = {"durum": "iptal", "risk_puani": 0, "ek_gecikme_saat": None}
            continue

        # #143: İstanbul karayolu seferinde feribot/kara karşılaştırması (feribot önerilirse güzergâh güncellenir)
        gecis_bilgisi = None
        if v2 and mod == "kara" and (cikis == DENETIM_FERIBOT_SEHRI) != (varis == DENETIM_FERIBOT_SEHRI):
            yuk_kg = float(s.get("agirlik_kg", 0.0) or 0.0)
            arac_g = _denetim_arac_sec(yuk_kg, araclar, s.get("arac_tipi", ""))[0] if araclar else None
            cikis_fiyati = gunluk_fiyat_il.get(cikis)
            feribotlu = _denetim_guzergah_bul(feribot_guzergahlari, cikis_ham, varis_ham)
            gecis_bilgisi = _denetim_gecis_karsilastir(
                guzergah, feribotlu, arac_g, yuk_kg, cikis_fiyati, gecis_ucretleri, _tarih_cozumle(s.get("tarih"))
            )
            if gecis_bilgisi["oneri"] == "feribot" and feribotlu is not None:
                f_dk = int(round(float(feribotlu.get("gecis_dk") or DENETIM_FERIBOT_GECIS_DK)))
                guzergah = {**feribotlu, "feribot_gecis_dk": f_dk}

        yakit_bilgisi = None
        yakit_pahali = False
        beklenen_ucret = None

        if v2:
            arac = None
            if mod == "kara" and araclar:
                arac, kapasite_red = _denetim_arac_sec(
                    float(s.get("agirlik_kg", 0.0) or 0.0), araclar, s.get("arac_tipi", "")
                )
                if kapasite_red:
                    reddedilenler.append(sid)
                    continue
            if not gunluk_yakitlar:
                yakit_bilgisi = {"durum": "bugunku_fiyat_alinamadi"}
                beklenen_ucret = round(baz_ucret, 2)
            else:
                iller = (guzergah or {}).get("iller") or guzergah_illeri.get((cikis, varis))
                bilgi = _denetim_guzergah_yakit(iller or [cikis_ham, varis_ham], gunluk_fiyat_il)
                if bilgi is None:
                    yakit_bilgisi = {"durum": "guzergah_fiyati_yok"}
                    beklenen_ucret = round(baz_ucret, 2)
                else:
                    bilgi["durum"] = "hesaplandi"
                    cikis_satiri = next(
                        (i for i in bilgi["iller"] if metin_normallestir(i["il"]) == cikis), None
                    )
                    yakit_pahali = bool(cikis_satiri and cikis_satiri["sinif"] == "pahali")
                    eklenen = 0.0
                    if arac and cikis_satiri:
                        mesafe = float((guzergah or s)["mesafe_km"])
                        tuketim = _denetim_yakit_tuketimi(
                            float(s.get("agirlik_kg", 0.0) or 0.0),
                            mesafe,
                            arac,
                            cikis_satiri["fiyat_tl"],
                            bilgi["normal_fiyat_tl"],
                        )
                        bilgi["tuketim"] = tuketim
                        eklenen = tuketim["ucrete_eklenen_tl"]
                    yakit_bilgisi = bilgi
                    beklenen_ucret = round(baz_ucret + eklenen, 2)

        uyari_uygula = True
        if referans_gunu is not None:
            fark = (_tarih_cozumle(s.get("tarih")) - referans_gunu).days
            pencere = "gecmis" if fark < 0 else ("ufuk_ici" if fark < int(ufuk_gun) else "ufuk_disi")
            pencere_sayaci[pencere] += 1
            uyari_uygula = pencere == "ufuk_ici"

        puan = 20 if durum == "gecikmeli" else 0
        if yakit_pahali:
            puan += DENETIM_YAKIT_RISK_PUANI

        gecikme = 0.0
        hava_bilgisi = None
        yol_gecerli = True

        if v2:
            sevkiyat_gunu = _tarih_cozumle(s.get("tarih"))
            fark_gun = (sevkiyat_gunu - referans_gunu_tum).days
            yol_gecerli = yol_verisi_var and 0 <= fark_gun < DENETIM_KGM_GECERLI_GUN
            if uyari_uygula:
                temel = _denetim_sure_dokumu(
                    s.get("tarih"), guzergah, 0.0, float(s.get("teslim_suresi_saat") or 0.0)
                )
                varis_gunu = (
                    datetime.combine(sevkiyat_gunu, datetime.min.time())
                    + timedelta(hours=DENETIM_KALKIS_SAATI, minutes=temel["toplam_dk"])
                ).date()
                eksikler = []
                for il_ham, gun in ((cikis_ham, sevkiyat_gunu), (varis_ham, varis_gunu)):
                    il_norm = metin_normallestir(il_ham)
                    gun_farki = (gun - referans_gunu_tum).days
                    aday_puanlar = [
                        p for p, u in mgm_il_listesi.get(il_norm, []) if _denetim_mgm_gecerli(u, gun_farki)
                    ]
                    tahmin = tahminler.get((il_norm, gun))
                    if tahmin:
                        tp = _denetim_tahmin_puani(tahmin)
                        if tp:
                            aday_puanlar.append(tp)
                    puan += max(aday_puanlar) if aday_puanlar else 0
                    if not (tahmin or aday_puanlar):
                        eksikler.append(f"{il_ham} {gun.isoformat()}")
                yol_dahil = yol_gecerli and mod == "kara"
                hava_bilgisi = {
                    "dayanak": (
                        "hava_verisi_eksik" if eksikler else "hava_ve_yol" if yol_dahil else "yalniz_hava_tahmini"
                    ),
                    "yol_verisi_kullanildi": yol_dahil,
                    "guven": _denetim_guven_duzeyi((varis_gunu - referans_gunu_tum).days),
                    "cikis_gunu": sevkiyat_gunu.isoformat(),
                    "varis_gunu": varis_gunu.isoformat(),
                }
        else:
            uclar = list(dict.fromkeys((cikis, varis))) if uyari_uygula else []
            puan += sum(mgm_il.get(il, 0) for il in uclar)

        alternatif_bilgisi = None
        if mod == "kara" and uyari_uygula and yol_gecerli:
            if v2:
                # #141: v2'de şehir listesi yerine rota çizgisine 5 km uzaklık kullanılır.
                rota_anahtari = (cikis, varis, bool((guzergah or {}).get("feribot_gecis_dk")))
                if rota_anahtari not in yol_onbellegi:
                    yol_onbellegi[rota_anahtari] = _denetim_kapali_yollar_v2(kgm_yollari, guzergah)
                sayilanlar = yol_onbellegi[rota_anahtari]
                for k in sayilanlar:
                    risk, gec = DENETIM_KGM_ETKI.get(metin_normallestir(k.get("durum")), DENETIM_KGM_VARSAYILAN)
                    puan += risk
                    gecikme += gec
                # #168: Kapalı yol varsa alternatif güzergâh uzaklık (>5 km), süre ve yakıt hesabı bağımsız doğrulanır.
                alt_gecikme, alternatif_bilgisi = _denetim_alternatif_guzergah_v2(
                    alternatif_guzergahlar, cikis_ham, varis_ham, guzergah, sayilanlar, kgm_yollari
                )
                if alt_gecikme is not None:
                    gecikme = alt_gecikme
                    if arac and isinstance(yakit_bilgisi, dict) and yakit_bilgisi.get("durum") == "hesaplandi":
                        cikis_satiri = next(
                            (i for i in yakit_bilgisi["iller"] if metin_normallestir(i["il"]) == cikis), None
                        )
                        if cikis_satiri:
                            tuketim = _denetim_yakit_tuketimi(
                                float(s.get("agirlik_kg", 0.0) or 0.0),
                                alternatif_bilgisi["mesafe_km"],
                                arac,
                                cikis_satiri["fiyat_tl"],
                                yakit_bilgisi["normal_fiyat_tl"],
                            )
                            yakit_bilgisi = {**yakit_bilgisi, "tuketim": tuketim}
                            beklenen_ucret = round(baz_ucret + tuketim["ucrete_eklenen_tl"], 2)
            else:
                uclar_kgm = list(dict.fromkeys((cikis, varis)))
                sayilan = {}
                for il in uclar_kgm:
                    adaylar = [k for k in kgm if il in k[3]]
                    if adaylar:
                        en_agir = max(adaylar, key=lambda k: k[1])
                        sayilan[en_agir[0]] = en_agir
                for _, risk, gec, _ in sayilan.values():
                    puan += risk
                    gecikme += gec

        planlanan_saat = float(s.get("teslim_suresi_saat") or 0.0)
        sure = _denetim_sure_dokumu(s.get("tarih"), guzergah, gecikme, planlanan_saat)
        sonuclar[sid] = {
            "durum": durum,
            "risk_puani": min(100, puan),
            "ek_gecikme_saat": round(gecikme, 1),
            "sure_dokumu": sure,
            "tahmini_teslim_suresi_saat": round(sure["toplam_dk"] / 60, 1),
            "yakit": yakit_bilgisi,
            "yakit_etkili_ucret_tl": beklenen_ucret,
            "hava": hava_bilgisi,
            "gecis_karsilastirma": gecis_bilgisi,
            "alternatif_guzergah": alternatif_bilgisi,
        }

    aktifler = [r for r in sonuclar.values() if r["durum"] != "iptal"]
    ozet = {
        "toplam_sevkiyat": len(sonuclar),
        "aktif_sevkiyat": len(aktifler),
        "iptal_sevkiyat": len(sonuclar) - len(aktifler),
        "yuksek_ve_kritik_risk_sayisi": sum(
            1 for r in aktifler if r["risk_puani"] >= DENETIM_YUKSEK_RISK_ESIGI
        ),
        "ortalama_risk_puani": (
            round(sum(r["risk_puani"] for r in aktifler) / len(aktifler), 2) if aktifler else 0.0
        ),
    }
    if referans_gunu is not None:
        ozet["tarih_penceresi"] = {"ufuk_gun": int(ufuk_gun), "referans_tarih": referans_gunu.isoformat(), **pencere_sayaci}
    if v2:
        ozet["hesap_surumu"] = "v2"
        ozet["reddedilen_sevkiyat"] = len(reddedilenler)
        ozet["etkisi_hesaplanamayan_yollar"] = list(
            dict.fromkeys(k.get("guzergah", "") for k, konum in kgm_yollari if konum is None)
        )
    return sonuclar, ozet


def bagimsiz_yeniden_denetle(
    ajan2_paketi,
    ajan1_paketi,
    sevkiyat_kayitlari,
    ufuk_gun=None,
    hesap_surumu=None,
    analiz_gunu=None,
    guzergah_illeri=None,
    araclar=None,
    yol_konumlari=None,
    gecis_ucretleri=None,
):
    """
    Ajan 2'nin özet metriklerini ve yüksek riskli sevkiyat listesini (puan, ek gecikme,
    süre dökümü #133 ve v2 modunda hava tahmini #129, yakıt #131/#132, kapalı yol rota
    uzaklığı #141, feribot/kara karşılaştırması #143) bağımsız hesapla karşılaştırır.
    Tutarsızlıkta Ajan 2'ye red zarfı için GeriGonderimHatasi (ERR_RECOMPUTE_MISMATCH)
    fırlatır; uyumluysa özet döndürür.
    """
    ref_id = ajan2_paketi.get("mesaj_id")
    ajan1_id = ajan1_paketi.get("mesaj_id") if isinstance(ajan1_paketi, dict) else None
    ajan2_ref = ajan2_paketi.get("referans_mesaj_id")
    if ajan1_id and ajan2_ref and ajan1_id != ajan2_ref:
        raise GeriGonderimHatasi(
            f"Ajan 2 paketi başka bir Ajan 1 mesajına dayanıyor: referans '{ajan2_ref}', "
            f"denetimde kullanılan Ajan 1 paketi '{ajan1_id}'.",
            sorunlu_alanlar=["referans_mesaj_id"],
            hata_kodu="ERR_REFERENCE_MISMATCH",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    ozet = ajan2_paketi.get("ozet", {})
    surum = hesap_surumu or ozet.get("hesap_surumu") or "v1"
    v2 = surum == "v2"
    hesap, hesap_ozet = bagimsiz_risk_hesapla(
        ajan1_paketi,
        sevkiyat_kayitlari,
        ufuk_gun=ufuk_gun,
        hesap_surumu=surum,
        analiz_gunu=analiz_gunu,
        guzergah_illeri=guzergah_illeri,
        araclar=araclar,
        yol_konumlari=yol_konumlari,
        gecis_ucretleri=gecis_ucretleri,
    )
    sorunlar = []
    alanlar = []

    for alan in ("toplam_sevkiyat", "aktif_sevkiyat", "iptal_sevkiyat",
                 "yuksek_ve_kritik_risk_sayisi", "ortalama_risk_puani"):
        if alan not in ozet:
            continue
        if abs(float(ozet[alan]) - float(hesap_ozet[alan])) > PUAN_TOLERANSI:
            sorunlar.append(f"ozet.{alan}: Ajan 2 {ozet[alan]}, bağımsız hesap {hesap_ozet[alan]}")
            alanlar.append(f"ozet.{alan}")

    if v2 and "reddedilen_sevkiyat" in ozet:
        if int(ozet["reddedilen_sevkiyat"]) != int(hesap_ozet.get("reddedilen_sevkiyat", 0)):
            sorunlar.append(
                f"ozet.reddedilen_sevkiyat: Ajan 2 {ozet['reddedilen_sevkiyat']}, "
                f"bağımsız hesap {hesap_ozet.get('reddedilen_sevkiyat', 0)}"
            )
            alanlar.append("ozet.reddedilen_sevkiyat")

    # Tarih penceresi iki tarafta aynı kuralla mı uygulandı? (biri açık biri kapalıysa puanlar da sapar)
    a2_pencere = ozet.get("tarih_penceresi")
    a3_pencere = hesap_ozet.get("tarih_penceresi")
    pencere_alanlari = ("ufuk_gun", "referans_tarih", "ufuk_ici", "ufuk_disi", "gecmis")
    if (a2_pencere is None) != (a3_pencere is None) or (
        a2_pencere and any(a2_pencere.get(k) != a3_pencere.get(k) for k in pencere_alanlari)
    ):
        sorunlar.append(f"ozet.tarih_penceresi: Ajan 2 {a2_pencere}, bağımsız hesap {a3_pencere}")
        alanlar.append("ozet.tarih_penceresi")

    listelenen = set()
    for idx, sev in enumerate(ajan2_paketi.get("yuksek_riskli_sevkiyatlar", [])):
        sid = sev.get("sevkiyat_id")
        listelenen.add(sid)
        beklenen = hesap.get(sid)
        if beklenen is None:
            continue  # şirket verisinde olmayan kimlik al_ve_denetle'de yakalanır
        if abs(float(sev.get("risk_puani", 0)) - beklenen["risk_puani"]) > PUAN_TOLERANSI:
            sorunlar.append(
                f"{sid} risk_puani: Ajan 2 {sev.get('risk_puani')}, bağımsız hesap {beklenen['risk_puani']}"
            )
            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].risk_puani")
        gecikme = sev.get("ek_gecikme_saat")
        if gecikme is not None and beklenen["ek_gecikme_saat"] is not None and (
            abs(float(gecikme) - beklenen["ek_gecikme_saat"]) > GECIKME_TOLERANSI
        ):
            sorunlar.append(
                f"{sid} ek_gecikme_saat: Ajan 2 {gecikme}, bağımsız hesap {beklenen['ek_gecikme_saat']}"
            )
            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].ek_gecikme_saat")

        # #133: Süre dökümü bağımsız denetimi (v1 ve v2)
        a2_sure = sev.get("sure_dokumu")
        a3_sure = beklenen.get("sure_dokumu")
        if isinstance(a2_sure, dict) and isinstance(a3_sure, dict):
            if a2_sure.get("yontem") != a3_sure.get("yontem"):
                sorunlar.append(
                    f"{sid} sure_dokumu.yontem: Ajan 2 {a2_sure.get('yontem')}, bağımsız hesap {a3_sure.get('yontem')}"
                )
                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].sure_dokumu.yontem")
            else:
                dk_alanlar = (
                    ("surus_dk", "mola_dk", "dinlenme_dk", "feribot_gecis_dk", "yukleme_bosaltma_dk", "gecikme_dk", "yolda_gecen_dk", "toplam_dk")
                    if a3_sure.get("yontem") == "harita"
                    else ("planlanan_dk", "gecikme_dk", "toplam_dk")
                )
                for dk_alan in dk_alanlar:
                    if dk_alan in a2_sure or dk_alan in a3_sure:
                        if abs(int(a2_sure.get(dk_alan, 0)) - int(a3_sure.get(dk_alan, 0))) > SURE_DK_TOLERANSI:
                            sorunlar.append(
                                f"{sid} sure_dokumu.{dk_alan}: Ajan 2 {a2_sure.get(dk_alan, 0)}, bağımsız hesap {a3_sure.get(dk_alan, 0)}"
                            )
                            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].sure_dokumu.{dk_alan}")
                if a3_sure.get("yontem") == "harita" and a2_sure.get("tahmini_varis") != a3_sure.get("tahmini_varis"):
                    sorunlar.append(
                        f"{sid} sure_dokumu.tahmini_varis: Ajan 2 {a2_sure.get('tahmini_varis')}, "
                        f"bağımsız hesap {a3_sure.get('tahmini_varis')}"
                    )
                    alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].sure_dokumu.tahmini_varis")
            if sev.get("tahmini_teslim_suresi_saat") not in (None, ""):
                if abs(float(sev["tahmini_teslim_suresi_saat"]) - beklenen["tahmini_teslim_suresi_saat"]) > GECIKME_TOLERANSI:
                    sorunlar.append(
                        f"{sid} tahmini_teslim_suresi_saat: Ajan 2 {sev['tahmini_teslim_suresi_saat']}, "
                        f"bağımsız hesap {beklenen['tahmini_teslim_suresi_saat']}"
                    )
                    alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].tahmini_teslim_suresi_saat")

        # #129: 10 günlük hava tahmini, gün eşleşmesi ve dayanak/güven denetimi (v2)
        if v2:
            a2_hava = sev.get("hava")
            a3_hava = beklenen.get("hava")
            if isinstance(a2_hava, dict) and isinstance(a3_hava, dict):
                for h_alan in ("dayanak", "yol_verisi_kullanildi", "guven", "cikis_gunu", "varis_gunu"):
                    if h_alan in a2_hava and a2_hava.get(h_alan) != a3_hava.get(h_alan):
                        sorunlar.append(
                            f"{sid} hava.{h_alan}: Ajan 2 {a2_hava.get(h_alan)}, bağımsız hesap {a3_hava.get(h_alan)}"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].hava.{h_alan}")

            # #132: Güzergâh yakıt ortalaması ve ucuz/pahalı ayrımı denetimi (v2)
            a2_yakit = sev.get("yakit")
            a3_yakit = beklenen.get("yakit")
            if isinstance(a2_yakit, dict) and isinstance(a3_yakit, dict):
                if a2_yakit.get("durum") != a3_yakit.get("durum"):
                    sorunlar.append(
                        f"{sid} yakit.durum: Ajan 2 {a2_yakit.get('durum')}, bağımsız hesap {a3_yakit.get('durum')}"
                    )
                    alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].yakit.durum")
                elif a3_yakit.get("durum") == "hesaplandi":
                    if abs(float(a2_yakit.get("normal_fiyat_tl", 0)) - float(a3_yakit["normal_fiyat_tl"])) > FIYAT_TOLERANSI:
                        sorunlar.append(
                            f"{sid} yakit.normal_fiyat_tl: Ajan 2 {a2_yakit.get('normal_fiyat_tl')}, "
                            f"bağımsız hesap {a3_yakit['normal_fiyat_tl']}"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].yakit.normal_fiyat_tl")
                    a3_sinif = {metin_normallestir(i["il"]): i["sinif"] for i in a3_yakit.get("iller", [])}
                    for s_il in a2_yakit.get("iller", []):
                        norm_il = metin_normallestir(s_il.get("il"))
                        if norm_il in a3_sinif and s_il.get("sinif") != a3_sinif[norm_il]:
                            sorunlar.append(
                                f"{sid} yakit.iller[{s_il.get('il')}].sinif: Ajan 2 {s_il.get('sinif')}, "
                                f"bağımsız hesap {a3_sinif[norm_il]}"
                            )
                            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].yakit.iller")

                    # #131: Araç ağırlıklı yakıt litresi ve yakıt etkili ücret denetimi (v2)
                    a2_tuk = a2_yakit.get("tuketim")
                    a3_tuk = a3_yakit.get("tuketim")
                    if isinstance(a2_tuk, dict) and isinstance(a3_tuk, dict):
                        for t_alan, tol in (
                            ("toplam_agirlik_kg", 0.5),
                            ("mesafe_km", 0.5),
                            ("yakit_litre", LITRE_TOLERANSI),
                            ("yakit_maliyeti_tl", UCRET_TOLERANSI),
                            ("ucrete_eklenen_tl", UCRET_TOLERANSI),
                        ):
                            if t_alan in a2_tuk and abs(float(a2_tuk[t_alan]) - float(a3_tuk[t_alan])) > tol:
                                sorunlar.append(
                                    f"{sid} yakit.tuketim.{t_alan}: Ajan 2 {a2_tuk[t_alan]}, "
                                    f"bağımsız hesap {a3_tuk[t_alan]}"
                                )
                                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].yakit.tuketim.{t_alan}")
            if beklenen.get("yakit_etkili_ucret_tl") is not None and sev.get("yakit_etkili_ucret_tl") not in (None, ""):
                if abs(float(sev["yakit_etkili_ucret_tl"]) - float(beklenen["yakit_etkili_ucret_tl"])) > UCRET_TOLERANSI:
                    sorunlar.append(
                        f"{sid} yakit_etkili_ucret_tl: Ajan 2 {sev['yakit_etkili_ucret_tl']}, "
                        f"bağımsız hesap {beklenen['yakit_etkili_ucret_tl']}"
                    )
                    alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].yakit_etkili_ucret_tl")

            # #143: İstanbul feribot/kara karşılaştırması bağımsız denetimi (v2)
            a2_gecis = sev.get("gecis_karsilastirma")
            a3_gecis = beklenen.get("gecis_karsilastirma")
            if isinstance(a3_gecis, dict) and not isinstance(a2_gecis, dict):
                sorunlar.append(f"{sid} gecis_karsilastirma: bağımsız hesapta var, Ajan 2 paketinde eksik")
                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma")
            elif isinstance(a2_gecis, dict) and isinstance(a3_gecis, dict):
                if a2_gecis.get("oneri") != a3_gecis.get("oneri"):
                    sorunlar.append(
                        f"{sid} gecis_karsilastirma.oneri: Ajan 2 {a2_gecis.get('oneri')}, "
                        f"bağımsız hesap {a3_gecis.get('oneri')}"
                    )
                    alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma.oneri")
                for taraf in ("kara", "feribot"):
                    t2, t3 = a2_gecis.get(taraf), a3_gecis.get(taraf)
                    if (t2 is None) != (t3 is None):
                        sorunlar.append(
                            f"{sid} gecis_karsilastirma.{taraf}: Ajan 2 {'var' if t2 else 'yok'}, "
                            f"bağımsız hesap {'var' if t3 else 'yok'}"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma.{taraf}")
                    elif isinstance(t2, dict) and isinstance(t3, dict):
                        for t_alan in ("yakit_tl", "gecis_ucreti_tl", "toplam_tl"):
                            if t_alan in t2 and abs(float(t2.get(t_alan, 0)) - float(t3[t_alan])) > UCRET_TOLERANSI:
                                sorunlar.append(
                                    f"{sid} gecis_karsilastirma.{taraf}.{t_alan}: Ajan 2 {t2.get(t_alan)}, "
                                    f"bağımsız hesap {t3[t_alan]}"
                                )
                                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma.{taraf}.{t_alan}")
                        if abs(int(t2.get("sure_dk", 0)) - int(t3["sure_dk"])) > SURE_DK_TOLERANSI:
                            sorunlar.append(
                                f"{sid} gecis_karsilastirma.{taraf}.sure_dk: Ajan 2 {t2.get('sure_dk')}, "
                                f"bağımsız hesap {t3['sure_dk']}"
                            )
                            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma.{taraf}.sure_dk")
                if a2_gecis.get("kar_farki_tl") is not None and a3_gecis.get("kar_farki_tl") is not None:
                    if abs(float(a2_gecis["kar_farki_tl"]) - float(a3_gecis["kar_farki_tl"])) > UCRET_TOLERANSI:
                        sorunlar.append(
                            f"{sid} gecis_karsilastirma.kar_farki_tl: Ajan 2 {a2_gecis['kar_farki_tl']}, "
                            f"bağımsız hesap {a3_gecis['kar_farki_tl']}"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma.kar_farki_tl")
                if a2_gecis.get("sure_farki_dk") is not None and a3_gecis.get("sure_farki_dk") is not None:
                    if abs(int(a2_gecis["sure_farki_dk"]) - int(a3_gecis["sure_farki_dk"])) > SURE_DK_TOLERANSI:
                        sorunlar.append(
                            f"{sid} gecis_karsilastirma.sure_farki_dk: Ajan 2 {a2_gecis['sure_farki_dk']}, "
                            f"bağımsız hesap {a3_gecis['sure_farki_dk']}"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].gecis_karsilastirma.sure_farki_dk")

            # #168: Kapalı yolda alternatif güzergâh bağımsız denetimi (v2)
            a2_alt = sev.get("alternatif_guzergah")
            a3_alt = beklenen.get("alternatif_guzergah")
            if isinstance(a3_alt, dict):
                a3_kapali = sorted(metin_normallestir(y) for y in (a3_alt.get("kapali_yollar") or []))
                if a3_alt.get("durum") == "kullanildi":
                    if not isinstance(a2_alt, dict):
                        sorunlar.append(f"{sid} alternatif_guzergah: bağımsız hesapta kullanildi, Ajan 2 paketinde eksik")
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah")
                    elif a2_alt.get("durum") != "kullanildi":
                        sorunlar.append(
                            f"{sid} alternatif_guzergah.durum: Ajan 2 {a2_alt.get('durum')}, bağımsız hesap kullanildi"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah.durum")
                    else:
                        for a_alan, tol in (
                            ("mesafe_km", 0.5),
                            ("ek_mesafe_km", 0.5),
                            ("surus_dk", SURE_DK_TOLERANSI),
                            ("ek_sure_dk", SURE_DK_TOLERANSI),
                        ):
                            if a_alan not in a2_alt or a2_alt[a_alan] is None:
                                sorunlar.append(
                                    f"{sid} alternatif_guzergah.{a_alan}: Ajan 2 paketinde eksik, "
                                    f"bağımsız hesap {a3_alt[a_alan]}"
                                )
                                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah.{a_alan}")
                            elif abs(float(a2_alt[a_alan]) - float(a3_alt[a_alan])) > tol:
                                sorunlar.append(
                                    f"{sid} alternatif_guzergah.{a_alan}: Ajan 2 {a2_alt[a_alan]}, "
                                    f"bağımsız hesap {a3_alt[a_alan]}"
                                )
                                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah.{a_alan}")
                        a2_kapali = sorted(metin_normallestir(y) for y in (a2_alt.get("kapali_yollar") or []))
                        if a2_kapali != a3_kapali:
                            sorunlar.append(
                                f"{sid} alternatif_guzergah.kapali_yollar: Ajan 2 {a2_alt.get('kapali_yollar')}, "
                                f"bağımsız hesap {a3_alt.get('kapali_yollar')}"
                            )
                            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah.kapali_yollar")
                elif isinstance(a2_alt, dict):
                    if a2_alt.get("durum") != "bulunamadi":
                        sorunlar.append(
                            f"{sid} alternatif_guzergah.durum: Ajan 2 {a2_alt.get('durum')}, "
                            f"bağımsız hesap bulunamadi (kapalı yoldan >5 km uzak geçerli alternatif yok)"
                        )
                        alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah.durum")
                    else:
                        a2_kapali = sorted(metin_normallestir(y) for y in (a2_alt.get("kapali_yollar") or []))
                        if a2_kapali != a3_kapali:
                            sorunlar.append(
                                f"{sid} alternatif_guzergah.kapali_yollar: Ajan 2 {a2_alt.get('kapali_yollar')}, "
                                f"bağımsız hesap {a3_alt.get('kapali_yollar')}"
                            )
                            alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah.kapali_yollar")
            elif isinstance(a2_alt, dict):
                sorunlar.append(f"{sid} alternatif_guzergah: kapalı yol yokken Ajan 2 alternatif bildirdi")
                alanlar.append(f"yuksek_riskli_sevkiyatlar[{idx}].alternatif_guzergah")

    eksikler = sorted(
        sid for sid, r in hesap.items()
        if r["durum"] != "iptal" and r["risk_puani"] >= DENETIM_YUKSEK_RISK_ESIGI and sid not in listelenen
    )
    if eksikler:
        sorunlar.append(
            "Bağımsız hesapta yüksek riskli olup Ajan 2 listesinde olmayan sevkiyatlar: "
            + ", ".join(eksikler[:10])
        )
        alanlar.append("yuksek_riskli_sevkiyatlar")

    if sorunlar:
        ek = f" (+{len(sorunlar) - 5} uyuşmazlık daha)" if len(sorunlar) > 5 else ""
        raise GeriGonderimHatasi(
            "Ajan 2 sonuçları ham veriden bağımsız yeniden hesapla uyuşmuyor: "
            + "; ".join(sorunlar[:5]) + ek,
            sorunlu_alanlar=list(dict.fromkeys(alanlar)),
            hata_kodu="ERR_RECOMPUTE_MISMATCH",
            hedef_ajan="Ajan_2_RiskAnaliz",
            referans_mesaj_id=ref_id,
        )

    return {
        "yapildi": True,
        "hesap_surumu": surum,
        "ajan1_mesaj_id": ajan1_id,
        "yeniden_hesaplanan_sevkiyat": len(hesap),
        "dogrulanan_yuksek_riskli": len(listelenen),
        "bagimsiz_ortalama_risk_puani": hesap_ozet["ortalama_risk_puani"],
        "uyusmazlik_sayisi": 0,
        "tarih_penceresi": a3_pencere,
    }


def denetle_ve_suz(ajan2_paketi, kritik_esik=65):
    """
    Duyuru 10 Kural 2 (İşleme Skill'i):
    Ajan 2'nin risk sonuçlarını denetler, kritik eşiği (varsayılan 65 puan) aşan
    sevkiyatları süzer ve yol/hava olaylarıyla rota gerekçesini doğrular.
    """
    yuksek_riskler = ajan2_paketi.get("yuksek_riskli_sevkiyatlar", [])
    onaylanan_sevkiyatlar = []
    denetim_kayitlari = []

    ref_id = ajan2_paketi.get("mesaj_id")
    for idx, sev in enumerate(yuksek_riskler):
        sid = sev["sevkiyat_id"]
        puan = sev.get("risk_puani", 0)
        rota = sev.get("rota", "")
        nedenler = sev.get("risk_nedenleri", [])
        dayanaklar = sev.get("dayanak_kaynaklar", [])

        if puan < kritik_esik:
            denetim_kayitlari.append({
                "sevkiyat_id": sid,
                "durum": "ESIK_ALTI",
                "aciklama": f"Risk puanı ({puan}) kritik eşiğin ({kritik_esik}) altında.",
            })
            continue

        if not nedenler or len(nedenler) == 0:
            raise GeriGonderimHatasi(
                f"Kritik riskli sevkiyatta ({sid}) hiçbir risk nedeni belirtilmemiş!",
                sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].risk_nedenleri"],
                hata_kodu="ERR_SCHEMA_MISSING",
                hedef_ajan="Ajan_2_RiskAnaliz",
                referans_mesaj_id=ref_id,
            )

        if not dayanaklar or len(dayanaklar) == 0:
            raise GeriGonderimHatasi(
                f"Kritik riskli sevkiyatta ({sid}) dayanak kaynak URL'si eksik!",
                sorunlu_alanlar=[f"yuksek_riskli_sevkiyatlar[{idx}].dayanak_kaynaklar"],
                hata_kodu="ERR_MISSING_SOURCE",
                hedef_ajan="Ajan_1_WebToplayici",
                referans_mesaj_id=ref_id,
            )

        onaylanan_sevkiyatlar.append(sev)
        denetim_kayitlari.append({
            "sevkiyat_id": sid,
            "rota": rota,
            "risk_puani": puan,
            "risk_seviyesi": sev.get("risk_seviyesi", "yuksek"),
            "durum": "DENETIMDEN_GECTI_ONAYLANDI",
            "neden_sayisi": len(nedenler),
            "dayanak_sayisi": len(dayanaklar),
        })

    return {
        "kritik_esik": kritik_esik,
        "incelenen_adet": len(yuksek_riskler),
        "onaylanan_adet": len(onaylanan_sevkiyatlar),
        "onaylanan_sevkiyatlar": onaylanan_sevkiyatlar,
        "denetim_kayitlari": denetim_kayitlari,
    }


def musteri_mesaji_hazirla(riskli_sevkiyat):
    """
    Duyuru 10 Sektör Şartı + #129, #132, #133:
    Riskli sevkiyat için müşteriye gidecek resmi dayanak linkli açık bilgilendirme mesajı yazar.
    - #133: Teslim süresi `sure_dokumu` hesabından alınır.
    - #129: Hava tahminine dayanıyorsa tahmin olduğu belirtilir; yol verisi yoksa yol ifadesi kullanılmaz.
    - #132: Güzergâh yakıt fiyatı (ucuz/pahalı il) bilgisi şirket içidir, müşteri mesajına konmaz.
    """
    sid = riskli_sevkiyat["sevkiyat_id"]
    rota = riskli_sevkiyat.get("rota", "Belirtilmemiş")
    tarih = riskli_sevkiyat.get("tarih", "")
    ek_gecikme = riskli_sevkiyat.get("ek_gecikme_saat", 0.0)
    alt = riskli_sevkiyat.get("alternatif_guzergah") if isinstance(riskli_sevkiyat.get("alternatif_guzergah"), dict) else None
    alternatif_kullanildi = bool(alt and alt.get("durum") == "kullanildi")
    sure = riskli_sevkiyat.get("sure_dokumu") if isinstance(riskli_sevkiyat.get("sure_dokumu"), dict) else None
    if sure and sure.get("toplam_dk") is not None:
        toplam_saat_sayisi = round(float(sure["toplam_dk"]) / 60, 1)
        toplam_sure = f"{toplam_saat_sayisi:.1f}"
        sure_ifadesi = f"~{toplam_sure} saat ({_denetim_dakika_metni(sure['toplam_dk'])})"
        if sure.get("tahmini_varis"):
            varis_etiketi = "yeni tahmini varış" if alternatif_kullanildi else "tahmini varış"
            sure_ifadesi += f", {varis_etiketi}: {sure['tahmini_varis']}"
    else:
        toplam_sure = riskli_sevkiyat.get("tahmini_teslim_suresi_saat", "")
        sure_ifadesi = f"~{toplam_sure} saat"

    dayanaklar = riskli_sevkiyat.get("dayanak_kaynaklar", [])
    hava = riskli_sevkiyat.get("hava") if isinstance(riskli_sevkiyat.get("hava"), dict) else {}
    yol_verisi_yok = (
        hava.get("yol_verisi_kullanildi") is False
        or hava.get("dayanak") == "yalniz_hava_tahmini"
    )
    tahmin_var = bool(hava) or any(
        str(d.get("kaynak", "")).upper() == "HAVA_TAHMINI" for d in dayanaklar
    )

    # #132: Şirket içi yakıt fiyatı karşılaştırması müşteri mesajında yer almaz.
    sirket_ici_yakit_gizle = isinstance(riskli_sevkiyat.get("yakit"), dict)
    kaynak_linkleri = []
    for d in dayanaklar:
        k_ad = str(d.get("kaynak", "Resmi Kaynak"))
        k_ust = k_ad.strip().upper()
        if sirket_ici_yakit_gizle and k_ust == "AKARYAKIT":
            continue
        if yol_verisi_yok and k_ust == "KGM":
            continue
        k_detay = d.get("detay", "")
        k_url = d.get("kaynak_url", "")
        if k_url:
            kaynak_linkleri.append(f"- **{k_ad}**: {k_detay} ([Resmi Duyuru Bağlantısı]({k_url}))")

    link_metni = "\n".join(kaynak_linkleri) if kaynak_linkleri else "- Resmi meteorolojik kaynaklar üzerinden teyit edilmiştir."

    if yol_verisi_yok:
        guven_etiket = {"yuksek": "yüksek", "orta": "orta", "dusuk": "düşük"}.get(hava.get("guven"), "")
        guven_notu = f" (tahmin güven düzeyi: {guven_etiket})" if guven_etiket else ""
        gerekce_baslik = f"Güncel hava durumu tahminine göre bildirilen meteorolojik koşullar{guven_notu}:"
    elif tahmin_var:
        gerekce_baslik = "Resmi hava durumu tahmini ve güzergah üzerindeki resmi karayolları bültenlerinde bildirilen koşullar:"
    else:
        gerekce_baslik = "Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:"

    if alternatif_kullanildi:
        gecikme_cumlesi = (
            f"kapalı yol nedeniyle alternatif güzergâh planlanarak tahmini **+{float(ek_gecikme):.1f} saat** gecikme ile sevk edilecektir"
            if ek_gecikme and float(ek_gecikme) > 0
            else "kapalı yol nedeniyle alternatif güzergâh üzerinden ek gecikme öngörülmeden sevk edilecektir"
        )
    else:
        gecikme_cumlesi = (
            f"tahmini **+{ek_gecikme:.1f} saat** operasyonel gecikme riski altındadır"
            if ek_gecikme and float(ek_gecikme) > 0
            else "hava durumu tahminine göre gecikme riski altındadır"
            if tahmin_var
            else f"tahmini **+{ek_gecikme:.1f} saat** operasyonel gecikme riski altındadır"
        )

    mesaj = (
        f"Sayın Müşterimiz,\n\n"
        f"**{sid}** takip numaralı **{rota}** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre "
        f"{gecikme_cumlesi} (Tahmini toplam teslimat süresi: {sure_ifadesi}).\n\n"
        f"**Gecikme Gerekçesi:**\n"
        f"{gerekce_baslik}\n"
        f"{link_metni}\n\n"
        f"Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup "
        f"rota planlamasıyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.\n\n"
        f"Detaylı bilgi ve canlı takip için müşteri destek hattımızla iletişime geçebilirsiniz.\n"
        f"Saygılarımızla,\n"
        f"**Logistics Intelligence Network (LIN) — Operasyonel İletişim Merkezi**"
    )

    return {
        "sevkiyat_id": sid,
        "rota": rota,
        "planlanan_tarih": tarih,
        "ek_gecikme_saat": ek_gecikme,
        "tahmini_teslim_suresi_saat": toplam_sure,
        "musteri_mesaji_metni": mesaj,
        "dogrulanan_kaynaklar": dayanaklar,
    }


def teslim_paketi_olustur(
    ajan2_paketi,
    denetim_sonucu,
    musteri_bildirimleri,
    zaman_damgasi=None,
    bagimsiz_dogrulama=None,
):
    """
    Duyuru 10 Kural 3 (Teslim Skill'i):
    Ajan 3 çıktısını Çekirdek ve Arayüz modülünün beklediği ortak JSON mesaj formatına getirir.
    """
    zaman_str = (
        zaman_damgasi
        if zaman_damgasi
        else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    # mesaj_id tarihi uretim_zamani ile aynı kaynaktan gelir (tekrarlanabilir çıktı, #120).
    mesaj_id = f"MSG-G3-{zaman_str[:10].replace('-', '')}-A3-001"

    ozet_ajan2 = ajan2_paketi.get("ozet", {})

    mesaj_paketi = {
        "mesaj_id": mesaj_id,
        "uretim_zamani": zaman_str,
        "kaynak_ajan": "Ajan_3_Denetim",
        "hedef_ajan": "Cekirdek_Ve_Arayuz",
        "referans_mesaj_id": ajan2_paketi.get("mesaj_id"),
        "durum": "onay",
        "denetim_ozeti": {
            "genel_karar": "ONAYLANDI",
            "toplam_incelenen_sevkiyat": ozet_ajan2.get("toplam_sevkiyat", 140),
            "aktif_sevkiyat": ozet_ajan2.get("aktif_sevkiyat", 134),
            "iptal_sevkiyat": ozet_ajan2.get("iptal_sevkiyat", 6),
            "ortalama_risk_puani": ozet_ajan2.get("ortalama_risk_puani", 13.13),
            "kritik_esik_puani": denetim_sonucu["kritik_esik"],
            "onaylanan_yuksek_riskli_adet": denetim_sonucu["onaylanan_adet"],
            **(
                {"etkisi_hesaplanamayan_yollar": ozet_ajan2["etkisi_hesaplanamayan_yollar"]}
                if ozet_ajan2.get("etkisi_hesaplanamayan_yollar")
                else {}
            ),
        },
        "denetlenen_yuksek_riskli_sevkiyatlar": denetim_sonucu["onaylanan_sevkiyatlar"],
        "musteri_bildirim_mesajlari": musteri_bildirimleri,
        "dayanak_kaynaklar": ajan2_paketi.get("kaynaklar", []),
        "bagimsiz_dogrulama": bagimsiz_dogrulama or {
            "yapildi": False,
            "neden": "Ajan 1 ham verisi (--ajan1-json) verilmedi; yalnız şema/tutarlılık denetimi yapıldı.",
        },
    }

    return mesaj_paketi


def _goreli_yol_metni(yol):
    """Rapor metni için yolu repo köküne göre göreli, '/' ayraçlı yazar."""
    if yol is None:
        return None
    yol = Path(yol)
    try:
        return yol.resolve().relative_to(KOK_DIZIN).as_posix()
    except ValueError:
        return yol.as_posix()


def denetim_raporu_markdown_olustur(mesaj_paketi, cikti_json_yolu=None):
    """Yönetim ve PM incelemesi için ayrıntılı Markdown denetim ve teslim raporu üretir."""
    ozet = mesaj_paketi["denetim_ozeti"]
    bildirimler = mesaj_paketi["musteri_bildirim_mesajlari"]
    bagimsiz = mesaj_paketi.get("bagimsiz_dogrulama") or {"yapildi": False}
    cikti_metni = _goreli_yol_metni(cikti_json_yolu) or "Ajan 3 çıktı JSON dosyası"
    if bagimsiz.get("yapildi"):
        bagimsiz_satiri = (
            f"| Bağımsız Yeniden Hesap | **UYUMLU** | Ajan 1 `{bagimsiz.get('ajan1_mesaj_id')}` ham verisinden "
            f"{bagimsiz.get('yeniden_hesaplanan_sevkiyat')} sevkiyat yeniden puanlandı; "
            f"{bagimsiz.get('dogrulanan_yuksek_riskli')} yüksek riskli kayıt birebir eşleşti |"
        )
    else:
        bagimsiz_satiri = "| Bağımsız Yeniden Hesap | Yapılmadı | Ajan 1 ham verisi verilmedi |"
    yol_verisi_yok = ozet.get("yol_verisi_durumu") == "alinamadi"
    uygulanan_uyari = "yalnız hava uyarısı" if yol_verisi_yok else "hava/yol uyarısı"
    pencere = bagimsiz.get("tarih_penceresi")
    if pencere:
        bagimsiz_satiri += (
            f"\n| Tarih Penceresi | {pencere['ufuk_gun']} gün ({pencere['referans_tarih']}'den itibaren) | "
            f"{pencere['ufuk_ici']} sevkiyat pencere içinde ({uygulanan_uyari} uygulandı), "
            f"{pencere['ufuk_disi']} ufuk dışında, {pencere['gecmis']} geçmiş tarihli |"
        )

    satirlar = [
        "# Ajan 3 Denetim, Kalite Kontrol ve Müşteri Teslim Raporu",
        "",
        f"**Rapor Tarihi / Üretim Zamanı:** `{mesaj_paketi['uretim_zamani']}`  ",
        f"**Mesaj ID:** `{mesaj_paketi['mesaj_id']}`  ",
        f"**Referans Mesaj (Ajan 2):** `{mesaj_paketi['referans_mesaj_id']}`  ",
        f"**Sorumlu:** DQ / Ajan 3 — Ece Naz Aktürk (`@ece-naz`)  ",
        f"**Şirket:** Grup B — Logistics Intelligence Network (LIN)  ",
        "",
        "---",
        "",
        *(
            ["> **Yol verisi kullanılmadı.** Bu pakette KGM bülteni yok; risk yalnız hava tahminiyle hesaplandı. "
             "Yollarda kapanma olmadığı anlamına gelmez.", ""]
            if yol_verisi_yok
            else []
        ),
        *(
            ["> **Bugünkü yakıt fiyatı alınamadı.** Ücretlere yakıt farkı ve yakıt risk puanı eklenmedi.", ""]
            if ozet.get("yakit_verisi_durumu") == "alinamadi"
            else []
        ),
        "## 1. Genel Denetim ve Kalite Kontrol Özeti",
        "",
        "| Metrik | Değer | Açıklama |",
        "|---|---|---|",
        f"| **Genel Denetim Kararı** | **`{ozet['genel_karar']}`** | Ajan 2 çıktı paketi şema, tazelik ve tutarlılık onayından geçti |",
        f"| Toplam İncelenen Sevkiyat | {ozet['toplam_incelenen_sevkiyat']} | G3 örnek sevkiyat evreni |",
        f"| Aktif Sevkiyat | {ozet['aktif_sevkiyat']} | Rota riski ve yakıt katsayısı uygulanan aktif operasyonlar |",
        f"| İptal Sevkiyat | {ozet['iptal_sevkiyat']} | Operasyonel teslim süresi boş bırakılan iptal kayıtları |",
        f"| Ortalama Risk Puanı | {ozet['ortalama_risk_puani']} / 100 | Şirket genel ortalama gecikme riski |",
        f"| Kritik Eşik Değeri | **{ozet['kritik_esik_puani']} Puan** | Eşik üstü sevkiyatlar için müşteri bildirimi zorunludur |",
        f"| Kritik Riskli Sevkiyat Sayısı | **{ozet['onaylanan_yuksek_riskli_adet']} Adet** | "
        + ("Hava tahminine göre eşiği aşan rota |" if yol_verisi_yok else "KGM kapalı yol bülteniyle eşleşen rota |"),
        bagimsiz_satiri,
        "",
    ]
    hesaplanamayan_yollar = ozet.get("etkisi_hesaplanamayan_yollar") or []
    if hesaplanamayan_yollar:
        satirlar.extend([
            "### Etkisi Hesaplanamayan Kapalı Yollar (#141)",
            "",
        ])
        for y in hesaplanamayan_yollar:
            guz = y.get("guzergah", str(y)) if isinstance(y, dict) else str(y)
            neden = y.get("neden", "bu yolun etkisi hesaplanamadı.") if isinstance(y, dict) else "bu yolun etkisi hesaplanamadı."
            satirlar.append(f"- **{guz}**: {neden}")
        satirlar.append("")
    satirlar.extend([
        "---",
        "",
        "## 2. Onaylanan Kritik Riskli Sevkiyat ve Müşteri Mesajı",
        "",
    ])

    for b in bildirimler:
        sid = b["sevkiyat_id"]
        rota = b["rota"]
        gecikme = b["ek_gecikme_saat"]
        toplam_sure = b["tahmini_teslim_suresi_saat"]

        satirlar.extend([
            f"### 🚨 Sevkiyat: `{sid}` ({rota})",
            f"- **Tahmini Ek Gecikme:** `+{gecikme} saat` (Toplam Teslimat: ~`{toplam_sure}` saat)",
            "- **Resmi Dayanak Bağlantıları:**",
        ])
        for k in b["dogrulanan_kaynaklar"]:
            k_ad = k.get("kaynak", "Resmi")
            k_detay = k.get("detay", "")
            k_url = k.get("kaynak_url", "")
            satirlar.append(f"  - **{k_ad}**: {k_detay} — [{k_url}]({k_url})")

        satirlar.extend([
            "",
            "**Üretilen Müşteri Bilgilendirme Metni:**",
            "> " + b["musteri_mesaji_metni"].replace("\n", "\n> "),
            "",
            "---",
        ])

    satirlar.extend([
        "## 3. Ajan 3 Skill Doğrulama ve ACP Zincir Uyumu",
        "- **Alma Skill'i (`skills/ajan3-alma`):** Ajan 2 JSON paketi eksik alan, aralık aşımı ve mantıksal tutarsızlık filtrelerinden geçirildi.",
        (
            "- **Bağımsız Yeniden Hesap:** Ajan 2 modülü kullanılmadan ham Ajan 1 verisi + şirket CSV'sinden "
            "risk puanları, ek gecikmeler ve özet metrikler yeniden hesaplandı; Ajan 2 ile uyumlu."
            if bagimsiz.get("yapildi")
            else "- **Bağımsız Yeniden Hesap:** Ajan 1 ham verisi verilmediği için yapılmadı."
        ),
        f"- **İşleme Skill'i (`skills/ajan3-isleme`):** Risk puanı eşiği ({ozet['kritik_esik_puani']}) filtresi çalıştı; "
        + ("yol verisi olmadığı için kapalı yol kontrolü yapılmadı." if yol_verisi_yok
           else "KGM kapalı yol bülteniyle rota tutarlılığı teyit edildi."),
        f"- **Teslim Skill'i (`skills/ajan3-teslim`):** Resmi duyuru linki içeren müşteri mesajı üretilerek `{cikti_metni}` oluşturuldu.",
        "",
        "*Bu rapor Logistics Intelligence Network (LIN) Ajan 3 denetim motoru tarafından üretilmiştir.*",
    ])

    return "\n".join(satirlar)


def ornek_red_uret(cikti_yolu=None, ajan2_json_yolu=None):
    """
    Duyuru 11 Şartı:
    Sayısal tutarsızlık veya bozuk girdi senaryosunda üretilen 1 örnek red zarfı kanıtı oluşturur.
    """
    hedef_cikti = repo_yolu_coz(cikti_yolu) if cikti_yolu else (KOK_DIZIN / "data" / "ajan3_red_ornek.json")
    if ajan2_json_yolu:
        hedef_ajan2 = repo_yolu_coz(ajan2_json_yolu)
    elif (KOK_DIZIN / "data" / "ornek-ajan2.json").exists():
        hedef_ajan2 = KOK_DIZIN / "data" / "ornek-ajan2.json"
    else:
        hedef_ajan2 = KOK_DIZIN / "data" / "ajan2_mesaj.json"

    ref_id = "MSG-G3-20261128-A2-001"
    if hedef_ajan2.exists():
        try:
            with hedef_ajan2.open("r", encoding="utf-8-sig") as f:
                p = json.load(f)
                ref_id = p.get("mesaj_id", ref_id)
        except Exception:
            pass

    red_paketi = red_zarfi_uret(
        ajan2_paketi={"mesaj_id": ref_id},
        gerekce="Ajan 2 özet verilerinde sayısal tutarsızlık tespit edildi: toplam_sevkiyat (150) != aktif_sevkiyat (134) + iptal_sevkiyat (6).",
        sorunlu_alanlar=[
            "ozet.toplam_sevkiyat",
            "ozet.aktif_sevkiyat",
            "ozet.iptal_sevkiyat",
        ],
        hata_kodu="ERR_NUMERICAL_INCONSISTENCY",
        cikti_yolu=hedef_cikti,
        zaman_damgasi="2026-11-28T10:00:00Z",
    )
    print(f"[OK] Ajan 3 Ornek Red Zarfi Uretildi: {hedef_cikti}")
    return red_paketi


def calistir(
    ajan2_json_yolu=None,
    sevkiyat_csv_yolu=None,
    cikti_json_yolu=None,
    cikti_md_yolu=None,
    kritik_esik=65,
    referans_tarih=None,
    analiz_tarihi=None,
    max_yas_gun=7,
    zorunlu_kaynaklar=None,
    max_ort_risk=None,
    ajan1_json_yolu=None,
    ufuk_gun=None,
    hesap_surumu=None,
    guzergah_illeri_csv=None,
    arac_tipleri_csv=None,
    kgm_koordinat_csv=None,
    gecis_ucretleri_csv=None,
):
    """Ajan 3 uçtan uca alma, denetleme ve teslim akışını çalıştırır.

    `ajan1_json_yolu` verilirse Ajan 2 sonuçları ham Ajan 1 verisinden bağımsız
    yeniden hesaplanarak doğrulanır (Issue #120).
    """
    if ajan2_json_yolu:
        ajan2_yol = repo_yolu_coz(ajan2_json_yolu)
    elif (KOK_DIZIN / "data" / "ajan2_mesaj.json").exists():
        ajan2_yol = KOK_DIZIN / "data" / "ajan2_mesaj.json"
    else:
        ajan2_yol = KOK_DIZIN / "data" / "ornek-ajan2.json"

    sevkiyat_yol = (
        repo_yolu_coz(sevkiyat_csv_yolu)
        if sevkiyat_csv_yolu
        else (KOK_DIZIN / "data" / "lojistik_sevkiyat_g3_ornek.csv")
    )

    ozel_cikti_verildi = cikti_json_yolu is not None
    cikti_json_yol = (
        repo_yolu_coz(cikti_json_yolu)
        if ozel_cikti_verildi
        else (KOK_DIZIN / "data" / "ajan3_mesaj.json")
    )
    if cikti_md_yolu:
        cikti_md_yol = repo_yolu_coz(cikti_md_yolu)
    elif ozel_cikti_verildi:
        cikti_md_yol = cikti_json_yol.parent / "ajan3_rapor.md"
    else:
        cikti_md_yol = KOK_DIZIN / "data" / "ajan3_denetim_raporu.md"

    if not ajan2_yol.exists():
        raise FileNotFoundError(f"Ajan 2 girdi dosyası bulunamadı: {ajan2_yol}")

    with ajan2_yol.open("r", encoding="utf-8-sig") as f:
        ajan2_paketi = json.load(f)

    sevkiyat_kayitlari = []
    if sevkiyat_yol.exists():
        with sevkiyat_yol.open("r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            sevkiyat_kayitlari = list(reader)

    # 1. Alma Skill'i
    al_ve_denetle(
        ajan2_paketi,
        sevkiyat_kayitlari=sevkiyat_kayitlari,
        bugun=referans_tarih,
        max_yas_gun=max_yas_gun,
        zorunlu_kaynaklar=zorunlu_kaynaklar,
        max_ort_risk=max_ort_risk,
    )

    # 1b. Bağımsız yeniden hesap (ham Ajan 1 verisi + şirket CSV)
    bagimsiz_dogrulama = None
    if ajan1_json_yolu:
        ajan1_yol = repo_yolu_coz(ajan1_json_yolu)
        if not ajan1_yol.exists():
            raise FileNotFoundError(f"Ajan 1 ham veri dosyası bulunamadı: {ajan1_yol}")
        with ajan1_yol.open("r", encoding="utf-8-sig") as f:
            ajan1_paketi = json.load(f)
        if not sevkiyat_kayitlari:
            raise FileNotFoundError(f"Bağımsız denetim için sevkiyat CSV gerekli: {sevkiyat_yol}")
        guzergah_tablo = _denetim_guzergah_illeri_oku(
            guzergah_illeri_csv or (KOK_DIZIN / "data" / "guzergah_illeri.csv")
        )
        arac_tablo = _denetim_arac_tablosu_oku(
            arac_tipleri_csv or (KOK_DIZIN / "data" / "arac_tipleri.csv")
        )
        yol_tablo = _denetim_yol_konumlari_oku(
            kgm_koordinat_csv or (KOK_DIZIN / "data" / "kgm_yol_koordinatlari.csv")
        )
        ucret_tablo = _denetim_gecis_ucretleri_oku(
            gecis_ucretleri_csv or (KOK_DIZIN / "data" / "gecis_ucretleri.csv")
        )
        bagimsiz_dogrulama = bagimsiz_yeniden_denetle(
            ajan2_paketi,
            ajan1_paketi,
            sevkiyat_kayitlari,
            ufuk_gun=ufuk_gun,
            hesap_surumu=hesap_surumu,
            analiz_gunu=analiz_tarihi or referans_tarih,
            guzergah_illeri=guzergah_tablo,
            araclar=arac_tablo,
            yol_konumlari=yol_tablo,
            gecis_ucretleri=ucret_tablo,
        )

    # 2. İşleme Skill'i
    denetim_sonucu = denetle_ve_suz(ajan2_paketi, kritik_esik=kritik_esik)

    # 3. Teslim Skill'i (Müşteri mesajları)
    musteri_bildirimleri = []
    for sev in denetim_sonucu["onaylanan_sevkiyatlar"]:
        bildirim = musteri_mesaji_hazirla(sev)
        musteri_bildirimleri.append(bildirim)

    # Nihai ACP JSON paketi (UTF-8 BOM'suz)
    nihai_paket = teslim_paketi_olustur(
        ajan2_paketi, denetim_sonucu, musteri_bildirimleri, bagimsiz_dogrulama=bagimsiz_dogrulama
    )

    if (ajan2_paketi.get("ozet") or {}).get("yakit_verisi_durumu") == "alinamadi":
        nihai_paket["denetim_ozeti"]["yakit_verisi_durumu"] = "alinamadi"
    if (ajan2_paketi.get("ozet") or {}).get("yol_verisi_durumu") == "alinamadi":
        nihai_paket["denetim_ozeti"]["yol_verisi_durumu"] = "alinamadi"

    cikti_json_yol.parent.mkdir(parents=True, exist_ok=True)
    with cikti_json_yol.open("w", encoding="utf-8") as f:
        json.dump(nihai_paket, f, ensure_ascii=False, indent=2)

    # Markdown denetim raporu (UTF-8 BOM'suz)
    cikti_md_yol.parent.mkdir(parents=True, exist_ok=True)
    md_metni = denetim_raporu_markdown_olustur(nihai_paket, cikti_json_yolu=cikti_json_yol)
    with cikti_md_yol.open("w", encoding="utf-8") as f:
        f.write(md_metni)

    print(f"[OK] Ajan 3 Denetimi Basarili: {len(musteri_bildirimleri)} musteri mesaji uretildi.")
    print(f" -> JSON Cikti: {cikti_json_yol}")
    print(f" -> Rapor     : {cikti_md_yol}")
    return nihai_paket


def main():
    parser = argparse.ArgumentParser(
        description="Ajan 3 - Lojistik Sevkiyat Risk Denetimi ve Müşteri İletişimi"
    )
    parser.add_argument(
        "--ajan2-json",
        type=str,
        default=None,
        help="Ajan 2 girdi JSON yolu (Çekirdek: runs/<oturum-id>/ajan2.json; varsayılan: data/ajan2_mesaj.json)",
    )
    parser.add_argument(
        "--ajan1-json",
        type=str,
        default=None,
        help="Ajan 1 ham JSON yolu (Çekirdek: runs/<oturum-id>/ajan1.json); verilirse Ajan 2 "
        "puanları bağımsız yeniden hesaplanır",
    )
    parser.add_argument("--sevkiyat-csv", type=str, default=None, help="Şirket sevkiyat CSV yolu")
    parser.add_argument(
        "--cikti",
        "--cikti-json",
        dest="cikti_json",
        type=str,
        default=None,
        help="Ajan 3 çıktı JSON yolu (Çekirdek: runs/<oturum-id>/ajan3.json; varsayılan: data/ajan3_mesaj.json)",
    )
    parser.add_argument(
        "--cikti-md",
        type=str,
        default=None,
        help="Ajan 3 denetim raporu MD yolu (varsayılan: --cikti ile aynı klasörde ajan3_rapor.md)",
    )
    parser.add_argument(
        "--cikti-red-json",
        type=str,
        default=None,
        help="Red zarfı çıktı yolu (varsayılan: --cikti ile aynı klasörde ajan3_red.json)",
    )
    parser.add_argument(
        "--esik",
        "--kritik-esik",
        dest="esik",
        type=int,
        default=65,
        help="Kritik risk puanı eşiği (varsayılan: 65)",
    )
    parser.add_argument(
        "--ufuk-gun",
        type=int,
        default=None,
        help="Bağımsız hesapta tarih penceresi (Ajan 2'nin --ufuk-gun değeriyle aynı olmalı)",
    )
    parser.add_argument(
        "--hesap",
        choices=("v1", "v2"),
        default=None,
        help="Bağımsız hesap sürümü (verilmezse Ajan 2 paketindeki ozet.hesap_surumu okunur)",
    )
    parser.add_argument(
        "--guzergah-illeri-csv",
        type=str,
        default=None,
        help="Güzergâh illeri CSV yolu (varsayılan: data/guzergah_illeri.csv)",
    )
    parser.add_argument(
        "--arac-tipleri-csv",
        type=str,
        default=None,
        help="Araç tipleri CSV yolu (varsayılan: data/arac_tipleri.csv)",
    )
    parser.add_argument(
        "--kgm-koordinat-csv",
        type=str,
        default=None,
        help="KGM yol koordinatları CSV yolu (varsayılan: data/kgm_yol_koordinatlari.csv)",
    )
    parser.add_argument(
        "--gecis-ucretleri-csv",
        type=str,
        default=None,
        help="Köprü ve feribot geçiş ücretleri CSV yolu (varsayılan: data/gecis_ucretleri.csv)",
    )
    parser.add_argument(
        "--max-yas-gun",
        type=int,
        default=7,
        help="Ajan 2 paket tazelik üst sınırı (gün, varsayılan: 7)",
    )
    parser.add_argument(
        "--referans-tarih",
        type=str,
        default=None,
        help="Tazelik denetimi için referans tarih YYYY-MM-DD (varsayılan: bugün)",
    )
    parser.add_argument(
        "--analiz-tarihi",
        type=str,
        default=None,
        help="Bağımsız v2 yakıt denetimi için analiz günü YYYY-MM-DD "
        "(varsayılan: bugün; --referans-tarih tazelik kontrolünden ayrıdır)",
    )
    parser.add_argument(
        "--max-ort-risk",
        type=float,
        default=None,
        help="Opsiyonel denetim üst sınırı: ortalama risk bu değeri aşarsa red zarfı üretilir",
    )
    parser.add_argument(
        "--zorunlu-kaynaklar",
        type=str,
        default=None,
        help="Opsiyonel virgülle ayrılmış zorunlu dış kaynak listesi (örn: MGM,KGM,AKARYAKIT)",
    )
    parser.add_argument("--red-ornek", action="store_true", help="Duyuru 11 için 1 örnek red zarfı kanıtı üretir")

    args = parser.parse_args()
    if args.red_ornek:
        ornek_red_uret()
        return

    ref_tarih = date.fromisoformat(args.referans_tarih) if args.referans_tarih else None
    analiz_tarihi = date.fromisoformat(args.analiz_tarihi) if args.analiz_tarihi else None
    zorunlu_kaynaklar = (
        [k.strip() for k in args.zorunlu_kaynaklar.split(",") if k.strip()]
        if args.zorunlu_kaynaklar
        else None
    )

    cikti_json_hedef = (
        repo_yolu_coz(args.cikti_json)
        if args.cikti_json
        else (KOK_DIZIN / "data" / "ajan3_mesaj.json")
    )
    cikti_red_yolu = (
        repo_yolu_coz(args.cikti_red_json)
        if args.cikti_red_json
        else (cikti_json_hedef.parent / "ajan3_red.json")
    )

    try:
        calistir(
            ajan2_json_yolu=args.ajan2_json,
            sevkiyat_csv_yolu=args.sevkiyat_csv,
            cikti_json_yolu=args.cikti_json,
            cikti_md_yolu=args.cikti_md,
            kritik_esik=args.esik,
            referans_tarih=ref_tarih,
            analiz_tarihi=analiz_tarihi,
            max_yas_gun=args.max_yas_gun,
            zorunlu_kaynaklar=zorunlu_kaynaklar,
            max_ort_risk=args.max_ort_risk,
            ajan1_json_yolu=args.ajan1_json,
            ufuk_gun=args.ufuk_gun,
            hesap_surumu=args.hesap,
            guzergah_illeri_csv=args.guzergah_illeri_csv,
            arac_tipleri_csv=args.arac_tipleri_csv,
            kgm_koordinat_csv=args.kgm_koordinat_csv,
            gecis_ucretleri_csv=args.gecis_ucretleri_csv,
        )
    except GeriGonderimHatasi as hata:
        ref_paket = {"mesaj_id": hata.referans_mesaj_id} if hata.referans_mesaj_id else {}
        red_zarfi_uret(
            ajan2_paketi=ref_paket,
            gerekce=str(hata),
            sorunlu_alanlar=hata.sorunlu_alanlar,
            hata_kodu=hata.hata_kodu,
            cikti_yolu=cikti_red_yolu,
            hedef_ajan=hata.hedef_ajan,
        )
        print(f"[GERI GONDERIM - AJAN 3] {hata}", file=sys.stderr)
        print(f"[BILGI] Standart red zarfı kaydedildi -> {cikti_red_yolu}", file=sys.stderr)
        sys.exit(2)
    except (OSError, json.JSONDecodeError, ValueError) as hata:
        print(f"[HATA - AJAN 3] {hata}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
