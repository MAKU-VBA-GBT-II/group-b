// Çekirdek güvenlik yardımcıları için birim testleri (#119). Çalıştırma: node --test tests/test_cekirdek_guvenlik.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, symlinkSync, rmSync } from "node:fs";
import { join, resolve } from "node:path";
import { tmpdir } from "node:os";
import { yolDenetle, ortamTemizle, kayitMaskeleyici, yolBicimleri } from "../cekirdek/guvenlik.mjs";

const kok = mkdtempSync(join(tmpdir(), "lin-guvenlik-"));
const repo = join(kok, "repo");
const kosu = join(repo, "runs", "2026-12-18T00-00-00Z-sahte");
mkdirSync(join(repo, ".git"), { recursive: true });
mkdirSync(join(repo, "data"), { recursive: true });
mkdirSync(kosu, { recursive: true });
writeFileSync(join(repo, "data", "ornek.csv"), "a,b\n");
writeFileSync(join(kok, "gizli.txt"), "gizli");
process.on("exit", () => rmSync(kok, { recursive: true, force: true }));

test("repo içindeki dosya okunabilir (göreli ve mutlak yol)", () => {
  assert.equal(yolDenetle(repo, "data/ornek.csv").ok, true);
  assert.equal(yolDenetle(repo, join(repo, "data", "ornek.csv")).ok, true);
});

test(".. ile repo dışına çıkış reddedilir", () => {
  const d = yolDenetle(repo, "../gizli.txt");
  assert.equal(d.ok, false);
  assert.match(d.neden, /dışında/);
  assert.equal(yolDenetle(repo, "data/../../gizli.txt").ok, false);
});

test("repo dışındaki mutlak yol reddedilir", () => {
  assert.equal(yolDenetle(repo, join(kok, "gizli.txt")).ok, false);
  assert.equal(yolDenetle(repo, resolve("/")).ok, false);
});

test("adı .. ile başlayan ama repo içinde olan dosya reddedilmez", () => {
  assert.equal(yolDenetle(repo, "data/..notlar.txt").ok, true);
});

test(".git/ altı okunamaz ve yazılamaz", () => {
  assert.equal(yolDenetle(repo, ".git/config").ok, false);
  assert.equal(yolDenetle(repo, ".GIT/config").ok, false); // büyük/küçük harf duyarsız dosya sistemlerinde de aynı dizin
  assert.equal(yolDenetle(repo, ".git/hooks/pre-commit", { yazma: true, yazilabilir: [repo] }).ok, false);
});

test("yazma yalnızca izinli dizinlerde yapılabilir", () => {
  assert.equal(yolDenetle(repo, join(kosu, "ajan1.json"), { yazma: true, yazilabilir: [kosu] }).ok, true);
  assert.equal(yolDenetle(repo, join(kosu, "alt", "yeni.json"), { yazma: true, yazilabilir: [kosu] }).ok, true);
  const d = yolDenetle(repo, "README.md", { yazma: true, yazilabilir: [kosu] });
  assert.equal(d.ok, false);
  assert.match(d.neden, /izinli dizin/);
  assert.equal(yolDenetle(repo, "../disari.txt", { yazma: true, yazilabilir: [kosu] }).ok, false);
});

test("sembolik bağla repo dışına çıkış reddedilir", (t) => {
  try {
    symlinkSync(kok, join(repo, "data", "kacis"), "junction");
  } catch {
    return t.skip("bu sistemde sembolik bağ oluşturulamadı");
  }
  assert.equal(yolDenetle(repo, "data/kacis/gizli.txt").ok, false);
  assert.equal(yolDenetle(repo, "data/kacis/yeni.txt", { yazma: true, yazilabilir: [join(repo, "data")] }).ok, false);
});

test("geçersiz yol reddedilir", () => {
  for (const y of ["", "   ", null, undefined, 42, "data/a\0b"]) assert.equal(yolDenetle(repo, y).ok, false);
});

test("API anahtarı değişkenleri silinir, diğerleri kalır; değerler raporlanmaz", () => {
  const { ortam, silinen } = ortamTemizle({
    PATH: "/usr/bin", HOME: "/home/x", ANTHROPIC_API_KEY: "sk-ant-x", anthropic_auth_token: "t", OPENAI_API_KEY: "sk-x",
    CODEX_API_KEY: "c", MISTRAL_API_KEY: "m", GEMINI_API_KEY: "g", GOOGLE_API_KEY: "g2", DEEPSEEK_API_KEY: "d", PYTHONUTF8: "1",
  });
  assert.deepEqual(Object.keys(ortam).sort(), ["HOME", "PATH", "PYTHONUTF8"]);
  assert.deepEqual(silinen, ["ANTHROPIC_API_KEY", "CODEX_API_KEY", "DEEPSEEK_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "MISTRAL_API_KEY", "OPENAI_API_KEY", "anthropic_auth_token"]);
  assert.ok(!JSON.stringify(silinen).includes("sk-"));
});

test("kaynak ortam nesnesi değiştirilmez", () => {
  const kaynak = { OPENAI_API_KEY: "x", PATH: "p" };
  ortamTemizle(kaynak);
  assert.equal(kaynak.OPENAI_API_KEY, "x");
});

test("kayıt maskeleme: ACP hesap kimliği (e-posta, organizasyon) gizlenir", () => {
  const m = kayitMaskeleyici([]);
  const kayit = {
    olay: "gelen",
    mesaj: { method: "auth/status_update", params: { accounts: [{ label: "Claude Pro", email: "ornek.kisi@example.com", organization: "Ornek Org", plan: "pro" }] } },
  };
  const satir = m(kayit);
  assert.ok(!satir.includes("ornek.kisi@example.com") && !satir.includes("Ornek Org"));
  const geri = JSON.parse(satir);
  assert.equal(geri.mesaj.params.accounts[0].email, "<gizli>");
  assert.equal(geri.mesaj.params.accounts[0].organization, "<gizli>");
  assert.equal(geri.mesaj.params.accounts[0].plan, "pro");
  assert.equal(geri.mesaj.params.accounts[0].label, "Claude Pro");
});

test("kayıt maskeleme: metin içindeki e-posta adresi gizlenir, paket sürümleri bozulmaz", () => {
  const m = kayitMaskeleyici([]);
  const satir = m({ metin: "giriş yapan: kisi_1@ornek.com.tr; araç: @agentclientprotocol/claude-agent-acp@0.5.1" });
  assert.ok(!satir.includes("kisi_1@ornek.com.tr"));
  assert.ok(satir.includes("<e-posta>"));
  assert.ok(satir.includes("@agentclientprotocol/claude-agent-acp@0.5.1"));
});

test("kayıt maskeleme: Windows, Git Bash ve WSL yol biçimleri maskelenir", () => {
  assert.deepEqual(yolBicimleri("C:\\Users\\kisi").sort(), ["/C/Users/kisi", "/c/Users/kisi", "/mnt/c/Users/kisi", "C:/Users/kisi", "C:\\Users\\kisi"].sort());
  const m = kayitMaskeleyici([["C:\\Users\\kisi\\proje", "<repo>"], ["C:\\Users\\kisi", "~"]]);
  const satir = m({ a: "C:\\Users\\kisi\\proje\\data\\x.csv", b: "/c/Users/kisi/proje/runs", c: "/c/Users/kisi/.claude", d: "C:/Users/kisi/AppData", e: "/mnt/c/Users/kisi/x" });
  assert.ok(!satir.includes("kisi"), satir);
  const geri = JSON.parse(satir);
  assert.equal(geri.a, "<repo>\\data\\x.csv");
  assert.equal(geri.b, "<repo>/runs");
  assert.equal(geri.c, "~/.claude");
});

test("kayıt maskeleme: POSIX yolları ve kısa yollar", () => {
  const m = kayitMaskeleyici([["/home/kisi/proje", "<repo>"], ["/home/kisi", "~"], ["/", "x"]]);
  const geri = JSON.parse(m({ a: "/home/kisi/proje/src", b: "/home/kisi/.npm", c: "/usr/bin" }));
  assert.deepEqual(geri, { a: "<repo>/src", b: "~/.npm", c: "/usr/bin" });
});
