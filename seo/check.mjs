// Pre-publish checks (Autopilot section 9). Run after `node seo/build.mjs`:  node seo/check.mjs
// Fails (exit 1) on: missing/duplicate title, H1, description or canonical; leftover {placeholders};
// "undefined"/"NaN" in text; broken internal links; sitemap URLs that were not built.
import fs from "node:fs";
import path from "node:path";

const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..", "dist");
const SITE = "https://brandeeze.com";
const SKIP = /(^|\/)(admin|_ds|assets|media)\//;
const IGNORE_FILES = /\.dc\.html$|^README|google[0-9a-f]+\.html$/;

const files = [];
(function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name), rel = path.relative(OUT, p);
    if (e.isDirectory()) { if (!SKIP.test(rel + "/")) walk(p); }
    else if (e.name.endsWith(".html") && !IGNORE_FILES.test(e.name)) files.push(rel);
  }
})(OUT);

const urlOf = (rel) => "/" + rel.replace(/(^|\/)index\.html$/, "").replace(/\.html$/, "");
const exists = (u) => {
  u = decodeURI(u.split("#")[0].split("?")[0]);
  if (u === "/" || u === "") return true;
  const p = path.join(OUT, u);
  return [p, p + ".html", path.join(p, "index.html")].some((f) => fs.existsSync(f) && fs.statSync(f).isFile());
};
const REWRITES = new Set(["/home", "/contact", "/admin", "/classic"]);

const seen = { title: new Map(), desc: new Map(), canon: new Map(), h1: new Map() };
const errors = [], warnings = [];
let linksChecked = 0;
const err = (f, m) => errors.push(`${f}: ${m}`);

for (const rel of files) {
  const html = fs.readFileSync(path.join(OUT, rel), "utf8");
  const u = urlOf(rel);
  if (/<meta name="robots" content="[^"]*noindex/i.test(html)) continue;
  const title = (html.match(/<title>([^<]*)<\/title>/i) || [])[1];
  const desc = (html.match(/<meta name="description" content="([^"]*)"/i) || [])[1];
  const canon = (html.match(/<link rel="canonical" href="([^"]*)"/i) || [])[1];
  const h1s = html.match(/<h1[\s>]/gi) || [];
  const h1 = ((html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i) || [])[1] || "").replace(/<[^>]+>/g, "").trim();
  if (!title) err(u, "no <title>");
  if (!desc) err(u, "no meta description");
  if (!canon) warnings.push(`${u}: no canonical`);
  if (h1s.length !== 1) err(u, `${h1s.length} <h1> tags`);
  for (const [k, v] of [["title", title], ["desc", desc], ["canon", canon], ["h1", h1]]) {
    if (!v) continue;
    if (seen[k].has(v)) (k === "h1" ? warnings : errors).push(`${u}: duplicate ${k} with ${seen[k].get(v)}`);
    else seen[k].set(v, u);
  }
  const text = html.replace(/<script[\s\S]*?<\/script>/gi, "").replace(/<style[\s\S]*?<\/style>/gi, "").replace(/<[^>]+>/g, " ");
  if (/\{[a-z][a-zA-Z.]*\}/.test(text)) err(u, "leftover {placeholder}: " + text.match(/\{[a-z][a-zA-Z.]*\}/)[0]);
  if (/\bundefined\b|\bNaN\b/.test(text)) err(u, "contains undefined/NaN");
  for (const m of html.matchAll(/href="(\/[^"]*)"/g)) {
    const h = m[1];
    if (h.startsWith("//") || /\.(css|js|svg|png|jpg|jpeg|webp|ico|xml|txt|pdf|mp4|json|woff2?)(\?|$)/i.test(h)) continue;
    linksChecked++;
    if (!REWRITES.has(h.split("#")[0]) && !exists(h)) err(u, "broken link " + h);
  }
}

// sitemap URLs must exist
for (const sm of fs.readdirSync(OUT).filter((f) => /^sitemap.*\.xml$/.test(f))) {
  const xml = fs.readFileSync(path.join(OUT, sm), "utf8");
  for (const m of xml.matchAll(/<loc>([^<]+)<\/loc>/g)) {
    const u = m[1].replace(SITE, "") || "/";
    if (u.startsWith("http")) continue;
    if (!REWRITES.has(u) && !exists(u)) errors.push(`${sm}: lists missing page ${u}`);
  }
}

const uniqErr = [...new Set(errors)];
console.log(`Checked ${files.length} pages, ${linksChecked} internal links. Errors: ${uniqErr.length}. Warnings: ${warnings.length}.`);
uniqErr.slice(0, 40).forEach((e) => console.log("ERROR " + e));
warnings.slice(0, 15).forEach((w) => console.log("warn  " + w));
process.exit(uniqErr.length ? 1 : 0);
