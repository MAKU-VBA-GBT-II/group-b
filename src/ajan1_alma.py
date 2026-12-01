import datetime
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "data" / "ajan1_ham.json"
EKRAN = KOK / "data" / "ajan1_mgm_ekran.png"
BEKLEME_SN = 3  # istekler arası bekleme (skill kuralı)

URLS = {
    "bugun": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=1",
    "yarin": "https://www.mgm.gov.tr/Meteouyari/turkiye.aspx?Gun=2",
}

# Harita elemanlarının adı (title/id) ile renk değerini toplar
JS_RENKLER = """() => {
  const sonuc = {};
  document.querySelectorAll('g[data-iladi]').forEach(el => {
    sonuc[el.getAttribute('data-iladi')] = el.style.fill;
  });
  return sonuc;
}"""


def main():
    bugun = datetime.date.today().isoformat()
    ham = {
        "alinma_zamani": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mgm": {},
    }
    with sync_playwright() as p:
        tarayici = p.chromium.launch(headless=True)
        sayfa = tarayici.new_page()
        for anahtar, url in URLS.items():
            sayfa.goto(url, wait_until="networkidle", timeout=60000)
            time.sleep(BEKLEME_SN)
            if anahtar == "bugun":
                sayfa.screenshot(path=str(EKRAN), full_page=True)
            ham["mgm"][anahtar] = {
                "url": url,
                "erisim_tarihi": bugun,
                "renkler": sayfa.evaluate(JS_RENKLER),
            }
        tarayici.close()

    CIKTI.write_text(json.dumps(ham, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Yazildi: {CIKTI}")
    for anahtar in URLS:
        print(anahtar, "renk kaydi:", len(ham["mgm"][anahtar]["renkler"]))


if __name__ == "__main__":
    main()