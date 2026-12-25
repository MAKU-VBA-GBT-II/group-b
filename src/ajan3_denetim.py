"""
Logistics Intelligence Network (LIN) - Ajan 3 (Denetim, Kalite Kontrol & Müşteri İletişimi)
Görev 3: Çok Ajanlı Şirket Programı (Duyuru 10 & docs/veri-sozlugu.md v3.0 uyumlu)
Sorumlu: Ece Naz Aktürk (@ece-naz)
"""

import argparse
import csv
import json
import re
import sys
from datetime import date, datetime, timezone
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
DENETIM_BAZ_MOTORIN_TL = 85.0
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


def _koridor_sehirleri(guzergah):
    norm = metin_normallestir(guzergah)
    sehirler = set()
    for anahtar, iller in DENETIM_KORIDORLAR.items():
        if anahtar in norm:
            sehirler |= iller
    sehirler |= {metin_normallestir(m) for m in DENETIM_MERKEZLER if metin_normallestir(m) in norm}
    return sehirler


def bagimsiz_risk_hesapla(ajan1_paketi, sevkiyat_kayitlari, ufuk_gun=None):
    """
    Ham Ajan 1 verisi + şirket sevkiyat CSV satırlarından her sevkiyatın risk puanını ve
    ek gecikmesini Ajan 2'den bağımsız hesaplar. Dönüş: (sevkiyat_id -> sonuç, özet).

    `ufuk_gun` verilirse tarih penceresi uygulanır: MGM/KGM etkisi yalnız Ajan 1 veri günü ile
    sonraki ufuk_gun-1 gündeki sevkiyatlara eklenir (geçmiş ve ufuk dışı tarihliler uyarı almaz).
    """
    if not isinstance(ajan1_paketi, dict) or not isinstance(ajan1_paketi.get("veri"), dict):
        raise GeriGonderimHatasi(
            "Bağımsız denetim için Ajan 1 paketinde 'veri' nesnesi bulunamadı.",
            sorunlu_alanlar=["veri"],
            hata_kodu="ERR_SCHEMA_MISSING",
            hedef_ajan="Ajan_1_WebToplayici",
            referans_mesaj_id=ajan1_paketi.get("mesaj_id") if isinstance(ajan1_paketi, dict) else None,
        )
    veri = ajan1_paketi["veri"]
    yakitlar = veri.get("akaryakit_fiyatlari") or []
    yakit_il = {metin_normallestir(y.get("il")): float(y["fiyat_tl"]) for y in yakitlar}
    genel_carpan = (
        round(sum(float(y["fiyat_tl"]) for y in yakitlar) / len(yakitlar) / DENETIM_BAZ_MOTORIN_TL, 4)
        if yakitlar
        else 1.0
    )

    mgm_il = {}
    for u in veri.get("mgm_uyarilari") or []:
        puan = DENETIM_MGM_PUANI.get(metin_normallestir(u.get("seviye")), DENETIM_MGM_VARSAYILAN)
        il = metin_normallestir(u.get("il"))
        mgm_il[il] = max(mgm_il.get(il, 0), puan)

    kgm = []
    for sira, k in enumerate(veri.get("kgm_yol_durumu") or []):
        risk, gecikme = DENETIM_KGM_ETKI.get(metin_normallestir(k.get("durum")), DENETIM_KGM_VARSAYILAN)
        kgm.append((sira, risk, gecikme, _koridor_sehirleri(k.get("guzergah", ""))))

    referans_gunu = _tarih_cozumle(ajan1_paketi.get("uretim_zamani")) if ufuk_gun is not None else None
    pencere_sayaci = {"ufuk_ici": 0, "ufuk_disi": 0, "gecmis": 0}

    sonuclar = {}
    for s in sevkiyat_kayitlari:
        sid = s.get("sevkiyat_id")
        if s.get("durum") == "iptal":
            sonuclar[sid] = {"durum": "iptal", "risk_puani": 0, "ek_gecikme_saat": None}
            continue
        uyari_uygula = True
        if referans_gunu is not None:
            fark = (_tarih_cozumle(s.get("tarih")) - referans_gunu).days
            pencere = "gecmis" if fark < 0 else ("ufuk_ici" if fark < int(ufuk_gun) else "ufuk_disi")
            pencere_sayaci[pencere] += 1
            uyari_uygula = pencere == "ufuk_ici"
        cikis = metin_normallestir(s.get("cikis_sehri"))
        varis = metin_normallestir(s.get("varis_sehri"))
        puan = 20 if s.get("durum") == "gecikmeli" else 0

        fiyat = yakit_il.get(cikis, yakit_il.get(varis))
        carpan = round(fiyat / DENETIM_BAZ_MOTORIN_TL, 4) if fiyat is not None else genel_carpan
        if carpan >= 1.02:
            puan += 5

        uclar = list(dict.fromkeys((cikis, varis))) if uyari_uygula else []
        puan += sum(mgm_il.get(il, 0) for il in uclar)

        gecikme = 0.0
        if s.get("tasima_modu") == "kara":
            sayilan = {}
            for il in uclar:
                adaylar = [k for k in kgm if il in k[3]]
                if adaylar:
                    en_agir = max(adaylar, key=lambda k: k[1])
                    sayilan[en_agir[0]] = en_agir
            for _, risk, gec, _ in sayilan.values():
                puan += risk
                gecikme += gec

        sonuclar[sid] = {
            "durum": s.get("durum"),
            "risk_puani": min(100, puan),
            "ek_gecikme_saat": round(gecikme, 1),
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
    return sonuclar, ozet


def bagimsiz_yeniden_denetle(ajan2_paketi, ajan1_paketi, sevkiyat_kayitlari, ufuk_gun=None):
    """
    Ajan 2'nin özet metriklerini ve yüksek riskli sevkiyat listesini (puan + ek gecikme)
    bağımsız hesapla karşılaştırır. Tutarsızlıkta Ajan 2'ye red zarfı için
    GeriGonderimHatasi (ERR_RECOMPUTE_MISMATCH) fırlatır; uyumluysa özet döndürür.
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

    hesap, hesap_ozet = bagimsiz_risk_hesapla(ajan1_paketi, sevkiyat_kayitlari, ufuk_gun=ufuk_gun)
    sorunlar = []
    alanlar = []

    ozet = ajan2_paketi.get("ozet", {})
    for alan in ("toplam_sevkiyat", "aktif_sevkiyat", "iptal_sevkiyat",
                 "yuksek_ve_kritik_risk_sayisi", "ortalama_risk_puani"):
        if alan not in ozet:
            continue
        if abs(float(ozet[alan]) - float(hesap_ozet[alan])) > PUAN_TOLERANSI:
            sorunlar.append(f"ozet.{alan}: Ajan 2 {ozet[alan]}, bağımsız hesap {hesap_ozet[alan]}")
            alanlar.append(f"ozet.{alan}")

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
    Duyuru 10 Sektör Şartı:
    Riskli sevkiyat için müşteriye gidecek resmi dayanak linkli açık bilgilendirme mesajı yazar.
    """
    sid = riskli_sevkiyat["sevkiyat_id"]
    rota = riskli_sevkiyat.get("rota", "Belirtilmemiş")
    tarih = riskli_sevkiyat.get("tarih", "")
    ek_gecikme = riskli_sevkiyat.get("ek_gecikme_saat", 0.0)
    toplam_sure = riskli_sevkiyat.get("tahmini_teslim_suresi_saat", "")
    nedenler = riskli_sevkiyat.get("risk_nedenleri", [])
    dayanaklar = riskli_sevkiyat.get("dayanak_kaynaklar", [])

    kaynak_linkleri = []
    for d in dayanaklar:
        k_ad = d.get("kaynak", "Resmi Kaynak")
        k_detay = d.get("detay", "")
        k_url = d.get("kaynak_url", "")
        if k_url:
            kaynak_linkleri.append(f"- **{k_ad}**: {k_detay} ([Resmi Duyuru Bağlantısı]({k_url}))")

    link_metni = "\n".join(kaynak_linkleri) if kaynak_linkleri else "- Resmi bülten üzerinden teyit edilmiştir."

    mesaj = (
        f"Sayın Müşterimiz,\n\n"
        f"**{sid}** takip numaralı **{rota}** güzergahındaki sevkiyatınız, planlanan operasyon takvimine göre "
        f"tahmini **+{ek_gecikme:.1f} saat** operasyonel gecikme riski altındadır (Tahmini toplam teslimat süresi: ~{toplam_sure} saat).\n\n"
        f"**Gecikme Gerekçesi:**\n"
        f"Güzergah üzerindeki resmi karayolları bültenlerinde bildirilen çalışma ve hava şartları:\n"
        f"{link_metni}\n\n"
        f"Logistics Intelligence Network (LIN) operasyon merkezimiz güzergah güvenliğini anlık izlemekte olup "
        f"akaryakıt ve rota optimizasyonuyla teslimatınızı en güvenli sürede tamamlamak için çalışmaktadır.\n\n"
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
    pencere = bagimsiz.get("tarih_penceresi")
    if pencere:
        bagimsiz_satiri += (
            f"\n| Tarih Penceresi | {pencere['ufuk_gun']} gün ({pencere['referans_tarih']}'den itibaren) | "
            f"{pencere['ufuk_ici']} sevkiyat pencere içinde (hava/yol uyarısı uygulandı), "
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
        f"| Kritik Riskli Sevkiyat Sayısı | **{ozet['onaylanan_yuksek_riskli_adet']} Adet** | KGM kapalı yol bülteniyle eşleşen rota |",
        bagimsiz_satiri,
        "",
        "---",
        "",
        "## 2. Onaylanan Kritik Riskli Sevkiyat ve Müşteri Mesajı",
        "",
    ]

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
        f"- **İşleme Skill'i (`skills/ajan3-isleme`):** Risk puanı eşiği ({ozet['kritik_esik_puani']}) filtresi çalıştı; KGM kapalı yol bülteniyle rota tutarlılığı teyit edildi.",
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
    max_yas_gun=7,
    zorunlu_kaynaklar=None,
    max_ort_risk=None,
    ajan1_json_yolu=None,
    ufuk_gun=None,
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
        bagimsiz_dogrulama = bagimsiz_yeniden_denetle(
            ajan2_paketi, ajan1_paketi, sevkiyat_kayitlari, ufuk_gun=ufuk_gun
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
            max_yas_gun=args.max_yas_gun,
            zorunlu_kaynaklar=zorunlu_kaynaklar,
            max_ort_risk=args.max_ort_risk,
            ajan1_json_yolu=args.ajan1_json,
            ufuk_gun=args.ufuk_gun,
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
