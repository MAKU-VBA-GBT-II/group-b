#!/usr/bin/env node
// LIN Çekirdek v2: 3 ajanlık zincir, geri gönderme döngüsü ve terminal arayüzü (İnşa Haftası 2, #85)
//
// Kullanıcı tek bir iş verir. Çekirdek seçilen Zed ACP aracını bir kez başlatır ve
// config.json'daki "ajanlar" sırasıyla (Ajan 1 -> Ajan 2 -> Ajan 3) her ajan için ayrı bir
// session/new + session/prompt açar. Her adımdan sonra çıktıyı docs/mesaj-bicimi.md'ye göre
// kendisi denetler:
//   - ajan red zarfı yazdıysa (durum: red) işi zarftaki hedef_ajan'a gerekçesiyle geri gönderir,
//   - çıktı eksik/bozuksa Çekirdek kendi red zarfını üretip aynı ajanı yeniden çalıştırır,
//   - red turu max_red_turu'yu aşarsa çökmeden durur, gerekçeyi ve son durumu gösterir.
// Ara dosyalar ve tek birleşik oturum kaydı runs/<oturum-id>/ altına yazılır.
//
// Kullanım:
//   node cekirdek/cekirdek.mjs                                   # etkileşimli: araç seçimi + iş girişi
//   node cekirdek/cekirdek.mjs --arac claude "iş metni"
//   node cekirdek/cekirdek.mjs --arac sahte --izin evet          # yapay zekâ olmadan zincir testi
//   node cekirdek/cekirdek.mjs --ek ajan3="--max-ort-risk 10"    # ajan betiğine ek argüman
//
// İnşa Haftası 3 (#102): ACP alt süreci repo içindeki .venv'i PATH'in başında ve PYTHONUTF8=1 ile görür;
// ajan komutlarındaki {python} bu .venv Python'una çözülür. Önerilen başlatma: python baslat.py
//
// Bağımlılık yok: yalnızca Node.js >= 18. API anahtarı kullanılmaz; ACP aracı kullanıcının
// yerel oturumuyla (ör. `claude` girişi) çalışır.

import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { readFileSync, writeFileSync, mkdirSync, appendFileSync, existsSync, renameSync, copyFileSync, readdirSync, statSync } from "node:fs";
import { resolve, dirname, isAbsolute, join, relative, delimiter, extname } from "node:path";
import { homedir } from "node:os";
import { fileURLToPath } from "node:url";
import { yolDenetle, ortamTemizle } from "./guvenlik.mjs";

const PROTOKOL_SURUMU = 1;
const BURASI = dirname(fileURLToPath(import.meta.url));
let bitiyor = false;
let iptalIstendi = false; // yalnızca Ctrl+C ile true olur
let reddedilenIzin = 0; // o anki ajan adımında reddedilen izin isteği sayısı
const CIKIS = { onay: 0, hata: 1, kullanim: 2, kontrollu_durus: 3, iptal: 130 };

// ---------- argümanlar ve ayar ----------
function argumanlariAyristir(argv) {
  const sonuc = { ayar: join(BURASI, "config.json"), arac: null, izin: null, maxRed: null, zamanAsimi: null, ek: {}, is: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--ayar") sonuc.ayar = argv[++i];
    else if (a === "--arac") sonuc.arac = argv[++i];
    else if (a === "--izin") sonuc.izin = argv[++i];
    else if (a === "--max-red") sonuc.maxRed = Number(argv[++i]);
    else if (a === "--zaman-asimi") sonuc.zamanAsimi = Number(argv[++i]);
    else if (a === "--ek") {
      const [anahtar, ...deger] = String(argv[++i]).split("=");
      sonuc.ek[anahtar] = deger.join("=");
    } else if (a === "-h" || a === "--help") sonuc.yardim = true;
    else sonuc.is.push(a);
  }
  return sonuc;
}

const arg = argumanlariAyristir(process.argv.slice(2));
if (arg.yardim) {
  console.log(`Kullanım: node cekirdek/cekirdek.mjs [seçenekler] ["iş metni"]
  --arac ad          config.json'daki ACP aracı (claude, codex, vibe, sahte)
  --izin kip         sor (varsayılan) | evet | hayir
  --max-red n        en fazla kaç red turu (varsayılan: config max_red_turu)
  --zaman-asimi sn   her ajan adımı için süre sınırı, 0 = kapalı (varsayılan: config zaman_asimi_sn)
  --ek ajanN="..."   o ajanın betiğine eklenecek argümanlar (ör. --ek ajan3="--max-ort-risk 10")
  --ayar dosya       başka bir config.json
İş metni ve araç verilmezse ve terminal etkileşimliyse ikisi de sorulur.`);
  process.exit(0);
}

const ayarYolu = resolve(arg.ayar);
const ayar = JSON.parse(readFileSync(ayarYolu, "utf8"));
const ayarDizini = dirname(ayarYolu);
const yolCoz = (p) => (isAbsolute(p) ? p : resolve(ayarDizini, p));
const calismaDizini = yolCoz(ayar.calisma_dizini || "..");
// Prompt'larda ve ekranda repo köküne göre göreli, / ayraçlı yol gösteriyoruz.
const goreli = (p) => relative(calismaDizini, p).split("\\").join("/");

const ajanlar = ayar.ajanlar || [];
if (!ajanlar.length) {
  console.error("Hata: config.json içinde \"ajanlar\" listesi yok.");
  process.exit(CIKIS.kullanim);
}
const izinModu = arg.izin || ayar.izin_modu || "sor";
if (!["sor", "evet", "hayir"].includes(izinModu)) {
  console.error(`Hata: izin_modu "sor", "evet" veya "hayir" olmalı (verilen: ${izinModu})`);
  process.exit(CIKIS.kullanim);
}
const maxRed = Number.isInteger(arg.maxRed) ? arg.maxRed : Number(ayar.max_red_turu ?? 2);
if (arg.zamanAsimi !== null && !(arg.zamanAsimi >= 0)) {
  console.error("Hata: --zaman-asimi 0 veya pozitif bir saniye olmalı");
  process.exit(CIKIS.kullanim);
}
for (const k of Object.keys(arg.ek)) {
  if (!ajanlar.some((a) => a.anahtar === k)) {
    console.error(`Hata: --ek ${k}=… tanımsız ajan. Tanımlı: ${ajanlar.map((a) => a.anahtar).join(", ")}`);
    process.exit(CIKIS.kullanim);
  }
}

// ---------- terminal ----------
const renkli = process.stdout.isTTY;
const r = (kod) => (s) => (renkli ? `\x1b[${kod}m${s}\x1b[0m` : s);
const renk = { gri: r(90), sari: r(33), yesil: r(32), kirmizi: r(31), mavi: r(36), kalin: r(1) };

// Kullanıcı girdisi: satırları kuyruğa alır, böylece borudan (pipe) gelen cevaplar da kaybolmaz.
const girdiSatirlari = [];
const girdiBekleyenler = [];
let girdiKapandi = false;
const rl = createInterface({ input: process.stdin, terminal: false });
rl.on("line", (s) => (girdiBekleyenler.length ? girdiBekleyenler.shift()(s) : girdiSatirlari.push(s)));
rl.on("close", () => {
  girdiKapandi = true;
  while (girdiBekleyenler.length) girdiBekleyenler.shift()(null);
});
function satirOku(soru) {
  process.stdout.write(soru);
  if (girdiSatirlari.length) return Promise.resolve(girdiSatirlari.shift());
  if (girdiKapandi) return Promise.resolve(null);
  return new Promise((res) => girdiBekleyenler.push(res));
}

let satirBasi = true;
function yaz(metin) {
  process.stdout.write(metin);
  satirBasi = metin.endsWith("\n");
}
function satir(metin = "") {
  if (!satirBasi) process.stdout.write("\n");
  console.log(metin);
  satirBasi = true;
}

// ---------- iş girişi ve araç seçimi ----------
const etkilesimli = process.stdin.isTTY && !arg.arac && !arg.is.length;
let aracAdi = arg.arac || ayar.aktif_arac;
let is = arg.is.join(" ").trim();

if (etkilesimli) {
  satir(renk.kalin("LIN Çekirdek: Ajan 1 → Ajan 2 → Ajan 3"));
  const adlar = Object.keys(ayar.araclar || {});
  adlar.forEach((ad, i) => satir(`  ${i + 1}) ${ad}${ad === ayar.aktif_arac ? " (varsayılan)" : ""} ${renk.gri(ayar.araclar[ad].aciklama || "")}`));
  const c = ((await satirOku(`ACP aracı (1-${adlar.length}, Enter = ${ayar.aktif_arac}): `)) || "").trim();
  if (/^\d+$/.test(c) && adlar[Number(c) - 1]) aracAdi = adlar[Number(c) - 1];
  else if (adlar.includes(c)) aracAdi = c;
  satir(renk.gri(`  varsayılan iş: ${ayar.varsayilan_is}`));
  is = ((await satirOku("İş (Enter = varsayılan): ")) || "").trim();
}
is = is || ayar.varsayilan_is;
const arac = ayar.araclar?.[aracAdi];
if (!arac) {
  console.error(`Hata: config içinde "${aracAdi}" adlı araç yok. Tanımlı araçlar: ${Object.keys(ayar.araclar || {}).join(", ")}`);
  process.exit(CIKIS.kullanim);
}
if (!is) {
  console.error("Hata: iş metni verilmedi ve config içinde varsayilan_is yok.");
  process.exit(CIKIS.kullanim);
}

// ---------- koşu klasörü ve birleşik oturum kaydı ----------
// Aynı saniyede başlayan iki koşu aynı klasöre yazmasın diye gerekirse -2, -3 eki alır.
const kosuKoku = yolCoz(ayar.kosu_dizini || "../runs");
const kimlikTabani = `${new Date().toISOString().replace(/\.\d+Z$/, "Z").replace(/:/g, "-")}-${aracAdi}`;
let oturumKimligi = kimlikTabani;
for (let n = 2; existsSync(join(kosuKoku, oturumKimligi)); n++) oturumKimligi = `${kimlikTabani}-${n}`;
const kosuDizini = join(kosuKoku, oturumKimligi);
mkdirSync(kosuDizini, { recursive: true });
const logYolu = join(kosuDizini, "oturum.jsonl");

// Oturum kayıtları repoya kanıt olarak girdiği için makineye özel yollar (repo kökü, kullanıcı klasörü)
// kayda yazılırken <repo> ve ~ ile maskelenir; ekranda gösterilen metin değişmez.
const maskeler = [
  [calismaDizini, "<repo>"],
  [homedir(), "~"],
]
  .filter(([yol]) => yol && yol.length > 3)
  .flatMap(([yol, yerine]) => [...new Set([yol, yol.split("\\").join("/")])].map((y) => [JSON.stringify(y).slice(1, -1), yerine]));
const maskele = (metin) => maskeler.reduce((m, [aranan, yerine]) => m.split(aranan).join(yerine), metin);

// Her satır: zaman, olay, arac, ajan, red_turu + olaya özgü alanlar.
const baglam = { ajan: null, red_turu: 0, acp_oturum: null };
function kaydet(olay, veri = {}) {
  const kayit = { zaman: new Date().toISOString(), olay, arac: aracAdi, ajan: baglam.ajan, red_turu: baglam.red_turu, ...veri };
  appendFileSync(logYolu, maskele(JSON.stringify(kayit)) + "\n");
}
const etiket = () => `[${baglam.ajan ? ajanlar.find((a) => a.anahtar === baglam.ajan).ad : "Çekirdek"}${baglam.red_turu ? ` | red turu ${baglam.red_turu}/${maxRed}` : ""}]`;

// ---------- izole ortam (.venv) ve komut çözümleme (#102) ----------
// ACP alt süreci ve onun çalıştırdığı ajan betikleri repo içindeki .venv'i PATH'in başında görür;
// böylece "python" her işletim sisteminde .venv Python'u ve paketleri demektir.
const pencere = process.platform === "win32";
const venvDizini = join(calismaDizini, ".venv");
const venvBin = join(venvDizini, pencere ? "Scripts" : "bin");
const venvVar = existsSync(join(venvBin, pencere ? "python.exe" : "python"));
const pathAnahtari = Object.keys(process.env).find((k) => k.toUpperCase() === "PATH") || "PATH";
const aramaYollari = [
  ...(venvVar ? [venvBin] : []),
  join(calismaDizini, "node_modules", ".bin"),
  ...String(process.env[pathAnahtari] || "").split(delimiter).filter(Boolean),
];

// shutil.which eşdeğeri: Windows'ta PATHEXT uzantılarını (npx.cmd, vibe-acp.exe …) dener.
function komutBul(ad) {
  if (ad === "node") return process.execPath;
  const dosyaMi = (y) => {
    try {
      return statSync(y).isFile();
    } catch {
      return false;
    }
  };
  if (isAbsolute(ad) || /[\\/]/.test(ad)) {
    const y = isAbsolute(ad) ? ad : resolve(calismaDizini, ad);
    return dosyaMi(y) ? y : null;
  }
  const uzantilar = pencere && !extname(ad) ? String(process.env.PATHEXT || ".COM;.EXE;.BAT;.CMD").split(";").filter(Boolean) : [""];
  for (const dizin of aramaYollari) for (const uz of uzantilar) if (dosyaMi(join(dizin, ad + uz))) return join(dizin, ad + uz);
  return null;
}

// Ajan komutlarındaki {python}: .venv varsa (PATH'te önde olduğu için) "python", yoksa sistemde bulunan ad.
const python = venvVar || komutBul("python") ? "python" : komutBul("python3") ? "python3" : "python";
if (!venvVar) satir(renk.sari("[çekirdek] uyarı: .venv bulunamadı; önce `python baslat.py --sadece-kur` çalıştırın. Sistem Python'u kullanılacak."));

satir(renk.mavi(`[çekirdek] araç: ${aracAdi} -> ${arac.komut} ${(arac.argumanlar || []).join(" ")}`));
satir(renk.mavi(`[çekirdek] iş: ${is}`));
satir(renk.mavi(`[çekirdek] koşu klasörü: ${goreli(kosuDizini)} | izin modu: ${izinModu} | en fazla ${maxRed} red turu`));
kaydet("baslangic", {
  oturum_kimligi: oturumKimligi,
  is,
  komut: arac.komut,
  argumanlar: arac.argumanlar || [],
  calisma_dizini: calismaDizini,
  venv: venvVar,
  python,
  platform: process.platform,
  izin_modu: izinModu,
  oturum_modu: arac.oturum_modu ?? ayar.oturum_modu ?? null,
  max_red_turu: maxRed,
  zincir: ajanlar.map((a) => a.anahtar),
  ek_argumanlar: arg.ek,
});

// ---------- ACP alt süreci ve JSON-RPC ----------
const komutYolu = komutBul(arac.komut);
if (!komutYolu) {
  const ipucu = { npx: "Node.js 18+ (npm/npx dahil) kurulu olmalı.", "vibe-acp": "Mistral Vibe kurulu olmalı (mistral-vibe)." }[arac.komut] || "Aracın kurulu ve PATH'te olduğundan emin olun.";
  satir(renk.kirmizi(`[çekirdek] "${arac.komut}" bulunamadı. ${ipucu}`));
  kaydet("hata", { mesaj: `ACP komutu bulunamadı: ${arac.komut}` });
  process.exit(CIKIS.hata);
}
// Ajanların çalıştırdığı Python betikleri .venv'i kullansın ve Türkçe karakterler/→ Windows konsolunda bozulmasın.
// #119: bilgisayarda tanımlı API anahtarları alt sürece geçmez; ACP aracı kullanıcının yerel oturumuyla çalışır.
// Bilerek anahtar kullanmak isteyen, config.json'da aracın "ortam" alanına yazabilir (aşağıda en son uygulanır).
const { ortam: temizOrtam, silinen: silinenDegiskenler } = ortamTemizle(process.env);
const ortam = { ...temizOrtam, [pathAnahtari]: aramaYollari.join(delimiter), PYTHONIOENCODING: "utf-8", PYTHONUTF8: "1" };
if (silinenDegiskenler.length) {
  satir(renk.gri(`[çekirdek] güvenlik: ${silinenDegiskenler.length} API anahtarı değişkeni ACP aracına aktarılmadı (${silinenDegiskenler.join(", ")})`));
  kaydet("ortam_temizligi", { silinen: silinenDegiskenler }); // yalnızca adlar, değerler asla
}
if (venvVar) ortam.VIRTUAL_ENV = venvDizini;
delete ortam.PYTHONHOME;
Object.assign(ortam, arac.ortam || {});
const secenek = { cwd: calismaDizini, stdio: ["pipe", "pipe", "pipe"], env: ortam };
// Windows'ta .cmd/.bat (ör. npx.cmd) yalnızca kabuk üzerinden başlatılabilir; tek, tırnaklı satır veriyoruz.
const tirnakla = (s) => (/[\s"&|<>^]/.test(s) ? `"${s.replace(/"/g, '\\"')}"` : s);
const alt =
  pencere && /\.(cmd|bat)$/i.test(komutYolu)
    ? spawn([komutYolu, ...(arac.argumanlar || [])].map(tirnakla).join(" "), { ...secenek, shell: true })
    : spawn(komutYolu, arac.argumanlar || [], secenek);
alt.on("error", (e) => {
  satir(renk.kirmizi(`[çekirdek] araç başlatılamadı: ${e.message}`));
  kaydet("hata", { mesaj: `araç başlatılamadı: ${e.message}` });
  bitir(CIKIS.hata);
});
alt.on("exit", (kod) => {
  if (!bitiyor) {
    kaydet("hata", { mesaj: `ACP aracı beklenmedik şekilde kapandı (kod ${kod})` });
    for (const b of bekleyen.values()) b.rej(new Error(`ACP aracı kapandı (kod ${kod})`));
    bekleyen.clear();
  }
});
alt.stderr.on("data", (d) => kaydet("arac_stderr", { metin: d.toString() }));

let sonrakiId = 1;
const bekleyen = new Map();

function gonder(mesaj) {
  const tam = { jsonrpc: "2.0", ...mesaj };
  kaydet("giden", { mesaj: tam });
  alt.stdin.write(JSON.stringify(tam) + "\n");
}
function istek(method, params) {
  const id = sonrakiId++;
  gonder({ id, method, params });
  return new Promise((res, rej) => bekleyen.set(id, { res, rej, method }));
}
const cevapla = (id, result) => gonder({ id, result });
const hataCevapla = (id, code, message) => gonder({ id, error: { code, message } });

createInterface({ input: alt.stdout }).on("line", (s) => {
  if (!s.trim()) return;
  let m;
  try {
    m = JSON.parse(s);
  } catch {
    kaydet("ayristirilamayan", { satir: s });
    return;
  }
  kaydet("gelen", { mesaj: m });
  if (m.id !== undefined && m.method === undefined) {
    const b = bekleyen.get(m.id);
    if (!b) return;
    bekleyen.delete(m.id);
    m.error ? b.rej(new Error(`${b.method}: ${m.error.message} (${m.error.code})`)) : b.res(m.result);
  } else if (m.method) {
    ajandanGelen(m).catch((e) => {
      kaydet("hata", { mesaj: e.message, method: m.method });
      if (m.id !== undefined) hataCevapla(m.id, -32603, e.message);
    });
  }
});

// ---------- ajandan gelen istek/bildirimler ----------
// Ajanın fs/write_text_file ile yazabileceği dizinler: koşu klasörü + config'te "yazilabilir_dizinler" (repo köküne göre).
const yazilabilirDizinler = [kosuDizini, ...(ayar.yazilabilir_dizinler || []).map((d) => resolve(calismaDizini, d))];
function guvenlikReddi(id, islem, yol, neden) {
  satir(renk.kirmizi(`[çekirdek] güvenlik: ${etiket()} dosya ${islem} isteği reddedildi (${neden}): ${String(yol).slice(0, 200)}`));
  kaydet("guvenlik_reddi", { islem, yol: String(yol), neden });
  return hataCevapla(id, -32602, `Güvenlik: dosya ${islem} reddedildi: ${neden}`);
}
const sonGirdi = new Map();
const aracBasliklari = new Map(); // tool_call_update başlık taşımazsa ilk tool_call'daki başlık gösterilir

async function ajandanGelen(m) {
  const p = m.params || {};
  switch (m.method) {
    case "session/update":
      return guncellemeGoster(p.update || {});
    case "session/request_permission":
      return cevapla(m.id, await izinSor(p));
    case "fs/read_text_file": {
      const d = yolDenetle(calismaDizini, p.path);
      if (!d.ok) return guvenlikReddi(m.id, "okuma", p.path, d.neden);
      let icerik = readFileSync(d.yol, "utf8");
      if (p.line || p.limit) {
        const satirlar = icerik.split("\n");
        const bas = Math.max((p.line || 1) - 1, 0);
        icerik = satirlar.slice(bas, p.limit ? bas + p.limit : undefined).join("\n");
      }
      kaydet("arac_izi", { islem: "dosya_okuma", yol: goreli(d.yol) });
      return cevapla(m.id, { content: icerik });
    }
    case "fs/write_text_file": {
      // Ajan önce izin ister; ayrıca Çekirdek yazmayı yalnızca koşu klasörüyle (ve config'teki
      // "yazilabilir_dizinler" ile) sınırlar (#119).
      const d = yolDenetle(calismaDizini, p.path, { yazma: true, yazilabilir: yazilabilirDizinler });
      if (!d.ok) return guvenlikReddi(m.id, "yazma", p.path, d.neden);
      mkdirSync(dirname(d.yol), { recursive: true });
      writeFileSync(d.yol, String(p.content ?? ""), "utf8");
      kaydet("arac_izi", { islem: "dosya_yazma", yol: goreli(d.yol), bayt: Buffer.byteLength(String(p.content ?? "")) });
      return cevapla(m.id, null);
    }
    default:
      if (m.id !== undefined) hataCevapla(m.id, -32601, `Desteklenmeyen yöntem: ${m.method}`);
  }
}

function guncellemeGoster(u) {
  switch (u.sessionUpdate) {
    case "agent_message_chunk":
      if (u.content?.type === "text") yaz(u.content.text);
      break;
    case "agent_thought_chunk":
      if (u.content?.type === "text") yaz(renk.gri(u.content.text));
      break;
    case "tool_call":
      if (u.title) aracBasliklari.set(u.toolCallId, u.title);
      kaydet("arac_izi", { islem: "arac_cagrisi", arac_id: u.toolCallId, baslik: u.title, tur_: u.kind, durum: u.status, girdi: u.rawInput });
      satir(renk.sari(`▶ ${etiket()} ${u.title || u.kind || "araç"}${u.status ? ` (${u.status})` : ""}`));
      break;
    case "tool_call_update": {
      // Bazı ajanlar (ör. claude-agent-acp) komutu/girdiyi ilk tool_call'da boş gönderip
      // sonraki güncellemede doldurur; izde görünmesi için ayrıca kaydediyoruz.
      const girdi = u.rawInput && Object.keys(u.rawInput).length ? JSON.stringify(u.rawInput) : null;
      if (girdi && girdi !== sonGirdi.get(u.toolCallId)) {
        sonGirdi.set(u.toolCallId, girdi);
        kaydet("arac_izi", { islem: "arac_girdisi", arac_id: u.toolCallId, baslik: u.title, girdi: u.rawInput });
        const ozet = u.rawInput.command || u.rawInput.file_path || u.rawInput.path || u.rawInput.url;
        if (ozet) satir(renk.gri(`  │ ${String(ozet).slice(0, 160)}`));
      }
      if (u.rawOutput !== undefined)
        kaydet("arac_izi", { islem: "arac_ciktisi", arac_id: u.toolCallId, cikti: String(typeof u.rawOutput === "string" ? u.rawOutput : JSON.stringify(u.rawOutput)).slice(0, 2000) });
      if (u.status) {
        kaydet("arac_izi", { islem: "arac_durumu", arac_id: u.toolCallId, durum: u.status });
        if (u.status === "completed" || u.status === "failed")
          satir((u.status === "completed" ? renk.yesil : renk.kirmizi)(`  └ ${String(u.title || aracBasliklari.get(u.toolCallId) || u.toolCallId).slice(0, 100)}: ${u.status}`));
      }
      break;
    }
    case "plan":
      satir(renk.mavi(`${etiket()} plan:`));
      for (const e of u.entries || []) satir(renk.mavi(`  - [${e.status}] ${e.content}`));
      break;
    default:
      break; // available_commands_update, current_mode_update vb. yalnızca kayda girer
  }
}

let izinBekleniyor = false; // kullanıcı izin ekranındayken zaman aşımı tetiklenmez
async function izinSor(p) {
  izinBekleniyor = true;
  try {
    return await izinSorIc(p);
  } finally {
    izinBekleniyor = false;
  }
}
async function izinSorIc(p) {
  const tc = p.toolCall || {};
  const secenekler = p.options || [];
  const baslik = tc.title || tc.kind || tc.toolCallId || "bilinmeyen araç";
  satir(renk.sari(`\n⚠ ${etiket()} İZİN: ajan şu işlemi yapmak istiyor: ${baslik}`));
  const girdi = tc.rawInput?.command || tc.rawInput?.file_path || tc.rawInput?.url;
  if (girdi) {
    if (!baslik.includes(girdi)) satir(renk.gri(`  ${String(girdi).slice(0, 300)}`));
  } else if (tc.rawInput) {
    satir(renk.gri(`  girdi: ${JSON.stringify(tc.rawInput).slice(0, 300)}`));
  }

  const bul = (...turler) => secenekler.find((o) => turler.includes(o.kind));
  let secim = null;
  let kaynak = izinModu;

  if (izinModu === "evet") secim = bul("allow_once", "allow_always");
  else if (izinModu === "hayir") secim = bul("reject_once", "reject_always");
  else {
    secenekler.forEach((o, i) => satir(`  ${i + 1}) ${o.name} [${o.kind}]`));
    for (;;) {
      const c = await satirOku(`  Seçiminiz (1-${secenekler.length}, e=bir kez izin ver, h=reddet): `);
      if (c === null) {
        kaynak = "girdi_kapandi";
        secim = bul("reject_once", "reject_always");
        satir(renk.kirmizi("  (girdi kapandı, güvenli tarafta kalınarak reddedildi)"));
        break;
      }
      const t = c.trim().toLowerCase();
      if (!process.stdin.isTTY) satir(t);
      if (t === "e") secim = bul("allow_once", "allow_always");
      else if (t === "h") secim = bul("reject_once", "reject_always");
      else if (/^\d+$/.test(t)) secim = secenekler[Number(t) - 1];
      if (secim) {
        kaynak = process.stdin.isTTY ? "kullanici_terminal" : "kullanici_girdi_borusu";
        break;
      }
      satir(renk.kirmizi("  Geçersiz seçim."));
    }
  }

  kaydet("izin_karari", { arac_id: tc.toolCallId, baslik, girdi: tc.rawInput, secenek: secim?.optionId ?? null, karar: secim?.kind ?? "iptal", kaynak });
  if (!secim) return { outcome: { outcome: "cancelled" } };
  if (secim.kind.startsWith("reject")) reddedilenIzin++;
  satir((secim.kind.startsWith("allow") ? renk.yesil : renk.kirmizi)(`  → ${secim.name}`));
  return { outcome: { outcome: "selected", optionId: secim.optionId } };
}

// ---------- mesaj denetimi (docs/mesaj-bicimi.md) ----------
function jsonOku(yol) {
  return JSON.parse(readFileSync(yol, "utf8").replace(/^\uFEFF/, ""));
}
const alanAl = (nesne, yol) => yol.split(".").reduce((o, k) => (o == null ? undefined : o[k]), nesne);

// Onay paketini denetler; sorun yoksa boş liste döner.
function paketDenetle(ajan, yol) {
  if (!existsSync(yol)) return { sorunlar: [`${goreli(yol)} dosyası üretilmedi`], alanlar: ["(dosya)"] };
  let p;
  try {
    p = jsonOku(yol);
  } catch (e) {
    return { sorunlar: [`${goreli(yol)} geçerli JSON değil: ${e.message}`], alanlar: ["(dosya)"] };
  }
  const sorunlar = [];
  const alanlar = [];
  const sorun = (alan, metin) => (alanlar.push(alan), sorunlar.push(metin));
  for (const f of ["mesaj_id", "uretim_zamani", "kaynak_ajan", "hedef_ajan", "durum"]) if (!p[f]) sorun(f, `zorunlu alan eksik: ${f}`);
  if (p.durum && p.durum !== "onay") sorun("durum", `durum "onay" olmalı (bulunan: ${p.durum})`);
  if (ajan.kod && p.kaynak_ajan && p.kaynak_ajan !== ajan.kod) sorun("kaynak_ajan", `kaynak_ajan "${ajan.kod}" olmalı (bulunan: ${p.kaynak_ajan})`);
  for (const d of ajan.zorunlu_diziler || []) if (!Array.isArray(alanAl(p, d))) sorun(d, `${d} bir liste olmalı`);
  return { paket: p, sorunlar, alanlar };
}

function redDenetle(yol) {
  const z = jsonOku(yol);
  const eksik = ["durum", "hedef_ajan", "gerekce", "sorunlu_alanlar"].filter((f) => z[f] === undefined);
  if (z.durum !== "red" || eksik.length) throw new Error(`${goreli(yol)} geçerli bir red zarfı değil (eksik: ${eksik.join(", ") || "durum≠red"})`);
  return z;
}

// Çekirdek'in kendi ürettiği red zarfı (ajan çıktı üretmediğinde ya da çıktı sözleşmeye uymadığında).
function cekirdekRedi(ajan, denetim) {
  const simdi = new Date();
  return {
    mesaj_id: `MSG-G3-${simdi.toISOString().slice(0, 10).replace(/-/g, "")}-RED-CK${baglam.red_turu + 1}`,
    uretim_zamani: simdi.toISOString().replace(/\.\d+Z$/, "Z"),
    kaynak_ajan: "Cekirdek",
    hedef_ajan: ajan.kod,
    referans_mesaj_id: denetim.paket?.mesaj_id ?? null,
    durum: "red",
    gerekce: `Çekirdek denetimi: ${denetim.sorunlar.join("; ")}`,
    sorunlu_alanlar: denetim.alanlar,
    hata_kodu: "ERR_SCHEMA_MISSING",
  };
}

// ---------- prompt şablonu ----------
function sablonDoldur(metin, degerler) {
  return metin.replace(/\{(\w+)\}/g, (tam, k) => (k in degerler ? degerler[k] : tam));
}

function promptHazirla(ajan, onceki, redYolu, redZarfi) {
  const d = {
    is,
    kosu: goreli(kosuDizini),
    cikti: goreli(join(kosuDizini, ajan.cikti)),
    red_cikti: ajan.red_cikti ? goreli(join(kosuDizini, ajan.red_cikti)) : "",
    girdi: onceki ? goreli(join(kosuDizini, onceki.cikti)) : "",
    python,
    ek: arg.ek[ajan.anahtar] ? ` ${arg.ek[ajan.anahtar]}` : ajan.ek_argumanlar ? ` ${ajan.ek_argumanlar}` : "",
    red_arg: redYolu && ajan.red_parametresi ? ` ${ajan.red_parametresi} ${goreli(redYolu)}` : "",
  };
  d.komut = ajan.komut ? sablonDoldur(ajan.komut, d) : "";
  let metin = sablonDoldur(ajan.gorev, d);
  if (redZarfi) {
    metin +=
      `\n\nGERİ GÖNDERME (red turu ${baglam.red_turu}/${maxRed}): önceki çıktın ${redZarfi.kaynak_ajan} tarafından reddedildi.` +
      `\nGerekçe: ${redZarfi.gerekce}` +
      `\nSorunlu alanlar: ${(redZarfi.sorunlu_alanlar || []).join(", ") || "-"}` +
      `\nHata kodu: ${redZarfi.hata_kodu || "-"}` +
      `\nRed zarfının tamamı: ${goreli(redYolu)}. Bu sorunları gidererek işini yeniden yap; gideremiyorsan nedenini açıkça yaz, değer uydurma.`;
  }
  // Sahte ajan yapay zekâ değildir; ne çalıştıracağını bu satırdan okur.
  if (aracAdi === "sahte") metin += `\n\nSAHTE_KOMUT: ${sablonDoldur(ajan.sahte_komut || ajan.komut || "", d)}`;
  return metin;
}

// ---------- tek ajan adımı ----------
async function ajanCalistir(ajan, indeks, onceki, redYolu) {
  baglam.ajan = ajan.anahtar;
  const baslangicMs = Date.now();
  const ciktiYolu = join(kosuDizini, ajan.cikti);
  const redCiktiYolu = ajan.red_cikti ? join(kosuDizini, ajan.red_cikti) : null;
  const cekirdekRedYolu = join(kosuDizini, `${ajan.anahtar}_cekirdek_red.json`);
  // Önceki turun dosyaları kanıt olarak saklanır, yeni turun çıktısıyla karışmaz.
  for (const y of [ciktiYolu, redCiktiYolu, cekirdekRedYolu]) {
    if (y && existsSync(y)) {
      const arsiv = y.replace(/\.json$/, `.tur${baglam.red_turu}-oncesi.json`);
      renameSync(y, arsiv);
      kaydet("arsiv", { dosya: goreli(y), arsiv: goreli(arsiv) });
    }
  }
  const redZarfi = redYolu ? jsonOku(redYolu) : null;
  const prompt = promptHazirla(ajan, onceki, redYolu, redZarfi);

  satir("");
  satir(renk.kalin(renk.mavi(`━━━ (${indeks + 1}/${ajanlar.length}) ${etiket()} ${ajan.aciklama || ""} ━━━`)));
  const oturum = await istek("session/new", { cwd: calismaDizini, mcpServers: [] });
  baglam.acp_oturum = oturum.sessionId;
  kaydet("ajan_basladi", { acp_oturum: oturum.sessionId, girdi: onceki ? goreli(join(kosuDizini, onceki.cikti)) : null, red_zarfi: redYolu ? goreli(redYolu) : null, prompt });
  await modAyarla(oturum);

  reddedilenIzin = 0;
  // #119: takılan bir araç ya da web taraması zinciri sonsuza dek bekletmesin. Süre aşılınca
  // session/cancel gönderilir ve zincir kontrollü durur (çıkış 3). Kullanıcı izin ekranındayken süre işlemez.
  const zamanAsimiSn = Number(arg.zamanAsimi ?? ajan.zaman_asimi_sn ?? ayar.zaman_asimi_sn ?? 0);
  const promptIstegi = istek("session/prompt", { sessionId: oturum.sessionId, prompt: [{ type: "text", text: prompt }] });
  let sonuc;
  if (zamanAsimiSn > 0) {
    const ZAMAN_ASIMI = Symbol("zaman_asimi");
    let saat;
    const sure = new Promise((res) => {
      const kur = (ms) => (saat = setTimeout(() => (izinBekleniyor ? kur(1000) : res(ZAMAN_ASIMI)), ms));
      kur(zamanAsimiSn * 1000);
    });
    sonuc = await Promise.race([promptIstegi, sure]);
    clearTimeout(saat);
    if (sonuc === ZAMAN_ASIMI) {
      satir(renk.sari(`\n[çekirdek] ${etiket()} ${zamanAsimiSn} sn içinde bitmedi; session/cancel gönderiliyor…`));
      kaydet("zaman_asimi", { zaman_asimi_sn: zamanAsimiSn });
      gonder({ method: "session/cancel", params: { sessionId: oturum.sessionId } });
      // Ajanın turu "cancelled" ile kapatmasını kısa bir süre bekle; gelmezse yine de devam et.
      await Promise.race([promptIstegi.catch(() => {}), new Promise((r) => setTimeout(r, 10000).unref())]);
      baglam.acp_oturum = null;
      return { durum: "zaman_asimi", zaman_asimi_sn: zamanAsimiSn, sure_sn: Number(((Date.now() - baslangicMs) / 1000).toFixed(1)) };
    }
  } else sonuc = await promptIstegi;
  baglam.acp_oturum = null;
  const sureSn = Number(((Date.now() - baslangicMs) / 1000).toFixed(1));
  satir(renk.gri(`\n${etiket()} ajan bitti (stopReason: ${sonuc.stopReason}, ${sureSn} sn)`));
  kaydet("ajan_bitti", { stop_reason: sonuc.stopReason, sure_sn: sureSn });
  // Codex, reddedilen izinden sonra turu "cancelled" ile bitirir (#104). Bu kullanıcı iptali (Ctrl+C) değildir:
  // zincir kapanmaz, aşağıdaki dosya denetimi ve üst sınırlı geri gönderme işler.
  if (sonuc.stopReason === "cancelled") {
    if (iptalIstendi || !reddedilenIzin) return { durum: "iptal", sure_sn: sureSn };
    satir(renk.sari(`[çekirdek] ${etiket()} izin reddedildiği için ajan turu bitirdi; zincir sürüyor.`));
    kaydet("uyari", { mesaj: "izin reddi sonrası tur cancelled ile bitti; kullanıcı iptali sayılmadı", reddedilen_izin: reddedilenIzin });
  }

  // Ajanın kendi beyanına değil, dosyalara bakılır.
  if (redCiktiYolu && existsSync(redCiktiYolu)) {
    const zarf = redDenetle(redCiktiYolu);
    return { durum: "red", zarf, yol: redCiktiYolu, sure_sn: sureSn };
  }
  const denetim = paketDenetle(ajan, ciktiYolu);
  if (denetim.sorunlar.length) {
    if (reddedilenIzin) denetim.sorunlar.push(`bu adımda kullanıcı ${reddedilenIzin} izin isteğini reddetti`);
    const zarf = cekirdekRedi(ajan, denetim);
    writeFileSync(cekirdekRedYolu, JSON.stringify(zarf, null, 2), "utf8");
    return { durum: "red", zarf, yol: cekirdekRedYolu, sure_sn: sureSn };
  }
  kaydet("ajan_onay", { cikti: goreli(ciktiYolu), mesaj_id: denetim.paket.mesaj_id });
  satir(renk.yesil(`✔ ${etiket()} çıktı sözleşmeye uygun: ${goreli(ciktiYolu)} (${denetim.paket.mesaj_id})`));
  return { durum: "onay", paket: denetim.paket, sure_sn: sureSn };
}

let modUyarisiVerildi = false;
async function modAyarla(oturum) {
  // İzinlerin her zaman Çekirdek'e sorulması için ajanın modunu ayardan seçiyoruz.
  // Araçların mod adları farklı olduğundan (Claude: default, Codex: read-only/agent/…) önce
  // aracın kendi oturum_modu'na, yoksa genel oturum_modu'na bakılır (#104).
  const istenen = arac.oturum_modu ?? ayar.oturum_modu;
  if (!istenen || oturum.modes?.currentModeId === istenen) return;
  const modlar = oturum.modes?.availableModes || [];
  if (modlar.some((m) => m.id === istenen)) {
    await istek("session/set_mode", { sessionId: oturum.sessionId, modeId: istenen });
    kaydet("mod", { onceki: oturum.modes.currentModeId, yeni: istenen });
  } else if (!modUyarisiVerildi) {
    modUyarisiVerildi = true;
    satir(renk.sari(`[çekirdek] uyarı: ajan "${istenen}" modunu desteklemiyor (mevcut: ${modlar.map((m) => m.id).join(", ") || "yok"})`));
    kaydet("uyari", { mesaj: `oturum_modu desteklenmiyor: ${istenen}` });
  }
}

// ---------- zincir ve geri gönderme döngüsü ----------
async function zinciriCalistir() {
  const adimlar = []; // son sonuç ekranı için
  const bekleyenRed = new Map(); // ajan anahtarı -> o ajana gönderilecek red zarfının yolu
  let i = 0;
  const kosuBaslangicMs = Date.now();
  while (i < ajanlar.length) {
    const ajan = ajanlar[i];
    const sonuc = await ajanCalistir(ajan, i, ajanlar[i - 1], bekleyenRed.get(ajan.anahtar));
    adimlar.push({ ajan: ajan.ad, red_turu: baglam.red_turu, durum: sonuc.durum, sure_sn: sonuc.sure_sn });
    if (sonuc.durum === "iptal") return { durum: "iptal", adimlar, toplam_sure_sn: Number(((Date.now() - kosuBaslangicMs) / 1000).toFixed(1)) };
    if (sonuc.durum === "zaman_asimi") {
      return { durum: "durdu", neden: `${ajan.ad} ${sonuc.zaman_asimi_sn} sn zaman aşımını aştı; session/cancel ile durduruldu.`, adimlar, toplam_sure_sn: Number(((Date.now() - kosuBaslangicMs) / 1000).toFixed(1)) };
    }
    if (sonuc.durum === "onay") {
      bekleyenRed.delete(ajan.anahtar);
      i++;
      continue;
    }

    // --- red ---
    const z = sonuc.zarf;
    const hedefIndeks = ajanlar.findIndex((a) => a.kod === z.hedef_ajan || a.anahtar === z.hedef_ajan);
    satir(renk.kirmizi(`✘ ${etiket()} RED: ${z.kaynak_ajan} → ${z.hedef_ajan}`));
    satir(renk.kirmizi(`  gerekçe: ${z.gerekce}`));
    satir(renk.kirmizi(`  sorunlu alanlar: ${(z.sorunlu_alanlar || []).join(", ") || "-"}${z.hata_kodu ? ` | ${z.hata_kodu}` : ""}`));
    // Zarf numaralı bir kopyayla saklanır; bir sonraki turda üzerine yazılmaz.
    const arsivYolu = join(kosuDizini, `red-${baglam.red_turu + 1}.json`);
    copyFileSync(sonuc.yol, arsivYolu);
    kaydet("red", { zarf: z, dosya: goreli(sonuc.yol), arsiv: goreli(arsivYolu) });

    if (hedefIndeks < 0 || hedefIndeks > i) {
      return { durum: "durdu", neden: `Red zarfındaki hedef_ajan tanınmıyor ya da zincirde ileride: ${z.hedef_ajan}`, zarf: z, adimlar, toplam_sure_sn: Number(((Date.now() - kosuBaslangicMs) / 1000).toFixed(1)) };
    }
    if (baglam.red_turu >= maxRed) {
      return { durum: "durdu", neden: `Geri gönderme üst sınırına (${maxRed} tur) ulaşıldı; iş yeniden gönderilmedi (hedef: ${z.hedef_ajan}).`, zarf: z, adimlar, toplam_sure_sn: Number(((Date.now() - kosuBaslangicMs) / 1000).toFixed(1)) };
    }
    baglam.red_turu++;
    kaydet("geri_gonderme", { hedef: ajanlar[hedefIndeks].anahtar, red_zarfi: goreli(arsivYolu) });
    satir(renk.sari(`↩ ${etiket()} geri gönderiliyor → ${ajanlar[hedefIndeks].ad}; zincir oradan devam edecek.`));
    bekleyenRed.set(ajanlar[hedefIndeks].anahtar, arsivYolu);
    i = hedefIndeks;
  }
  return { durum: "onay", adimlar, toplam_sure_sn: Number(((Date.now() - kosuBaslangicMs) / 1000).toFixed(1)) };
}

// ---------- son sonuç ekranı ----------
function sonucEkrani(s) {
  satir("");
  satir(renk.kalin("══════════ SONUÇ ══════════"));
  for (const a of s.adimlar) {
    const r2 = a.durum === "onay" ? renk.yesil("onay") : a.durum === "red" ? renk.kirmizi("red") : renk.sari(a.durum);
    const sure = a.sure_sn !== undefined ? renk.gri(` (${a.sure_sn} sn)`) : "";
    satir(`  ${a.ajan.padEnd(8)} tur ${a.red_turu}  ${r2}${sure}`);
  }
  if (s.toplam_sure_sn !== undefined) satir(renk.gri(`  Toplam süre: ${s.toplam_sure_sn} sn`));
  if (s.durum === "onay") {
    const son = ajanlar[ajanlar.length - 1];
    const rapor = son.rapor ? join(kosuDizini, son.rapor) : null;
    satir(renk.yesil(`\n✔ Zincir tamamlandı (${baglam.red_turu} red turu). Son çıktı: ${goreli(join(kosuDizini, son.cikti))}`));
    if (rapor && existsSync(rapor)) {
      satir(renk.mavi(`\n--- ${goreli(rapor)} (ilk 25 satır) ---`));
      satir(readFileSync(rapor, "utf8").split("\n").slice(0, 25).join("\n"));
    }
  } else if (s.durum === "durdu") {
    satir(renk.sari(`\n■ Kontrollü duruş: ${s.neden}`));
    if (s.zarf) satir(renk.sari(`  Son red: ${s.zarf.kaynak_ajan} → ${s.zarf.hedef_ajan}: ${s.zarf.gerekce}`));
  } else if (s.durum === "iptal") satir(renk.sari("\n■ Kullanıcı tarafından iptal edildi."));
  const dosyalar = readdirSync(kosuDizini).sort();
  satir(renk.mavi(`\nKoşu klasörü: ${goreli(kosuDizini)}\nOturum kaydı: ${goreli(logYolu)}`));
  satir(renk.gri(`Klasördeki dosyalar (${dosyalar.length}): ${dosyalar.join(", ")}`));
}

// ---------- ana akış ----------
process.on("SIGINT", () => {
  iptalIstendi = true;
  if (baglam.acp_oturum) {
    satir(renk.kirmizi("\n[çekirdek] iptal ediliyor (session/cancel)…"));
    gonder({ method: "session/cancel", params: { sessionId: baglam.acp_oturum } });
    setTimeout(() => bitir(CIKIS.iptal), 3000);
  } else bitir(CIKIS.iptal);
});

function bitir(kod) {
  if (bitiyor) return;
  bitiyor = true;
  baglam.ajan = null;
  kaydet("bitis", { cikis_kodu: kod });
  rl.close();
  alt.stdin.end();
  alt.kill();
  process.exit(kod);
}

try {
  const init = await istek("initialize", {
    protocolVersion: PROTOKOL_SURUMU,
    clientCapabilities: { fs: { readTextFile: true, writeTextFile: true }, terminal: false },
    clientInfo: { name: "lin-cekirdek", version: "0.2.0" },
  });
  satir(renk.mavi(`[çekirdek] initialize tamam: protokol v${init.protocolVersion}${init.agentInfo?.name ? `, ajan: ${init.agentInfo.name}` : ""}`));

  const s = await zinciriCalistir();
  baglam.ajan = null;
  kaydet("sonuc", { durum: s.durum, red_turu: baglam.red_turu, neden: s.neden ?? null, adimlar: s.adimlar });
  sonucEkrani(s);
  bitir(s.durum === "onay" ? CIKIS.onay : s.durum === "iptal" ? CIKIS.iptal : CIKIS.kontrollu_durus);
} catch (e) {
  satir(renk.kirmizi(`[çekirdek] hata: ${e.message}`));
  kaydet("hata", { mesaj: e.message });
  satir(renk.mavi(`Oturum kaydı: ${goreli(logYolu)}`));
  bitir(CIKIS.hata);
}
