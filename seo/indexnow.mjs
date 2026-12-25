// Send changed URLs to IndexNow (Bing, Yandex, Seznam, Naver; Bing feeds Copilot). Google does not use IndexNow.
// usage: node seo/indexnow.mjs /path1 /path2 ...      (or full https://brandeeze.com/... URLs)
//        node seo/indexnow.mjs --sitemap              (send every URL in dist/sitemap*.xml; use rarely)
import fs from "node:fs";
const KEY = "251b5df557c101b3e2d72e1fa7f27319"; // key file: /251b5df557c101b3e2d72e1fa7f27319.txt in the site root
const HOST = "brandeeze.com", SITE = "https://" + HOST;
let urls = process.argv.slice(2).filter((a) => !a.startsWith("--"));
if (process.argv.includes("--sitemap")) {
  for (const f of fs.readdirSync("dist").filter((f) => /^sitemap.*\.xml$/.test(f)))
    urls.push(...[...fs.readFileSync("dist/" + f, "utf8").matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]));
}
urls = [...new Set(urls.map((u) => (u.startsWith("http") ? u : SITE + (u.startsWith("/") ? u : "/" + u))))];
if (!urls.length) { console.log("No URLs given."); process.exit(0); }
for (let i = 0; i < urls.length; i += 10000) {
  const res = await fetch("https://api.indexnow.org/indexnow", { method: "POST", headers: { "Content-Type": "application/json; charset=utf-8" },
    body: JSON.stringify({ host: HOST, key: KEY, keyLocation: SITE + "/" + KEY + ".txt", urlList: urls.slice(i, i + 10000) }) });
  console.log("IndexNow", res.status, res.statusText, urls.slice(i, i + 10000).length, "URLs");
}
