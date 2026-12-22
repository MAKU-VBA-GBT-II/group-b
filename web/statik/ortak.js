// LIN Web Paneli — ortak yardımcılar (tema, API, bildirim, modal, biçimlendirme)
(function () {
  const kayitli = localStorage.getItem("lin-tema");
  const tema = kayitli || (matchMedia("(prefers-color-scheme: dark)").matches ? "koyu" : "acik");
  document.documentElement.dataset.tema = tema;
})();

const LIN = {
  temaDegistir() {
    const yeni = document.documentElement.dataset.tema === "koyu" ? "acik" : "koyu";
    document.documentElement.dataset.tema = yeni;
    localStorage.setItem("lin-tema", yeni);
    document.querySelectorAll("[data-tema-ikon]").forEach(LIN.temaIkonu);
  },
  temaIkonu(el) {
    el.innerHTML = document.documentElement.dataset.tema === "koyu"
      ? '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
      : '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  },

  async api(yol, { yontem = "GET", govde } = {}) {
    const secenek = { method: yontem, headers: { "X-LIN": "1" }, credentials: "same-origin" };
    if (govde !== undefined) {
      secenek.headers["Content-Type"] = "application/json";
      secenek.body = JSON.stringify(govde);
    }
    const yanit = await fetch("/api/" + yol, secenek);
    let veri = null;
    try { veri = await yanit.json(); } catch { /* boş gövde */ }
    if (!yanit.ok) {
      const hata = new Error((veri && veri.hata) || `İstek başarısız (${yanit.status})`);
      hata.durum = yanit.status;
      throw hata;
    }
    return veri;
  },

  bildir(metin, tur = "") {
    let kutu = document.getElementById("bildirimler");
    if (!kutu) {
      kutu = document.createElement("div");
      kutu.id = "bildirimler";
      kutu.setAttribute("role", "status");
      kutu.setAttribute("aria-live", "polite");
      document.body.appendChild(kutu);
    }
    const b = document.createElement("div");
    b.className = "bildirim " + tur;
    b.textContent = metin;
    kutu.appendChild(b);
    setTimeout(() => b.remove(), tur === "hata" ? 6500 : 3500);
  },

  esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  },

  sayi(n, basamak = 0) {
    if (n === null || n === undefined || n === "" || Number.isNaN(Number(n))) return "—";
    return Number(n).toLocaleString("tr-TR", { minimumFractionDigits: basamak, maximumFractionDigits: basamak });
  },

  tarih(iso, saatli = false) {
    if (!iso) return "—";
    const d = new Date(iso.length === 10 ? iso + "T00:00:00" : iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleDateString("tr-TR", saatli
      ? { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" }
      : { day: "numeric", month: "short", year: "numeric" });
  },

  // Basit modal: govdeHtml + butonlar; dönen söz, tıklanan butonun değerini verir.
  modal({ baslik, govde, butonlar = [{ etiket: "Kapat", deger: null }], genis = false, acilinca }) {
    return new Promise((coz) => {
      const zemin = document.createElement("div");
      zemin.className = "modal-zemin";
      zemin.innerHTML = `
        <div class="modal" role="dialog" aria-modal="true" aria-label="${LIN.esc(baslik)}" style="${genis ? "width:min(860px,100%)" : ""}">
          <div class="modal-baslik"><h3>${LIN.esc(baslik)}</h3>
            <button class="btn btn-hayalet btn-kucuk" data-kapat aria-label="Kapat">✕</button></div>
          <div class="modal-govde">${govde}</div>
          <div class="modal-alt">${butonlar.map((b, i) =>
            `<button class="btn ${b.sinif || ""}" data-i="${i}">${LIN.esc(b.etiket)}</button>`).join("")}</div>
        </div>`;
      const kapat = (deger) => { zemin.remove(); document.removeEventListener("keydown", tus); coz(deger); };
      const tus = (e) => { if (e.key === "Escape") kapat(null); };
      document.addEventListener("keydown", tus);
      zemin.addEventListener("mousedown", (e) => { if (e.target === zemin) kapat(null); });
      zemin.querySelector("[data-kapat]").onclick = () => kapat(null);
      zemin.querySelectorAll("[data-i]").forEach((btn) => {
        btn.onclick = async () => {
          const b = butonlar[Number(btn.dataset.i)];
          if (b.eylem) {
            btn.disabled = true;
            try {
              const sonuc = await b.eylem(zemin);
              if (sonuc === false) { btn.disabled = false; return; }
              kapat(sonuc === undefined ? b.deger : sonuc);
            } catch (h) {
              btn.disabled = false;
              LIN.bildir(h.message, "hata");
            }
          } else kapat(b.deger);
        };
      });
      document.body.appendChild(zemin);
      const ilk = zemin.querySelector("input, select, textarea, .modal-alt .btn:last-child");
      if (ilk) ilk.focus();
      if (acilinca) acilinca(zemin);
    });
  },

  async onayla(baslik, metin, etiket = "Onayla", tehlike = false) {
    return LIN.modal({
      baslik,
      govde: `<p style="margin:0">${metin}</p>`,
      butonlar: [{ etiket: "Vazgeç", deger: false }, { etiket, deger: true, sinif: tehlike ? "btn-tehlike" : "btn-ana" }],
    });
  },

  logoSvg: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="5" cy="18" r="2.2" fill="currentColor" stroke="none"/><circle cx="19" cy="6" r="2.2" fill="currentColor" stroke="none"/><path d="M6.8 16.4 11 12l2 2 4.3-6.1"/></svg>',
};

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-tema-ikon]").forEach((el) => {
    LIN.temaIkonu(el);
    el.addEventListener("click", LIN.temaDegistir);
  });
  document.querySelectorAll("[data-logo]").forEach((el) => (el.innerHTML = LIN.logoSvg));
});
