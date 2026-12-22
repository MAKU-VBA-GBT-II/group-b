#!/usr/bin/env python3
"""LIN tek komutlu başlatıcı (İnşa Haftası 3, #102).

Windows, macOS ve Linux'ta yalnızca Python standart kütüphanesiyle çalışır:

    python baslat.py                     # gerekirse kurulum, ardından Çekirdek arayüzü
    python baslat.py --sadece-kur        # yalnızca kurulum + ortam doğrulaması (CI, temiz klasör testi)
    python baslat.py --yeniden-kur       # kurulum adımlarını baştan yapar
    python baslat.py --arac sahte --izin evet    # kalan tüm argümanlar Çekirdek'e aynen geçer
    python baslat.py --web               # şirket web paneli (http://127.0.0.1:8765)

İlk çalıştırmada repo içinde izole bir `.venv` oluşturur (sistem Python'una dokunmaz, PEP 668),
`requirements.txt`'i kurar, `npm install` ve `python -m playwright install chromium` çalıştırır.
Kurulumun parmak izi `.venv/lin-kurulum.json`'a yazılır; dosyalar değişmedikçe sonraki
çalıştırmalarda kurulum atlanır ve doğrudan Çekirdek açılır.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

KOK = Path(__file__).resolve().parent
VENV = KOK / ".venv"
WINDOWS = os.name == "nt"
VENV_BIN = VENV / ("Scripts" if WINDOWS else "bin")
VENV_PY = VENV_BIN / ("python.exe" if WINDOWS else "python")
DAMGA = VENV / "lin-kurulum.json"
REQUIREMENTS = KOK / "requirements.txt"
PACKAGE_JSON = KOK / "package.json"
CEKIRDEK = KOK / "cekirdek" / "cekirdek.mjs"
AYAR = KOK / "cekirdek" / "config.json"
MIN_PYTHON = (3, 10)
MIN_NODE = 18
DAMGA_SURUMU = 1

# Konsol/boru kodlaması ne olursa olsun (ör. Windows cp1254) Türkçe çıktı UTF-8 yazılsın, çökmesin.
for _akis in (sys.stdout, sys.stderr):
    try:
        _akis.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


class KurulumHatasi(Exception):
    pass


def bilgi(metin):
    print(f"[baslat] {metin}", flush=True)


def uyari(metin):
    print(f"[baslat] UYARI: {metin}", flush=True)


def ortam_degiskenleri():
    """Alt süreçler için: .venv önce gelir, Python UTF-8 kipinde çalışır."""
    ortam = dict(os.environ)
    yol_anahtari = next((k for k in ortam if k.upper() == "PATH"), "PATH")
    ortam[yol_anahtari] = os.pathsep.join([str(VENV_BIN), ortam.get(yol_anahtari, "")])
    ortam["VIRTUAL_ENV"] = str(VENV)
    ortam["PYTHONUTF8"] = "1"
    ortam["PYTHONIOENCODING"] = "utf-8"
    ortam.pop("PYTHONHOME", None)
    return ortam


def calistir(komut, aciklama):
    bilgi(aciklama)
    gosterim = " ".join(Path(k).name if i == 0 else str(k) for i, k in enumerate(komut))
    print(f"         $ {gosterim}", flush=True)
    sonuc = subprocess.run([str(k) for k in komut], cwd=KOK, env=ortam_degiskenleri())
    if sonuc.returncode != 0:
        raise KurulumHatasi(f"{aciklama} başarısız oldu (çıkış kodu {sonuc.returncode}).")


def parmak_izi():
    h = hashlib.sha256(f"lin-kurulum-{DAMGA_SURUMU}".encode())
    for dosya in (REQUIREMENTS, PACKAGE_JSON, KOK / "package-lock.json"):
        h.update(dosya.name.encode())
        h.update(dosya.read_bytes() if dosya.exists() else b"-")
    return h.hexdigest()


def python_surumu_denetle():
    if sys.version_info < MIN_PYTHON:
        raise KurulumHatasi(
            f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ gerekli, bu Python {sys.version.split()[0]}."
        )


def node_bul():
    node = shutil.which("node")
    if not node:
        raise KurulumHatasi("Node.js bulunamadı. Node.js 18 veya üstünü kurun: https://nodejs.org")
    surum = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()
    try:
        ana = int(surum.lstrip("v").split(".")[0])
    except ValueError:
        ana = 0
    if ana < MIN_NODE:
        raise KurulumHatasi(f"Node.js {MIN_NODE}+ gerekli, bulunan: {surum or 'bilinmiyor'}.")
    return node, surum


def venv_olustur():
    if VENV_PY.exists():
        return
    bilgi(f"izole sanal ortam oluşturuluyor: {VENV.name}/")
    try:
        venv.EnvBuilder(with_pip=True).create(VENV)
    except (subprocess.CalledProcessError, OSError) as hata:
        shutil.rmtree(VENV, ignore_errors=True)
        ipucu = ""
        if sys.platform.startswith("linux"):
            ipucu = " Debian/Ubuntu'da önce: sudo apt install python3-venv"
        raise KurulumHatasi(f".venv oluşturulamadı: {hata}.{ipucu}") from hata
    if not VENV_PY.exists():
        shutil.rmtree(VENV, ignore_errors=True)
        raise KurulumHatasi(f".venv oluşturuldu ama {VENV_PY.relative_to(KOK)} yok.")


def venv_paketi_var(modul):
    kod = f"import importlib.util,sys; sys.exit(0 if importlib.util.find_spec({modul!r}) else 1)"
    return subprocess.run([str(VENV_PY), "-c", kod], env=ortam_degiskenleri()).returncode == 0


def kur(yeniden):
    venv_olustur()
    iz = parmak_izi()
    if not yeniden and DAMGA.exists():
        try:
            if json.loads(DAMGA.read_text(encoding="utf-8")).get("parmak_izi") == iz:
                bilgi("bağımlılıklar güncel, kurulum atlandı.")
                return
        except (OSError, ValueError):
            pass

    if REQUIREMENTS.exists():
        calistir(
            [VENV_PY, "-m", "pip", "install", "--disable-pip-version-check", "-r", REQUIREMENTS.name],
            "Python bağımlılıkları kuruluyor (requirements.txt)",
        )
    else:
        uyari("requirements.txt yok, Python bağımlılık kurulumu atlandı.")

    if PACKAGE_JSON.exists():
        npm = shutil.which("npm")
        if not npm:
            raise KurulumHatasi("npm bulunamadı. Node.js 18 veya üstünü (npm dahil) kurun.")
        calistir([npm, "install", "--no-audit", "--no-fund"], "Node bağımlılıkları kuruluyor (npm install)")

    if venv_paketi_var("playwright"):
        calistir([VENV_PY, "-m", "playwright", "install", "chromium"], "Ajan 1 için Chromium kuruluyor (Playwright)")
    else:
        uyari("Playwright .venv'de yok; Ajan 1'in canlı web toplaması çalışmaz.")

    # npm install ilk çalıştırmada package-lock.json oluşturabilir; parmak izi kurulumdan sonraki hâlden alınır.
    DAMGA.write_text(json.dumps({"parmak_izi": parmak_izi()}, indent=2) + "\n", encoding="utf-8")
    bilgi("kurulum tamamlandı.")


def dogrula():
    """Kurulumdan sonra ortamın gerçekten çalışır olduğunu denetler."""
    node, node_surum = node_bul()
    py_surum = subprocess.run(
        [str(VENV_PY), "-c", "import sys; print(sys.version.split()[0])"],
        capture_output=True, text=True, env=ortam_degiskenleri(),
    )
    if py_surum.returncode != 0:
        raise KurulumHatasi(f"{VENV_PY.relative_to(KOK)} çalışmıyor; --yeniden-kur deneyin.")
    if not CEKIRDEK.exists():
        raise KurulumHatasi(f"{CEKIRDEK.relative_to(KOK)} bulunamadı.")
    try:
        araclar = json.loads(AYAR.read_text(encoding="utf-8")).get("araclar", {})
    except (OSError, ValueError) as hata:
        raise KurulumHatasi(f"{AYAR.relative_to(KOK)} okunamadı: {hata}") from hata

    bilgi(f"ortam: .venv Python {py_surum.stdout.strip()}, Node.js {node_surum}, {sys.platform}")
    bilgi(f"Playwright: {'kurulu' if venv_paketi_var('playwright') else 'YOK'}")
    arama_yolu = next((v for k, v in ortam_degiskenleri().items() if k.upper() == "PATH"), None)
    for ad, tanim in araclar.items():
        komut = tanim.get("komut", "")
        bulundu = komut == "node" or shutil.which(komut, path=arama_yolu)
        bilgi(f"ACP aracı {ad:<6} ({komut}): {'hazır' if bulundu else 'bulunamadı'}")
    return node


def cekirdegi_ac(node, argumanlar):
    bilgi("Çekirdek açılıyor…")
    surec = subprocess.Popen([node, str(CEKIRDEK), *argumanlar], cwd=KOK, env=ortam_degiskenleri())
    while True:
        try:
            return surec.wait()
        except KeyboardInterrupt:
            # Ctrl+C Çekirdek'e de gider; o session/cancel gönderip kendisi çıkar.
            continue


def main(argv):
    if argv and argv[0] in ("-h", "--help", "/?"):
        print(__doc__.strip())
        return 0
    sadece_kur = "--sadece-kur" in argv or "--setup-only" in argv
    yeniden = "--yeniden-kur" in argv
    web = "--web" in argv
    cekirdek_argumanlari = [a for a in argv if a not in ("--sadece-kur", "--setup-only", "--yeniden-kur", "--web")]

    try:
        python_surumu_denetle()
        node_bul()
        kur(yeniden)
        node = dogrula()
    except KurulumHatasi as hata:
        print(f"[baslat] HATA: {hata}", file=sys.stderr, flush=True)
        return 1

    if sadece_kur:
        bilgi("--sadece-kur: kurulum ve ortam doğrulaması başarılı.")
        return 0
    if web:
        return web_panelini_ac(cekirdek_argumanlari)
    return cekirdegi_ac(node, cekirdek_argumanlari)


def web_panelini_ac(argumanlar):
    """Şirket web panelini (web/sunucu.py) .venv Python'uyla açar; tarayıcı otomatik açılır."""
    bilgi("LIN web paneli açılıyor… (durdurmak için Ctrl+C)")
    surec = subprocess.Popen([str(VENV_PY), str(KOK / "web" / "sunucu.py"), *argumanlar], cwd=KOK, env=ortam_degiskenleri())
    while True:
        try:
            return surec.wait()
        except KeyboardInterrupt:
            continue


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
