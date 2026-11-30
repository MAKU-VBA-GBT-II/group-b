#!/usr/bin/env node
// LIN Çekirdek — Zed ACP (Agent Client Protocol) istemcisi, İnşa Haftası 1 (#74)
//
// Ayar dosyasında seçilen ACP aracını alt süreç olarak başlatır ve
// stdin/stdout üzerinden JSON-RPC 2.0 ile konuşur:
//   initialize -> session/new -> session/prompt
// Ajanın izin isteklerini (session/request_permission) kullanıcıya sorar,
// cevabını canlı gösterir ve her mesajı zaman damgasıyla logs/ altına yazar.
//
// Kullanım:
//   node cekirdek/cekirdek.mjs [--ayar cekirdek/config.json] [--arac claude] [--izin sor|evet|hayir] "görev metni"
// Görev metni verilmezse config.json içindeki "varsayilan_gorev" kullanılır.
//
// Bağımlılık yok: yalnızca Node.js >= 18. API anahtarı kullanılmaz; ACP aracı
// kullanıcının yerel oturumuyla (ör. `claude` girişi) çalışır.

import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { readFileSync, writeFileSync, mkdirSync, appendFileSync, existsSync } from "node:fs";
import { resolve, dirname, isAbsolute, join } from "node:path";
import { fileURLToPath } from "node:url";

const PROTOKOL_SURUMU = 1;
const BURASI = dirname(fileURLToPath(import.meta.url));

// ---------- argümanlar ve ayar ----------
function argumanlariAyristir(argv) {
  const sonuc = { ayar: join(BURASI, "config.json"), arac: null, izin: null, gorev: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--ayar") sonuc.ayar = argv[++i];
    else if (a === "--arac") sonuc.arac = argv[++i];
    else if (a === "--izin") sonuc.izin = argv[++i];
    else if (a === "-h" || a === "--help") sonuc.yardim = true;
    else sonuc.gorev.push(a);
  }
  return sonuc;
}

const arg = argumanlariAyristir(process.argv.slice(2));
if (arg.yardim) {
  console.log('Kullanım: node cekirdek/cekirdek.mjs [--ayar dosya] [--arac ad] [--izin sor|evet|hayir] "görev"');
  process.exit(0);
}

const ayarYolu = resolve(arg.ayar);
const ayar = JSON.parse(readFileSync(ayarYolu, "utf8"));
const ayarDizini = dirname(ayarYolu);
const yolCoz = (p) => (isAbsolute(p) ? p : resolve(ayarDizini, p));

const aracAdi = arg.arac || ayar.aktif_arac;
const arac = ayar.araclar?.[aracAdi];
if (!arac) {
  console.error(`Hata: config içinde "${aracAdi}" adlı araç yok. Tanımlı araçlar: ${Object.keys(ayar.araclar || {}).join(", ")}`);
  process.exit(2);
}
const izinModu = arg.izin || ayar.izin_modu || "sor";
if (!["sor", "evet", "hayir"].includes(izinModu)) {
  console.error(`Hata: izin_modu "sor", "evet" veya "hayir" olmalı (verilen: ${izinModu})`);
  process.exit(2);
}
const calismaDizini = yolCoz(ayar.calisma_dizini || "..");
const gorev = arg.gorev.join(" ").trim() || ayar.varsayilan_gorev;
if (!gorev) {
  console.error("Hata: görev metni verilmedi ve config içinde varsayilan_gorev yok.");
  process.exit(2);
}

// ---------- oturum kaydı ----------
const logDizini = yolCoz(ayar.log_dizini || "../logs");
mkdirSync(logDizini, { recursive: true });
const damga = new Date().toISOString().replace(/[:.]/g, "-");
const logYolu = join(logDizini, `oturum-${damga}-${aracAdi}.jsonl`);
function kaydet(tur, veri) {
  appendFileSync(logYolu, JSON.stringify({ zaman: new Date().toISOString(), tur, ...veri }) + "\n");
}

// ---------- terminal ----------
const renk = process.stdout.isTTY
  ? { gri: (s) => `\x1b[90m${s}\x1b[0m`, sari: (s) => `\x1b[33m${s}\x1b[0m`, yesil: (s) => `\x1b[32m${s}\x1b[0m`, kirmizi: (s) => `\x1b[31m${s}\x1b[0m`, mavi: (s) => `\x1b[36m${s}\x1b[0m` }
  : { gri: (s) => s, sari: (s) => s, yesil: (s) => s, kirmizi: (s) => s, mavi: (s) => s };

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
  return new Promise((r) => girdiBekleyenler.push(r));
}

// ---------- ACP alt süreci ve JSON-RPC ----------
console.log(renk.mavi(`[çekirdek] araç: ${aracAdi} -> ${arac.komut} ${(arac.argumanlar || []).join(" ")}`));
console.log(renk.mavi(`[çekirdek] çalışma dizini: ${calismaDizini}`));
console.log(renk.mavi(`[çekirdek] izin modu: ${izinModu} | oturum kaydı: ${logYolu}`));
kaydet("baslangic", { arac: aracAdi, komut: arac.komut, argumanlar: arac.argumanlar || [], calisma_dizini: calismaDizini, izin_modu: izinModu, gorev });

// Windows'ta npx/vibe-acp birer .cmd dosyasıdır ve kabuk üzerinden başlatılmalıdır;
// bu durumda komutu tek bir (tırnaklanmış) satır olarak veriyoruz.
const pencere = process.platform === "win32";
const tirnakla = (s) => (/[\s"]/.test(s) ? `"${s.replace(/"/g, '\\"')}"` : s);
const secenek = { cwd: calismaDizini, stdio: ["pipe", "pipe", "pipe"], env: { ...process.env, ...(arac.ortam || {}) } };
const alt = pencere
  ? spawn([arac.komut, ...(arac.argumanlar || [])].map(tirnakla).join(" "), { ...secenek, shell: true })
  : spawn(arac.komut, arac.argumanlar || [], secenek);
alt.on("error", (e) => {
  console.error(renk.kirmizi(`[çekirdek] araç başlatılamadı: ${e.message}`));
  kaydet("hata", { mesaj: `araç başlatılamadı: ${e.message}` });
  process.exit(1);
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

createInterface({ input: alt.stdout }).on("line", (satir) => {
  if (!satir.trim()) return;
  let m;
  try {
    m = JSON.parse(satir);
  } catch {
    kaydet("ayristirilamayan", { satir });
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
let satirBasi = true;
const sonGirdi = new Map();
function yaz(metin) {
  process.stdout.write(metin);
  satirBasi = metin.endsWith("\n");
}
function satir(metin) {
  if (!satirBasi) process.stdout.write("\n");
  console.log(metin);
  satirBasi = true;
}

async function ajandanGelen(m) {
  const p = m.params || {};
  switch (m.method) {
    case "session/update":
      return guncellemeGoster(p.update || {});
    case "session/request_permission":
      return cevapla(m.id, await izinSor(p));
    case "fs/read_text_file": {
      let icerik = readFileSync(p.path, "utf8");
      if (p.line || p.limit) {
        const satirlar = icerik.split("\n");
        const bas = Math.max((p.line || 1) - 1, 0);
        icerik = satirlar.slice(bas, p.limit ? bas + p.limit : undefined).join("\n");
      }
      kaydet("arac_izi", { islem: "dosya_okuma", yol: p.path });
      return cevapla(m.id, { content: icerik });
    }
    case "fs/write_text_file": {
      // Ajan önce izin ister; buraya gelindiyse kullanıcı onaylamıştır.
      mkdirSync(dirname(p.path), { recursive: true });
      writeFileSync(p.path, p.content, "utf8");
      kaydet("arac_izi", { islem: "dosya_yazma", yol: p.path, bayt: Buffer.byteLength(p.content) });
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
      kaydet("arac_izi", { islem: "arac_cagrisi", arac_id: u.toolCallId, baslik: u.title, tur_: u.kind, durum: u.status, girdi: u.rawInput });
      satir(renk.sari(`▶ [araç] ${u.title || u.kind || "araç"}${u.status ? ` (${u.status})` : ""}`));
      break;
    case "tool_call_update": {
      // Bazı ajanlar (ör. claude-agent-acp) komutu/girdiyi ilk tool_call'da boş gönderip
      // sonraki güncellemede doldurur; izde görünmesi için ayrıca kaydediyoruz.
      const girdi = u.rawInput && Object.keys(u.rawInput).length ? JSON.stringify(u.rawInput) : null;
      if (girdi && girdi !== sonGirdi.get(u.toolCallId)) {
        sonGirdi.set(u.toolCallId, girdi);
        kaydet("arac_izi", { islem: "arac_girdisi", arac_id: u.toolCallId, baslik: u.title, girdi: u.rawInput });
        const ozet = u.rawInput.command || u.rawInput.file_path || u.rawInput.path;
        if (ozet) satir(renk.gri(`  │ ${String(ozet).slice(0, 160)}`));
      }
      if (u.rawOutput !== undefined)
        kaydet("arac_izi", { islem: "arac_ciktisi", arac_id: u.toolCallId, cikti: String(typeof u.rawOutput === "string" ? u.rawOutput : JSON.stringify(u.rawOutput)).slice(0, 2000) });
      if (u.status) {
        kaydet("arac_izi", { islem: "arac_durumu", arac_id: u.toolCallId, durum: u.status });
        if (u.status === "completed" || u.status === "failed")
          satir((u.status === "completed" ? renk.yesil : renk.kirmizi)(`  └ [araç] ${u.title || u.toolCallId}: ${u.status}`));
      }
      break;
    }
    case "plan":
      satir(renk.mavi("[plan]"));
      for (const e of u.entries || []) satir(renk.mavi(`  - [${e.status}] ${e.content}`));
      break;
    default:
      break; // available_commands_update, current_mode_update vb. yalnızca kayda girer
  }
}

async function izinSor(p) {
  const tc = p.toolCall || {};
  const secenekler = p.options || [];
  const baslik = tc.title || tc.kind || tc.toolCallId || "bilinmeyen araç";
  satir(renk.sari(`\n⚠ [izin] Ajan şu işlem için izin istiyor: ${baslik}`));
  if (tc.rawInput) satir(renk.gri(`  girdi: ${JSON.stringify(tc.rawInput)}`));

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

  kaydet("izin_karari", { arac_id: tc.toolCallId, baslik, girdi: tc.rawInput, secenek: secim?.optionId ?? null, tur_: secim?.kind ?? "iptal", kaynak });
  if (!secim) return { outcome: { outcome: "cancelled" } };
  satir((secim.kind.startsWith("allow") ? renk.yesil : renk.kirmizi)(`  → ${secim.name}`));
  return { outcome: { outcome: "selected", optionId: secim.optionId } };
}

// ---------- ana akış ----------
let oturumId = null;
process.on("SIGINT", () => {
  if (oturumId) {
    satir(renk.kirmizi("\n[çekirdek] iptal ediliyor (session/cancel)…"));
    gonder({ method: "session/cancel", params: { sessionId: oturumId } });
    setTimeout(() => bitir(130), 2000);
  } else bitir(130);
});

function bitir(kod) {
  kaydet("bitis", { cikis_kodu: kod });
  rl.close();
  alt.stdin.end();
  alt.kill();
  console.log(renk.mavi(`\n[çekirdek] oturum kaydı: ${logYolu}`));
  process.exit(kod);
}

try {
  const init = await istek("initialize", {
    protocolVersion: PROTOKOL_SURUMU,
    clientCapabilities: { fs: { readTextFile: true, writeTextFile: true }, terminal: false },
    clientInfo: { name: "lin-cekirdek", version: "0.1.0" },
  });
  satir(renk.mavi(`[çekirdek] initialize tamam: protokol v${init.protocolVersion}${init.agentInfo?.name ? `, ajan: ${init.agentInfo.name}` : ""}`));

  const oturum = await istek("session/new", { cwd: calismaDizini, mcpServers: [] });
  oturumId = oturum.sessionId;
  kaydet("oturum", { session_id: oturumId });
  satir(renk.mavi(`[çekirdek] session/new tamam: ${oturumId}`));

  // İzinlerin her zaman Çekirdek'e sorulması için ajanın modunu ayardan seçiyoruz.
  // (ör. Claude, kullanıcının kendi ayarına göre "auto" modda açılıp izin sormadan çalışabilir.)
  const modlar = oturum.modes?.availableModes || [];
  const istenenMod = ayar.oturum_modu;
  if (istenenMod && oturum.modes?.currentModeId !== istenenMod) {
    if (modlar.some((m) => m.id === istenenMod)) {
      await istek("session/set_mode", { sessionId: oturumId, modeId: istenenMod });
      kaydet("mod", { onceki: oturum.modes.currentModeId, yeni: istenenMod });
      satir(renk.mavi(`[çekirdek] ajan modu: ${oturum.modes.currentModeId} -> ${istenenMod}`));
    } else {
      satir(renk.sari(`[çekirdek] uyarı: ajan "${istenenMod}" modunu desteklemiyor (mevcut: ${modlar.map((m) => m.id).join(", ") || "yok"})`));
      kaydet("uyari", { mesaj: `oturum_modu desteklenmiyor: ${istenenMod}` });
    }
  }

  satir(renk.mavi(`[çekirdek] session/prompt gönderiliyor:\n  "${gorev}"\n`));
  const sonuc = await istek("session/prompt", { sessionId: oturumId, prompt: [{ type: "text", text: gorev }] });
  satir(renk.mavi(`\n[çekirdek] görev bitti, stopReason: ${sonuc.stopReason}`));
  kaydet("sonuc", { stop_reason: sonuc.stopReason });
  bitir(0);
} catch (e) {
  satir(renk.kirmizi(`[çekirdek] hata: ${e.message}`));
  kaydet("hata", { mesaj: e.message });
  bitir(1);
}
