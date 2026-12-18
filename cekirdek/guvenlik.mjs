// LIN Çekirdek güvenlik yardımcıları (#119). Yalnızca Node.js standart kütüphanesi.
//   - yolDenetle: ajanın fs/read_text_file ve fs/write_text_file isteklerini repo köküyle (ve yazmada
//     izinli dizinlerle) sınırlar; ".." ile, mutlak yolla, başka sürücüyle ya da sembolik bağla dışarı
//     çıkmayı ve .git/ altına erişimi reddeder.
//   - ortamTemizle: ACP alt sürecine geçen ortamdan API anahtarı/token değişkenlerini siler; böylece
//     araç kullanıcının yerel aboneliği yerine bilgisayarda tanımlı bir API anahtarını tüketmez.
import { existsSync, realpathSync } from "node:fs";
import { basename, dirname, isAbsolute, relative, resolve, sep } from "node:path";

const pencere = process.platform === "win32";
const esitle = (p) => (pencere ? p.toLowerCase() : p);

// Var olmayan bir yolun (ör. yazılacak yeni dosya) gerçek konumunu, var olan en yakın üst dizinin
// gerçek yolu üzerinden bulur; böylece sembolik bağla dışarı çıkılması da yakalanır.
function gercekYol(p) {
  const kalan = [];
  let y = p;
  while (!existsSync(y)) {
    const ust = dirname(y);
    if (ust === y) return p;
    kalan.unshift(basename(y));
    y = ust;
  }
  return resolve(realpathSync.native(y), ...kalan);
}

// kok içinde mi? (kok'un kendisi de içeride sayılır)
export function icinde(kok, hedef) {
  const r = relative(esitle(kok), esitle(hedef));
  return r === "" || (r !== ".." && !r.startsWith(".." + sep) && !isAbsolute(r));
}

/**
 * @param {string} calismaDizini repo kökü
 * @param {string} istenen ajanın verdiği yol (mutlak ya da göreli)
 * @param {{yazma?: boolean, yazilabilir?: string[]}} [secenek] yazilabilir: yazmaya izinli mutlak dizinler
 * @returns {{ok: true, yol: string} | {ok: false, neden: string}}
 */
export function yolDenetle(calismaDizini, istenen, secenek = {}) {
  if (typeof istenen !== "string" || !istenen.trim() || istenen.includes("\0")) return { ok: false, neden: "geçersiz yol" };
  const kok = gercekYol(resolve(calismaDizini));
  const hedef = gercekYol(resolve(kok, istenen));
  if (!icinde(kok, hedef)) return { ok: false, neden: "yol çalışma dizininin (repo kökü) dışında" };
  const ilk = relative(kok, hedef).split(/[\\/]/)[0];
  if (ilk.toLowerCase() === ".git") return { ok: false, neden: ".git/ altına erişim yasak" };
  if (secenek.yazma) {
    const izinli = (secenek.yazilabilir || []).map((d) => gercekYol(resolve(kok, d)));
    if (!izinli.some((d) => icinde(d, hedef))) {
      return { ok: false, neden: `yazma yalnızca izinli dizinlerde yapılabilir: ${izinli.map((d) => relative(kok, d).split(sep).join("/") || ".").join(", ")}` };
    }
  }
  return { ok: true, yol: hedef };
}

// ACP alt sürecine geçmemesi gereken anahtar/token değişkenleri. Liste açıkça yazıldı; ek olarak
// adı _API_KEY ile biten her değişken de silinir (ör. DEEPSEEK_API_KEY).
export const GIZLI_DEGISKENLER = [
  "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_API_KEY",
  "OPENAI_API_KEY", "OPENAI_ORG_ID", "OPENAI_PROJECT_ID", "CODEX_API_KEY", "AZURE_OPENAI_API_KEY",
  "MISTRAL_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_API_KEY",
];

/**
 * @param {Record<string,string|undefined>} kaynak ör. process.env
 * @returns {{ortam: Record<string,string|undefined>, silinen: string[]}} silinen: yalnızca adlar, değerler asla
 */
export function ortamTemizle(kaynak) {
  const ortam = { ...kaynak };
  const silinen = [];
  const liste = new Set(GIZLI_DEGISKENLER);
  for (const ad of Object.keys(ortam)) {
    const buyuk = ad.toUpperCase(); // Windows'ta ortam adları büyük/küçük harf duyarsız
    if (liste.has(buyuk) || buyuk.endsWith("_API_KEY")) {
      delete ortam[ad];
      silinen.push(ad);
    }
  }
  return { ortam, silinen: silinen.sort() };
}

// ---------- oturum kaydı maskeleme ----------
// oturum.jsonl repoya kanıt olarak girer. Makineye özel yollar ve hesap kimliği kayda yazılmamalı:
// claude-agent-acp kimlik doğrulama bildirimlerinde hesap e-postasını ve organizasyon adını gönderir;
// Git Bash / MSYS yolları "/c/Users/..." biçimindedir.

/** Değeri "<gizli>" yapılan kimlik alanları (anahtar adına göre, büyük/küçük harf duyarsız). */
const KIMLIK_ALANI = /^(e-?mail|user_?e-?mail|organi[sz]ation(_?(name|id|uuid))?|org_?(name|id|uuid)|account_?(id|uuid)|user_?(id|uuid))$/i;
/** Metnin içinde kalan e-posta adresleri. */
const EPOSTA = /[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}/g;

/**
 * Bir yolun kayıtta görülebilecek biçimleri: "C:\\x", "C:/x", "/c/x" (Git Bash), "/C/x", "/mnt/c/x" (WSL).
 * @param {string} yol
 * @returns {string[]}
 */
export function yolBicimleri(yol) {
  if (typeof yol !== "string" || yol.length <= 3) return [];
  const ileri = yol.split("\\").join("/");
  const bicimler = new Set([yol, ileri]);
  const m = /^([A-Za-z]):\/(.*)$/.exec(ileri);
  if (m) {
    const [, surucu, kalan] = m;
    for (const b of [`/${surucu.toLowerCase()}/${kalan}`, `/${surucu.toUpperCase()}/${kalan}`, `/mnt/${surucu.toLowerCase()}/${kalan}`]) bicimler.add(b);
  }
  return [...bicimler];
}

/**
 * Kayıt nesnesini maskelenmiş JSON satırına çeviren fonksiyon üretir.
 * @param {Array<[string, string]>} yollar [yol, yerine] çiftleri, örn. [[repoKoku, "<repo>"], [homedir(), "~"]]
 * @returns {(kayit: unknown) => string}
 */
export function kayitMaskeleyici(yollar) {
  const ciftler = yollar
    .flatMap(([yol, yerine]) => yolBicimleri(yol).map((y) => [JSON.stringify(y).slice(1, -1), yerine]))
    .sort((a, b) => b[0].length - a[0].length); // uzun yol önce: repo kullanıcı klasörünün içinde olabilir
  return (kayit) => {
    let metin = JSON.stringify(kayit, (anahtar, deger) =>
      KIMLIK_ALANI.test(anahtar) && (typeof deger === "string" || typeof deger === "number") ? "<gizli>" : deger);
    for (const [aranan, yerine] of ciftler) metin = metin.split(aranan).join(yerine);
    return metin.replace(EPOSTA, "<e-posta>");
  };
}
