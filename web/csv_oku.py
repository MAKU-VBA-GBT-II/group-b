"""Issue #134: Excel'den gelen CSV dosyalarını okur.

- Ayraç virgül ya da noktalı virgül olabilir (Türkçe Excel genelde noktalı virgül yazar).
- "İstanbul", "ISTANBUL", "Istanbul" aynı şehir sayılır (panelin kod adı "Istanbul").
- Tarih 2026-12-28 ya da 28.12.2026 (ayrıca 28/12/2026) biçiminde yazılabilir.
"""

import csv
import io
import re
from datetime import date

_TR_KATLA = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g",
                           "Ç": "c", "ç": "c", "Ö": "o", "ö": "o", "Ü": "u", "ü": "u"})
_TARIH_GG_AA_YYYY = re.compile(r"^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$")


def katla(metin):
    """Türkçe harfleri ve büyük/küçük farkını ortadan kaldırır: 'İSTANBUL' -> 'istanbul'."""
    return str(metin or "").strip().translate(_TR_KATLA).lower()


def ayrac_bul(metin):
    """İlk dolu satıra bakıp ayracı seçer: noktalı virgül daha çoksa ';', yoksa ','."""
    for satir in metin.splitlines():
        if satir.strip():
            return ";" if satir.count(";") > satir.count(",") else ","
    return ","


def okuyucu_olustur(metin):
    """BOM'u atar, ayracı kendisi bulur; başlıkları küçük harfe çevirip boşluklardan arındırır."""
    metin = str(metin or "").lstrip("﻿")
    okuyucu = csv.DictReader(io.StringIO(metin), delimiter=ayrac_bul(metin))
    if okuyucu.fieldnames:
        okuyucu.fieldnames = [str(a or "").strip().lstrip("﻿").lower() for a in okuyucu.fieldnames]
    return okuyucu


def sehir_duzelt(deger, sehirler):
    """'İstanbul' / 'ISTANBUL' / 'Izmir' -> panelin kod adı. Tanınmazsa değer olduğu gibi döner."""
    hedef = katla(deger)
    for sehir in sehirler:
        if katla(sehir) == hedef:
            return sehir
    return str(deger or "").strip()


def tarih_duzelt(deger):
    """'28.12.2026' ve '2026-12-28' -> '2026-12-28'. Geçersiz tarih olduğu gibi döner (doğrulama hata verir)."""
    metin = str(deger or "").strip()
    eslesme = _TARIH_GG_AA_YYYY.match(metin)
    if not eslesme:
        return metin
    gun, ay, yil = (int(x) for x in eslesme.groups())
    try:
        return date(yil, ay, gun).isoformat()
    except ValueError:
        return metin


def satir_duzelt(satir, sehirler):
    """Bir CSV satırındaki şehir ve tarih alanlarını panelin beklediği biçime çevirir."""
    yeni = dict(satir)
    for alan in ("cikis_sehri", "varis_sehri"):
        if alan in yeni:
            yeni[alan] = sehir_duzelt(yeni[alan], sehirler)
    if "tarih" in yeni:
        yeni["tarih"] = tarih_duzelt(yeni["tarih"])
    return yeni
