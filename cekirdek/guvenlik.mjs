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
