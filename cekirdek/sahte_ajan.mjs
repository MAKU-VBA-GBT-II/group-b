#!/usr/bin/env node
// Test için sahte ACP ajanı: gerçek bir yapay zekâ çağırmaz, hiçbir komut çalıştırmaz.
// Çekirdek'in initialize -> session/new -> session/prompt akışını, izin isteğini
// (session/request_permission) ve fs/read_text_file desteğini sınamak için kullanılır.
//   node cekirdek/cekirdek.mjs --arac sahte
import { createInterface } from "node:readline";
import { resolve } from "node:path";

let id = 1000;
const bekleyen = new Map();
const yaz = (m) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");
const istek = (method, params) =>
  new Promise((res) => {
    const i = id++;
    bekleyen.set(i, res);
    yaz({ id: i, method, params });
  });
const guncelle = (sessionId, update) => yaz({ method: "session/update", params: { sessionId, update } });

let cwd = process.cwd();

createInterface({ input: process.stdin }).on("line", async (s) => {
  const m = JSON.parse(s);
  if (m.method === undefined) {
    bekleyen.get(m.id)?.(m.result ?? m.error);
    bekleyen.delete(m.id);
    return;
  }
  if (m.method === "initialize") return yaz({ id: m.id, result: { protocolVersion: 1, agentCapabilities: {}, authMethods: [], agentInfo: { name: "sahte-ajan", version: "0.0.1" } } });
  if (m.method === "session/new") {
    cwd = m.params.cwd;
    return yaz({ id: m.id, result: { sessionId: "sahte-oturum-1" } });
  }
  if (m.method === "session/prompt") {
    const sid = m.params.sessionId;
    guncelle(sid, { sessionUpdate: "plan", entries: [{ content: "CSV dosyasını oku", status: "in_progress", priority: "high" }] });

    // 1) dosya okuma (izin gerektirmeyen araç, istemcinin fs desteği ile)
    guncelle(sid, { sessionUpdate: "tool_call", toolCallId: "t1", title: "Read data/lojistik_sevkiyat_g3_ornek.csv", kind: "read", status: "pending" });
    const oku = await istek("fs/read_text_file", { sessionId: sid, path: resolve(cwd, "data/lojistik_sevkiyat_g3_ornek.csv") });
    const satir = (oku.content || "").trim().split("\n").length - 1;
    guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: "t1", status: "completed" });

    // 2) izin gerektiren araç
    const tc = { toolCallId: "t2", title: "`wc -l data/lojistik_sevkiyat_g3_ornek.csv`", kind: "execute", status: "pending", rawInput: { command: "wc -l data/lojistik_sevkiyat_g3_ornek.csv" } };
    guncelle(sid, { sessionUpdate: "tool_call", ...tc });
    const izin = await istek("session/request_permission", {
      sessionId: sid,
      toolCall: tc,
      options: [
        { optionId: "allow", name: "Allow", kind: "allow_once" },
        { optionId: "allow_always", name: "Always Allow", kind: "allow_always" },
        { optionId: "reject", name: "Reject", kind: "reject_once" },
      ],
    });
    const onay = izin?.outcome?.outcome === "selected" && izin.outcome.optionId.startsWith("allow");
    guncelle(sid, { sessionUpdate: "tool_call_update", toolCallId: "t2", status: onay ? "completed" : "failed" });

    for (const parca of [`Dosyada ${satir} sevkiyat var. `, onay ? "Komut onaylandı (sahte, çalıştırılmadı)." : "Komut reddedildi, yalnızca dosya okuması kullanıldı."])
      guncelle(sid, { sessionUpdate: "agent_message_chunk", content: { type: "text", text: parca } });
    return yaz({ id: m.id, result: { stopReason: "end_turn" } });
  }
  if (m.id !== undefined) yaz({ id: m.id, error: { code: -32601, message: "yok" } });
});
