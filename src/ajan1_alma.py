"""
Logistics Intelligence Network (LIN) - Ajan 1 (Web Veri Toplayıcı)
Görev 3 / İnşa Haftası 2 (#86): MGM, KGM ve Petrol Ofisi verilerini Playwright ile
sağlam biçimde toplar, docs/mesaj-bicimi.md (§2) sözleşmesine çevirir ve --red-json
ile gelen red zarflarına göre yalnızca ilgili kaynağı yeniden toplar.
"""

import argparse
import datetime
import json
import os
import re
import sys
import time
from pathlib import Path

try:
    from ajan1_ek import ek_bolumleri_topla
except ImportError:  # testler modülü src.* olarak yüklediğinde
    from src.ajan1_ek import ek_bolumleri_topla

KOK = Path(__file__).resolve().parent.parent
VARSAYILAN_CIKTI = KOK / "data" / "ajan1_gercek_ciktisi.json"
VARSAYILAN_HAM = KOK / "data" / "ajan1_ham.json"
VARSAYILAN_EKRAN = KOK / "data" / "ajan1_mgm_ekran.png"
BEKLEME_SN = 3.0
ZAMAN_ASIMI_MS = 60000
VARSAYILAN_DENEME = 3

MGM_URLS = {
    "bugun": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1",
    "yarin": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2",
}
KGM_URL = "https://www.kgm.gov.tr/Sayfalar/KGM/SiteTr/YolDanisma/GunlukYolDurumuBulteni.aspx"
AKARYAKIT_URL = "https://www.petrolofisi.com.tr/akaryakit-fiyatlari"

HEDEF_AKARYAKIT_ILLERI = {
    "TRABZON": "Trabzon",
    "ANTALYA": "Antalya",
    "ANKARA": "Ankara",
    "ISTANBUL (AVRUPA)": "Istanbul",
    "IZMIR": "Izmir",
    "ADANA": "Adana",
    "BURSA": "Bursa",
    "GAZIANTEP": "Gaziantep",
}

JS_MGM_RENKLER = """() => {
  const sonuc = {};
  document.querySelectorAll('g[data-iladi]').forEach(el => {
    sonuc[el.getAttribute('data-iladi')] = el.style.fill || getComputedStyle(el).fill || '';
  });
  return sonuc;
}"""

JS_KGM_VERI = """() => {
  const temizle = (s) => (s || '').replace(/\\s+/g, ' ').trim();
  const tablo = [];
  document.querySelectorAll('table.table-bordered > tbody > tr').forEach(tr => {
    const td = tr.querySelectorAll(':scope > td');
    if (td.length >= 7) {
      tablo.push({
        sira: temizle(td[0].innerText),
        sube: temizle(td[2].innerText),
        kk_no: temizle(td[3].innerText),
        yol_adi: temizle(td[5].innerText),
        neden: temizle(td[6].innerText),
        guncelleme: td.length >= 12 ? temizle(td[11].innerText) : ''
      });
    }
  });
  const bulten = [];
  document.querySelectorAll('table.table tbody.text-left.pull-left tr').forEach(tr => {
    const noEl = tr.querySelector('th.no');
    const tdEl = tr.querySelector('td');
    if (noEl && tdEl) {
      bulten.push({
        no: temizle(noEl.innerText),
        metin: temizle(tdEl.innerText)
      });
    }
  });
  return { tablo, bulten };
}"""

JS_PETROL_OFISI = """() => {
  const temizle = (s) => (s || '').replace(/\\s+/g, ' ').trim();
  const satirlar = [];
  document.querySelectorAll('table.table-prices tbody tr').forEach(tr => {
    const td = tr.querySelectorAll('td');
    if (td.length >= 3) {
      const sehir = temizle(td[0].innerText);
      const motorinHucre = td[2];
      const withTax = motorinHucre.querySelector('.with-tax');
      satirlar.push({
        sehir,
        fiyat_metin: temizle(withTax ? withTax.innerText : motorinHucre.innerText),
        hucre_metin: temizle(motorinHucre.innerText)
      });
    }
  });
  return satirlar;
}"""


class ToplamaHatasi(RuntimeError):
    """Web toplama veya şema doğrulama hatasında standart red zarfı bilgisini taşır."""

    def __init__(self, gerekce, sorunlu_alanlar=None, hata_kodu="ERR_SCRAPE_FAILED"):
        super().__init__(gerekce)
        self.gerekce = gerekce
        self.sorunlu_alanlar = sorunlu_alanlar or []
        self.hata_kodu = hata_kodu


def repo_yolu_coz(yol_degeri):
    """Göreceli yolları çalışma dizininden bağımsız olarak repo köküne göre çözer."""
    yol = Path(yol_degeri)
    return yol if yol.is_absolute() else (KOK / yol)


def utc_simdi_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def metin_normallestir(metin):
    donusum = str.maketrans("çğıİöşüÇĞÖŞÜ", "cgiiosuCGOSU")
    return str(metin or "").translate(donusum).lower().strip()


def mgm_renk_esle(renk_str):
    """MGM harita dolgu renginden uyarı seviyesini döndürür; yeşil/boş için None döner."""
    parcalar = re.findall(r"\d+", str(renk_str or ""))
    if len(parcalar) < 3:
        return None
    r, g, b = (int(parcalar[0]), int(parcalar[1]), int(parcalar[2]))
    # Yeşil (rgb(29, 206, 125)) uyarı değildir
    if g > r and g > b:
        return None
    # Sarı (ör. rgb(247, 247, 57))
    if r >= 200 and g >= 200 and b < 120:
        return "sari"
    # Turuncu (ör. rgb(255, 165, 0) / rgb(245, 130, 32))
    if r >= 200 and 80 <= g < 200 and b < 100:
        return "turuncu"
    # Kırmızı (ör. rgb(230, 30, 30))
    if r >= 180 and g < 80 and b < 80:
        return "kirmizi"
    return None


def _neden_slug_yap(metin):
    norm = metin_normallestir(metin)
    if "heyelan" in norm:
        return "heyelan"
    if "patlatma" in norm:
        return "yol_yapim_patlatma"
    if "derz" in norm:
        return "kopru_derz_yenileme"
    if "kopru" in norm and "bakim" in norm:
        return "kopru_bakim_onarim"
    if "kopru" in norm:
        return "kopru_yapim_calismasi"
    if "ust yapi" in norm or "ustyapi" in norm:
        return "ust_yapi_onarim"
    if "asfalt" in norm:
        return "asfalt_yenileme"
    if "levha" in norm:
        return "levha_montaj_calismasi"
    # "kar" yalnız bağımsız kelime olarak aranır: An-kar-a, Kar-aman, Kar-s, Kar-abük, kar-ayolu kış uyarısı sayılmaz (#118).
    kar_var = re.search(r"\bkar(?:li|la)?\b|\btipi\b|\bbuzlanma\b", norm) is not None
    if kar_var and re.search(r"\b(?:tir|cekici)", norm):
        return "kar_ve_tipi_tir_ve_cekici"
    if kar_var:
        return "kar_ve_tipi"
    if "yol yapim" in norm or "yapim" in norm:
        return "yol_yapim_calismasi"
    if "bakim" in norm or "onarim" in norm:
        return "bakim_onarim"
    return "yol_calismasi"


def _guzergah_ozetle(metin):
    parca = re.split(r"\s+(?:arasında|istikametinde|yönünde|kesimlerinde|km\.?\s*leri)\b", metin, maxsplit=1, flags=re.IGNORECASE)[0]
    parca = parca.strip(" .,-:;")
    if len(parca) > 95:
        parca = parca[:92].rstrip() + "..."
    return parca or metin[:95]


def kgm_bulten_siniflandir(metin):
    """Yol Durum Bülteni metin maddesini (durum, neden) olarak sınıflandırır; kapsam dışıysa None döner."""
    norm = metin_normallestir(metin)
    # Tam kapanma / yön kapanması önce kontrol edilir
    if any(k in norm for k in ("trafige kapatil", "arac trafigine kapali", "istikameti kapat", "yonu kapat", "trafige kapali")):
        if "serit" in norm and "sag ve emniyet seridi" in norm:
            return "tek_serit", _neden_slug_yap(metin)
        if "tek serit" in norm or "sol seritten" in norm or "seridi trafige kapat" in norm:
            return "tek_serit", _neden_slug_yap(metin)
        return "kapali", _neden_slug_yap(metin)
    if any(k in norm for k in ("tek seritten", "seridi trafige kapat", "serit trafige kapali")):
        return "tek_serit", _neden_slug_yap(metin)
    return None


def petrol_ofisi_fiyat_ayristir(fiyat_metin, hucre_metin=""):
    """Akaryakıt hücre metninden pozitif float TL/LT fiyatını çıkarır."""
    for aday in (fiyat_metin, hucre_metin):
        eslesme = re.search(r"(\d+(?:[.,]\d+)?)", str(aday or ""))
        if eslesme:
            deger = float(eslesme.group(1).replace(",", "."))
            if deger > 0:
                return round(deger, 2)
    return None


def _yeniden_dene(adim_adi, alan, fonksiyon, deneme_sayisi, bekleme_sn):
    son_hata = None
    for deneme in range(1, deneme_sayisi + 1):
        try:
            return fonksiyon()
        except ToplamaHatasi as exc:
            son_hata = exc
        except Exception as exc:
            hata_metni = str(exc)
            kod = "ERR_SCRAPE_TIMEOUT" if "timeout" in hata_metni.lower() else "ERR_SCRAPE_FAILED"
            son_hata = ToplamaHatasi(
                f"{adim_adi} deneme {deneme}/{deneme_sayisi} başarısız: {hata_metni}",
                sorunlu_alanlar=[alan],
                hata_kodu=kod,
            )
        if deneme < deneme_sayisi:
            time.sleep(min(bekleme_sn, 5.0))
    raise son_hata


def _sayfadan_mgm_topla(tarayici, bugun_str, ekran_cikti, bekleme_sn, zaman_asimi_ms, deneme_sayisi):
    mgm_ham = {}
    uyarilar = []
    sayfa = tarayici.new_page(viewport={"width": 1280, "height": 800})
    try:
        for idx, (anahtar, url) in enumerate(MGM_URLS.items()):
            if idx > 0:
                time.sleep(bekleme_sn)

            def _cek():
                sayfa.goto(url, wait_until="networkidle", timeout=zaman_asimi_ms)
                sayfa.wait_for_selector("g[data-iladi]", timeout=zaman_asimi_ms)
                time.sleep(bekleme_sn)
                renkler = sayfa.evaluate(JS_MGM_RENKLER)
                if not isinstance(renkler, dict) or len(renkler) < 70:
                    raise ToplamaHatasi(
                        f"MGM ({anahtar}) il renk haritası eksik/boş döndü ({len(renkler) if isinstance(renkler, dict) else 0} il).",
                        sorunlu_alanlar=["veri.mgm_uyarilari"],
                        hata_kodu="ERR_EMPTY_RESULT",
                    )
                if anahtar == "bugun" and ekran_cikti is not None:
                    ekran_cikti.parent.mkdir(parents=True, exist_ok=True)
                    sayfa.screenshot(path=str(ekran_cikti), full_page=True)
                return renkler

            renkler = _yeniden_dene(f"MGM {anahtar}", "veri.mgm_uyarilari", _cek, deneme_sayisi, bekleme_sn)
            mgm_ham[anahtar] = {"url": url, "erisim_tarihi": bugun_str, "renkler": renkler}
            tur_etiketi = f"renk_{{seviye}}_{anahtar}"
            for il, renk in renkler.items():
                seviye = mgm_renk_esle(renk)
                if seviye:
                    uyarilar.append({
                        "il": il,
                        "seviye": seviye,
                        "tur": tur_etiketi.format(seviye=seviye),
                        "kaynak": "MGM",
                        "kaynak_url": url,
                        "erisim_tarihi": bugun_str,
                    })
    finally:
        sayfa.close()
    return uyarilar, mgm_ham


def _sayfadan_kgm_topla(tarayici, bugun_str, bekleme_sn, zaman_asimi_ms, deneme_sayisi):
    sayfa = tarayici.new_page(viewport={"width": 1280, "height": 800})
    try:
        def _cek():
            sayfa.goto(KGM_URL, wait_until="domcontentloaded", timeout=zaman_asimi_ms)
            sayfa.wait_for_selector("div.panel-body", timeout=zaman_asimi_ms)
            time.sleep(bekleme_sn)
            veri = sayfa.evaluate(JS_KGM_VERI)
            tablo = veri.get("tablo", []) if isinstance(veri, dict) else []
            bulten = veri.get("bulten", []) if isinstance(veri, dict) else []
            if not tablo and not bulten:
                raise ToplamaHatasi(
                    "KGM bülten sayfasından ne kapalı yol tablosu ne bülten maddesi okunabildi.",
                    sorunlu_alanlar=["veri.kgm_yol_durumu"],
                    hata_kodu="ERR_EMPTY_RESULT",
                )
            return veri

        ham_kgm = _yeniden_dene("KGM bülteni", "veri.kgm_yol_durumu", _cek, deneme_sayisi, bekleme_sn)
    finally:
        sayfa.close()

    kayitlar = []
    for satir in ham_kgm.get("tablo", []):
        yol_adi = satir.get("yol_adi", "").strip()
        if not yol_adi:
            continue
        kk_no = satir.get("kk_no", "").strip()
        guzergah = f"{yol_adi} ({kk_no})" if kk_no else yol_adi
        kayitlar.append({
            "guzergah": guzergah,
            "durum": "kapali",
            "neden": _neden_slug_yap(satir.get("neden", "Kar ve Tipi")),
            "kaynak": "KGM",
            "kaynak_url": KGM_URL,
            "erisim_tarihi": bugun_str,
        })

    for madde in ham_kgm.get("bulten", []):
        metin = madde.get("metin", "").strip()
        if not metin:
            continue
        sinif = kgm_bulten_siniflandir(metin)
        if not sinif:
            continue
        durum, neden = sinif
        kayitlar.append({
            "guzergah": _guzergah_ozetle(metin),
            "durum": durum,
            "neden": neden,
            "kaynak": "KGM",
            "kaynak_url": KGM_URL,
            "erisim_tarihi": bugun_str,
        })

    return kayitlar, ham_kgm


def _sayfadan_akaryakit_topla(tarayici, bugun_str, bekleme_sn, zaman_asimi_ms, deneme_sayisi):
    sayfa = tarayici.new_page(viewport={"width": 1280, "height": 800})
    try:
        def _cek():
            sayfa.goto(AKARYAKIT_URL, wait_until="domcontentloaded", timeout=zaman_asimi_ms)
            sayfa.wait_for_selector("table.table-prices tbody tr", timeout=zaman_asimi_ms)
            time.sleep(bekleme_sn)
            satirlar = sayfa.evaluate(JS_PETROL_OFISI)
            if not isinstance(satirlar, list) or len(satirlar) < 8:
                raise ToplamaHatasi(
                    f"Petrol Ofisi tablosu eksik/boş döndü ({len(satirlar) if isinstance(satirlar, list) else 0} satır).",
                    sorunlu_alanlar=["veri.akaryakit_fiyatlari"],
                    hata_kodu="ERR_EMPTY_RESULT",
                )
            return satirlar

        satirlar = _yeniden_dene("Petrol Ofisi", "veri.akaryakit_fiyatlari", _cek, deneme_sayisi, bekleme_sn)
    finally:
        sayfa.close()

    bulunan = {}
    for satir in satirlar:
        ham_sehir = satir.get("sehir", "").strip().upper()
        # İstanbul'da Avrupa yakası fiyatı kullanılır; Anadolu satırı atlanır (#132).
        if ham_sehir and "ANADOLU" not in ham_sehir:
            fiyat = petrol_ofisi_fiyat_ayristir(satir.get("fiyat_metin"), satir.get("hucre_metin"))
            if (fiyat is None or fiyat <= 0) and ham_sehir not in HEDEF_AKARYAKIT_ILLERI:
                continue
            if fiyat is None or fiyat <= 0:
                raise ToplamaHatasi(
                    f"Petrol Ofisi '{ham_sehir}' için geçerli pozitif motorin fiyatı okunamadı.",
                    sorunlu_alanlar=["veri.akaryakit_fiyatlari"],
                    hata_kodu="ERR_EMPTY_RESULT",
                )
            hedef_il = HEDEF_AKARYAKIT_ILLERI.get(ham_sehir) or ham_sehir.split(" (")[0].title()
            bulunan[hedef_il] = {
                "il": hedef_il,
                "urun": "motorin",
                "fiyat_tl": fiyat,
                "birim": "TL/LT",
                "kaynak": "AKARYAKIT",
                "kaynak_url": AKARYAKIT_URL,
                "erisim_tarihi": bugun_str,
            }

    eksikler = [il for il in HEDEF_AKARYAKIT_ILLERI.values() if il not in bulunan]
    if eksikler:
        raise ToplamaHatasi(
            f"Petrol Ofisi tablosunda beklenen merkez iller bulunamadı: {', '.join(eksikler)}",
            sorunlu_alanlar=["veri.akaryakit_fiyatlari"],
            hata_kodu="ERR_EMPTY_RESULT",
        )

    fiyatlar = list(bulunan.values())
    return fiyatlar, satirlar


def canli_kaynaklari_topla(hedef_kaynaklar, bugun_str, ekran_cikti=None, bekleme_sn=BEKLEME_SN, zaman_asimi_ms=ZAMAN_ASIMI_MS, deneme_sayisi=VARSAYILAN_DENEME):
    """Belirtilen web kaynaklarını tek Playwright Chromium oturumunda sırayla toplar."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as hata:
        raise ToplamaHatasi(
            "Playwright kurulu değil. Çözüm: python -m pip install -r requirements.txt",
            hata_kodu="ERR_SCRAPE_FAILED",
        ) from hata

    sonuclar = {}
    ham = {}
    bekleme_sn = max(3.0, float(bekleme_sn))
    with sync_playwright() as p:
        try:
            tarayici = p.chromium.launch(headless=True)
        except Exception as hata:  # Chromium indirilmemişse Playwright "Executable doesn't exist" fırlatır
            raise ToplamaHatasi(
                "Chromium başlatılamadı (kurulu olmayabilir). Çözüm: python -m playwright install chromium"
                f" | ayrıntı: {str(hata).splitlines()[0][:160]}",
                hata_kodu="ERR_SCRAPE_FAILED",
            ) from hata
        try:
            ilk = True
            if "mgm" in hedef_kaynaklar:
                mgm_liste, mgm_ham = _sayfadan_mgm_topla(
                    tarayici, bugun_str, ekran_cikti, bekleme_sn, zaman_asimi_ms, deneme_sayisi
                )
                sonuclar["mgm_uyarilari"] = mgm_liste
                ham["mgm"] = mgm_ham
                ilk = False

            if "kgm" in hedef_kaynaklar:
                if not ilk:
                    time.sleep(bekleme_sn)
                try:
                    kgm_liste, kgm_ham = _sayfadan_kgm_topla(
                        tarayici, bugun_str, bekleme_sn, zaman_asimi_ms, deneme_sayisi
                    )
                    sonuclar["kgm_yol_durumu"] = kgm_liste
                    ham["kgm"] = kgm_ham
                except ToplamaHatasi as hata:
                    print(f"[UYARI - AJAN 1] Yol verisi alınamadı: {hata.gerekce}", file=sys.stderr)
                    sonuclar["kgm_yol_durumu"] = []
                    sonuclar["yol_verisi_durumu"] = "alinamadi"
                ilk = False

            if "akaryakit" in hedef_kaynaklar:
                if not ilk:
                    time.sleep(bekleme_sn)
                try:
                    yakit_liste, yakit_ham = _sayfadan_akaryakit_topla(
                        tarayici, bugun_str, bekleme_sn, zaman_asimi_ms, deneme_sayisi
                    )
                    sonuclar["akaryakit_fiyatlari"] = yakit_liste
                    ham["akaryakit"] = yakit_ham
                except ToplamaHatasi as hata:
                    # Eski fiyat kullanılmaz; paket ve rapor bunu açıkça söyler (#132).
                    print(f"[UYARI - AJAN 1] Bugünkü yakıt fiyatı alınamadı: {hata.gerekce}", file=sys.stderr)
                    sonuclar["akaryakit_fiyatlari"] = []
                    sonuclar["yakit_verisi_durumu"] = "alinamadi"
        finally:
            tarayici.close()
    return sonuclar, ham


def red_zarfi_oku(red_json_yolu):
    """Ajan 2/3 veya Çekirdek'ten gelen standart red zarfını okur ve doğrular."""
    yol = Path(red_json_yolu)
    if not yol.exists():
        raise ValueError(f"Red zarfı dosyası bulunamadı: {yol}")
    with open(yol, "r", encoding="utf-8-sig") as f:
        zarf = json.load(f)
    if not isinstance(zarf, dict) or zarf.get("durum") != "red":
        raise ValueError(f"Geçerli red zarfı değil (durum != 'red'): {yol}")
    if not zarf.get("gerekce"):
        raise ValueError(f"Red zarfında 'gerekce' alanı eksik: {yol}")
    return zarf


def kaynak_sec_redden(red_zarfi):
    """
    Red zarfındaki `hata_kodu`, `sorunlu_alanlar` ve `gerekce` bilgisine bakarak
    hangi kaynakların (mgm, kgm, akaryakit) yeniden toplanacağını belirler.
    """
    kod = str(red_zarfi.get("hata_kodu", "")).upper()
    alanlar = " ".join(str(a) for a in red_zarfi.get("sorunlu_alanlar", []))
    gerekce = str(red_zarfi.get("gerekce", ""))
    birlesik = metin_normallestir(f"{alanlar} {gerekce}")

    secilen = set()
    if "mgm" in birlesik:
        secilen.add("mgm")
    if "kgm" in birlesik:
        secilen.add("kgm")
    if any(k in birlesik for k in ("akaryakit", "motorin", "fiyat_tl", "birim", "tl/lt", "petrol")):
        secilen.add("akaryakit")

    # Bayat veri veya kök zarf hatası tüm kaynakların taze çekilmesini gerektirir
    if kod == "ERR_STALE_DATA" and not secilen:
        return {"mgm", "kgm", "akaryakit"}
    if not secilen:
        return {"mgm", "kgm", "akaryakit"}
    return secilen


def _en_guncel_onceki_paket(aday_yollar):
    for yol in aday_yollar:
        if yol and Path(yol).exists():
            try:
                with open(yol, "r", encoding="utf-8-sig") as f:
                    paket = json.load(f)
                if isinstance(paket, dict) and isinstance(paket.get("veri"), dict):
                    return paket
            except (OSError, ValueError):
                continue
    return None


def _korunan_kayitlar_taze_mi(kayitlar, bugun_tarih, paket_uretim_zamani=None, max_yas_gun=3):
    if not isinstance(kayitlar, list):
        return False
    if paket_uretim_zamani:
        try:
            uretim_tarih = datetime.date.fromisoformat(str(paket_uretim_zamani)[:10])
        except ValueError:
            return False
        if (bugun_tarih - uretim_tarih).days > max_yas_gun:
            return False
    for k in kayitlar:
        if not isinstance(k, dict) or not k.get("kaynak_url") or not k.get("erisim_tarihi"):
            return False
        try:
            erisim = datetime.date.fromisoformat(str(k["erisim_tarihi"])[:10])
        except ValueError:
            return False
        if (bugun_tarih - erisim).days > max_yas_gun:
            return False
    return True


def paketi_dogrula(paket):
    """Oluşturulan Ajan 1 JSON paketinin docs/mesaj-bicimi.md §2 sözleşmesine uyduğunu doğrular."""
    for alan in ("mesaj_id", "uretim_zamani", "kaynak_ajan", "hedef_ajan", "durum", "veri"):
        if not paket.get(alan):
            raise ToplamaHatasi(
                f"Ajan 1 paketinde zorunlu alan eksik: '{alan}'",
                sorunlu_alanlar=[alan],
                hata_kodu="ERR_SCHEMA_MISSING",
            )
    if paket["durum"] != "onay":
        raise ToplamaHatasi("Paket durumu 'onay' olmalıdır.", sorunlu_alanlar=["durum"], hata_kodu="ERR_SCHEMA_MISSING")

    veri = paket["veri"]
    for liste_adi in ("mgm_uyarilari", "kgm_yol_durumu", "akaryakit_fiyatlari"):
        if liste_adi not in veri or not isinstance(veri[liste_adi], list):
            raise ToplamaHatasi(
                f"'veri.{liste_adi}' listesi eksik.",
                sorunlu_alanlar=[f"veri.{liste_adi}"],
                hata_kodu="ERR_SCHEMA_MISSING",
            )

    if not veri["akaryakit_fiyatlari"] and veri.get("yakit_verisi_durumu") != "alinamadi":
        raise ToplamaHatasi(
            "'veri.akaryakit_fiyatlari' boş olamaz.",
            sorunlu_alanlar=["veri.akaryakit_fiyatlari"],
            hata_kodu="ERR_EMPTY_RESULT",
        )

    for idx, y in enumerate(veri["akaryakit_fiyatlari"]):
        if y.get("birim") != "TL/LT":
            raise ToplamaHatasi(
                f"Akaryakıt birim uyumsuzluğu: {y.get('birim')}",
                sorunlu_alanlar=[f"veri.akaryakit_fiyatlari[{idx}].birim"],
                hata_kodu="ERR_UNIT_MISMATCH",
            )
        if not isinstance(y.get("fiyat_tl"), (int, float)) or y["fiyat_tl"] <= 0:
            raise ToplamaHatasi(
                f"Akaryakıt fiyatı pozitif sayı olmalıdır: {y.get('fiyat_tl')}",
                sorunlu_alanlar=[f"veri.akaryakit_fiyatlari[{idx}].fiyat_tl"],
                hata_kodu="ERR_SCHEMA_MISSING",
            )

    for liste_adi in ("mgm_uyarilari", "kgm_yol_durumu", "akaryakit_fiyatlari"):
        for idx, kayit in enumerate(veri[liste_adi]):
            url = str(kayit.get("kaynak_url", ""))
            tarih = str(kayit.get("erisim_tarihi", ""))
            if not kayit.get("kaynak") or not (url.startswith("https://") or url.startswith("http://")) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", tarih):
                raise ToplamaHatasi(
                    f"veri.{liste_adi}[{idx}] içinde kaynak/kaynak_url/erisim_tarihi eksik veya geçersiz.",
                    sorunlu_alanlar=[f"veri.{liste_adi}[{idx}]"],
                    hata_kodu="ERR_SCHEMA_MISSING",
                )


def sozlesme_paketi_olustur(veri_bolumleri, bugun_str=None, uretim_zamani=None, mesaj_sira=1):
    """Toplanan verilerden docs/mesaj-bicimi.md §2 biçiminde Ajan 1 onay paketi üretir."""
    zaman = uretim_zamani or utc_simdi_iso()
    tarih_kisa = (bugun_str or zaman[:10]).replace("-", "")
    paket = {
        "mesaj_id": f"MSG-G3-{tarih_kisa}-A1-{mesaj_sira:03d}",
        "uretim_zamani": zaman,
        "kaynak_ajan": "Ajan_1_WebToplayici",
        "hedef_ajan": "Ajan_2_RiskAnaliz",
        "durum": "onay",
        "veri": {
            "mgm_uyarilari": veri_bolumleri.get("mgm_uyarilari", []),
            "kgm_yol_durumu": veri_bolumleri.get("kgm_yol_durumu", []),
            "akaryakit_fiyatlari": veri_bolumleri.get("akaryakit_fiyatlari", []),
        },
    }
    for durum_alani in ("yol_verisi_durumu", "yakit_verisi_durumu"):
        if veri_bolumleri.get(durum_alani):
            paket["veri"][durum_alani] = veri_bolumleri[durum_alani]
    paketi_dogrula(paket)
    return paket


def red_zarfi_yaz(cikti_red_yolu, gerekce, sorunlu_alanlar=None, hata_kodu="ERR_SCRAPE_FAILED", referans_mesaj_id="BILINMIYOR"):
    zaman = utc_simdi_iso()
    tarih_kisa = zaman[:10].replace("-", "")
    zarf = {
        "mesaj_id": f"MSG-G3-{tarih_kisa}-RED-001",
        "uretim_zamani": zaman,
        "kaynak_ajan": "Ajan_1_WebToplayici",
        "hedef_ajan": "Ajan_1_WebToplayici",
        "referans_mesaj_id": referans_mesaj_id,
        "durum": "red",
        "gerekce": gerekce,
        "sorunlu_alanlar": sorunlu_alanlar or [],
        "hata_kodu": hata_kodu,
    }
    cikti_red_yolu.parent.mkdir(parents=True, exist_ok=True)
    cikti_red_yolu.write_text(json.dumps(zarf, ensure_ascii=False, indent=2), encoding="utf-8")
    return zarf


def calistir(
    cikti_yolu,
    ham_cikti_yolu=VARSAYILAN_HAM,
    ekran_cikti_yolu=VARSAYILAN_EKRAN,
    cikti_red_yolu=None,
    red_json_yolu=None,
    onceki_cikti_yolu=None,
    bekleme_sn=BEKLEME_SN,
    zaman_asimi_ms=ZAMAN_ASIMI_MS,
    deneme_sayisi=VARSAYILAN_DENEME,
    bugun=None,
    toplayici_fn=None,
    ek_toplayici_fn=None,
    kgm_atla=False,
):
    """
    Ajan 1 uçtan uca akışı:
    - Red zarfı varsa (--red-json) yalnızca ilgili kaynakları yeniden toplar.
    - Başarıda §2 onay paketini `cikti_yolu`na, ham veriyi `ham_cikti_yolu`na yazar (çıkış 0).
    - Hata durumunda standart §4 red zarfını `cikti_red_yolu`na yazar (çıkış 2).
    - `kgm_atla` ise KGM'ye hiç gidilmez; paket yol verisini "alinamadi" diye işaretler (#129).
    """
    cikti_yolu = repo_yolu_coz(cikti_yolu)
    ham_cikti_yolu = repo_yolu_coz(ham_cikti_yolu) if ham_cikti_yolu else None
    ekran_cikti_yolu = repo_yolu_coz(ekran_cikti_yolu) if ekran_cikti_yolu else None
    cikti_red_yolu = repo_yolu_coz(cikti_red_yolu) if cikti_red_yolu else (cikti_yolu.parent / "ajan1_red.json")

    bugun_tarih = bugun or datetime.date.today()
    bugun_str = bugun_tarih.isoformat()

    hedef_kaynaklar = {"mgm", "kgm", "akaryakit"}
    korunan_veri = {}
    mesaj_sira = 1
    gelen_red = None

    if red_json_yolu:
        gelen_red = red_zarfi_oku(repo_yolu_coz(red_json_yolu))
        hedef_kaynaklar = kaynak_sec_redden(gelen_red)
        onceki = _en_guncel_onceki_paket([
            repo_yolu_coz(onceki_cikti_yolu) if onceki_cikti_yolu else None,
            cikti_yolu,
            *sorted(KOK.joinpath("data").glob("ajan1_gercek_ciktisi*.json"), reverse=True),
        ])
        if onceki:
            eski_id = str(onceki.get("mesaj_id", ""))
            eslesme = re.search(r"-(\d{3})$", eski_id)
            if eslesme:
                mesaj_sira = int(eslesme.group(1)) + 1
            else:
                mesaj_sira = 2
            eski_veri = onceki.get("veri", {})
            eski_uretim = onceki.get("uretim_zamani")
            alan_esleme = {
                "mgm": "mgm_uyarilari",
                "kgm": "kgm_yol_durumu",
                "akaryakit": "akaryakit_fiyatlari",
            }
            # Alınamamış yol verisi "kapalı yol yok" diye korunmaz; yeniden denenir.
            if onceki.get("veri", {}).get("yol_verisi_durumu") == "alinamadi":
                hedef_kaynaklar.add("kgm")
            for anahtar, liste_adi in alan_esleme.items():
                if anahtar not in hedef_kaynaklar:
                    aday_liste = eski_veri.get(liste_adi)
                    if _korunan_kayitlar_taze_mi(
                        aday_liste, bugun_tarih, paket_uretim_zamani=eski_uretim,
                        max_yas_gun=0 if anahtar == "akaryakit" else 3,
                    ):
                        if anahtar == "akaryakit" and not aday_liste:
                            hedef_kaynaklar.add(anahtar)
                        else:
                            korunan_veri[liste_adi] = aday_liste
                    else:
                        hedef_kaynaklar.add(anahtar)
        else:
            hedef_kaynaklar = {"mgm", "kgm", "akaryakit"}
            mesaj_sira = 2

    if kgm_atla:
        # Eski bülten de korunmaz; yoksa paket hem "alinamadi" der hem dolu liste taşırdı.
        hedef_kaynaklar.discard("kgm")
        korunan_veri.pop("kgm_yol_durumu", None)
        print("[BILGI - AJAN 1] --kgm-atla: yol verisi bilerek toplanmadı.", file=sys.stderr)

    toplayici = toplayici_fn or canli_kaynaklari_topla
    try:
        yeni_veri, ham_veri = toplayici(
            hedef_kaynaklar,
            bugun_str,
            ekran_cikti=ekran_cikti_yolu,
            bekleme_sn=bekleme_sn,
            zaman_asimi_ms=zaman_asimi_ms,
            deneme_sayisi=deneme_sayisi,
        )
        birlesik_veri = {
            "mgm_uyarilari": yeni_veri.get("mgm_uyarilari", korunan_veri.get("mgm_uyarilari", [])),
            "kgm_yol_durumu": yeni_veri.get("kgm_yol_durumu", korunan_veri.get("kgm_yol_durumu", [])),
            "akaryakit_fiyatlari": yeni_veri.get("akaryakit_fiyatlari", korunan_veri.get("akaryakit_fiyatlari", [])),
        }
        for durum_alani in ("yol_verisi_durumu", "yakit_verisi_durumu"):
            if yeni_veri.get(durum_alani):
                birlesik_veri[durum_alani] = yeni_veri[durum_alani]
        if kgm_atla:
            birlesik_veri["yol_verisi_durumu"] = "alinamadi"
        paket = sozlesme_paketi_olustur(birlesik_veri, bugun_str=bugun_str, mesaj_sira=mesaj_sira)
        ek = ek_toplayici_fn or (ek_bolumleri_topla if toplayici_fn is None else None)
        if ek:
            paket["veri"].update(ek(bugun_str))
    except ToplamaHatasi as hata:
        ref_id = gelen_red.get("mesaj_id", "BILINMIYOR") if gelen_red else "BILINMIYOR"
        zarf = red_zarfi_yaz(
            cikti_red_yolu,
            gerekce=hata.gerekce,
            sorunlu_alanlar=hata.sorunlu_alanlar,
            hata_kodu=hata.hata_kodu,
            referans_mesaj_id=ref_id,
        )
        print(f"[HATA - AJAN 1] {hata.gerekce}", file=sys.stderr)
        print(f"[BILGI] Standart red zarfı kaydedildi -> {cikti_red_yolu}", file=sys.stderr)
        return 2, zarf

    cikti_yolu.parent.mkdir(parents=True, exist_ok=True)
    cikti_yolu.write_text(json.dumps(paket, ensure_ascii=False, indent=2), encoding="utf-8")

    if ham_cikti_yolu:
        ham_cikti_yolu.parent.mkdir(parents=True, exist_ok=True)
        ham_kayit = {
            "alinma_zamani": paket["uretim_zamani"],
            "toplanan_kaynaklar": sorted(hedef_kaynaklar),
            "red_referansi": gelen_red.get("mesaj_id") if gelen_red else None,
            **({"kgm_atlandi": True} if kgm_atla else {}),
            **ham_veri,
        }
        ham_cikti_yolu.write_text(json.dumps(ham_kayit, ensure_ascii=False, indent=2), encoding="utf-8")

    return 0, paket


def main():
    parser = argparse.ArgumentParser(
        description="Görev 3 - Ajan 1: Web Veri Toplayıcı (MGM, KGM, Akaryakıt)"
    )
    parser.add_argument(
        "--cikti",
        "--cikti-json",
        dest="cikti",
        type=str,
        default=str(VARSAYILAN_CIKTI.relative_to(KOK)),
        help="docs/mesaj-bicimi.md §2 onay paketinin yazılacağı yol (varsayılan: data/ajan1_gercek_ciktisi.json)",
    )
    parser.add_argument(
        "--ham-cikti",
        type=str,
        default=str(VARSAYILAN_HAM.relative_to(KOK)),
        help="Ham veri çıktısı yolu (varsayılan: data/ajan1_ham.json)",
    )
    parser.add_argument(
        "--ekran-cikti",
        type=str,
        default=str(VARSAYILAN_EKRAN.relative_to(KOK)),
        help="MGM bugün haritası ekran görüntüsü yolu (varsayılan: data/ajan1_mgm_ekran.png)",
    )
    parser.add_argument(
        "--cikti-red-json",
        type=str,
        default=None,
        help="Toplama/şema hatasında yazılacak §4 red zarfı yolu (varsayılan: --cikti ile aynı klasörde ajan1_red.json)",
    )
    parser.add_argument(
        "--red-json",
        type=str,
        default=None,
        help="Ajan 2/3 veya Çekirdek'ten gelen red zarfı; yalnızca ilgili kaynağı yeniden toplar",
    )
    parser.add_argument(
        "--onceki-cikti",
        type=str,
        default=None,
        help="--red-json ile kısmi yenilemede korunacak önceki Ajan 1 JSON yolu",
    )
    parser.add_argument(
        "--bekleme-sn",
        type=float,
        default=BEKLEME_SN,
        help="İstekler arası minimum bekleme süresi (saniye, en az 3.0)",
    )
    parser.add_argument(
        "--zaman-asimi-ms",
        type=int,
        default=ZAMAN_ASIMI_MS,
        help="Sayfa yükleme ve seçici bekleme zaman aşımı (ms, varsayılan: 60000)",
    )
    parser.add_argument(
        "--deneme",
        type=int,
        default=VARSAYILAN_DENEME,
        help="Hata veya boş sonuçta yeniden deneme sayısı (varsayılan: 3)",
    )
    parser.add_argument(
        "--kgm-atla",
        action="store_true",
        help="KGM yol bültenini toplamadan devam eder; paket yol_verisi_durumu='alinamadi' taşır (#129)",
    )
    args = parser.parse_args()

    try:
        kod, sonuc = calistir(
            cikti_yolu=args.cikti,
            ham_cikti_yolu=args.ham_cikti,
            ekran_cikti_yolu=args.ekran_cikti,
            cikti_red_yolu=args.cikti_red_json,
            red_json_yolu=args.red_json,
            onceki_cikti_yolu=args.onceki_cikti,
            bekleme_sn=args.bekleme_sn,
            zaman_asimi_ms=args.zaman_asimi_ms,
            deneme_sayisi=args.deneme,
            kgm_atla=args.kgm_atla,
        )
    except (OSError, ValueError, json.JSONDecodeError) as hata:
        print(f"[HATA - AJAN 1] {hata}", file=sys.stderr)
        sys.exit(1)

    if kod != 0:
        sys.exit(kod)

    veri = sonuc["veri"]
    print(
        f"[OK] Ajan 1 teslimi hazir: {sonuc['mesaj_id']} "
        f"(MGM={len(veri['mgm_uyarilari'])}, KGM={len(veri['kgm_yol_durumu'])}, "
        f"AKARYAKIT={len(veri['akaryakit_fiyatlari'])}) -> {repo_yolu_coz(args.cikti)}"
    )


if __name__ == "__main__":
    main()
