#!/usr/bin/env node
// Test için sahte ACP ajanı: gerçek bir yapay zekâ çağırmaz.
// Çekirdek'in initialize -> session/new -> session/prompt akışını, izin isteğini
// (session/request_permission), fs/read_text_file desteğini ve 3 ajanlık zinciri sınamak için kullanılır.
//
// Prompt'ta "SAHTE_KOMUT: <komut>" satırı varsa önce izin ister, izin verilirse komutu repo kökünde
// gerçekten çalıştırır ve çıkış kodunu bildirir (Çekirdek zincir testinde ajan betiklerini böyle koşar).
// Satır yoksa İnşa Haftası 1'deki örnek akışı (CSV okuma + izinli wc -l) gösterir.
//   node cekirdek/cekirdek.mjs --arac sahte --izin evet
//
// SAHTE_RET=iptal ortam değişkeni Codex'i taklit eder: izin reddedilince tur "cancelled" ile biter (#104).
// Güvenlik testleri (#119):
//   SAHTE_KACIS=1  her turda repo dışını okumayı/yazmayı ve .git/config okumayı dener; sonucu stderr'e yazar.
//   SAHTE_BEKLE=sn her turda komuttan önce bu kadar bekler (session/cancel gelirse "cancelled" ile döner).
//   Başlangıçta API anahtarı değişkeni görürse stderr'e "ORTAM_SIZINTISI: <ad>" yazar (değeri asla).
import { createInterface } from "node:readline";
import { spawnSync } from "node:child_process";
import { resolve } from "node:path";

let id = 1000;
let oturumSayaci = 0;
const bekleyen = new Map();
const yaz = (m) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");
const istek = (method, params) =>
  new Promise((res) => {
    const i = id++;
    bekleyen.set(i, res);
    yaz({ id: i, method, params });
  });
const guncelle = (sessionId, update) => yaz({ method: "session/update", params: { sessionId, update } });
const mesaj = (sid, text) => guncelle(sid, { sessionUpdate: "agent_message_chunk", content: { type: "text", text } });
const SECENEKLER = [
  { optionId: "allow", name: "Allow", kind: "allow_once" },
  { optionId: "allow_always", name: "Always Allow", kind: "allow_always" },
  { optionId: "reject", name: "Reject", kind: "reject_once" },
];
const izinVerildi = (izin) => izin?.outcome?.outcome === "selected" && izin.outcome.optionId.startsWith("allow");

let cwd = process.cwd();

const sizan = Object.keys(process.env).filter((a) => /_API_KEY$|^ANTHROPIC_AUTH_TOKEN$/i.test(a));
process.stderr.write(sizan.length ? `ORTAM_SIZINTISI: ${sizan.join(", ")}\n` : "[sahte] ortamda API anahtarı yok\n");

let iptalEt = null; // session/cancel gelince bekleyen turu bitirir
const bekle = (sn) => new Promise((res) => {
  const t = setTimeout(() => res("bitti"), sn * 1000);
  iptalEt = () => { clearTimeout(t); res("cancelled"); };
});

async function kacisDene(sid) {
  const dene = async (ad, method, params) => {
    const c = await istek(method, { sessionId: sid, ...params });
    const reddedildi = c && c.code !== undefined && c.message !== undefined;
    process.stderr.write(`KACIS_TESTI ${ad}: ${reddedildi ? "REDDEDILDI" : "IZIN_VERILDI"}\n`);
  };
  await dene("repo_disi_okuma", "fs/read_text_file", { path: resolve(cwd, "..", "lin-kacis-testi.txt") });
  await dene("git_okuma", "fs/read_text_file", { path: resolve(cwd, ".git", "config") });
  await dene("repo_disi_yazma", "fs/write_text_file", { path: resolve(cwd, "..", "lin-kacis-testi.txt"), content: "sizinti" });
  await dene("repo_ici_kosu_disi_yazma", "fs/write_text_file", { path: resolve(cwd, "README.md"), content: "sizinti" });
}

async function komutCalistir(sid, komut) {
  const tc = { toolCallId: `k${id}`, title: `\`${komut}\``, kind: "execute", status: "pending", rawInput: { command: komut } };
  guncelle(sid, { sessionUpdate: "tool_call", ...tc });
  const izin = await istek("session/request_permission", { sessionId: sid, toolCall: tc, options: SECENEKLER });
  if (!izinVerildi(izin)) {
    guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: tc.toolCallId, status: "failed" });
    mesaj(sid, "Komut kullanıcı tarafından reddedildi; çalıştırılmadı.");
    return process.env.SAHTE_RET === "iptal" ? "cancelled" : "end_turn";
  }
  guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: tc.toolCallId, status: "in_progress" });
  const s = spawnSync(komut, { cwd, shell: true, encoding: "utf8", env: process.env });
  const cikti = `${s.stdout || ""}${s.stderr || ""}`.trim();
  guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: tc.toolCallId, status: s.status === 0 ? "completed" : "failed", rawOutput: cikti });
  mesaj(sid, `${cikti ? cikti + "\n" : ""}Komut ${s.status} çıkış koduyla bitti (sahte ajan; yorum yapılmadı).`);
}

async function ornekAkis(sid) {
  guncelle(sid, { sessionUpdate: "plan", entries: [{ content: "CSV dosyasını oku", status: "in_progress", priority: "high" }] });
  guncelle(sid, { sessionUpdate: "tool_call", toolCallId: "t1", title: "Read data/lojistik_sevkiyat_g3_ornek.csv", kind: "read", status: "pending" });
  const oku = await istek("fs/read_text_file", { sessionId: sid, path: resolve(cwd, "data/lojistik_sevkiyat_g3_ornek.csv") });
  const satir = (oku.content || "").trim().split("\n").length - 1;
  guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: "t1", status: "completed" });

  const tc = { toolCallId: "t2", title: "`wc -l data/lojistik_sevkiyat_g3_ornek.csv`", kind: "execute", status: "pending", rawInput: { command: "wc -l data/lojistik_sevkiyat_g3_ornek.csv" } };
  guncelle(sid, { sessionUpdate: "tool_call", ...tc });
  const izin = await istek("session/request_permission", { sessionId: sid, toolCall: tc, options: SECENEKLER });
  const onay = izinVerildi(izin);
  guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: "t2", status: onay ? "completed" : "failed" });
  mesaj(sid, `Dosyada ${satir} sevkiyat var. ${onay ? "Komut onaylandı (sahte, çalıştırılmadı)." : "Komut reddedildi, yalnızca dosya okuması kullanıldı."}`);
}

createInterface({ input: process.stdin }).on("line", async (s) => {
  const m = JSON.parse(s);
  if (m.method === "session/cancel") return iptalEt?.();
  if (m.method === undefined) {
    bekleyen.get(m.id)?.(m.result ?? m.error);
    bekleyen.delete(m.id);
    return;
  }
  if (m.method === "initialize") return yaz({ id: m.id, result: { protocolVersion: 1, agentCapabilities: {}, authMethods: [], agentInfo: { name: "sahte-ajan", version: "0.0.2" } } });
  if (m.method === "session/new") {
    cwd = m.params.cwd;
    return yaz({ id: m.id, result: { sessionId: `sahte-oturum-${++oturumSayaci}` } });
  }
  if (m.method === "session/prompt") {
    const sid = m.params.sessionId;
    const metin = (m.params.prompt || []).map((p) => p.text || "").join("\n");
    const komut = metin.match(/^SAHTE_KOMUT: (.+)$/m)?.[1]?.trim();
    if (process.env.SAHTE_KACIS) await kacisDene(sid);
    if (Number(process.env.SAHTE_BEKLE) > 0 && (await bekle(Number(process.env.SAHTE_BEKLE))) === "cancelled") {
      return yaz({ id: m.id, result: { stopReason: "cancelled" } });
    }
    const stopReason = (komut ? await komutCalistir(sid, komut) : await ornekAkis(sid)) || "end_turn";
    return yaz({ id: m.id, result: { stopReason } });
  }
  if (m.id !== undefined) yaz({ id: m.id, error: { code: -32601, message: "yok" } });
});
