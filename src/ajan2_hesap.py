"""
Logistics Intelligence Network (LIN) - Ajan 2 açıklanabilir hesaplar
Sorumlu: Aykut Çakıcı (@Aykuutt)

Süre (#133), yakıt (#131, #132), hava tahmini (#129), kapalı yol (#141) ve feribot/kara
karşılaştırması (#143) hesapları. Her fonksiyon yalnız
sonucu değil, sonucun hangi parçalardan oluştuğunu da döndürür. Dosya erişimi yalnız
`*_oku` fonksiyonlarındadır; hesaplar saf fonksiyondur. `src/ajan2_risk.py` kullanır.
"""

import csv
import math
import re
from datetime import datetime, timedelta
from pathlib import Path

# --- Süre (#133) -------------------------------------------------------------------
# Karayolları Trafik Yönetmeliği md. 98: 4,5 saat sürüşten sonra 45 dk mola; 24 saatte
# en fazla 9 saat sürüş; yol bitmediyse 11 saat dinlenme. Araçta tek şoför varsayılır.
KESINTISIZ_SURUS_DK = 270
MOLA_DK = 45
GUNLUK_SURUS_DK = 540
DINLENME_DK = 660
# Varsayımlar (ölçüm değil): şirket verisinde yükleme süresi ve kalkış saati yok.
YUKLEME_BOSALTMA_DK = 240
KALKIS_SAATI = 8

# --- Yakıt (#132) ------------------------------------------------------------------
UCUZ_PAHALI_ESIK_YUZDE = 0.5
YAKIT_RISK_PUANI = 5

# --- Hava tahmini (#129) -----------------------------------------------------------
# (alt sınır, puan) en ağırdan hafife. Puanlar MGM renk puanlarıyla aynı ölçektedir
# (25 sarı / 50 turuncu / 75 kırmızı). Eşikler ekip varsayımıdır; bkz. SKILL.md.
HAVA_ESIKLERI = {
    "kar": ("kar_cm", "cm", ((15, 75), (5, 50), (1, 25))),
    "yagis": ("yagis_mm", "mm", ((76, 75), (51, 50), (21, 25))),
    "ruzgar": ("ruzgar_hamle_kmh", "km/s", ((89, 75), (75, 50), (62, 25))),
}
BUZLANMA_PUANI = 25  # en düşük sıcaklık <= 0 °C ve o gün en az 1 mm yağış ya da 1 cm kar
DON_PUANI = 10  # yağışsız don
HAVA_UFUK_GUN = 11  # bugün + sonraki 10 gün
KGM_GECERLI_GUN = 1  # günlük bülten yalnız yayımlandığı gün için geçerli sayılır

# --- Kapalı yol (#141) -------------------------------------------------------------
YOL_YAKINLIK_KM = 5.0  # yolun noktası rota çizgisine bu kadar yakınsa sefer o yolu kullanıyor

# --- Feribot mu kara mı (#143) ------------------------------------------------------
FERIBOT_SEHRI = "istanbul"
FERIBOT_GECIS_DK = 34  # Eskihisar-Topçular geçişi, kayıtta `gecis_dk` yoksa; iskelede bekleme bilinmediği için eklenmez
OSMANGAZI_KOPRUSU = (40.7560, 29.5161)  # OpenStreetMap way 618599081
KOPRU_YAKINLIK_KM = 1.5  # köprüden geçen rotalar < 0,3 km, geçmeyenler > 3 km uzakta
KOPRU_GECISLERI = ("osmangazi_koprusu", "altinova_cikisi")
FERIBOT_GECISLERI = ("eskihisar_topcular",)
GECIS_ADLARI = {
    "osmangazi_koprusu": "Osmangazi Köprüsü",
    "altinova_cikisi": "Altınova çıkışı",
    "eskihisar_topcular": "Eskihisar-Topçular",
}

ARAC_SUTUNLARI = (
    "arac_tipi", "bos_agirlik_kg", "kapasite_kg", "bos_tuketim_l100km", "dolu_tuketim_l100km",
)


def dakika_metni(dakika):
    """476 -> '7 sa 56 dk'."""
    dakika = int(round(dakika))
    return f"{dakika // 60} sa {dakika % 60:02d} dk"


def sayi_metni(deger, hane=2):
    """1234.5 -> '1234,50' (Türkçe ondalık)."""
    return f"{deger:.{hane}f}".replace(".", ",")


# ------------------------------------------------------------------------------- süre
def mola_ve_dinlenme(surus_dk):
    """Sürüş süresine göre yasal mola ve günlük dinlenme dakikalarını döndürür."""
    kalan = int(round(surus_dk))
    bugun = mola = dinlenme = 0
    while kalan > KESINTISIZ_SURUS_DK:
        kalan -= KESINTISIZ_SURUS_DK
        bugun += KESINTISIZ_SURUS_DK
        if bugun >= GUNLUK_SURUS_DK:
            dinlenme += DINLENME_DK  # günlük dinlenme aynı zamanda moladır
            bugun = 0
        else:
            mola += MOLA_DK
    return mola, dinlenme


def yolda_gecen_dk(surus_dk):
    """Sürüş + zorunlu mola + günlük dinlenme (#168: iki güzergâh bu toplamla karşılaştırılır)."""
    return int(round(float(surus_dk))) + sum(mola_ve_dinlenme(surus_dk))


def guzergah_bul(guzergahlar, cikis, varis, normallestir):
    """Ajan 1'in güzergâh kayıtlarından rotayı bulur. Dönüş: (kayıt, ters_yon_mu)."""
    aranan = (normallestir(cikis), normallestir(varis))
    ters = None
    for g in guzergahlar or []:
        uclar = (normallestir(g["cikis"]), normallestir(g["varis"]))
        if uclar == aranan:
            return g, False
        if uclar == aranan[::-1]:
            ters = g
    return ters, ters is not None


def sure_dokumu(tarih, guzergah, gecikme_saat, planlanan_saat, ters_yon=False, zaten_gecikmeli=False):
    """
    Teslim süresini parçalarına ayırır: sürüş + mola + dinlenme + yükleme + gecikme.
    Güzergâh kaydı yoksa sürüş süresi uydurulmaz; şirketin planladığı süre kullanılır ve
    bu açıkça yazılır.
    """
    gecikme_dk = int(round(gecikme_saat * 60))
    if guzergah is None:
        planlanan_dk = int(round(planlanan_saat * 60))
        return {
            "yontem": "planlanan_sure",
            "planlanan_dk": planlanan_dk,
            "gecikme_dk": gecikme_dk,
            "toplam_dk": planlanan_dk + gecikme_dk,
            "aciklama": (
                f"Toplam {dakika_metni(planlanan_dk + gecikme_dk)} = şirketin planladığı süre "
                f"{dakika_metni(planlanan_dk)} + hava/yol gecikmesi {dakika_metni(gecikme_dk)}. "
                "Bu sevkiyat için harita verisi olmadığından sürüş, mola ve dinlenme ayrılamadı."
            ),
        }

    surus = int(round(float(guzergah["surus_dk"])))
    mola, dinlenme = mola_ve_dinlenme(surus)
    gecis = int(guzergah.get("feribot_gecis_dk") or 0)  # yalnız feribot önerildiyse (#143)
    toplam = surus + mola + dinlenme + gecis + YUKLEME_BOSALTMA_DK + gecikme_dk
    baslangic = datetime.fromisoformat(tarih[:10]) + timedelta(hours=KALKIS_SAATI)
    parcalar = [f"sürüş {dakika_metni(surus)} ({sayi_metni(float(guzergah['mesafe_km']), 0)} km)"]
    if mola:
        parcalar.append(f"zorunlu mola {dakika_metni(mola)}")
    if dinlenme:
        parcalar.append(f"günlük dinlenme {dakika_metni(dinlenme)}")
    if gecis:
        parcalar.append(f"feribot geçişi {dakika_metni(gecis)} (bekleme hariç)")
    parcalar.append(f"yükleme ve boşaltma {dakika_metni(YUKLEME_BOSALTMA_DK)} (varsayım)")
    if gecikme_dk:
        parcalar.append(f"hava/yol gecikmesi {dakika_metni(gecikme_dk)}")
    aciklama = f"Toplam {dakika_metni(toplam)} = " + " + ".join(parcalar) + "."
    if zaten_gecikmeli:
        aciklama += (
            " Sevkiyat şirket kaydında zaten gecikmeli; bu gecikmenin süresi ve nedeni kayıtta "
            "ayrı yazmadığından toplama eklenmedi."
        )
    return {
        "yontem": "harita",
        "mesafe_km": float(guzergah["mesafe_km"]),
        "surus_dk": surus,
        "mola_dk": mola,
        "dinlenme_dk": dinlenme,
        "yukleme_bosaltma_dk": YUKLEME_BOSALTMA_DK,
        "gecikme_dk": gecikme_dk,
        **({"feribot_gecis_dk": gecis} if gecis else {}),
        "yolda_gecen_dk": surus + mola + dinlenme + gecis,
        "toplam_dk": toplam,
        "varsayilan_baslangic": baslangic.isoformat(timespec="minutes"),
        "tahmini_varis": (baslangic + timedelta(minutes=toplam)).isoformat(timespec="minutes"),
        "ters_yon_kullanildi": ters_yon,
        "kaynak_url": guzergah["kaynak_url"],
        "erisim_tarihi": guzergah["erisim_tarihi"],
        "aciklama": aciklama,
    }


# ------------------------------------------------------------------------------ yakıt
def _csv_oku(yol):
    yol = Path(yol)
    if not yol.exists():
        return []
    with yol.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def guzergah_illeri_oku(yol, normallestir):
    """data/guzergah_illeri.csv (cikis,varis,iller; iller ';' ile ayrılır) -> {(cikis, varis): [il]}."""
    tablo = {}
    for r in _csv_oku(yol):
        iller = [i.strip() for i in r["iller"].split(";") if i.strip()]
        cikis, varis = normallestir(r["cikis"]), normallestir(r["varis"])
        tablo[(cikis, varis)] = iller
        tablo.setdefault((varis, cikis), iller[::-1])
    return tablo


def arac_tablosu_oku(yol):
    """data/arac_tipleri.csv -> kapasiteye göre küçükten büyüğe araç listesi."""
    araclar = []
    for r in _csv_oku(yol):
        arac = {"arac_tipi": r["arac_tipi"].strip()}
        arac.update({k: float(r[k]) for k in ARAC_SUTUNLARI[1:]})
        if (r.get("aks_sayisi") or "").strip():  # #143; yoksa geçiş ücreti hesaplanamaz
            arac["aks_sayisi"] = int(r["aks_sayisi"])
        if arac["kapasite_kg"] <= 0 or arac["dolu_tuketim_l100km"] < arac["bos_tuketim_l100km"]:
            raise ValueError(f"Araç tablosunda tutarsız değer: {arac}")
        araclar.append(arac)
    return sorted(araclar, key=lambda a: a["kapasite_kg"])


def guzergah_yakit_fiyatlari(iller, fiyatlar, normallestir, esik_yuzde=UCUZ_PAHALI_ESIK_YUZDE):
    """
    Normal fiyat = güzergâhtaki illerin ortalaması. Her il ortalamaya göre ucuz / normal /
    pahalı işaretlenir. Fiyatı bilinmeyen iller ortalamaya girmez ve ayrıca listelenir.
    `fiyatlar`: normalleştirilmiş il -> TL/L.
    """
    bilinen = [(il, float(fiyatlar[normallestir(il)])) for il in iller if normallestir(il) in fiyatlar]
    if not bilinen:
        return None
    normal = sum(f for _, f in bilinen) / len(bilinen)
    satirlar = []
    for il, fiyat in bilinen:
        yuzde = (fiyat - normal) / normal * 100
        sinif = "ucuz" if yuzde <= -esik_yuzde else "pahali" if yuzde >= esik_yuzde else "normal"
        satirlar.append({"il": il, "fiyat_tl": fiyat, "fark_tl": round(fiyat - normal, 2), "sinif": sinif})
    return {
        "normal_fiyat_tl": round(normal, 4),
        "iller": satirlar,
        "en_ucuz": min(satirlar, key=lambda s: s["fiyat_tl"]),
        "en_pahali": max(satirlar, key=lambda s: s["fiyat_tl"]),
        "fiyati_bilinmeyen_iller": [il for il in iller if normallestir(il) not in fiyatlar],
    }


def arac_sec(yuk_kg, araclar, arac_tipi=""):
    """
    Aracı belirler. Tip yazılmışsa o araç, yazılmamışsa yükü taşıyabilen en küçük araç.
    Dönüş: (arac, otomatik_mi, red_nedeni). Yük sığmıyorsa arac None'dır.
    """
    istenen = (arac_tipi or "").strip()
    if istenen:
        arac = next((a for a in araclar if a["arac_tipi"].lower() == istenen.lower()), None)
        if arac is None:
            return None, False, f"Araç tipi tabloda yok: '{istenen}'."
        if yuk_kg > arac["kapasite_kg"]:
            return None, False, (
                f"Yük {yuk_kg:.0f} kg, {arac['arac_tipi']} kapasitesini ({arac['kapasite_kg']:.0f} kg) aşıyor."
            )
        return arac, False, None
    arac = next((a for a in araclar if yuk_kg <= a["kapasite_kg"]), None)
    if arac is None:
        return None, True, (
            f"Yük {yuk_kg:.0f} kg, en büyük aracın kapasitesini ({araclar[-1]['kapasite_kg']:.0f} kg) aşıyor."
        )
    return arac, True, None


def yakit_tuketimi(yuk_kg, mesafe_km, arac, guncel_fiyat, normal_fiyat):
    """Ağırlığa bağlı tüketim, litre, maliyet ve ücrete eklenen fark (#131)."""
    bos, dolu = arac["bos_tuketim_l100km"], arac["dolu_tuketim_l100km"]
    tuketim = bos + (dolu - bos) * yuk_kg / arac["kapasite_kg"]
    litre = mesafe_km / 100 * tuketim
    return {
        "arac_tipi": arac["arac_tipi"],
        "toplam_agirlik_kg": round(arac["bos_agirlik_kg"] + yuk_kg, 1),
        "mesafe_km": mesafe_km,
        "tuketim_l100km": round(tuketim, 2),
        "yakit_litre": round(litre, 2),
        "yakit_maliyeti_tl": round(litre * guncel_fiyat, 2),
        "ucrete_eklenen_tl": round(litre * (guncel_fiyat - normal_fiyat), 2),
        "aciklama": (
            f"{sayi_metni(mesafe_km, 0)} km × {sayi_metni(tuketim, 1)} L/100 km = {sayi_metni(litre, 1)} L; "
            f"{sayi_metni(guncel_fiyat)} TL/L ile {sayi_metni(litre * guncel_fiyat)} TL."
        ),
    }


# ------------------------------------------------------------------------------- hava
def tahmin_puani(tahmin):
    """
    Bir ilin bir günlük tahminini puana çevirir. Kar, yağış, rüzgâr ve don toplanmaz;
    en ağır olan alınır (aynı hava olayı iki kez sayılmasın). Dönüş: (puan, tur, detay).
    """
    adaylar = []
    for tur, (alan, birim, esikler) in HAVA_ESIKLERI.items():
        deger = float(tahmin[alan])
        for sinir, puan in esikler:
            if deger >= sinir:
                adaylar.append((puan, tur, f"{tur} {sayi_metni(deger, 1)} {birim} (eşik {sinir})"))
                break
    sicaklik = float(tahmin["en_dusuk_sicaklik_c"])
    if sicaklik <= 0:
        islak = float(tahmin["yagis_mm"]) >= 1 or float(tahmin["kar_cm"]) >= 1
        ad = "buzlanma" if islak else "don"
        adaylar.append((BUZLANMA_PUANI if islak else DON_PUANI, ad, f"{ad} {sayi_metni(sicaklik, 1)} °C"))
    return max(adaylar, key=lambda a: a[0]) if adaylar else (0, None, None)


def guven_duzeyi(gun_farki):
    """Tahminin kaç gün sonrasına ait olduğuna göre güven: 0-3 yüksek, 4-7 orta, 8-10 düşük."""
    return "yuksek" if gun_farki <= 3 else "orta" if gun_farki <= 7 else "dusuk"


def mgm_uyarisi_gecerli(uyari, gun_farki):
    """MGM haritası yalnız bugün (Gun=1) ve yarın (Gun=2) içindir."""
    tur = str(uyari.get("tur", ""))
    if tur.endswith("_bugun"):
        return gun_farki == 0
    if tur.endswith("_yarin"):
        return gun_farki == 1
    return 0 <= gun_farki <= 1


# ------------------------------------------------------------------- kapalı yol (#141)
def yol_konumlari_oku(yol):
    """
    data/kgm_yol_koordinatlari.csv -> [{"yol", "anahtarlar", "noktalar"}].
    `anahtarlar`: '|' seçenekleri, '+' birlikte geçmesi gereken sözcükleri ayırır.
    `noktalar`: yolun içinden 'enlem boylam' çiftleri, ';' ile ayrılır.
    """
    tablo = []
    for r in _csv_oku(yol):
        noktalar = [tuple(float(x) for x in n.split()) for n in r["noktalar"].split(";")]
        if any(len(n) != 2 for n in noktalar):
            raise ValueError(f"Yol koordinatı okunamadı: {r['yol']}")
        anahtarlar = [frozenset(a.split("+")) for a in r["anahtarlar"].split("|")]
        tablo.append({"yol": r["yol"], "anahtarlar": anahtarlar, "noktalar": noktalar})
    return tablo


def yol_konumu_bul(metin, tablo, normallestir):
    """Bülten metnindeki yolu tabloda arar: önce KGM yol numarası/sözcükler; yoksa None."""
    norm = normallestir(metin)
    sozcukler = set(re.findall(r"[a-z]+", norm)) | set(re.findall(r"\b\d{2,3}-\d{2}\b", norm))
    for kayit in tablo:
        if any(anahtar <= sozcukler for anahtar in kayit["anahtarlar"]):
            return kayit
    return None


def cizgiye_uzaklik_km(nokta, cizgi):
    """Noktanın rota çizgisine (parçalarına, yalnız köşelerine değil) en kısa uzaklığı."""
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


def kapali_yol_etkisi(noktalar, cizgi, esik_km=YOL_YAKINLIK_KM):
    """
    Sefer kapalı yolu kullanıyor mu? Dönüş: (sonuc, en_yakin_km).
    'etkilenir': yolun bütün noktaları rotaya yakın. 'etkilenmez': hiçbiri yakın değil.
    'belirsiz': yalnız bir kısmı yakın; kapalı kesimin rotada olup olmadığı bilinmiyor.
    """
    uzakliklar = [cizgiye_uzaklik_km(n, cizgi) for n in noktalar]
    yakin = [u <= esik_km for u in uzakliklar]
    sonuc = "etkilenir" if all(yakin) else "belirsiz" if any(yakin) else "etkilenmez"
    return sonuc, round(min(uzakliklar), 1)


# ----------------------------------------------------------- feribot mu kara mı (#143)
def gecis_ucretleri_oku(yol):
    """
    data/gecis_ucretleri.csv -> satır listesi. Sütunlar: gecis, arac_sinifi, aks_sayisi,
    ucret_tl, gecerlilik_tarihi, kaynak_url ve isteğe bağlı arac_tipi (aynı aks sayısında
    farklı sınıf varsa, ör. kamyonet).
    """
    satirlar = []
    for r in _csv_oku(yol):
        gecis, ucret = r["gecis"].strip(), float(r["ucret_tl"])
        if gecis not in GECIS_ADLARI or not math.isfinite(ucret) or ucret <= 0:
            raise ValueError(f"Geçiş ücreti tablosunda geçersiz satır: {r}")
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


def gecis_ucreti_bul(ucretler, gecis, arac, gun):
    """Aracın o gün geçerli en yeni tarifesi; araç tipine özel satır genel satırdan önce gelir."""
    adaylar = [
        u for u in ucretler
        if u["gecis"] == gecis and u["aks_sayisi"] == arac.get("aks_sayisi")
        and u["arac_tipi"] in ("", arac["arac_tipi"].lower()) and u["gecerlilik_tarihi"] <= gun
    ]
    return max(adaylar, key=lambda u: (u["arac_tipi"] != "", u["gecerlilik_tarihi"]), default=None)


def feribot_gecis_dk(guzergah):
    """Geçiş süresi Ajan 1 kaydındaki `gecis_dk`, yoksa varsayılan."""
    return int(round(float(guzergah.get("gecis_dk") or FERIBOT_GECIS_DK)))


def kopruden_gecer(cizgi):
    """Rota Osmangazi Köprüsü'nden geçiyor mu? Elle liste yok, rota çizgisine bakılır."""
    return cizgiye_uzaklik_km(OSMANGAZI_KOPRUSU, cizgi) <= KOPRU_YAKINLIK_KM


def _gecis_secenegi(guzergah, feribot, arac, yuk_kg, yakit_fiyati, ucretler, gun):
    """Bir seçeneğin maliyeti. Dönüş: (seçenek veya None, kullanılan ücretler, eksik nedeni)."""
    ad = "Feribot" if feribot else "Kara"
    if guzergah is None:
        return None, [], f"{ad} güzergâhı Ajan 1 paketinde yok"
    if not guzergah.get("rota_cizgisi"):
        return None, [], f"{ad} güzergâhının rota çizgisi yok, köprü geçişi bilinemiyor"
    gecisler = (FERIBOT_GECISLERI if feribot else ()) + (
        KOPRU_GECISLERI if kopruden_gecer(guzergah["rota_cizgisi"]) else ()
    )
    satirlar = []
    for g in gecisler:
        satir = gecis_ucreti_bul(ucretler, g, arac, gun)
        if satir is None:
            return None, [], f"{GECIS_ADLARI[g]} ücreti {arac['arac_tipi']} için tabloda yok"
        satirlar.append(satir)
    mesafe = float(guzergah["mesafe_km"])
    yakit = yakit_tuketimi(yuk_kg, mesafe, arac, yakit_fiyati, yakit_fiyati)
    ucret = round(sum(s["ucret_tl"] for s in satirlar), 2)
    return {
        "mesafe_km": mesafe,
        "yakit_litre": yakit["yakit_litre"],
        "yakit_tl": yakit["yakit_maliyeti_tl"],
        "gecis_ucreti_tl": ucret,
        "gecisler": [GECIS_ADLARI[g] for g in gecisler],
        "toplam_tl": round(yakit["yakit_maliyeti_tl"] + ucret, 2),
        "sure_dk": int(round(float(guzergah["surus_dk"]))) + (feribot_gecis_dk(guzergah) if feribot else 0),
    }, satirlar, None


def _oneri_cumlesi(kar_farki, sure_farki):
    tutar = f"{abs(kar_farki):,.0f}".replace(",", ".")
    dakika = abs(sure_farki)
    if kar_farki > 0:
        if sure_farki > 0:
            return f"Feribot {tutar} TL ucuz, ancak en az {dakika} dakika daha geç."
        return f"Feribot {tutar} TL ucuz ve iskelede bekleme hariç {dakika} dakika daha erken."
    bas = f"Kara {tutar} TL ucuz" if kar_farki else "Maliyetler eşit; bekleme olmadığı için kara önerildi"
    if sure_farki >= 0:
        return f"{bas} ve feribot en az {dakika} dakika daha geç."
    return f"{bas}, ancak feribot iskelede bekleme hariç {dakika} dakika daha erken."


def gecis_karsilastir(kara, feribot, arac, yuk_kg, yakit_fiyati, ucretler, gun):
    """
    Kara ve feribot maliyetini (yakıt + geçiş ücreti) karşılaştırır (#143). Müşteri ücreti iki
    seçenekte aynı olduğundan maliyet farkı kâr farkıdır; mutlak kâr ve saatlik maliyet yazılmaz.
    Bir taraf hesaplanamazsa o taraf None olur, neden `eksik` alanına yazılır, öneri yapılmaz.
    """
    sonuc = {"kara": None, "feribot": None, "kar_farki_tl": None, "sure_farki_dk": None, "oneri": None}
    if arac is None:
        return {**sonuc, "eksik": "Araç tablosu yok, tüketim ve araç sınıfı bilinmiyor"}
    if yakit_fiyati is None:
        return {**sonuc, "eksik": "Çıkış şehrinin bugünkü yakıt fiyatı yok"}
    if not arac.get("aks_sayisi"):
        return {**sonuc, "eksik": f"Araç tablosunda {arac['arac_tipi']} için aks sayısı yok"}
    ortak = (arac, yuk_kg, yakit_fiyati, ucretler, gun)
    sonuc["kara"], kara_ucret, eksik_kara = _gecis_secenegi(kara, False, *ortak)
    sonuc["feribot"], feribot_ucret, eksik_feribot = _gecis_secenegi(feribot, True, *ortak)
    kullanilan = kara_ucret + feribot_ucret
    siniflar = {u["gecis"]: u["arac_sinifi"] for u in kullanilan}
    sonuc["arac_sinifi"] = {
        "kopru": siniflar.get("osmangazi_koprusu"), "feribot": siniflar.get("eskihisar_topcular"),
    }
    sonuc["ucret_tarihi"] = max((u["gecerlilik_tarihi"] for u in kullanilan), default=None)
    if sonuc["ucret_tarihi"]:
        sonuc["ucret_tarihi"] = sonuc["ucret_tarihi"].isoformat()
    sonuc["ucret_kaynaklari"] = list(dict.fromkeys(u["kaynak_url"] for u in kullanilan))
    eksikler = [e for e in (eksik_kara, eksik_feribot) if e]
    if eksikler:
        return {**sonuc, "eksik": "; ".join(eksikler)}
    fark = round(sonuc["kara"]["toplam_tl"] - sonuc["feribot"]["toplam_tl"], 2)
    sure = sonuc["feribot"]["sure_dk"] - sonuc["kara"]["sure_dk"]
    return {
        **sonuc,
        "kar_farki_tl": fark,
        "sure_farki_dk": sure,
        "oneri": "feribot" if fark > 0 else "kara",
        "oneri_aciklamasi": _oneri_cumlesi(fark, sure),
    }
