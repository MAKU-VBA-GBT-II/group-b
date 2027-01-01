// LIN şirket paneli — görünümler (genel, sevkiyatlar, analiz, sonuçlar, mesajlar, geçmiş, ayarlar)
const D = { oturum: null, sabit: null, ayar: null, sevkiyat: null, analizler: null, sonOnay: null, aktif: null };
const $ = (s, k = document) => k.querySelector(s);
const $$ = (s, k = document) => [...k.querySelectorAll(s)];
const esc = LIN.esc;
const icerik = $("#icerik");
const SEHIR_AD = { Istanbul: "İstanbul", Izmir: "İzmir" };
const sehirAd = (s) => SEHIR_AD[s] || s;
// Program yalnız karayolu sevkiyatlarıyla çalışır (#130). Bu adlar yalnız eski kayıtları açıklamak için kullanılır.
const ESKI_MOD_AD = { kara: "Karayolu", demiryolu: "Demiryolu", deniz: "Denizyolu", hava: "Havayolu" };
const eskiModAd = (m) => ESKI_MOD_AD[m] || m || "tanımsız mod";
const DURUM_AD = { zamaninda: ["Zamanında", "yesil"], gecikmeli: ["Gecikmeli", "turuncu"], iptal: ["İptal", ""] };
const SEVIYE = { kritik: ["Kritik", "kirmizi"], yuksek: ["Yüksek", "turuncu"], orta: ["Orta", "sari"], dusuk: ["Düşük", "yesil"], iptal: ["İptal", ""] };
const SONUC = { onay: ["Tamamlandı", "yesil"], durdu: ["Durdu", "kirmizi"], hata: ["Hata", "kirmizi"], iptal: ["İptal edildi", ""], calisiyor: ["Çalışıyor", "sari"] };
const TAHMIN_TUR = { kar: "Kar", yagis: "Yağış", ruzgar: "Rüzgâr", buzlanma: "Buzlanma", don: "Don" };
// #129: v2 hesabında hava tahmini bugün + sonraki 10 gündür; dayanak ve güven düzeyi Ajan 2'den gelir.
const V2_UFUK_GUN = 11;
const DAYANAK_AD = { hava_ve_yol: ["Hava + yol", "mavi"], yalniz_hava_tahmini: ["Yalnız hava tahmini", "sari"], hava_verisi_eksik: ["Hava verisi eksik", "kirmizi"] };
const GUVEN_AD = { yuksek: ["Güven: yüksek (0–3 gün)", "yesil"], orta: ["Güven: orta (4–7 gün)", "sari"], dusuk: ["Güven: düşük (8–10 gün)", "turuncu"] };
const YAKIT_SINIF = { ucuz: ["ucuz", "yesil"], normal: ["normal", ""], pahali: ["pahalı", "kirmizi"] };
const v2Acik = () => D.ayar?.analiz?.hesap_surumu === "v2";
const ufukGun = () => (v2Acik() ? V2_UFUK_GUN : Number(D.ayar.analiz.tarih_ufku_gun ?? 3));
const ARAC_AD = { sahte: "Hızlı deneme (yapay zekâ yok)", claude: "Claude Code", codex: "Codex", vibe: "Mistral Vibe" };

const rozet = ([metin, renk]) => `<span class="rozet ${renk}">${esc(metin)}</span>`;
const riskRenk = (p) => (p >= 80 ? "var(--kirmizi)" : p >= 60 ? "var(--turuncu)" : p >= 30 ? "var(--sari, #f59e0b)" : "var(--yesil)");
const riskSinif = (p) => (p >= 80 ? "kirmizi" : p >= 60 ? "turuncu" : p >= 30 ? "sari" : "yesil");
// Çekirdek olay zamanlarını UTC yazar; ekranda yerel saat (ör. Türkiye UTC+3) gösterilir.
function yerelSaat(z) {
  if (!z) return "";
  let d;
  if (/^\d{2}:\d{2}:\d{2}$/.test(z)) {
    const [h, m, s] = z.split(":").map(Number);
    const n = new Date();
    d = new Date(Date.UTC(n.getUTCFullYear(), n.getUTCMonth(), n.getUTCDate(), h, m, s));
  } else d = new Date(z);
  return Number.isNaN(d.getTime()) ? z : d.toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}
const rotaMetin = (r) => String(r || "").split(" -> ").map(sehirAd).join(" → ");

function nedenMetni(n) {
  if (n === "operasyonel_gecikme") return ["Sevkiyat zaten gecikmeli", "turuncu"];
  if (n === "yuksek_akaryakit_maliyeti") return ["Yüksek motorin fiyatı", "sari"];
  if (n === "sevkiyat_iptal") return ["İptal", ""];
  if (n === "gecmis_tarihli_sevkiyat") return ["Geçmiş tarihli · hava/yol uyarısı uygulanmadı", ""];
  if (n === "tahmin_ufku_disinda") return ["Tahmin ufku dışında · uyarı uygulanmadı", ""];
  if (n === "hava_tahmini_eksik") return ["Hava tahmini eksik · risk yok sayılmadı", "sari"];
  if (n === "bugunku_fiyat_alinamadi") return ["Bugünkü yakıt fiyatı alınamadı", "sari"];
  if (n.startsWith("normal")) return ["Olağan akış", "yesil"];
  let m = n.match(/^mgm_([a-z]+)_(.+)$/);
  if (m) return [`MGM ${({ sari: "sarı", kirmizi: "kırmızı" })[m[1]] || m[1]} uyarı · ${sehirAd(m[2])}`, m[1] === "kirmizi" ? "kirmizi" : "turuncu"];
  m = n.match(/^tahmin_([a-z]+)_(.+)_(\d{4}-\d{2}-\d{2})$/);
  if (m) return [`${TAHMIN_TUR[m[1]] || m[1]} tahmini · ${sehirAd(m[2])} ${LIN.tarih(m[3])}`, m[1] === "kar" || m[1] === "buzlanma" ? "kirmizi" : "turuncu"];
  m = n.match(/^kgm_(kapali|tek_serit|[a-z]+)_(.+)$/);
  if (m) return [`KGM · ${m[2]} (${m[1].replace("_", " ")})`, "mavi"];
  return [n, ""];
}

// Risk puanı dökümü: hangi neden kaç puan getirdi. Değerler Ajan 2'nin sabitleriyle aynıdır
// (src/ajan2_risk.py MGM_RISK_PUANI / KGM_ETKI, src/ajan2_hesap.py HAVA_ESIKLERI). Toplam
// Ajan 2'nin puanını tutmazsa döküm gösterilmez; panel yanlış bir döküm uydurmaz.
const PUAN = {
  operasyonel: 20, yakit: 5, buzlanma: 25, don: 10,
  mgm: { sari: 25, turuncu: 50, kirmizi: 75 }, mgmDiger: 15,
  kgm: { kapali: 35, tek_serit: 15 }, kgmDiger: 10,
  hava: { kar: { 15: 75, 5: 50, 1: 25 }, yagis: { 76: 75, 51: 50, 21: 25 }, ruzgar: { 89: 75, 75: 50, 62: 25 } },
};
function nedenPuani(n, det) {
  if (n === "operasyonel_gecikme") return PUAN.operasyonel;
  if (n === "yuksek_akaryakit_maliyeti") return PUAN.yakit;
  let m = n.match(/^mgm_([a-z]+)_/);
  if (m) return PUAN.mgm[m[1]] ?? PUAN.mgmDiger;
  m = n.match(/^kgm_(kapali|tek_serit|[a-z]+)_/);
  if (m) return PUAN.kgm[m[1]] ?? PUAN.kgmDiger;
  m = n.match(/^tahmin_([a-z]+)_(.+)_(\d{4}-\d{2}-\d{2})$/);
  if (m) {
    if (m[1] === "buzlanma" || m[1] === "don") return PUAN[m[1]];
    const d = (det?.dayanak_kaynaklar || []).find((k) => k.kaynak === "HAVA_TAHMINI" && String(k.detay).startsWith(`${m[2]} ${m[3]} `));
    const esik = d && String(d.detay).match(/\(eşik ([\d.,]+)\)/);
    return esik ? PUAN.hava[m[1]]?.[Number(esik[1].replace(",", "."))] ?? null : null;
  }
  return 0; // puan getirmeyen bilgi (pencere dışı, eksik tahmin, olağan akış)
}
function puanRehberi() {
  const esik = (t) => Object.entries(PUAN.hava[t]).sort((a, b) => b[1] - a[1]).map(([s, p]) => `≥ ${s} → ${p}`).join(" · ");
  return `<details class="puan-rehber"><summary>Puanlar neye göre verilir?</summary>
    <p>Her sevkiyatın puanı aşağıdaki kalemlerin toplamıdır, en fazla 100. Her kartta “Puan nasıl oluştu” satırı o sevkiyatın kalemlerini gösterir.</p>
    <table>
      <tr><td>Hava (çıkış ili ve varış ili ayrı ayrı)</td><td>Her il için o günün en ağır olayı sayılır; kar, yağış ve rüzgâr toplanmaz. MGM uyarısı varsa tahminle uyarıdan ağır olanı alınır.</td></tr>
      <tr><td class="cok-soluk">· Rüzgâr hamlesi (km/s)</td><td>${esik("ruzgar")}</td></tr>
      <tr><td class="cok-soluk">· Yağış (mm)</td><td>${esik("yagis")}</td></tr>
      <tr><td class="cok-soluk">· Kar (cm)</td><td>${esik("kar")}</td></tr>
      <tr><td class="cok-soluk">· Buzlanma / don</td><td>${PUAN.buzlanma} / ${PUAN.don}</td></tr>
      <tr><td class="cok-soluk">· MGM uyarısı (bugün, yarın)</td><td>kırmızı ${PUAN.mgm.kirmizi} · turuncu ${PUAN.mgm.turuncu} · sarı ${PUAN.mgm.sari}</td></tr>
      <tr><td>Kapalı yol (KGM, yalnız bugünkü seferler)</td><td>kapalı ${PUAN.kgm.kapali} · tek şerit ${PUAN.kgm.tek_serit} · diğer ${PUAN.kgmDiger}</td></tr>
      <tr><td>Sevkiyat zaten gecikmeli</td><td>${PUAN.operasyonel}</td></tr>
      <tr><td>Çıkış ilinde motorin pahalı</td><td>${PUAN.yakit}</td></tr>
    </table>
    <p class="cok-soluk">Seviye: 0–29 düşük · 30–59 orta · 60–79 yüksek · 80+ kritik. Güven düzeyi puanı değiştirmez, kartta ayrıca yazar.</p>
  </details>`;
}
function puanDokumu(r, det) {
  if (r.durum === "iptal") return "";
  const kalemler = r.risk_nedenleri.map((n) => ({ n, p: nedenPuani(n, det) })).filter((k) => k.p !== 0);
  if (!kalemler.length) return "";
  const bilinen = kalemler.filter((k) => k.p != null).reduce((t, k) => t + k.p, 0);
  const bilinmeyen = kalemler.filter((k) => k.p == null);
  // Ayrıntısı panele gelmeyen sevkiyatlarda tek hava kalemi kalan puandan bulunur. Kalan puan
  // o olayın tablodaki değerlerinden biri değilse (sabitler değişmiş olabilir) döküm gösterilmez.
  if (bilinmeyen.length === 1 && r.risk_puani < 100) {
    const kalan = r.risk_puani - bilinen;
    const tur = bilinmeyen[0].n.match(/^tahmin_([a-z]+)_/)?.[1];
    if (Object.values(PUAN.hava[tur] || {}).includes(kalan)) bilinmeyen[0].p = kalan;
  }
  if (kalemler.some((k) => k.p == null || k.p < 0)) return "";
  const ham = kalemler.reduce((t, k) => t + k.p, 0);
  if (Math.min(100, ham) !== r.risk_puani) return "";
  const satir = kalemler.map((k) => `<span class="puan-kalem">${esc(nedenMetni(k.n)[0])} <b>+${k.p}</b></span>`).join('<span class="cok-soluk">+</span>');
  return `<div class="puan-dokumu"><span class="etiket">Puan nasıl oluştu</span><span>${satir}
    <span class="cok-soluk">=</span> <b>${r.risk_puani}</b>${ham > 100 ? ` <span class="cok-soluk">(toplam ${ham}, en fazla 100)</span>` : ""}</span></div>`;
}

// ------------------------------------------------------------ başlangıç
async function baslat() {
  try {
    D.oturum = await LIN.api("oturum");
  } catch { D.oturum = { giris: false }; }
  if (!D.oturum.giris) { location.href = "/giris"; return; }
  D.sabit = await LIN.api("sabitler");
  await sirketBasligi();
  $("#cikisBtn").onclick = async () => { await LIN.api("cikis", { yontem: "POST" }); location.href = "/"; };
  window.addEventListener("hashchange", yonlendir);
  yonlendir();
  setInterval(arkaPlanKontrol, 4000);
  arkaPlanKontrol();
}

async function sirketBasligi() {
  const s = D.oturum.sirket;
  D.ayar = await LIN.api("ayarlar");
  $("#sirketAd").textContent = D.ayar.profil.ad;
  $("#sirketAlt").textContent = s.demo ? "Demo hesap" : s.eposta;
  $("#avatar").textContent = D.ayar.profil.ad.trim().slice(0, 1).toLocaleUpperCase("tr");
  $("#demoSerit").classList.toggle("gizli", !s.demo);
}

async function arkaPlanKontrol() {
  try {
    D.aktif = await LIN.api("analiz/aktif");
    $("#canliNokta").classList.toggle("gizli", !(D.aktif && !D.aktif.bitti));
  } catch { /* oturum düşmüş olabilir */ }
}

let analizZamanlayici = null;
function yonlendir() {
  clearInterval(analizZamanlayici);
  const [ad, ...arg] = (location.hash.slice(1) || "genel").split("/");
  const gorunum = GORUNUMLER[ad] ? ad : "genel";
  $$(".menu a").forEach((a) => (a.dataset.gorunum === gorunum ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
  icerik.innerHTML = '<p class="cok-soluk">Yükleniyor…</p>';
  GORUNUMLER[gorunum](...arg).catch((h) => {
    if (h.durum === 401) { location.href = "/giris"; return; }
    icerik.innerHTML = `<div class="kart bos"><div class="ikon">⚠️</div><h3>Bir sorun oluştu</h3><p>${esc(h.message)}</p></div>`;
  });
  icerik.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

async function verileriYukle({ sevkiyat = false, analiz = false } = {}) {
  const isler = [];
  if (sevkiyat) isler.push(LIN.api("sevkiyatlar").then((x) => (D.sevkiyat = x)));
  if (analiz) isler.push(LIN.api("analizler").then((x) => (D.analizler = x)));
  await Promise.all(isler);
  if (D.sevkiyat) $("#sayacSevkiyat").textContent = D.sevkiyat.length;
}

// ------------------------------------------------------------ GENEL BAKIŞ
async function gGenel() {
  const o = await LIN.api("ozet");
  await verileriYukle({ sevkiyat: true, analiz: true });
  const s = o.sevkiyat;
  const son = o.son_analiz;
  const k = o.kosullar;
  const saat = new Date().getHours();
  const selam = saat < 12 ? "Günaydın" : saat < 18 ? "İyi günler" : "İyi akşamlar";
  const yeni = s.toplam === 0;
  const adimlar = [
    [D.ayar.profil.telefon || D.ayar.profil.eposta_iletisim, "Şirket profilini ve müşteri mesajı imzanızı tamamlayın", "#ayarlar"],
    [s.toplam > 0, "İlk sevkiyatlarınızı ekleyin (tek tek, CSV ya da toplu)", "#sevkiyatlar"],
    [o.analiz_sayisi > 0, "İlk risk analizinizi çalıştırın", "#analiz"],
  ];
  const enYuksekRota = Math.max(1, ...s.en_yogun_rotalar.map((r) => r[1]));

  icerik.innerHTML = `
    <div class="sayfa-baslik">
      <div><h1>${selam}, ${esc(D.ayar.profil.ad)}</h1>
        <p>${s.toplam ? `${LIN.sayi(s.aktif)} aktif sevkiyat · ${LIN.tarih(s.tarih_araligi[0])} – ${LIN.tarih(s.tarih_araligi[1])}` : "Paneliniz hazır. Birkaç adımda ilk analizinize ulaşın."}</p></div>
      <div class="eylemler">
        <a class="btn" href="#sevkiyatlar/yeni">+ Sevkiyat ekle</a>
        <a class="btn btn-ana" href="#analiz">Analizi başlat ▶</a>
      </div>
    </div>

    ${yeni || adimlar.some((a) => !a[0]) ? `
    <div class="kart kart-ic" style="margin-bottom:18px">
      <h3 style="margin:0 0 12px">Başlarken</h3>
      <ul class="kontrol-liste">${adimlar.map(([tamam, metin, link]) => `
        <li class="${tamam ? "tamam" : ""}"><span class="isaret">${tamam ? "✓" : ""}</span><span>${metin}</span>
          ${tamam ? "" : `<a class="btn btn-kucuk" href="${link}">Git →</a>`}</li>`).join("")}</ul>
    </div>` : ""}

    <div class="metrikler">
      <div class="kart metrik vurgulu"><div class="etiket">Toplam sevkiyat</div><div class="deger">${LIN.sayi(s.toplam)}</div><div class="alt">${LIN.sayi(s.aktif)} aktif · ${LIN.sayi(s.iptal)} iptal</div></div>
      <div class="kart metrik"><div class="etiket">Gecikmeli</div><div class="deger" style="color:var(--turuncu)">${LIN.sayi(s.gecikmeli)}</div><div class="alt">operasyonel olarak geride</div></div>
      <div class="kart metrik"><div class="etiket">Son analiz · ort. risk</div><div class="deger">${son?.ozet?.ortalama_risk != null ? LIN.sayi(son.ozet.ortalama_risk, 1) : "—"}</div><div class="alt">${son ? LIN.tarih(son.baslangic, true) : "henüz analiz yok"}</div></div>
      <div class="kart metrik"><div class="etiket">Yüksek / kritik risk</div><div class="deger" style="color:var(--kirmizi)">${son?.ozet?.yuksek_riskli ?? "—"}</div><div class="alt">${son?.ozet?.mesaj_sayisi != null ? `${son.ozet.mesaj_sayisi} müşteri mesajı hazır` : "puan ≥ 60"}</div></div>
    </div>

    <div class="iki-sutun">
      <div class="yigin">
        <div class="kart">
          <div class="kart-baslik"><h3>Son analiz</h3>${son ? `<a class="btn btn-kucuk" href="#sonuclar/${son.kosu}">Sonuçları aç →</a>` : ""}</div>
          ${son ? sonAnalizOzeti(son) : `<div class="bos"><div class="ikon">🛣️</div><h3>Henüz analiz yok</h3><p>Sevkiyatlarınızı ekledikten sonra analizi başlatın; riskli yükler ve müşteri mesajları burada görünür.</p><a class="btn btn-ana" href="#analiz">Analize git</a></div>`}
        </div>
        <div class="kart">
          <div class="kart-baslik"><h3>En yoğun rotalarınız</h3><a class="btn btn-kucuk btn-hayalet" href="#sevkiyatlar">Tümü</a></div>
          <div class="kart-ic">${s.en_yogun_rotalar.length ? s.en_yogun_rotalar.map(([r, n]) => {
            const [a, b] = r.split("|");
            return `<div class="cubuk-satir" style="grid-template-columns:190px 1fr 40px"><span>${sehirAd(a)} → ${sehirAd(b)}</span><div class="cubuk"><span style="width:${(n / enYuksekRota) * 100}%"></span></div><span class="sag sayi">${n}</span></div>`;
          }).join("") : '<p class="cok-soluk" style="margin:0">Sevkiyat eklendikçe burada görünür.</p>'}</div>
        </div>
      </div>
      <div class="yigin">
        <div class="kart">
          <div class="kart-baslik"><h3>Bugünün yol koşulları</h3><span class="rozet">${k.var ? "Ajan 1 · " + LIN.tarih(k.uretim_zamani) : "veri yok"}</span></div>
          <div class="kart-ic">${k.var ? `
            <div class="cubuk-satir"><span>MGM uyarısı</span><b class="sayi">${k.mgm_uyari_sayisi}</b><span></span></div>
            <p class="cok-soluk" style="margin:0 0 10px;font-size:13px">${esc(k.mgm_iller.map(sehirAd).join(", ") || "Uyarı yok")}</p>
            <div class="cubuk-satir"><span>KGM yol kaydı</span><b class="sayi">${k.kgm_kayit_sayisi} <span class="cok-soluk" style="font-weight:600">(${k.kgm_kapali} kapalı)</span></b><span></span></div>
            <p class="cok-soluk" style="margin:0 0 10px;font-size:13px">${esc(k.kgm_ornekler.slice(0, 3).join(" · "))}</p>
            <div class="cubuk-satir"><span>Ort. motorin</span><b class="sayi">${LIN.sayi(k.ortalama_motorin, 2)} TL/LT</b><span></span></div>
            <p class="cok-soluk" style="margin:6px 0 0;font-size:12px">Analiz başlatıldığında Ajan 1 bu verileri yeniden toplar (hızlı denemede arşiv verisi kullanılır).</p>`
          : '<p class="cok-soluk" style="margin:0">Henüz Ajan 1 verisi yok; ilk analizle birlikte toplanır.</p>'}</div>
        </div>
        ${s.karayolu_disi ? `<div class="kart">
          <div class="kart-baslik"><h3>Analiz dışı kayıtlar</h3><a class="btn btn-kucuk" href="#sevkiyatlar">İncele →</a></div>
          <div class="kart-ic"><p style="margin:0">${analizDisiMetni(s.karayolu_disi)}</p></div>
        </div>` : ""}
      </div>
    </div>`;
}

function sonAnalizOzeti(a) {
  const o = a.ozet || {};
  return `<div class="kart-ic">
    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:14px">${rozet(SONUC[a.sonuc] || [a.sonuc, ""])}
      <span class="cok-soluk">${LIN.tarih(a.baslangic, true)} · ${esc(ARAC_AD[a.arac] || a.arac)} · ${LIN.sayi(a.sure_sn, 0)} sn${a.red_turu ? ` · ${a.red_turu} red turu` : ""}</span></div>
    <div class="izgara-3">
      <div><div class="cok-soluk" style="font-size:12px;font-weight:700">İNCELENEN</div><div style="font-size:22px;font-weight:800" class="sayi">${o.toplam ?? "—"}</div></div>
      <div><div class="cok-soluk" style="font-size:12px;font-weight:700">ORT. RİSK</div><div style="font-size:22px;font-weight:800" class="sayi">${o.ortalama_risk != null ? LIN.sayi(o.ortalama_risk, 1) : "—"}</div></div>
      <div><div class="cok-soluk" style="font-size:12px;font-weight:700">MÜŞTERİ MESAJI</div><div style="font-size:22px;font-weight:800" class="sayi">${o.mesaj_sayisi ?? "—"}</div></div>
    </div></div>`;
}

// ------------------------------------------------------------ SEVKİYAT LİSTESİ (analiz öncesi)
// Bu sekme yalnız kullanıcının girdiği planlanan değerleri gösterir; risk puanı ve hava/yol/yakıt etkisi
// analiz sonrası "Riskli sevkiyatlar" sekmesindedir (#130).
const SV = { ara: "", durum: "", sehir: "", sirala: "tarih", ters: false, sayfa: 0, secili: new Set() };
const SAYFA_BOYU = 50;
const SABLON_URL = "/api/sevkiyatlar/sablon";
const sablonLinki = (sinif = "btn") => `<a class="${sinif}" href="${SABLON_URL}" download="${esc(D.sabit.sablon_dosyasi || "sevkiyat-sablonu.csv")}">⇩ Boş şablon indir</a>`;
const analizDisiMetni = (n) => `<b>${LIN.sayi(n)} kayıt karayolu dışı</b> (havayolu, demiryolu ya da denizyolu olarak girilmiş). Program yalnız karayolu sevkiyatlarıyla çalıştığı için bu kayıtlar <b>analize alınmaz</b>. Düzenleyip karayolu olarak kaydedebilir ya da silebilirsiniz.`;

async function gSevkiyatlar(alt) {
  await verileriYukle({ sevkiyat: true });
  SV.secili = new Set([...SV.secili].filter((id) => D.sevkiyat.some((s) => s.sevkiyat_id === id)));
  const disi = D.sevkiyat.filter((s) => s.karayolu_disi);

  icerik.innerHTML = `
    <div class="sayfa-baslik">
      <div><h1>Sevkiyat listesi <span class="baslik-etiket">analiz öncesi</span></h1>
        <p>Bunlar sizin girdiğiniz planlanan sevkiyatlardır. Hava, yol ve yakıt etkisi henüz eklenmemiştir.
        Analiz sonrası risk puanları ve tahmini süreler <a href="#sonuclar">Riskli sevkiyatlar</a> sekmesindedir.</p></div>
      <div class="eylemler">
        <label class="btn" for="dosyaSec">⇪ CSV içe aktar</label><input type="file" id="dosyaSec" accept=".csv,text/csv" class="gizli">
        ${sablonLinki()}
        <a class="btn" href="/api/sevkiyatlar/csv" download>⇩ Dışa aktar</a>
        <button class="btn" id="topluBtn">⚡ Toplu oluştur</button>
        <button class="btn btn-ana" id="ekleBtn">+ Sevkiyat ekle</button>
      </div>
    </div>
    ${disi.length ? `<div class="sonuc-serit hata" style="display:flex;margin-bottom:18px;font-weight:500"><span style="font-size:20px">⚠</span>
      <span>${analizDisiMetni(disi.length)}</span>
      <button class="btn btn-kucuk" id="disiSec">Bu kayıtları seç</button></div>` : ""}
    <div class="kart">
      <div class="arac-cubugu">
        <input class="girdi ara" id="svAra" placeholder="Ara: sevkiyat no, şehir…" value="${esc(SV.ara)}" aria-label="Ara">
        <select class="girdi" id="svDurum" aria-label="Durum"><option value="">Tüm durumlar</option>${D.sabit.durumlar.map((d) => `<option value="${d}" ${SV.durum === d ? "selected" : ""}>${DURUM_AD[d][0]}</option>`).join("")}</select>
        <select class="girdi" id="svSehir" aria-label="Şehir"><option value="">Tüm şehirler</option>${D.sabit.sehirler.map((x) => `<option value="${x.kod}" ${SV.sehir === x.kod ? "selected" : ""}>${x.ad}</option>`).join("")}</select>
        <span class="rozet" title="Tüm sevkiyatlar karayoluyla taşınır">🚚 Yalnız karayolu</span>
      </div>
      <div id="secimCubugu"></div>
      <div class="tablo-kap"><table class="tablo" id="svTablo"></table></div>
      <div class="sayfalama" id="svSayfa"></div>
    </div>`;

  const ciz = () => sevkiyatTablosu();
  $("#svAra").oninput = (e) => { SV.ara = e.target.value; SV.sayfa = 0; ciz(); };
  $("#svDurum").onchange = (e) => { SV.durum = e.target.value; SV.sayfa = 0; ciz(); };
  $("#svSehir").onchange = (e) => { SV.sehir = e.target.value; SV.sayfa = 0; ciz(); };
  $("#ekleBtn").onclick = () => sevkiyatFormu();
  $("#topluBtn").onclick = topluOlusturFormu;
  $("#dosyaSec").onchange = csvIceAktar;
  if ($("#disiSec")) $("#disiSec").onclick = () => { disi.forEach((s) => SV.secili.add(s.sevkiyat_id)); ciz(); };
  ciz();
  if (alt === "yeni") { history.replaceState(null, "", "#sevkiyatlar"); sevkiyatFormu(); }
  if (alt === "toplu") { history.replaceState(null, "", "#sevkiyatlar"); topluOlusturFormu(); }
}

function sevkiyatTablosu() {
  const ara = SV.ara.toLocaleLowerCase("tr");
  let liste = D.sevkiyat.filter((s) =>
    (!SV.durum || s.durum === SV.durum) &&
    (!SV.sehir || s.cikis_sehri === SV.sehir || s.varis_sehri === SV.sehir) &&
    (!ara || `${s.sevkiyat_id} ${sehirAd(s.cikis_sehri)} ${sehirAd(s.varis_sehri)} ${s.tarih}`.toLocaleLowerCase("tr").includes(ara)));
  const anahtar = SV.sirala;
  const sayisal = ["agirlik_kg", "mesafe_km", "ucret_tl", "teslim_suresi_saat"].includes(anahtar);
  liste.sort((a, b) => {
    const va = sayisal ? Number(a[anahtar] || 0) : a[anahtar];
    const vb = sayisal ? Number(b[anahtar] || 0) : b[anahtar];
    return (va < vb ? -1 : va > vb ? 1 : 0) * (SV.ters ? -1 : 1);
  });
  const toplam = liste.length;
  const sayfaSayisi = Math.max(1, Math.ceil(toplam / SAYFA_BOYU));
  SV.sayfa = Math.min(SV.sayfa, sayfaSayisi - 1);
  const gorunen = liste.slice(SV.sayfa * SAYFA_BOYU, (SV.sayfa + 1) * SAYFA_BOYU);
  const th = (k, etiket, sag = false) => `<th class="${sag ? "sag" : ""}"><button data-sirala="${k}">${etiket}${SV.sirala === k ? (SV.ters ? " ↓" : " ↑") : ""}</button></th>`;

  if (!D.sevkiyat.length) {
    $("#svTablo").innerHTML = "";
    $("#svSayfa").innerHTML = "";
    $("#secimCubugu").innerHTML = `<div class="bos"><div class="ikon">📦</div><h3>Henüz sevkiyat yok</h3>
      <p>Sevkiyatlarınızı tek tek ekleyebilir, mevcut Excel/CSV listenizi içe aktarabilir ya da tarih aralığı ve şehirlere göre toplu oluşturabilirsiniz.
      Excel'de doldurmak için önce boş şablonu indirin.</p>
      <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap"><button class="btn btn-ana" onclick="sevkiyatFormu()">+ Sevkiyat ekle</button><button class="btn" onclick="topluOlusturFormu()">⚡ Toplu oluştur</button><label class="btn" for="dosyaSec">⇪ CSV içe aktar</label>${sablonLinki()}</div></div>`;
    return;
  }

  $("#svTablo").innerHTML = `
    <thead><tr><th style="width:36px"><input type="checkbox" id="hepsiSec" aria-label="Sayfadakilerin hepsini seç"></th>
      ${th("sevkiyat_id", "Sevkiyat no")}${th("tarih", "Tarih")}${th("cikis_sehri", "Rota")}
      ${th("agirlik_kg", "Ağırlık", true)}${th("mesafe_km", "Mesafe", true)}${th("ucret_tl", "Planlanan ücret", true)}${th("teslim_suresi_saat", "Planlanan süre", true)}
      ${th("durum", "Durum")}<th></th></tr></thead>
    <tbody>${gorunen.map((s) => {
      const sec = SV.secili.has(s.sevkiyat_id);
      return `<tr class="${sec ? "secili" : ""}${s.karayolu_disi ? " analiz-disi" : ""}">
        <td><input type="checkbox" data-sec="${esc(s.sevkiyat_id)}" ${sec ? "checked" : ""} aria-label="${esc(s.sevkiyat_id)} seç"></td>
        <td class="mono">${esc(s.sevkiyat_id)}</td><td>${LIN.tarih(s.tarih)}</td>
        <td><b>${sehirAd(s.cikis_sehri)}</b> → ${sehirAd(s.varis_sehri)}</td>
        <td class="sag">${LIN.sayi(s.agirlik_kg)} kg</td><td class="sag">${LIN.sayi(s.mesafe_km)} km</td>
        <td class="sag">${LIN.sayi(s.ucret_tl, 2)} ₺</td><td class="sag">${s.teslim_suresi_saat ? LIN.sayi(s.teslim_suresi_saat, 1) + " sa" : "—"}</td>
        <td>${rozet(DURUM_AD[s.durum] || [s.durum, ""])}${s.karayolu_disi ? ` <span class="rozet kirmizi" title="Program yalnız karayolu sevkiyatlarıyla çalışır">Analiz dışı · ${esc(eskiModAd(s.tasima_modu))}</span>` : ""}</td>
        <td class="sag"><button class="btn btn-kucuk btn-hayalet" data-duzenle="${esc(s.sevkiyat_id)}">Düzenle</button></td></tr>`;
    }).join("")}</tbody>`;
  $("#svSayfa").innerHTML = `<span>${toplam === D.sevkiyat.length ? `${LIN.sayi(toplam)} sevkiyat` : `${LIN.sayi(toplam)} / ${LIN.sayi(D.sevkiyat.length)} sevkiyat gösteriliyor`}</span>
    <span style="display:flex;gap:8px;align-items:center"><button class="btn btn-kucuk" id="onceki" ${SV.sayfa === 0 ? "disabled" : ""}>←</button>
    Sayfa ${SV.sayfa + 1} / ${sayfaSayisi}<button class="btn btn-kucuk" id="sonraki" ${SV.sayfa >= sayfaSayisi - 1 ? "disabled" : ""}>→</button></span>`;
  $("#secimCubugu").innerHTML = SV.secili.size ? `<div class="secim-cubugu">${SV.secili.size} sevkiyat seçildi
    <button class="btn btn-kucuk" id="secimDurum">Durumu değiştir</button><button class="btn btn-kucuk btn-tehlike" id="secimSil">Seçilenleri sil</button>
    <button class="btn btn-kucuk btn-hayalet" id="secimTemizle">Seçimi kaldır</button></div>` : "";

  const yeniden = () => sevkiyatTablosu();
  $$("[data-sirala]").forEach((b) => (b.onclick = () => { SV.ters = SV.sirala === b.dataset.sirala ? !SV.ters : false; SV.sirala = b.dataset.sirala; yeniden(); }));
  $$("[data-sec]").forEach((c) => (c.onchange = () => { c.checked ? SV.secili.add(c.dataset.sec) : SV.secili.delete(c.dataset.sec); yeniden(); }));
  $("#hepsiSec").checked = gorunen.length > 0 && gorunen.every((s) => SV.secili.has(s.sevkiyat_id));
  $("#hepsiSec").onchange = (e) => { gorunen.forEach((s) => (e.target.checked ? SV.secili.add(s.sevkiyat_id) : SV.secili.delete(s.sevkiyat_id))); yeniden(); };
  $$("[data-duzenle]").forEach((b) => (b.onclick = () => sevkiyatFormu(D.sevkiyat.find((s) => s.sevkiyat_id === b.dataset.duzenle))));
  if ($("#onceki")) { $("#onceki").onclick = () => { SV.sayfa--; yeniden(); }; $("#sonraki").onclick = () => { SV.sayfa++; yeniden(); }; }
  if ($("#secimSil")) {
    $("#secimTemizle").onclick = () => { SV.secili.clear(); yeniden(); };
    $("#secimSil").onclick = async () => {
      if (!(await LIN.onayla("Sevkiyatları sil", `${SV.secili.size} sevkiyat listeden kalıcı olarak silinecek. Geçmiş analiz sonuçları etkilenmez.`, "Sil", true))) return;
      const r = await LIN.api("sevkiyatlar/sil", { yontem: "POST", govde: { idler: [...SV.secili] } });
      SV.secili.clear();
      LIN.bildir(`${r.silinen} sevkiyat silindi`, "basari");
      gSevkiyatlar();
    };
    $("#secimDurum").onclick = topluDurumDegistir;
  }
}

async function topluDurumDegistir() {
  const durum = await LIN.modal({
    baslik: `${SV.secili.size} sevkiyatın durumunu değiştir`,
    govde: `<div class="cip-grup">${D.sabit.durumlar.map((d, i) => `<label class="cip"><input type="radio" name="d" value="${d}" ${i === 0 ? "checked" : ""}>${DURUM_AD[d][0]}</label>`).join("")}</div>
      <p class="cok-soluk" style="margin:0;font-size:13px">İptal edilen sevkiyatların teslim süresi boşaltılır; diğerlerinde mevcut süre korunur ya da tahmin edilir.</p>`,
    butonlar: [{ etiket: "Vazgeç", deger: null }, { etiket: "Uygula", sinif: "btn-ana", eylem: (m) => $("input[name=d]:checked", m).value }],
  });
  if (!durum) return;
  let hata = 0;
  let atlanan = 0;
  for (const id of SV.secili) {
    const s = D.sevkiyat.find((x) => x.sevkiyat_id === id);
    // Karayolu dışı eski kayıt durum değişikliğiyle sessizce karayoluna çevrilmez; düzenleme formu açıkça sorar.
    if (s.karayolu_disi) { atlanan++; continue; }
    try { await LIN.api("sevkiyatlar/" + encodeURIComponent(id), { yontem: "PUT", govde: { ...s, durum, teslim_suresi_saat: durum === "iptal" ? "" : s.teslim_suresi_saat } }); }
    catch { hata++; }
  }
  const not = atlanan ? ` · ${atlanan} karayolu dışı kayıt atlandı (önce düzenleyin ya da silin)` : "";
  LIN.bildir((hata ? `${hata} sevkiyat güncellenemedi` : "Durumlar güncellendi") + not, hata || atlanan ? "hata" : "basari");
  SV.secili.clear();
  gSevkiyatlar();
}

function sehirSecenekleri(secili, sadeceHizmet = true) {
  const liste = sadeceHizmet ? D.sabit.sehirler.filter((x) => D.ayar.sehirler.includes(x.kod) || x.kod === secili) : D.sabit.sehirler;
  return liste.map((x) => `<option value="${x.kod}" ${x.kod === secili ? "selected" : ""}>${x.ad}</option>`).join("");
}

function tarihIpucu() {
  if (v2Acik()) return `Tarih önemlidir: bugünden itibaren 10 gün içindeki (en geç ${LIN.tarih(isoGun(new Date(Date.now() + 10 * 864e5)))}) sevkiyatlar o günün hava tahminiyle değerlendirilir; daha ileri tarihliler pencere dışında kalır.`;
  return `Tarih önemlidir: hava/yol uyarıları yalnız Ajan 1 veri gününden itibaren ${D.ayar.analiz.tarih_ufku_gun ?? 3} gün içindeki sevkiyatlara uygulanır. 10 günlük hava tahmini için Ayarlar'dan hesap sürümünü değiştirin.`;
}
// #131: araç tipi isteğe bağlıdır; boşsa Ajan 2 yükü taşıyan en küçük aracı seçer.
function aracTipiAlani(secili) {
  const tipler = D.sabit.arac_tipleri || [];
  const tanimsiz = secili && !tipler.some((a) => a.arac_tipi === secili);
  return `<label class="alan"><span>Araç tipi</span><select class="girdi" name="arac_tipi" ${tipler.length || tanimsiz ? "" : "disabled"}>
      <option value="">Otomatik: yükü taşıyan en küçük araç</option>
      ${tipler.map((a) => `<option value="${esc(a.arac_tipi)}" ${a.arac_tipi === secili ? "selected" : ""}>${esc(a.arac_tipi)} · en çok ${LIN.sayi(a.kapasite_kg)} kg</option>`).join("")}
      ${tanimsiz ? `<option value="${esc(secili)}" selected>${esc(secili)} (tabloda yok)</option>` : ""}
    </select><small>${tipler.length ? "Yakıt tüketimi araç ve yük ağırlığına göre hesaplanır." : "Araç tablosu (data/arac_tipleri.csv) henüz yok; araç analizde otomatik seçilir."}</small></label>`;
}

function sevkiyatFormu(s) {
  const yeni = !s;
  const bugun = new Date().toISOString().slice(0, 10);
  const merkez = D.ayar.profil.merkez_sehir;
  s = s || { tarih: bugun, cikis_sehri: merkez, varis_sehri: D.ayar.sehirler.find((x) => x !== merkez), agirlik_kg: 1000, durum: "zamaninda" };
  return LIN.modal({
    baslik: yeni ? "Yeni sevkiyat" : `Sevkiyatı düzenle · ${s.sevkiyat_id}`,
    govde: `<form id="svForm" class="yigin" style="gap:14px">
      <div class="izgara-3">
        <label class="alan"><span>Çıkış şehri</span><select class="girdi" name="cikis_sehri">${sehirSecenekleri(s.cikis_sehri)}</select></label>
        <label class="alan"><span>Varış şehri</span><select class="girdi" name="varis_sehri">${sehirSecenekleri(s.varis_sehri)}</select></label>
        <label class="alan"><span>Sevkiyat tarihi</span><input class="girdi" type="date" name="tarih" value="${esc(s.tarih)}" required></label>
      </div>
      ${s.karayolu_disi ? `<div class="ipucu sari"><span>⚠</span><span>Bu kayıt <b>${esc(eskiModAd(s.tasima_modu))}</b> olarak girilmişti ve şu an analize alınmıyor. Program yalnız karayolu sevkiyatlarıyla çalışır: <b>kaydederseniz karayolu sevkiyatı olarak kaydedilir</b> ve sonraki analize girer. İstemiyorsanız silebilirsiniz.</span></div>` : ""}
      <div class="izgara-2">
        <label class="alan"><span>Ağırlık (kg)</span><input class="girdi" type="number" name="agirlik_kg" min="1" max="60000" value="${esc(s.agirlik_kg)}" required></label>
        <label class="alan"><span>Durum</span><select class="girdi" name="durum">${D.sabit.durumlar.map((d) => `<option value="${d}" ${d === s.durum ? "selected" : ""}>${DURUM_AD[d][0]}</option>`).join("")}</select></label>
      </div>
      ${aracTipiAlani(s.arac_tipi)}
      <div class="ipucu"><span>ℹ️</span><span>Taşıma karayoluyla yapılır. Mesafe, planlanan ücret ve planlanan teslim süresi rota ve ağırlığa göre önerilir; kendi değerlerinizi yazabilirsiniz. Hava, yol ve yakıt etkisi analizde eklenir. ${tarihIpucu()}</span></div>
      <div class="izgara-3">
        <label class="alan"><span>Mesafe (km)</span><input class="girdi" type="number" name="mesafe_km" min="1" value="${esc(s.mesafe_km || "")}"></label>
        <label class="alan"><span>Planlanan ücret (₺)</span><input class="girdi" type="number" step="0.01" min="0.01" name="ucret_tl" value="${esc(s.ucret_tl || "")}"></label>
        <label class="alan"><span>Planlanan teslim süresi (saat)</span><input class="girdi" type="number" step="0.1" min="0.1" name="teslim_suresi_saat" value="${esc(s.teslim_suresi_saat || "")}"></label>
      </div>
      <label class="anahtar"><input type="checkbox" id="otoHesap" ${yeni ? "checked" : ""}> Rota veya ağırlık değişince mesafe/ücret/süreyi yeniden hesapla</label>
    </form>`,
    butonlar: [
      ...(yeni ? [] : [{ etiket: "Sil", sinif: "btn-tehlike", eylem: async () => {
        if (!(await LIN.onayla("Sevkiyatı sil", `${esc(s.sevkiyat_id)} kalıcı olarak silinecek.`, "Sil", true))) return false;
        await LIN.api("sevkiyatlar/sil", { yontem: "POST", govde: { idler: [s.sevkiyat_id] } });
        LIN.bildir("Sevkiyat silindi", "basari"); gSevkiyatlar();
      } }]),
      { etiket: "Vazgeç", deger: null },
      { etiket: yeni ? "Sevkiyatı ekle" : "Kaydet", sinif: "btn-ana", eylem: async (m) => {
        const g = Object.fromEntries(new FormData($("#svForm", m)));
        if (g.durum === "iptal") g.teslim_suresi_saat = "";
        const r = yeni ? await LIN.api("sevkiyatlar", { yontem: "POST", govde: g })
                       : await LIN.api("sevkiyatlar/" + encodeURIComponent(s.sevkiyat_id), { yontem: "PUT", govde: g });
        LIN.bildir(yeni ? `${r.sevkiyat_id} eklendi` : "Sevkiyat güncellendi", "basari");
        if (location.hash.startsWith("#sevkiyatlar")) gSevkiyatlar(); else location.hash = "#sevkiyatlar";
      } },
    ],
    acilinca: (m) => {
      const f = $("#svForm", m);
      const hesapla = async () => {
        if (!$("#otoHesap", m).checked) return;
        const g = Object.fromEntries(new FormData(f));
        if (g.cikis_sehri === g.varis_sehri) return;
        try {
          const t = await LIN.api("sevkiyatlar/tahmin", { yontem: "POST", govde: { cikis: g.cikis_sehri, varis: g.varis_sehri, agirlik: g.agirlik_kg } });
          f.mesafe_km.value = t.mesafe_km; f.ucret_tl.value = t.ucret_tl.toFixed(2);
          if (g.durum !== "iptal") f.teslim_suresi_saat.value = t.teslim_suresi_saat.toFixed(1);
        } catch { /* form doğrulaması kaydederken yapılır */ }
      };
      ["cikis_sehri", "varis_sehri", "agirlik_kg"].forEach((n) => f[n].addEventListener("change", hesapla));
      f.durum.addEventListener("change", () => { f.teslim_suresi_saat.disabled = f.durum.value === "iptal"; });
      f.teslim_suresi_saat.disabled = s.durum === "iptal";
      if (yeni) hesapla();
    },
  });
}

function topluOlusturFormu() {
  const bugun = new Date();
  const iso = (d) => d.toISOString().slice(0, 10);
  const arsivde = D.ayar.analiz.arac === "sahte" && Number(D.ayar.analiz.tarih_ufku_gun ?? 3) > 0;
  const baslangic = arsivde ? new Date(ARSIV_VERI_GUNU + "T12:00:00") : bugun;
  const bitis = new Date(baslangic.getTime() + (arsivde ? Number(D.ayar.analiz.tarih_ufku_gun ?? 3) + 2 : 13) * 864e5);
  return LIN.modal({
    baslik: "Toplu sevkiyat oluştur",
    genis: true,
    govde: `<form id="tpForm" class="yigin" style="gap:16px">
      <div class="izgara-3">
        <label class="alan"><span>Sevkiyat sayısı</span><input class="girdi" type="number" name="adet" min="1" max="500" value="50"></label>
        <label class="alan"><span>Başlangıç tarihi</span><input class="girdi" type="date" name="baslangic" value="${isoGun(baslangic)}"></label>
        <label class="alan"><span>Bitiş tarihi</span><input class="girdi" type="date" name="bitis" value="${isoGun(bitis)}"></label>
      </div>
      ${arsivde ? `<div class="ipucu sari"><span>📅</span><span>Hızlı deneme arşivdeki 2 Aralık verisini kullanır; hava/yol riskini görmek için tarihler bu veri gününün etrafında önerildi (ilk ${D.ayar.analiz.tarih_ufku_gun ?? 3} gün pencere içinde).</span></div>` : ""}
      <div class="alan"><span>Rotalar</span>
        <div class="cip-grup"><label class="cip"><input type="radio" name="rotaTuru" value="sehir" checked>Seçili şehirler arasında</label><label class="cip"><input type="radio" name="rotaTuru" value="rota">Belirli rotalar</label></div></div>
      <div id="sehirSecimi" class="alan"><span>Şehirler</span><div class="cip-grup">${D.sabit.sehirler.map((x) => `<label class="cip"><input type="checkbox" name="sehirler" value="${x.kod}" ${D.ayar.sehirler.includes(x.kod) ? "checked" : ""}>${x.ad}</label>`).join("")}</div></div>
      <div id="rotaSecimi" class="alan gizli"><span>Rotalar (çıkış → varış)</span>
        <div id="rotaListe" class="yigin" style="gap:8px"></div>
        <button type="button" class="btn btn-kucuk" id="rotaEkle" style="justify-self:start;width:max-content">+ Rota ekle</button></div>
      <div class="izgara-4">
        <label class="alan"><span>Gecikmeli oranı (%)</span><input class="girdi" type="number" name="gecikme" min="0" max="90" value="15"></label>
        <label class="alan"><span>İptal oranı (%)</span><input class="girdi" type="number" name="iptal" min="0" max="50" value="3"></label>
        <label class="alan"><span>En az ağırlık (kg)</span><input class="girdi" type="number" name="min_agirlik" min="1" value="100"></label>
        <label class="alan"><span>En çok ağırlık (kg)</span><input class="girdi" type="number" name="max_agirlik" min="1" value="8000"></label>
      </div>
      <label class="anahtar"><input type="checkbox" name="degistir"> Mevcut sevkiyat listesini sil ve yerine bunları koy</label>
    </form>`,
    butonlar: [{ etiket: "Vazgeç", deger: null }, { etiket: "Oluştur", sinif: "btn-ana", eylem: async (m) => {
      const f = $("#tpForm", m);
      const fd = new FormData(f);
      const rotaModu = fd.get("rotaTuru") === "rota";
      const govde = {
        adet: Number(fd.get("adet")), baslangic: fd.get("baslangic"), bitis: fd.get("bitis"),
        sehirler: rotaModu ? [] : fd.getAll("sehirler"),
        rotalar: rotaModu ? $$(".rota-satir", m).map((r) => ({ cikis: $("[data-c]", r).value, varis: $("[data-v]", r).value })) : [],
        gecikme_orani: Number(fd.get("gecikme")) / 100, iptal_orani: Number(fd.get("iptal")) / 100,
        min_agirlik: Number(fd.get("min_agirlik")), max_agirlik: Number(fd.get("max_agirlik")), degistir: fd.get("degistir") === "on",
      };
      if (govde.degistir && !(await LIN.onayla("Listeyi değiştir", "Mevcut tüm sevkiyatlarınız silinip yerine yenileri oluşturulacak. Emin misiniz?", "Evet, değiştir", true))) return false;
      const r = await LIN.api("sevkiyatlar/olustur", { yontem: "POST", govde });
      LIN.bildir(`${r.eklenen} sevkiyat oluşturuldu`, "basari");
      if (location.hash.startsWith("#sevkiyatlar")) gSevkiyatlar(); else location.hash = "#sevkiyatlar";
    } }],
    acilinca: (m) => {
      const rotaSatir = (c = D.ayar.profil.merkez_sehir, v) => {
        const div = document.createElement("div");
        div.className = "rota-satir";
        div.style.cssText = "display:grid;grid-template-columns:1fr 24px 1fr 36px;gap:8px;align-items:center";
        div.innerHTML = `<select class="girdi" data-c>${sehirSecenekleri(c, false)}</select><span style="text-align:center">→</span>
          <select class="girdi" data-v>${sehirSecenekleri(v || D.sabit.sehirler.find((x) => x.kod !== c).kod, false)}</select>
          <button type="button" class="btn btn-kucuk btn-hayalet" aria-label="Rotayı kaldır">✕</button>`;
        div.querySelector("button").onclick = () => div.remove();
        $("#rotaListe", m).appendChild(div);
      };
      rotaSatir();
      $("#rotaEkle", m).onclick = () => rotaSatir();
      $$("input[name=rotaTuru]", m).forEach((r) => (r.onchange = () => {
        const rota = $("input[name=rotaTuru]:checked", m).value === "rota";
        $("#sehirSecimi", m).classList.toggle("gizli", rota);
        $("#rotaSecimi", m).classList.toggle("gizli", !rota);
      }));
    },
  });
}

// İçe aktarma sütunları sunucunun tek listesinden gelir (#134); şablon da aynı listeden üretilir.
function sutunAciklamasi() {
  const sutunlar = D.sabit.ice_aktarma_sutunlari || [];
  return `<div class="tablo-kap"><table class="tablo sutun-tablosu"><thead><tr><th>Sütun</th><th>Zorunlu mu?</th><th>Anlamı</th><th>Örnek</th></tr></thead><tbody>
    ${sutunlar.map((s) => `<tr><td class="mono">${esc(s.ad)}</td><td>${s.zorunlu ? '<span class="rozet kirmizi">Zorunlu</span>' : '<span class="rozet">İsteğe bağlı</span>'}</td><td>${esc(s.aciklama)}</td><td class="mono">${esc(s.ornek)}</td></tr>`).join("")}
  </tbody></table></div>
  <p style="margin:0;font-size:13px"><b>Kabul edilen 8 şehir</b> (dosyada parantez içindeki yazımla): ${D.sabit.sehirler.map((x) => `${esc(x.ad)} <span class="mono">(${esc(x.kod)})</span>`).join(", ")}.
    Taşıma modu sütunu gerekmez; bütün sevkiyatlar karayolu sayılır.</p>
  <p style="margin:0">${sablonLinki("btn btn-kucuk")} <span class="cok-soluk" style="font-size:13px">Yalnız başlık satırını içerir; Excel'de doldurup bu pencereden geri yükleyebilirsiniz.</span></p>`;
}

async function csvIceAktar(e) {
  const dosya = e.target.files[0];
  e.target.value = "";
  if (!dosya) return;
  const metin = await dosya.text();
  const satir = metin.trim().split(/\r?\n/).length - 1;
  const secim = await LIN.modal({
    baslik: `CSV içe aktar · ${dosya.name}`,
    genis: true,
    govde: `<p style="margin:0">${LIN.sayi(satir)} satır bulundu. Virgül ya da noktalı virgülle ayrılmış dosyalar okunur; boş bırakılan isteğe bağlı değerler tahmin edilir.</p>
      ${sutunAciklamasi()}
      <label class="anahtar"><input type="checkbox" id="degistir"> Mevcut listeyi silip yerine bu dosyayı koy</label>
      <label class="anahtar"><input type="checkbox" id="atla" checked> Hatalı satırları atla (yoksa hiçbiri eklenmez)</label>`,
    butonlar: [{ etiket: "Vazgeç", deger: null }, { etiket: "İçe aktar", sinif: "btn-ana", eylem: (m) => ({ degistir: $("#degistir", m).checked, atla: $("#atla", m).checked }) }],
  });
  if (!secim) return;
  try {
    const r = await LIN.api("sevkiyatlar/ice-aktar", { yontem: "POST", govde: { csv: metin, degistir: secim.degistir, hatalilari_atla: secim.atla } });
    LIN.bildir(`${r.eklenen} sevkiyat eklendi${r.atlanan ? `, ${r.atlanan} satır atlandı` : ""}`, r.atlanan ? "" : "basari");
    if (r.hatalar?.length) LIN.modal({ baslik: "Atlanan satırlar", govde: `<ul style="margin:0;padding-left:18px;font-size:13px">${r.hatalar.map((h) => `<li>${esc(h)}</li>`).join("")}</ul>` });
    gSevkiyatlar();
  } catch (h) { LIN.bildir(h.message, "hata"); }
}

// ------------------------------------------------------------ ANALİZ
async function gAnaliz() {
  const [durum] = await Promise.all([LIN.api("analiz/aktif"), verileriYukle({ sevkiyat: true })]);
  D.aktif = durum;
  if (durum && !durum.bitti) analizEkrani(durum);
  else hazirlikEkrani();
}

// Hızlı denemede (sahte) Ajan 1 arşivlenmiş 2 Aralık verisini kopyalar; tarih penceresi bu güne göre işler.
const ARSIV_VERI_GUNU = "2026-12-02";
const isoGun = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
function pencereOnizleme() {
  const a = D.ayar.analiz;
  const ufuk = ufukGun();
  if (!ufuk) return null;
  const ref = a.arac === "sahte" ? ARSIV_VERI_GUNU : isoGun(new Date());
  const son = isoGun(new Date(new Date(ref + "T12:00:00").getTime() + (ufuk - 1) * 864e5));
  const sayi = { ici: 0, disi: 0, gecmis: 0 };
  for (const s of D.sevkiyat || []) {
    if (s.durum === "iptal") continue;
    if (s.tarih < ref) sayi.gecmis++;
    else if (s.tarih <= son) sayi.ici++;
    else sayi.disi++;
  }
  return { ref, son, ufuk, ...sayi };
}

function hazirlikEkrani() {
  const a = D.ayar.analiz;
  const analizDisi = D.sevkiyat.filter((s) => s.karayolu_disi).length;
  const aktif = D.sevkiyat.filter((s) => s.durum !== "iptal" && !s.karayolu_disi).length;
  const sahte = a.arac === "sahte";
  const pn = pencereOnizleme();
  const pencereSatiri = pn
    ? `${LIN.tarih(pn.ref)} – ${LIN.tarih(pn.son)} · <span style="color:var(--ana)">${pn.ici} içinde</span> · ${pn.disi} ufuk dışında · ${pn.gecmis} geçmiş`
    : "Kapalı — tarih puana girmez";
  const pencereUyarisi = pn && aktif && pn.ici === 0 ? `<div class="sonuc-serit hata" style="display:block;font-weight:500">
      <b>Bu analizde hava/yol riski oluşmayacak:</b> aktif sevkiyatlarınızın hiçbiri ${LIN.tarih(pn.ref)} – ${LIN.tarih(pn.son)} tahmin penceresinde değil
      ${sahte ? `(hızlı deneme arşivdeki <b>2 Aralık</b> verisini kullanır)` : ""}. Yalnız yakıt ve operasyonel gecikme puanlanır. Şunlardan birini yapın:
      <ul style="margin:8px 0 0;padding-left:20px">
        ${sahte ? `<li>Ayarlar'dan aracı <b>Claude Code</b> ya da <b>Codex</b> yapın; Ajan 1 bugünün verisini toplar.</li>` : ""}
        <li>Sevkiyat tarihlerini ${LIN.tarih(pn.ref)} – ${LIN.tarih(pn.son)} arasına alın (Toplu oluştur bu aralığı önerir).</li>
        <li>Ayarlar'dan tahmin penceresini <b>0</b> yapın (tarih puana girmez).</li>
      </ul></div>` : "";
  icerik.innerHTML = `
    <div class="sayfa-baslik"><div><h1>Risk analizi</h1><p>Ajan 1 → Ajan 2 → Ajan 3 zincirini kendi sevkiyatlarınızla çalıştırın.</p></div></div>
    <div class="iki-sutun">
      <div class="kart">
        <div class="kart-baslik"><h3>Bu analizde ne olacak?</h3></div>
        <div class="kart-ic yigin" style="gap:14px">
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">İncelenecek sevkiyat</span><b>${LIN.sayi(D.sevkiyat.length - analizDisi)} karayolu (${LIN.sayi(aktif)} aktif)</b></div>
          ${analizDisi ? `<div class="ipucu sari"><span>⚠</span><span>${analizDisiMetni(analizDisi)} <a href="#sevkiyatlar">Sevkiyat listesine git →</a></span></div>` : ""}
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">Ajan aracı</span><b>${esc(ARAC_AD[a.arac] || a.arac)}</b></div>
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">İzinler</span><b>${a.izin_modu === "sor" ? "Her komutta size sorulur" : "Otomatik onaylanır"}</b></div>
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">Kritik risk eşiği</span><b>${a.kritik_esik} puan</b></div>
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">Tarih penceresi</span><b>${pencereSatiri}</b></div>
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">Denetim kuralları</span><b>${[a.max_ort_risk != null ? `ort. risk ≤ ${a.max_ort_risk}` : null, a.zorunlu_kaynaklar.length ? `zorunlu: ${a.zorunlu_kaynaklar.join(", ")}` : null].filter(Boolean).join(" · ") || "varsayılan"}</b></div>
          <div class="cubuk-satir" style="grid-template-columns:200px 1fr"><span class="soluk">Geri gönderme sınırı</span><b>${a.max_red_turu} tur</b></div>
          ${sahte ? `<div class="ipucu sari"><span>⚡</span><span><b>Hızlı deneme modu:</b> yapay zekâ çağrılmaz; Ajan 1 yerine arşivlenmiş gerçek 2 Aralık verisi kullanılır. Ajan 2 ve Ajan 3 sizin sevkiyatlarınızla gerçekten çalışır. Hava/yol uyarıları bu yüzden 2 Aralık'tan itibaren pencere içindeki sevkiyatlara uygulanır. Canlı veri için Ayarlar'dan Claude/Codex seçin.</span></div>`
            : `<div class="ipucu"><span>🌐</span><span>Ajan 1 MGM, KGM ve akaryakıt sayfalarını şimdi tarayıcıyla toplayacak; bu birkaç dakika sürebilir.</span></div>`}
          ${pencereUyarisi}
          <div style="display:flex;gap:10px;flex-wrap:wrap">
            <button class="btn btn-ana btn-buyuk" id="baslatBtn" ${aktif ? "" : "disabled"}>▶ Analizi başlat</button>
            <a class="btn btn-buyuk" href="#ayarlar/analiz">Ayarları değiştir</a>
          </div>
          ${aktif ? "" : '<p class="cok-soluk" style="margin:0">Analiz için en az 1 aktif karayolu sevkiyatı gerekli. <a href="#sevkiyatlar/yeni">Sevkiyat ekleyin →</a></p>'}
        </div>
      </div>
      <div class="kart kart-ic">
        <h3 style="margin:0 0 12px">Zincir nasıl ilerler?</h3>
        <ol style="margin:0;padding-left:20px;display:grid;gap:10px;color:var(--yazi-2);font-size:14px">
          <li><b style="color:var(--yazi)">Ajan 1</b> dış verileri toplar ve sözleşmeye uygun pakete çevirir.</li>
          <li><b style="color:var(--yazi)">Ajan 2</b> sizin sevkiyat listenizi bu veriyle puanlar.</li>
          <li><b style="color:var(--yazi)">Ajan 3</b> puanları ham veriden bağımsız yeniden hesaplar; uyuşmazlıkta işi geri gönderir, uyumluysa müşteri mesajlarını yazar.</li>
          <li>Her ajan bir komut çalıştırmadan önce <b style="color:var(--yazi)">sizden onay</b> ister (izin modu “sor” ise).</li>
        </ol>
      </div>
    </div>
    ${D.aktif && D.aktif.bitti ? `<div style="margin-top:18px">${sonucSeridi(D.aktif)}</div>` : ""}`;
  $("#baslatBtn").onclick = async (e) => {
    e.target.disabled = true;
    try {
      await LIN.api("analiz", { yontem: "POST" });
      D.aktif = await LIN.api("analiz/aktif");
      $("#canliNokta").classList.remove("gizli");
      analizEkrani(D.aktif);
    } catch (h) { LIN.bildir(h.message, "hata"); e.target.disabled = false; }
  };
}

function sonucSeridi(d) {
  const [etiket] = SONUC[d.sonuc] || [d.sonuc];
  const aciklama = { onay: "Zincir tamamlandı, sonuçlar hazır.", durdu: "Zincir kontrollü olarak durdu (geri gönderme sınırı ya da tanınmayan red).", hata: "Zincir hata ile bitti; ayrıntılar terminal çıktısında.", iptal: "Analiz durduruldu." }[d.sonuc] || "";
  return `<div class="sonuc-serit ${d.sonuc}"><span style="font-size:20px">${d.sonuc === "onay" ? "✔" : d.sonuc === "iptal" ? "■" : "✘"}</span>
    <span><b>${esc(etiket)}</b> · ${aciklama} <span style="opacity:.8">(${LIN.sayi(d.sure_sn, 0)} sn)</span></span>
    ${d.kosu ? `<a class="btn btn-kucuk" href="#sonuclar/${esc(d.kosu)}">Sonuçları aç →</a>` : ""}
    <button class="btn btn-kucuk" onclick="hazirlikEkrani()">Yeni analiz</button></div>`;
}

function analizEkrani(d) {
  icerik.innerHTML = `
    <div class="sayfa-baslik"><div><h1>Risk analizi</h1><p id="anAlt"></p></div>
      <div class="eylemler"><button class="btn btn-tehlike" id="durdurBtn">■ Durdur</button></div></div>
    <div class="kart" style="margin-bottom:18px"><div class="adimlar" id="adimlar"></div></div>
    <div id="izinAlan" style="margin-bottom:18px"></div>
    <div id="sonucAlan" style="margin-bottom:18px"></div>
    <div class="iki-sutun-esit">
      <div class="kart"><div class="kart-baslik"><h3>Canlı akış</h3><span class="rozet" id="olaySayi"></span></div><ul class="zaman-cizgisi" id="olaylar"></ul></div>
      <div class="kart"><div class="kart-baslik"><h3>Çekirdek terminal çıktısı</h3><span class="rozet mono" id="kosuAd"></span></div><pre class="terminal" id="terminal"></pre></div>
    </div>`;
  $("#durdurBtn").onclick = async () => {
    if (!(await LIN.onayla("Analizi durdur", "Çalışan ajan zinciri sonlandırılacak. Yarım kalan çıktılar kaydedilmez.", "Durdur", true))) return;
    await LIN.api(`analiz/${D.aktif.kosu_no}/durdur`, { yontem: "POST" });
  };
  let sonIzin = null;
  const guncelle = (d) => {
    D.aktif = d;
    const ADIM = { ajan1: ["Veri toplama", "MGM · KGM · akaryakıt"], ajan2: ["Risk analizi", "sevkiyatlarınız puanlanıyor"], ajan3: ["Denetim ve mesaj", "bağımsız yeniden hesap"] };
    const DURUM = { bekliyor: "Sırada", calisiyor: "Çalışıyor…", tamam: "Tamamlandı", red: "Geri gönderildi", hata: "Hata" };
    $("#adimlar").innerHTML = Object.entries(d.adimlar).map(([k, v], i) => `
      <div class="adim" data-d="${v}"><div class="ust"><span class="daire">${v === "tamam" ? "✓" : v === "hata" ? "!" : v === "red" ? "↩" : i + 1}</span>
        <div><b>Ajan ${i + 1} · ${ADIM[k][0]}</b><div class="cok-soluk" style="font-size:12.5px">${ADIM[k][1]}</div></div></div>
        <p>${DURUM[v]}</p><span class="cubuk-alt"></span></div>`).join("");
    $("#anAlt").textContent = `${ARAC_AD[d.arac] || d.arac} · ${d.bitti ? "bitti" : "çalışıyor"} · ${LIN.sayi(d.sure_sn, 0)} sn`;
    $("#kosuAd").textContent = d.kosu || "";
    $("#durdurBtn").classList.toggle("gizli", d.bitti);
    const izinAnahtar = d.izin ? d.izin.komut + d.izin.baslik : null;
    if (izinAnahtar !== sonIzin) {
      sonIzin = izinAnahtar;
      $("#izinAlan").innerHTML = d.izin ? `
        <div class="izin-kart" role="alertdialog" aria-label="İzin isteği">
          <h3>⚠️ ${esc(d.izin.ajan_ad || "Ajan")} bir komut çalıştırmak istiyor</h3>
          <pre>${esc(d.izin.komut || d.izin.baslik)}</pre>
          <div class="eylemler"><button class="btn btn-ana" id="izinVer">✓ Bir kez izin ver</button><button class="btn btn-tehlike" id="izinRed">✕ Reddet</button>
          <span class="cok-soluk" style="align-self:center;font-size:13px">Komutu okuyun: yalnızca repo içindeki ajan betiklerini çalıştırması beklenir.</span></div>
        </div>` : "";
      if (d.izin) {
        const karar = async (izin) => {
          $$("#izinAlan button").forEach((b) => (b.disabled = true));
          try { await LIN.api(`analiz/${d.kosu_no}/izin`, { yontem: "POST", govde: { izin } }); }
          catch (h) { LIN.bildir(h.message, "hata"); }
        };
        $("#izinVer").onclick = () => karar(true);
        $("#izinRed").onclick = () => karar(false);
        $("#izinVer").focus();
      }
    }
    $("#olaySayi").textContent = `${d.olaylar.length} olay`;
    $("#olaylar").innerHTML = d.olaylar.map((o) => `<li data-t="${o.tur}"><span class="saat">${esc(yerelSaat(o.zaman))}</span><span class="im"></span><span class="metin">${esc(o.metin)}</span></li>`).join("") || '<li><span></span><span></span><span class="cok-soluk">Zincir başlatılıyor…</span></li>';
    const ol = $("#olaylar"); ol.scrollTop = ol.scrollHeight;
    const t = $("#terminal"); const altta = t.scrollTop + t.clientHeight >= t.scrollHeight - 30;
    t.textContent = d.terminal.join("\n");
    if (altta) t.scrollTop = t.scrollHeight;
    $("#sonucAlan").innerHTML = d.bitti ? sonucSeridi(d) : "";
    if (d.bitti) {
      clearInterval(analizZamanlayici);
      $("#canliNokta").classList.add("gizli");
      D.sonOnay = null;
      if (d.sonuc === "onay") LIN.bildir("Analiz tamamlandı", "basari");
    }
  };
  guncelle(d);
  if (!d.bitti) {
    analizZamanlayici = setInterval(async () => {
      try { guncelle(await LIN.api(`analiz/${d.kosu_no}`)); } catch { /* geçici */ }
    }, 1000);
  }
}

// ------------------------------------------------------------ SONUÇLAR
async function sonucGetir(kosu) {
  await verileriYukle({ analiz: true });
  if (!kosu) {
    const son = D.analizler.find((a) => a.sonuc === "onay") || D.analizler.find((a) => a.sonuc !== "calisiyor");
    kosu = son?.kosu;
  }
  if (!kosu) return null;
  return LIN.api("sonuc/" + kosu);
}

function analizSecici(secili, hedef) {
  const liste = D.analizler.filter((a) => a.sonuc !== "calisiyor");
  if (liste.length < 2) return "";
  return `<select class="girdi" style="width:auto;height:36px" onchange="location.hash='#${hedef}/'+this.value" aria-label="Analiz seç">
    ${liste.map((a) => `<option value="${esc(a.kosu)}" ${a.kosu === secili ? "selected" : ""}>${LIN.tarih(a.baslangic, true)} · ${(SONUC[a.sonuc] || [a.sonuc])[0]}</option>`).join("")}</select>`;
}

const bosSonuc = (baslik) => `<div class="sayfa-baslik"><div><h1>${baslik}</h1></div></div>
  <div class="kart bos"><div class="ikon">🧭</div><h3>Henüz tamamlanan analiz yok</h3><p>Analizi başlattığınızda riskli sevkiyatlar ve müşteri mesajları burada listelenir.</p><a class="btn btn-ana" href="#analiz">Analize git</a></div>`;

const RF = { seviye: "", ara: "" };
// Planlanan (kullanıcının girdiği) ve analiz sonrası tahmini değerler yan yana (#130).
function planTahmin(r) {
  const sayiVar = (x) => x !== null && x !== undefined && x !== "";
  const plSure = r.planlanan_teslim_suresi_saat;
  const ek = Number(r.ek_gecikme_saat || 0);
  const sure = r.durum === "iptal" || !sayiVar(r.tahmini_teslim_suresi_saat) ? "—"
    : `${sayiVar(plSure) ? `${LIN.sayi(plSure, 1)} sa → ` : ""}<b>${LIN.sayi(r.tahmini_teslim_suresi_saat, 1)} sa</b>${ek > 0 ? ` <span class="rozet turuncu">+${LIN.sayi(ek, 1)} sa</span>` : ""}`;
  const fark = Number(r.yakit_etkili_ucret_tl || 0) - Number(r.baz_ucret_tl || 0);
  const ucret = `${LIN.sayi(r.baz_ucret_tl, 2)} ₺ → <b>${LIN.sayi(r.yakit_etkili_ucret_tl, 2)} ₺</b>${fark > 0.004 ? ` <span class="rozet sari">+${LIN.sayi(fark, 2)} ₺</span>` : ""}`;
  return `<div class="plan-tahmin">
    <div><span class="etiket">Teslim süresi · planlanan → tahmini</span><span>${sure}</span></div>
    <div><span class="etiket">Ücret · planlanan → yakıt etkili</span><span>${ucret}</span></div></div>`;
}
// Analiz sonrası ayrıntı: sevkiyat/varış günü, hava dayanağı ve güveni, araç ve yakıt, güzergâh fiyatları.
// Ayrıntılar Ajan 2 paketindeki yüksek riskli kayıtlardan gelir; diğer satırlarda yalnız süre dökümü vardır.
// #143: İstanbul seferlerinde kara ve feribot yan yana. Sayılar Ajan 2'den gelir, panel hesaplamaz.
const GECIS_SECENEK = { kara: "Karayolu", feribot: "Feribotlu" };
function sureMetni(dk) {
  if (dk == null || Number.isNaN(Number(dk))) return "—";
  const m = Math.round(Math.abs(Number(dk)));
  return m < 60 ? `${m} dk` : `${Math.floor(m / 60)} sa ${String(m % 60).padStart(2, "0")} dk`;
}
function gecisKarsilastirma(gk) {
  const tl = (v) => (v == null ? "—" : `${LIN.sayi(v, 0)} ₺`);
  const sutun = (ad) => {
    const x = gk[ad];
    const secili = gk.oneri === ad;
    if (!x) return `<td class="cok-soluk">hesaplanamadı${gk.eksik ? `: ${esc(gk.eksik)}` : ""}</td>`;
    return `<td class="${secili ? "gecis-oneri" : ""}">
      <div><b>${GECIS_SECENEK[ad]}</b>${secili ? ` ${rozet(["önerilen", "yesil"])}` : ""}</div>
      <div>${LIN.sayi(x.mesafe_km, 0)} km · ${sureMetni(x.sure_dk)}</div>
      <div>Yakıt ${tl(x.yakit_tl)}${x.yakit_litre != null ? ` <span class="cok-soluk">(${LIN.sayi(x.yakit_litre, 1)} L)</span>` : ""}</div>
      <div>Geçiş ${tl(x.gecis_ucreti_tl)}${(x.gecisler || []).length ? ` <span class="cok-soluk">(${x.gecisler.map(esc).join(", ")})</span>` : ""}</div>
      <div><b>Toplam ${tl(x.toplam_tl)}</b></div></td>`;
  };
  const fark = Number(gk.kar_farki_tl);
  const sureFark = Number(gk.sure_farki_dk);
  // Ucuz olan daha yavaşsa "ancak ... daha geç", değilse "ve ... daha erken" (#143: saatlik maliyet uydurulmaz).
  const ucuzFeribot = fark > 0;  // Ajan 2 kuralı: maliyet eşitse kara
  const ucuzYavas = ucuzFeribot ? sureFark > 0 : sureFark < 0;
  const varsayilanCumle = gk.kara && gk.feribot && !Number.isNaN(fark)
    ? `${ucuzFeribot ? "Feribot" : "Kara"} ${LIN.sayi(Math.abs(fark), 0)} ₺ ucuz${!Number.isNaN(sureFark) && sureFark !== 0 ? (ucuzYavas ? `, ancak en az ${sureMetni(sureFark)} daha geç` : ` ve ${sureMetni(sureFark)} daha erken`) : ""}.`
    : "";
  const cumle = gk.oneri_aciklamasi || varsayilanCumle;
  const siniflar = [["köprü", gk.arac_sinifi?.kopru], ["feribot", gk.arac_sinifi?.feribot]].filter(([, v]) => v);
  const sinif = siniflar.length ? ` · araç sınıfı: ${siniflar.map(([k, v]) => `${k} ${esc(v)}`).join(", ")}` : "";
  const kaynak = (gk.ucret_kaynaklari || []).map((u, i) => `<a class="kaynak-link" href="${esc(u)}" target="_blank" rel="noopener noreferrer">kaynak ${i + 1}</a>`).join(" ");
  return `<div><span class="etiket">Kara mı feribot mu</span><span>
    ${gk.kara || gk.feribot ? `<table class="gecis-tablo"><tr>${sutun("kara")}${sutun("feribot")}</tr></table>` : `<div class="cok-soluk">Karşılaştırma yapılamadı${gk.eksik ? `: ${esc(gk.eksik)}` : ""}.</div>`}
    ${cumle ? `<div><b>${esc(cumle)}</b></div>` : ""}
    <div class="cok-soluk">Ücretler ${gk.ucret_tarihi ? `${LIN.tarih(gk.ucret_tarihi)} tarihli` : "tarihi belirtilmemiş"}${sinif}${kaynak ? ` · ${kaynak}` : ""}. Şirket içi bilgidir, müşteriye gönderilmez.</div>
  </span></div>`;
}

function analizAyrintisi(r, det) {
  const satirlar = [];
  const h = det?.hava;
  if (h) {
    satirlar.push(`<div><span class="etiket">Hava tahmini</span><span>Çıkış ${LIN.tarih(h.cikis_gunu)} · varış ${LIN.tarih(h.varis_gunu)}
      ${rozet(DAYANAK_AD[h.dayanak] || [h.dayanak, ""])} ${rozet(GUVEN_AD[h.guven] || [h.guven, ""])}
      ${h.yol_verisi_kullanildi ? "" : '<span class="cok-soluk">· yol verisi kullanılmadı</span>'}
      ${(h.eksik_tahminler || []).length ? `<span class="cok-soluk">· eksik: ${h.eksik_tahminler.map(esc).join(", ")}</span>` : ""}</span></div>`);
  }
  const y = det?.yakit;
  if (y?.tuketim) {
    const t = y.tuketim;
    satirlar.push(`<div><span class="etiket">Araç ve yakıt</span><span>${esc(t.arac_tipi)}${t.arac_otomatik_secildi ? ' <span class="cok-soluk">(otomatik seçildi)</span>' : ""} ·
      toplam ${LIN.sayi(t.toplam_agirlik_kg)} kg · ${LIN.sayi(t.tuketim_l100km, 1)} L/100 km · <b>${LIN.sayi(t.yakit_litre, 1)} L</b> · yakıt maliyeti <b>${LIN.sayi(t.yakit_maliyeti_tl, 2)} ₺</b>
      ${Math.abs(t.ucrete_eklenen_tl) > 0.004 ? `<span class="rozet ${t.ucrete_eklenen_tl > 0 ? "sari" : "yesil"}">${t.ucrete_eklenen_tl > 0 ? "+" : ""}${LIN.sayi(t.ucrete_eklenen_tl, 2)} ₺ ücrete</span>` : ""}</span></div>`);
  }
  if (y?.durum === "hesaplandi") {
    satirlar.push(`<div><span class="etiket">Güzergâhta motorin · ${LIN.tarih(y.fiyat_tarihi)}</span><span>
      ${y.iller.map((i) => `${esc(sehirAd(i.il))} ${LIN.sayi(i.fiyat_tl, 2)} ₺ ${i.sinif === "normal" ? "" : rozet(YAKIT_SINIF[i.sinif])}`).join(" → ")}
      <span class="cok-soluk">· ortalama ${LIN.sayi(y.normal_fiyat_tl, 2)} ₺${y.guzergah_kapsami === "yalniz_cikis_ve_varis" ? " (yalnız çıkış ve varış ili)" : ""}</span></span></div>`);
  } else if (y?.aciklama) {
    satirlar.push(`<div><span class="etiket">Yakıt fiyatı</span><span>${esc(y.aciklama)}</span></div>`);
  }
  const gk = det?.gecis_karsilastirma;
  if (gk) satirlar.push(gecisKarsilastirma(gk));
  else if (r.gecis_onerisi) satirlar.push(`<div><span class="etiket">Kara mı feribot mu</span><span>${esc(r.gecis_onerisi)} <span class="cok-soluk">· şirket içi bilgidir</span></span></div>`);
  const sure = det?.sure_dokumu?.aciklama || r.sure_aciklamasi;
  if (sure) satirlar.push(`<div><span class="etiket">Süre dökümü</span><span>${esc(sure)}${r.tahmini_varis ? ` · tahmini varış ${LIN.tarih(r.tahmini_varis, true)}` : ""}</span></div>`);
  return satirlar.length ? `<div class="analiz-ayrinti">${satirlar.join("")}</div>` : "";
}

async function gSonuclar(kosu) {
  const s = await sonucGetir(kosu);
  if (!s) { icerik.innerHTML = bosSonuc("Riskli sevkiyatlar"); return; }
  const o = s.ajan2?.ozet || {};
  const a3 = s.ajan3;
  const bd = a3?.bagimsiz_dogrulama;
  const kritikIdler = new Set((a3?.denetlenen_yuksek_riskli_sevkiyatlar || []).map((x) => x.sevkiyat_id));
  const ayrinti = new Map((s.ajan2?.yuksek_riskli_sevkiyatlar || []).map((x) => [x.sevkiyat_id, x]));
  const dag = s.seviye_dagilimi;
  const toplamDag = Object.values(dag).reduce((x, y) => x + y, 0) || 1;
  icerik.innerHTML = `
    <div class="sayfa-baslik">
      <div><h1>Riskli sevkiyatlar <span class="baslik-etiket sonrasi">analiz sonrası</span></h1><p>Analiz sonuçları: planlanan değerlere hava, yol ve yakıt etkisi eklendi. Girdiğiniz liste için <a href="#sevkiyatlar">Sevkiyat listesi</a>.<br>${LIN.tarih(s.kayit?.baslangic, true)} analizi · ${esc(ARAC_AD[s.kayit?.arac] || s.kayit?.arac || "")} · Ajan 1 verisi: ${s.ajan1 ? LIN.tarih(s.ajan1.uretim_zamani) : "—"}</p></div>
      <div class="eylemler">${analizSecici(s.kosu, "sonuclar")}
        ${s.dosyalar.includes("ajan3_rapor.md") ? `<a class="btn" href="/api/dosya/${esc(s.kosu)}/ajan3_rapor.md">⇩ Denetim raporu</a>` : ""}
        ${s.dosyalar.includes("ajan2_risk.csv") ? `<a class="btn" href="/api/dosya/${esc(s.kosu)}/ajan2_risk.csv">⇩ Risk tablosu (CSV)</a>` : ""}
        ${a3 ? `<a class="btn btn-ana" href="#mesajlar/${esc(s.kosu)}">✉ Müşteri mesajları (${a3.musteri_bildirim_mesajlari.length})</a>` : ""}</div>
    </div>
    ${s.redler.length && !a3 ? `<div class="sonuc-serit hata" style="margin-bottom:18px;display:block">${s.redler.map((r) => `<div><b>${esc(r.kaynak_ajan)} → ${esc(r.hedef_ajan)}</b> · <span class="mono">${esc(r.hata_kodu)}</span><br>${esc(r.gerekce)}</div>`).join("<hr style='border:0;border-top:1px solid currentColor;opacity:.2'>")}</div>` : ""}
    <div class="metrikler">
      <div class="kart metrik vurgulu"><div class="etiket">İncelenen</div><div class="deger">${o.toplam_sevkiyat ?? "—"}</div><div class="alt">${o.aktif_sevkiyat ?? "—"} aktif · ${o.iptal_sevkiyat ?? "—"} iptal</div></div>
      <div class="kart metrik"><div class="etiket">Ortalama risk</div><div class="deger">${o.ortalama_risk_puani != null ? LIN.sayi(o.ortalama_risk_puani, 1) : "—"}</div><div class="alt">0–100 ölçeğinde</div></div>
      <div class="kart metrik"><div class="etiket">Yüksek / kritik</div><div class="deger" style="color:var(--kirmizi)">${o.yuksek_ve_kritik_risk_sayisi ?? "—"}</div><div class="alt">puan ≥ 60</div></div>
      <div class="kart metrik"><div class="etiket">Bağımsız denetim</div><div class="deger" style="font-size:20px;color:${bd?.yapildi ? "var(--yesil)" : "var(--yazi-3)"}">${bd?.yapildi ? "✓ Uyumlu" : a3 ? "Yapılmadı" : "—"}</div><div class="alt">${bd?.yapildi ? `${bd.yeniden_hesaplanan_sevkiyat} sevkiyat yeniden hesaplandı` : "Ajan 3 kontrolü"}</div></div>
    </div>
    ${o.hesap_surumu === "v2" ? `<div class="ipucu" style="margin-bottom:18px"><span>🌦️</span><span><b>10 günlük hava tahmini (v2):</b> her sevkiyat kendi gününün tahminiyle puanlandı. Uzak günlerin tahmini daha belirsizdir; kartlardaki güven düzeyine bakın. Yakıt fiyatı tahmin edilmez, bugünün fiyatı kullanılır.</span></div>` : ""}
    ${o.yol_verisi_durumu === "alinamadi" ? `<div class="sonuc-serit hata" style="display:block;font-weight:500;margin-bottom:18px"><b>Yol verisi alınamadı:</b> KGM bülteni bu analizde yoktu. Yol kapanması hesaba katılmadı; bu "kapalı yol yok" anlamına gelmez.</div>` : ""}
    ${(o.reddedilenler || []).length ? `<div class="sonuc-serit hata" style="display:block;font-weight:500;margin-bottom:18px"><b>${o.reddedilenler.length} sevkiyat analize alınmadı:</b>
      <ul style="margin:6px 0 0;padding-left:20px">${o.reddedilenler.slice(0, 10).map((x) => `<li><span class="mono">${esc(x.sevkiyat_id || "")}</span> ${esc(x.neden || x.gerekce || "")}</li>`).join("")}</ul></div>` : ""}
    ${o.tarih_penceresi && o.tarih_penceresi.ufuk_ici === 0 ? `<div class="sonuc-serit hata" style="display:block;font-weight:500;margin-bottom:18px"><b>Hava/yol riski uygulanmadı:</b> hiçbir sevkiyat ${LIN.tarih(o.tarih_penceresi.referans_tarih)} – ${LIN.tarih(o.tarih_penceresi.son_gecerli_tarih)} tahmin penceresinde değildi (${o.tarih_penceresi.ufuk_disi} ufuk dışında, ${o.tarih_penceresi.gecmis} geçmiş). Puanlar yalnız yakıt ve operasyonel gecikmeden geliyor. Canlı veriyle (Claude/Codex) çalıştırın ya da sevkiyat tarihlerini pencereye alın.</div>` : ""}
    ${o.tarih_penceresi ? `<div class="ipucu" style="margin-bottom:18px"><span>📅</span><span><b>Tarih penceresi:</b> hava/yol uyarıları ${LIN.tarih(o.tarih_penceresi.referans_tarih)} – ${LIN.tarih(o.tarih_penceresi.son_gecerli_tarih)} arasındaki sevkiyatlara uygulandı (${o.tarih_penceresi.ufuk_gun} gün).
      <b>${o.tarih_penceresi.ufuk_ici}</b> sevkiyat pencere içinde · <b>${o.tarih_penceresi.ufuk_disi}</b> ufuk dışında · <b>${o.tarih_penceresi.gecmis}</b> geçmiş tarihli${bd?.tarih_penceresi ? " · Ajan 3 aynı kuralla doğruladı" : ""}.</span></div>` : ""}
    <div class="iki-sutun">
      <div class="kart">
        <div class="arac-cubugu">
          <input class="girdi ara" id="rfAra" placeholder="Sevkiyat no veya şehir ara…" value="${esc(RF.ara)}">
          <select class="girdi" id="rfSeviye"><option value="">Riskli (≥ 60)</option><option value="kritik" ${RF.seviye === "kritik" ? "selected" : ""}>Yalnız kritik (≥ 80)</option><option value="esik" ${RF.seviye === "esik" ? "selected" : ""}>Müşteri bildirimi gerekenler (≥ ${a3?.denetim_ozeti?.kritik_esik_puani ?? 65})</option><option value="tum" ${RF.seviye === "tum" ? "selected" : ""}>Tüm sevkiyatlar</option></select>
        </div>
        ${puanRehberi()}
        <div id="riskListe"></div>
      </div>
      <div class="yigin">
        <div class="kart"><div class="kart-baslik"><h3>Risk dağılımı</h3></div><div class="kart-ic">
          ${["kritik", "yuksek", "orta", "dusuk", "iptal"].map((k) => `<div class="cubuk-satir"><span>${SEVIYE[k][0]}</span><div class="cubuk ${SEVIYE[k][1] || "gri"}"><span style="width:${((dag[k] || 0) / toplamDag) * 100}%"></span></div><span class="sag sayi">${dag[k] || 0}</span></div>`).join("")}
        </div></div>
        <div class="kart"><div class="kart-baslik"><h3>En riskli rotalar</h3></div><div class="kart-ic">
          ${(o.en_riskli_rotalar || []).map((r) => `<div class="cubuk-satir" style="grid-template-columns:170px 1fr 44px"><span>${rotaMetin(r.rota)}</span><div class="cubuk ${riskSinif(r.ortalama_risk_puani)}"><span style="width:${r.ortalama_risk_puani}%"></span></div><span class="sag sayi">${LIN.sayi(r.ortalama_risk_puani, 0)}</span></div>`).join("") || '<p class="cok-soluk" style="margin:0">—</p>'}
          <p class="cok-soluk" style="font-size:12px;margin:8px 0 0">Rota ortalama risk puanı (aktif sevkiyatlar).</p></div></div>
        <div class="kart"><div class="kart-baslik"><h3>Dayanak kaynaklar</h3></div><div class="kart-ic" style="display:grid;gap:8px">
          ${(s.ajan2?.kaynaklar || []).slice(0, 8).map((k) => `<div style="display:flex;gap:8px;align-items:center;font-size:13px"><span class="rozet ${k.kaynak === "MGM" ? "turuncu" : k.kaynak === "KGM" ? "mavi" : "sari"}">${esc(k.kaynak)}</span><a class="kaynak-link" href="${esc(k.kaynak_url)}" target="_blank" rel="noopener noreferrer">${esc(new URL(k.kaynak_url).hostname)}</a><span class="cok-soluk" style="margin-left:auto">${esc(k.erisim_tarihi || "")}</span></div>`).join("") || '<p class="cok-soluk" style="margin:0">—</p>'}
        </div></div>
      </div>
    </div>`;

  const esik = a3?.denetim_ozeti?.kritik_esik_puani ?? 65;
  const ciz = () => {
    const ara = RF.ara.toLocaleLowerCase("tr");
    const liste = s.risk_tablosu.filter((r) =>
      (RF.seviye === "tum" || (RF.seviye === "kritik" ? r.risk_puani >= 80 : RF.seviye === "esik" ? r.risk_puani >= esik : r.risk_puani >= 60)) &&
      (!ara || `${r.sevkiyat_id} ${rotaMetin(r.rota)}`.toLocaleLowerCase("tr").includes(ara)))
      .sort((a, b) => b.risk_puani - a.risk_puani || a.sevkiyat_id.localeCompare(b.sevkiyat_id));
    $("#riskListe").innerHTML = liste.length ? liste.slice(0, 200).map((r) => {
      const det = ayrinti.get(r.sevkiyat_id);
      const kaynaklar = (det?.dayanak_kaynaklar || []).filter((k) => k.kaynak !== "AKARYAKIT" || r.risk_nedenleri.includes("yuksek_akaryakit_maliyeti"));
      return `<div class="risk-kart">
        <div class="puan-daire" style="background:color-mix(in srgb, ${riskRenk(r.risk_puani)} 14%, transparent);color:${riskRenk(r.risk_puani)}"><div style="text-align:center">${r.durum === "iptal" ? "—" : r.risk_puani}<small>${(SEVIYE[r.risk_seviyesi] || [r.risk_seviyesi])[0]}</small></div></div>
        <div style="min-width:0">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b class="mono">${esc(r.sevkiyat_id)}</b><b>${rotaMetin(r.rota)}</b><span class="cok-soluk">${LIN.tarih(r.tarih)}${r.tasima_modu && r.tasima_modu !== "kara" ? ` · ${esc(eskiModAd(r.tasima_modu))} (eski analiz)` : ""}</span>
            ${kritikIdler.has(r.sevkiyat_id) ? '<span class="rozet kirmizi">Müşteri bildirimi</span>' : ""}</div>
          ${planTahmin(r)}
          ${puanDokumu(r, det)}
          ${analizAyrintisi(r, det)}
          <div class="neden-liste">${r.risk_nedenleri.map((n) => rozet(nedenMetni(n))).join("")}</div>
          ${kaynaklar.length ? `<div style="margin-top:8px;display:flex;gap:12px;flex-wrap:wrap">${[...new Map(kaynaklar.map((k) => [k.kaynak_url + k.detay, k])).values()].slice(0, 4).map((k) => `<a class="kaynak-link" href="${esc(k.kaynak_url)}" target="_blank" rel="noopener noreferrer">↗ ${esc(k.kaynak)}: ${esc(k.detay)}</a>`).join("")}</div>` : ""}
        </div>
        <div></div></div>`;
    }).join("") + (liste.length > 200 ? `<p class="cok-soluk" style="padding:12px 18px;margin:0">İlk 200 kayıt gösteriliyor; tamamı için CSV'yi indirin.</p>` : "")
      : `<div class="bos"><div class="ikon">✅</div><h3>Bu filtreye uyan sevkiyat yok</h3><p>Filtreyi “Tüm sevkiyatlar” yaparak hepsini görebilirsiniz.</p></div>`;
  };
  $("#rfAra").oninput = (e) => { RF.ara = e.target.value; ciz(); };
  $("#rfSeviye").onchange = (e) => { RF.seviye = e.target.value; ciz(); };
  ciz();
}

// ------------------------------------------------------------ MESAJLAR
function mesajHtml(metin) {
  return esc(metin)
    .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
}
// Ajan 3'ün LIN imzasını şirketin imzası ve iletişim bilgileriyle değiştirir (markdown korunur).
function mesajImzali(metin, imza) {
  let m = metin.replace(/Logistics Intelligence Network \(LIN\) operasyon merkezimiz/, `${D.ayar.profil.ad} operasyon merkezimiz`);
  if (imza) m = m.replace(/Logistics Intelligence Network \(LIN\) — Operasyonel İletişim Merkezi/, imza);
  const iletisim = [D.ayar.profil.telefon, D.ayar.profil.eposta_iletisim].filter(Boolean).join(" · ");
  return iletisim ? `${m}\n${iletisim}` : m;
}
function mesajDuzMetin(metin, imza) {
  return mesajImzali(metin, imza).replace(/\*\*(.+?)\*\*/g, "$1").replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, "$1: $2");
}

async function gMesajlar(kosu) {
  const s = await sonucGetir(kosu);
  if (!s || !s.ajan3) { icerik.innerHTML = bosSonuc("Müşteri mesajları"); return; }
  const mesajlar = s.ajan3.musteri_bildirim_mesajlari;
  const imza = D.ayar.profil.imza;
  icerik.innerHTML = `
    <div class="sayfa-baslik">
      <div><h1>Müşteri mesajları</h1><p>${mesajlar.length} sevkiyat için kaynak bağlantılı bilgilendirme metni · kritik eşik ${s.ajan3.denetim_ozeti.kritik_esik_puani} puan</p></div>
      <div class="eylemler">${analizSecici(s.kosu, "mesajlar")}<button class="btn" id="hepsiniKopyala" ${mesajlar.length ? "" : "disabled"}>⧉ Tümünü kopyala</button></div>
    </div>
    <div class="ipucu" style="margin-bottom:18px"><span>✍️</span><span>Kopyalanan metinlerde imza olarak <b>${esc(imza || "LIN varsayılanı")}</b> kullanılır${D.ayar.profil.telefon || D.ayar.profil.eposta_iletisim ? " ve iletişim bilgileriniz eklenir" : ""}. <a href="#ayarlar">Ayarlar'dan değiştirin</a>. Mesajlar otomatik gönderilmez.</span></div>
    <div class="kart">${mesajlar.length ? mesajlar.map((m, i) => `
      <div class="mesaj-kart">
        <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
          <b class="mono">${esc(m.sevkiyat_id)}</b><b>${rotaMetin(m.rota)}</b><span class="cok-soluk">${LIN.tarih(m.planlanan_tarih)}</span>
          <span class="rozet turuncu">+${LIN.sayi(m.ek_gecikme_saat, 1)} sa gecikme riski</span>
          <span style="margin-left:auto;display:flex;gap:8px"><button class="btn btn-kucuk" data-goster="${i}">Önizle</button><button class="btn btn-kucuk btn-ana" data-kopyala="${i}">⧉ Kopyala</button></span>
        </div>
        <div class="mesaj-metin gizli" id="mesaj${i}">${mesajHtml(mesajImzali(m.musteri_mesaji_metni, imza))}</div>
      </div>`).join("") : '<div class="bos"><div class="ikon">🎉</div><h3>Bildirim gerektiren sevkiyat yok</h3><p>Bu analizde hiçbir sevkiyat kritik eşiği aşmadı.</p></div>'}</div>`;
  const kopyala = async (metin, bildirim) => {
    try { await navigator.clipboard.writeText(metin); LIN.bildir(bildirim, "basari"); }
    catch { LIN.modal({ baslik: "Metni kopyalayın", govde: `<textarea class="girdi" rows="14" readonly>${esc(metin)}</textarea>` }); }
  };
  $$("[data-goster]").forEach((b) => (b.onclick = () => { const el = $("#mesaj" + b.dataset.goster); el.classList.toggle("gizli"); b.textContent = el.classList.contains("gizli") ? "Önizle" : "Gizle"; }));
  $$("[data-kopyala]").forEach((b) => (b.onclick = () => kopyala(mesajDuzMetin(mesajlar[b.dataset.kopyala].musteri_mesaji_metni, imza), "Mesaj panoya kopyalandı")));
  if ($("#hepsiniKopyala")) $("#hepsiniKopyala").onclick = () => kopyala(mesajlar.map((m) => `### ${m.sevkiyat_id} · ${rotaMetin(m.rota)}\n\n${mesajDuzMetin(m.musteri_mesaji_metni, imza)}`).join("\n\n---\n\n"), `${mesajlar.length} mesaj kopyalandı`);
}

// ------------------------------------------------------------ GEÇMİŞ
async function gGecmis() {
  await verileriYukle({ analiz: true });
  const l = D.analizler;
  icerik.innerHTML = `
    <div class="sayfa-baslik"><div><h1>Analiz geçmişi</h1><p>Her koşunun çıktıları <span class="mono">runs/</span> klasöründe saklanır.</p></div><a class="btn btn-ana" href="#analiz">Yeni analiz ▶</a></div>
    <div class="kart">${l.length ? `<div class="tablo-kap"><table class="tablo"><thead><tr><th>Tarih</th><th>Sonuç</th><th>Araç</th><th class="sag">Süre</th><th class="sag">İncelenen</th><th class="sag">Ort. risk</th><th class="sag">Yüksek risk</th><th class="sag">Mesaj</th><th>Red turu</th><th></th></tr></thead><tbody>
      ${l.map((a) => `<tr><td>${LIN.tarih(a.baslangic, true)}</td><td>${rozet(SONUC[a.sonuc] || [a.sonuc, ""])}</td><td>${esc(ARAC_AD[a.arac] || a.arac)}</td>
        <td class="sag">${LIN.sayi(a.sure_sn, 0)} sn</td><td class="sag">${a.ozet?.toplam ?? "—"}</td><td class="sag">${a.ozet?.ortalama_risk != null ? LIN.sayi(a.ozet.ortalama_risk, 1) : "—"}</td>
        <td class="sag">${a.ozet?.yuksek_riskli ?? "—"}</td><td class="sag">${a.ozet?.mesaj_sayisi ?? "—"}</td><td>${a.red_turu || 0}</td>
        <td class="sag">${a.sonuc === "calisiyor" ? '<a class="btn btn-kucuk" href="#analiz">İzle</a>' : `<a class="btn btn-kucuk" href="#sonuclar/${esc(a.kosu)}">Aç</a> <a class="btn btn-kucuk btn-hayalet" href="/api/dosya/${esc(a.kosu)}/oturum.jsonl" title="Oturum kaydını indir">⇩ Kayıt</a>`}</td></tr>`).join("")}
      </tbody></table></div>` : '<div class="bos"><div class="ikon">🗂️</div><h3>Henüz analiz yok</h3><p>İlk analizinizi başlattığınızda burada listelenir.</p></div>'}</div>`;
}

// ------------------------------------------------------------ AYARLAR
async function gAyarlar(bolum) {
  D.ayar = await LIN.api("ayarlar");
  const a = D.ayar;
  const p = a.profil;
  const an = a.analiz;
  const demo = a.hesap.demo;
  icerik.innerHTML = `
    <div class="sayfa-baslik"><div><h1>Ayarlar</h1><p>Şirket bilgileriniz, hizmet bölgeniz ve analiz kurallarınız.</p></div></div>
    <div class="kart kart-ic" style="padding-top:4px;padding-bottom:4px">
      <div class="ayar-bolum" id="profil">
        <div><h3>Şirket profili</h3><p>Panelde ve müşteri mesajlarının imzasında kullanılır.</p></div>
        <form class="ayar-form" id="profilForm">
          <div class="izgara-2">
            <label class="alan"><span>Şirket adı</span><input class="girdi" name="ad" value="${esc(p.ad)}" maxlength="80" required></label>
            <label class="alan"><span>Faaliyet alanı</span><input class="girdi" name="sektor" value="${esc(p.sektor)}" maxlength="80"></label>
          </div>
          <div class="izgara-3">
            <label class="alan"><span>Merkez şehir</span><select class="girdi" name="merkez_sehir">${sehirSecenekleri(p.merkez_sehir, false)}</select></label>
            <label class="alan"><span>Müşteri hattı</span><input class="girdi" name="telefon" value="${esc(p.telefon)}" maxlength="30" placeholder="0 (312) 000 00 00"></label>
            <label class="alan"><span>Destek e-postası</span><input class="girdi" type="email" name="eposta_iletisim" value="${esc(p.eposta_iletisim)}" maxlength="120"></label>
          </div>
          <label class="alan"><span>Müşteri mesajı imzası</span><input class="girdi" name="imza" value="${esc(p.imza)}" maxlength="160"><small>Kopyalanan mesajlarda LIN imzasının yerine geçer.</small></label>
          <div class="eylemler"><button class="btn btn-ana">Profili kaydet</button></div>
        </form>
      </div>

      <div class="ayar-bolum" id="sehirler">
        <div><h3>Hizmet bölgesi</h3><p>Sevkiyat formunda ve toplu oluşturmada önerilen şehirler. Risk eşleştirmesi bu 8 merkez için yapılır.</p></div>
        <form class="ayar-form" id="sehirForm">
          <div class="cip-grup">${D.sabit.sehirler.map((x) => `<label class="cip"><input type="checkbox" name="sehirler" value="${x.kod}" ${a.sehirler.includes(x.kod) ? "checked" : ""}>${x.ad}</label>`).join("")}</div>
          <div class="eylemler"><button class="btn btn-ana">Bölgeyi kaydet</button></div>
        </form>
      </div>

      <div class="ayar-bolum" id="analiz">
        <div><h3>Analiz ve denetim</h3><p>Ajan zincirinin hangi araçla, hangi kurallarla çalışacağı. Kurallar Ajan 3'ün komutuna parametre olarak geçer.</p></div>
        <form class="ayar-form" id="analizForm">
          <div class="izgara-2">
            <label class="alan"><span>Ajan aracı</span><select class="girdi" name="arac">${D.sabit.araclar.map((x) => `<option value="${x}" ${x === an.arac ? "selected" : ""}>${esc(ARAC_AD[x] || x)}</option>`).join("")}</select>
              <small>“Hızlı deneme” yapay zekâ çağırmaz; diğerleri bu bilgisayarda oturum açılmış ACP aracını kullanır.</small></label>
            <label class="alan"><span>Komut izinleri</span><select class="girdi" name="izin_modu"><option value="sor" ${an.izin_modu === "sor" ? "selected" : ""}>Her komutta bana sor (önerilen)</option><option value="evet" ${an.izin_modu === "evet" ? "selected" : ""}>Otomatik onayla</option></select></label>
          </div>
          <div class="izgara-3">
            <label class="alan"><span>Müşteri bildirimi eşiği</span><input class="girdi" type="number" name="kritik_esik" min="1" max="100" value="${an.kritik_esik}"><small>Bu puan ve üstü için mesaj yazılır.</small></label>
            <label class="alan"><span>Ortalama risk üst sınırı</span><input class="girdi" type="number" name="max_ort_risk" min="0" max="100" step="0.1" value="${an.max_ort_risk ?? ""}" placeholder="kapalı"><small>Aşılırsa Ajan 3 reddeder.</small></label>
            <label class="alan"><span>Geri gönderme sınırı</span><input class="girdi" type="number" name="max_red_turu" min="0" max="5" value="${an.max_red_turu}"><small>Red turu sayısı.</small></label>
          </div>
          <label class="alan"><span>Hava ve yakıt hesabı</span><select class="girdi" name="hesap_surumu">
              <option value="v2" ${an.hesap_surumu === "v2" ? "selected" : ""}>10 günlük hava tahmini (v2, önerilen): sevkiyat gününün tahmini, güzergâh yakıt fiyatı, araç ağırlığı, İstanbul'da kara/feribot karşılaştırması</option>
              <option value="v1" ${an.hesap_surumu !== "v2" ? "selected" : ""}>Bugünkü uyarılar (v1): yalnız MGM uyarısı + KGM bülteni, tahmin penceresiyle</option>
            </select><small>v2'de tahmin penceresi bugün + 10 gündür ve aşağıdaki pencere ayarı kullanılmaz. Ajan 3 her iki hesabı da ham veriden bağımsız denetler.</small></label>
          <div class="izgara-2">
            <label class="alan"><span>Tahmin penceresi (gün)</span><input class="girdi" type="number" name="tarih_ufku_gun" min="0" max="14" value="${an.tarih_ufku_gun ?? 3}"><small>Hava/yol uyarıları Ajan 1 veri gününden itibaren bu kadar gün içindeki sevkiyatlara uygulanır. 0 = kapalı.</small></label>
            <label class="alan"><span>Ajan 2 paketi en fazla kaç günlük olabilir?</span><input class="girdi" type="number" name="max_yas_gun" min="1" max="30" value="${an.max_yas_gun}"></label>
            <div class="alan"><span>Zorunlu veri kaynakları</span><div class="cip-grup">${["MGM", "KGM", "AKARYAKIT"].map((k) => `<label class="cip"><input type="checkbox" name="zorunlu_kaynaklar" value="${k}" ${an.zorunlu_kaynaklar.includes(k) ? "checked" : ""}>${k}</label>`).join("")}</div><small>Eksikse iş Ajan 1'e geri gönderilir.</small></div>
          </div>
          <div class="eylemler"><button class="btn btn-ana">Analiz ayarlarını kaydet</button></div>
        </form>
      </div>

      <div class="ayar-bolum">
        <div><h3>Hesap</h3><p>${demo ? "Demo hesabının şifresi yoktur." : `Giriş e-postası: <b>${esc(a.hesap.eposta)}</b> · sevkiyat kodu <span class="mono">SVK-${esc(a.hesap.kod)}-…</span>`}</p></div>
        ${demo ? `<div class="ayar-form"><p style="margin:0" class="soluk">Demo şirketi örnek karayolu sevkiyatlarıyla gelir. Sıfırlarsanız sevkiyat listesi ve analiz geçmişi başlangıç hâline döner.</p><div class="eylemler"><button class="btn" id="demoSifirla">↺ Demoyu sıfırla</button></div></div>`
        : `<form class="ayar-form" id="sifreForm">
          <div class="izgara-2">
            <label class="alan"><span>Mevcut şifre</span><input class="girdi" type="password" name="eski" autocomplete="current-password" required></label>
            <label class="alan"><span>Yeni şifre</span><input class="girdi" type="password" name="yeni" minlength="8" autocomplete="new-password" required></label>
          </div>
          <div class="eylemler"><button class="btn">Şifreyi değiştir</button></div>
        </form>`}
      </div>

      ${demo ? "" : `<div class="ayar-bolum">
        <div><h3 style="color:var(--kirmizi)">Hesabı sil</h3><p>Şirket hesabınız, sevkiyatlarınız ve ayarlarınız bu bilgisayardan silinir. Geri alınamaz.</p></div>
        <div class="ayar-form"><div class="tehlike-bolge"><button class="btn btn-tehlike" id="hesapSil">Şirket hesabını sil…</button></div></div>
      </div>`}
    </div>`;

  const kaydet = async (govde, mesaj) => {
    await LIN.api("ayarlar", { yontem: "PUT", govde });
    await sirketBasligi();
    LIN.bildir(mesaj, "basari");
  };
  const formu = (id, f) => $(id).addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector("button");
    btn.disabled = true;
    try { await f(new FormData(e.target)); } catch (h) { LIN.bildir(h.message, "hata"); } finally { btn.disabled = false; }
  });
  formu("#profilForm", (fd) => kaydet({ profil: Object.fromEntries(fd) }, "Profil kaydedildi"));
  formu("#sehirForm", (fd) => kaydet({ sehirler: fd.getAll("sehirler") }, "Hizmet bölgesi kaydedildi"));
  formu("#analizForm", (fd) => kaydet({ analiz: {
    arac: fd.get("arac"), izin_modu: fd.get("izin_modu"), kritik_esik: fd.get("kritik_esik"), max_ort_risk: fd.get("max_ort_risk"),
    max_red_turu: fd.get("max_red_turu"), max_yas_gun: fd.get("max_yas_gun"), tarih_ufku_gun: fd.get("tarih_ufku_gun"), hesap_surumu: fd.get("hesap_surumu"), zorunlu_kaynaklar: fd.getAll("zorunlu_kaynaklar"),
  } }, "Analiz ayarları kaydedildi"));
  if ($("#sifreForm")) formu("#sifreForm", async (fd) => {
    await LIN.api("sifre", { yontem: "POST", govde: Object.fromEntries(fd) });
    $("#sifreForm").reset();
    LIN.bildir("Şifre değiştirildi", "basari");
  });
  if ($("#demoSifirla")) $("#demoSifirla").onclick = async () => {
    if (!(await LIN.onayla("Demoyu sıfırla", "Demo şirketinin sevkiyat listesi ve analiz geçmişi başlangıç hâline dönecek.", "Sıfırla", true))) return;
    await LIN.api("demo-sifirla", { yontem: "POST" });
    D.sevkiyat = null; D.sonOnay = null;
    LIN.bildir("Demo sıfırlandı", "basari");
    location.hash = "#genel";
  };
  if ($("#hesapSil")) $("#hesapSil").onclick = () => LIN.modal({
    baslik: "Şirket hesabını sil",
    govde: `<p style="margin:0">Bu işlem <b>${esc(p.ad)}</b> hesabını, tüm sevkiyatlarını ve ayarlarını kalıcı olarak siler. Onaylamak için şifrenizi girin.</p>
      <label class="alan"><span>Şifre</span><input class="girdi" type="password" id="silSifre" autocomplete="current-password"></label>`,
    butonlar: [{ etiket: "Vazgeç", deger: null }, { etiket: "Kalıcı olarak sil", sinif: "btn-tehlike", eylem: async (m) => {
      await LIN.api("hesap-sil", { yontem: "POST", govde: { sifre: $("#silSifre", m).value } });
      location.href = "/";
    } }],
  });
  if (bolum && $("#" + bolum)) $("#" + bolum).scrollIntoView({ behavior: "smooth", block: "start" });
}

const GORUNUMLER = { genel: gGenel, sevkiyatlar: gSevkiyatlar, analiz: gAnaliz, sonuclar: gSonuclar, mesajlar: gMesajlar, gecmis: gGecmis, ayarlar: gAyarlar };
baslat();
