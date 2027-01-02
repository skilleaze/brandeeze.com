// Brandeeze build: copies the static site to dist/ and generates service × city SEO pages,
// city hubs, service hubs, /locations, sitemap.xml and robots.txt.
// Run: node seo/build.mjs   (Vercel runs this on every deploy)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { COUNTRIES, CITIES, REGION_ORDER } from "./data/geo.mjs";
import { SERVICES, GROUPS, INDUSTRIES } from "./data/services.mjs";
import { WORK, CATEGORIES, VENTURES, HEADLINE_STATS, PROFILE_PDF } from "./data/work.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "dist");
const SITE = "https://brandeeze.com";
const TODAY = new Date().toISOString().slice(0, 10);
const HQ = { city: "Dubai", cc: "AE", utc: 4 };
// Where the team is based: its city pages may carry a longer direct answer (`baseAnswer` in services.mjs)
const BASE_CITY = "mangalore";
const DS = "/_ds/brandeez-design-system-fbe1068f-90f0-4bec-97b9-453ac5cf9fae/tokens/fonts.css";
const CONTACT_LABEL = { brand: "Branding", video: "Video & content", search: "SEO & performance", data: "SEO & performance", social: "Social media", automation: "Automation", web: "Web & software" };

/* ---------------- helpers ---------------- */
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const KEEP = new Set(["WhatsApp", "Google", "Meta", "Ads", "Instagram", "Facebook", "Shopify", "Arabic", "English"]);
const lc = (s) => s.split(" ").map((w) => KEEP.has(w) || /[A-Z].*[A-Z]/.test(w) ? w : w.toLowerCase()).join(" ");
const TOPIC = { "creative-agency": "creative work", "crm-consultancy": "CRM", "data-analytics-consultancy": "data and analytics", "social-media-autopilot": "social media automation", "meta-ads-agency": "Meta ads" };
const an = (s) => /^(AI|SEO|e-|influencer)/i.test(s) ? "an" : "a";
const topicOf = (svc) => TOPIC[svc.slug] || lc(svc.name.replace(/ (agency|company|consultancy)$/i, ""));
function hash(str) { let h = 2166136261; for (const c of str) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let a = hash(seed); return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const pick = (r, arr) => arr[Math.floor(r() * arr.length)];
function shuffle(r, arr) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const list = (xs) => xs.length < 2 ? xs.join("") : xs.slice(0, -1).join(", ") + " and " + xs[xs.length - 1];
function clock(h) { h = ((h % 24) + 24) % 24; const hh = Math.floor(h), mm = Math.round((h - hh) * 60); const ap = hh >= 12 ? "pm" : "am"; const h12 = hh % 12 === 0 ? 12 : hh % 12; return h12 + (mm ? ":" + String(mm).padStart(2, "0") : "") + ap; }
const trim = (s, n) => s.length <= n ? s : s.slice(0, s.lastIndexOf(" ", n - 1)) + "…";

/* ---------------- geo context ---------------- */
const SVC = Object.fromEntries(SERVICES.map((s) => [s.slug, s]));
const CITY = Object.fromEntries(CITIES.map((c) => [c.slug, c]));
function ctxFor(city) {
  const co = COUNTRIES[city.cc];
  const utc = city.utc ?? co.utc;
  const diff = utc - HQ.utc; // hours the city is ahead of Dubai
  // working-hours overlap (9–18 local) with Dubai 9–18
  const a0 = 9 - utc, a1 = 18 - utc, b0 = 9 - HQ.utc, b1 = 18 - HQ.utc;
  const overlap = Math.max(0, Math.min(a1, b1) - Math.max(a0, b0));
  let tz;
  if (city.cc === "AE" || city.cc === "IN") tz = { short: "Flexible hours", long: `We plan calls around the working day in ${city.name} and travel for workshops and shoots when a project needs it.` };
  else if (Math.abs(utc - HQ.utc) <= 3) tz = { short: "Easy overlap", long: `Our working day overlaps comfortably with ${city.name}, so calls, reviews and quick decisions are simple to schedule.` };
  else tz = { short: "Calls in your hours", long: `We book calls in ${city.name} working hours, run kick-offs and reviews on video and share progress in real time, so the time difference never slows a project down.` };
  const nearby = CITIES.filter((c) => c.slug !== city.slug && c.cc === city.cc);
  const regional = CITIES.filter((c) => c.slug !== city.slug && c.cc !== city.cc && COUNTRIES[c.cc].region === co.region);
  return { co, utc, tz, overlap, nearby: [...nearby, ...regional].slice(0, 6), local: city.cc === HQ.cc };
}
function fill(str, city, ctx) {
  return str.replace(/\{city\}/g, city.name).replace(/\{country\}/g, ctx.co.name).replace(/\{cur\}/g, `${ctx.co.cur[0]} (${ctx.co.cur[1]})`)
    .replace(/\{social\}/g, list(ctx.co.social.slice(0, 3))).replace(/\{region\}/g, ctx.co.region);
}

/* ---------------- shared chrome ---------------- */
const ARROW = '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
// Shared site chrome (same menu and footer as the homepage)
const HOME_BODY = fs.readFileSync(path.join(ROOT, "seo/home/body.html"), "utf8");
const NAV = HOME_BODY.match(/<header class="nav"[\s\S]*?<\/header>/)[0].replace(/href="#/g, 'href="/#').replace(/href="\/#contact"/g, 'href="/contact"');
const FOOTER = fs.readFileSync(path.join(ROOT, "seo/partials/footer.html"), "utf8").replace('<div class="foot-col">\n        <h4>Contact</h4>', '<div class="foot-col">\n        <h4>Popular</h4>\n        <a href="/dubai">Dubai</a>\n        <a href="/abu-dhabi">Abu Dhabi</a>\n        <a href="/riyadh">Riyadh</a>\n        <a href="/london">London</a>\n        <a href="/locations">All locations</a>\n      </div>\n      <div class="foot-col">\n        <h4>Contact</h4>');
function head({ title, desc, url, schema, og }) {
  const ogi = SITE + (og && fs.existsSync(path.join(ROOT, og.replace(/^\//, ""))) ? og : "/assets/og/home.jpg");
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${SITE}${url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="Brandeeze">
<meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${SITE}${url}">
<meta property="og:image" content="${ogi}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="${esc(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="${ogi}"><meta name="twitter:title" content="${esc(title)}"><meta name="twitter:description" content="${esc(desc)}">
<meta property="article:modified_time" content="${TODAY}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#1F2235">
<link rel="preload" href="/_ds/brandeez-design-system-fbe1068f-90f0-4bec-97b9-453ac5cf9fae/assets/fonts/archivo-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${DS}">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/seo.css">
<script type="application/ld+json">${JSON.stringify(schema)}</script>
</head>
<body>
${NAV}
<main>`;
}
function foot() {
  return `</main>
${FOOTER}
<script src="/assets/site.js" defer></script>
<script src="/assets/bz-track.js" defer></script>
</body>
</html>`;
}
const crumbs = (items) => `<nav class="crumbs" aria-label="Breadcrumb">${items.map(([n, u], i) => i === items.length - 1 ? `<span>${esc(n)}</span>` : `<a href="${u}">${esc(n)}</a>`).join("<i>/</i>")}</nav>`;
const crumbSchema = (items) => ({ "@type": "BreadcrumbList", itemListElement: items.map(([n, u], i) => ({ "@type": "ListItem", position: i + 1, name: n, item: SITE + u })) });
const ORG = { "@type": ["ProfessionalService", "Organization"], "@id": SITE + "/#org", name: "Brandeeze", url: SITE + "/", logo: SITE + "/assets/wordmark-on-dark.svg", image: SITE + "/assets/og-image.jpg", email: "hello@brandeeze.com", slogan: "Brands people choose.",
  description: "Brandeeze is a marketing and creative agency based in Mangalore, India, that works with businesses worldwide on branding, video and content, SEO and performance marketing, social media, automation and web and software.",
  knowsAbout: ["Branding", "Logo design", "Video production", "SEO", "Local SEO", "Google Ads", "Meta ads", "Performance marketing", "Social media marketing", "Social media automation", "AI video production", "Marketing automation", "WhatsApp automation", "CRM", "AI automation", "Web design", "E-commerce development", "Software development", "Data analytics"],
  areaServed: [{ "@type": "Place", name: "Worldwide" }, { "@type": "Country", name: "United Arab Emirates" }, { "@type": "Country", name: "Saudi Arabia" }, { "@type": "Country", name: "Qatar" }, { "@type": "Country", name: "India" }],
  contactPoint: { "@type": "ContactPoint", contactType: "sales", email: "hello@brandeeze.com", availableLanguage: ["English", "Arabic"] },
  address: { "@type": "PostalAddress", addressLocality: "Mangalore", addressRegion: "Karnataka", addressCountry: "IN" } };
const webPage = (url, name, desc, about) => ({ "@type": "WebPage", "@id": SITE + url + "#webpage", url: SITE + url, name, description: desc, inLanguage: "en", isPartOf: { "@type": "WebSite", "@id": SITE + "/#website", name: "Brandeeze", url: SITE + "/" }, publisher: { "@id": SITE + "/#org" }, dateModified: TODAY, ...(about ? { about } : {}) });
// Photography (generated in Magnific for Brandeeze)
const CITY_PH = new Set(["dubai", "abu-dhabi", "riyadh", "doha", "london", "new-york", "singapore", "toronto"]);
const GROUP_PH = { agency: "branding", brand: "branding", video: "video", search: "performance", social: "social", automation: "automation", web: "web", data: "performance" };
const withPh = (hero, city) => CITY_PH.has(city.slug) ? hero.replace(/^<section class="hero /, `<section style="--ph:url('/assets/photos/city-${city.slug}.webp')" class="hero has-ph `) : hero;
const svcFig = (g, alt) => `<figure class="hero-fig"><img src="/assets/photos/svc-${GROUP_PH[g]}.webp" alt="${esc(alt)}" width="928" height="1152" fetchpriority="high"></figure>`;
const bars = () => `<div class="bars" aria-hidden="true">${"<i></i>".repeat(6)}</div>`;

/* ---------------- service × city page ---------------- */
function servicePage(svc, city) {
  const ctx = ctxFor(city), co = ctx.co;
  // a service can replace its group's steps and FAQs with its own
  const g = { ...GROUPS[svc.group], ...(svc.steps && { steps: svc.steps }), ...(svc.groupFaqs && { faqs: svc.groupFaqs }) };
  const r = rng(svc.slug + "@" + city.slug);
  const F = (s) => fill(s, city, ctx);
  const url = `/${city.slug}/${svc.slug}`;
  const sName = svc.name, sLow = lc(svc.name), topic = topicOf(svc);
  const layout = Math.floor(r() * 3), order = Math.floor(r() * 3);

  // Page name = the keyword: same words in the address, title and heading (/city/keyword)
  const title = `${sName} in ${city.name} | Brandeeze`;
  const h1 = `${sName} in ${city.name}`;
  const lead = F(pick(r, svc.leads));
  const deliver = shuffle(r, svc.deliver).slice(0, 5 + Math.floor(r() * 2));
  const desc = trim(`${lead} ${deliver.slice(0, 2).map((d) => d[0]).join(", ")} and clear reporting. Free consultation.`, 158);

  // market paragraph variants
  const market = [
    `${city.name} is ${city.angle}. ${cap(co.short)} is ${co.note}. ${co.search}`,
    `Why ${city.name} needs a different approach: ${co.search} The city is ${city.angle}, which shapes how we plan every ${topic} engagement here.`,
    `We plan ${topic} work for ${city.name} around how the market actually behaves. ${co.search} Add the fact that ${city.name} is ${city.angle}, and generic playbooks stop working.`,
  ][Math.floor(r() * 3)];

  // FAQs
  const faqs = [];
  svc.faqs.forEach((f) => faqs.push([F(f[0]), F(f[1])]));
  g.faqs.forEach((f) => faqs.push([F(f[0]), F(f[1])]));
  if (!svc.noBest && !svc.faqs.some((f) => /best/i.test(f[0])))
    faqs.push([`How do I choose the best ${sLow} in ${city.name}?`, `Shortlist providers who can show results for businesses like yours, explain exactly what they will do in the first 90 days and report on leads and revenue rather than vanity metrics. Ask how they handle ${city.name}'s market specifically: ${lc(co.search)}`]);
  if (city.slug === "dubai") faqs.push(["Do you work with businesses in Dubai?", "Yes. We work with brands across Dubai and the UAE, run kick-offs and reviews on video calls, and travel for workshops and shoots when a project needs it."]);
  else if (ctx.local) faqs.push([`Do you work with businesses in ${city.name}?`, `Yes. ${ctx.tz.long} We share progress in real time and keep one lead on your account from start to finish.`]);
  else faqs.push([`Can Brandeeze work for a business in ${city.name}?`, `Yes. ${ctx.tz.long} We run kick-offs and reviews on video calls, share progress in real time and travel for workshops and shoots when a project needs it.`]);
  if (co.cur[0] !== "AED") faqs.push([`Can you quote in ${co.cur[0]} (${co.cur[1]})?`, co.cur[0] === "USD" ? "Yes. We quote and invoice in US dollars." : `Yes. We can quote and invoice in ${co.cur[0]} or USD, whichever is easier for your finance team.`]);
  const nonEn = co.lang.filter((l) => l !== "English");
  if (nonEn.length) faqs.push([`Can you create ${sLow === "logo design" ? "work" : "content"} in ${nonEn[0]}?`, nonEn[0] === "Arabic" ? "Yes. Our team creates content in English and Arabic in-house, written by native speakers, not machine translated." : `Yes. We work in English and Arabic in-house and partner with native ${nonEn[0]} writers and reviewers when your audience in ${city.name} needs it.`]);
  const faqSel = [faqs[0], ...shuffle(r, faqs.slice(1)).slice(0, 4 + Math.floor(r() * 2))];

  // sections
  const S = {};
  S.intro = (bg) => `<section class="sec ${bg}"><div class="wrap grid2">
    <div><span class="label">${pick(r, ["Overview", "The short version", `${sName}, explained`])}</span><h2 class="h2">${esc(pick(r, [`What ${topic} looks like with Brandeeze`, `How we approach ${topic} in ${city.name}`, `${cap(topic)} built around ${city.name}`]))}</h2></div>
    <div class="prose"><p>${esc(F(pick(r, svc.what)))}</p><p>${esc(market)}</p></div></div></section>`;
  S.industries = (bg) => `<section class="sec ${bg}"><div class="wrap">
    <span class="label">${pick(r, ["Industries", "Who we help", "Sectors"])}</span><h2 class="h2">${esc(pick(r, [`Who we help in ${city.name}`, `${sName} for ${city.name}'s key industries`, `Built for the sectors that drive ${city.name}`]))}</h2>
    <div class="cards">${shuffle(r, city.ind).slice(0, 3 + Math.floor(r() * 2)).map((k) => { const ind = INDUSTRIES[k]; const tpl = [`In ${lc(ind.label)}, ${ind.buyer}, so ${svc.benefit}.`, `${cap(ind.buyer)}. For ${lc(ind.label)} brands in ${city.name}, ${svc.benefit}.`, `${ind.label} in ${city.name} is demanding: ${ind.buyer}. That's where ${topic} earns its keep, because ${svc.benefit}.`]; return `<div class="card"><h3>${esc(ind.label)}</h3><p>${esc(pick(r, tpl))}</p></div>`; }).join("")}</div></div></section>`;
  S.deliver = (bg) => `<section class="sec ${bg}"><div class="wrap grid2">
    <div><span class="label">${pick(r, ["What's included", "Deliverables", "Scope"])}</span><h2 class="h2">${esc(pick(r, [`Our ${topic} services in ${city.name}`, `What you get`, `Everything ${topic} should include`]))}</h2><p class="muted">${esc(pick(r, ["Every engagement is scoped to your goals. These are the building blocks we combine.", "Pick what you need now and add the rest as you grow.", `One team delivers all of it, so nothing gets lost between suppliers.`]))}</p></div>
    <ol class="deliver">${deliver.map((d, i) => `<li><span class="n">${String(i + 1).padStart(2, "0")}</span><div><h3>${esc(F(d[0]))}</h3><p>${esc(F(d[1]))}</p></div></li>`).join("")}</ol></div></section>`;
  S.process = (bg) => `<section class="sec ${bg}"><div class="wrap">
    <span class="label">${pick(r, ["Process", "How it works", "How we work"])}</span><h2 class="h2">${esc(pick(r, ["Four steps. No guesswork.", "From first call to results", `How ${an(topic)} ${topic} project runs`]))}</h2>
    <div class="steps">${g.steps.map((s, i) => `<div class="step" style="--w:${(i + 1) * 25}%"><span class="n">0${i + 1}</span><h3>${esc(s[0])}</h3><p>${esc(F(s[1]))}</p></div>`).join("")}</div></div></section>`;
  S.local = (bg) => `<section class="sec ${bg}"><div class="wrap grid2">
    <div><span class="label">${esc(city.name)}</span><h2 class="h2">${esc(pick(r, [`Working with us from ${city.name}`, `${city.name} at a glance`, `What makes ${city.name} different`]))}</h2></div>
    <div><div class="facts">
      <div><span>Working hours</span><b>${esc(ctx.tz.short)}</b></div>
      <div><span>We quote in</span><b>${esc(co.cur[0] === "USD" ? "USD" : co.cur[0] + " or USD")}</b></div>
      <div><span>Content languages</span><b>${esc(list(co.lang.slice(0, 2)))}</b></div>
      <div><span>Channels that matter</span><b>${esc(list(co.social.slice(0, 3)))}</b></div>
    </div><p class="muted" style="margin-top:20px">${esc(ctx.tz.long)} ${esc(co.search)}</p></div></div></section>`;
  const whySets = [
    [["One team, six disciplines", "Brand, content, SEO and performance, social, automation and web under one roof, so nothing gets lost between suppliers."], ["Reporting you can read", "One dashboard and a monthly review focused on leads, sales and revenue."], ["Built for the region", "Fluent in English and Arabic, and used to working across time zones."]],
    [["Strategy first", "Every project starts with your numbers and your customers, not a template."], ["Craft that stands out", "Design, film and copy made to be remembered in a crowded market."], ["Honest by default", "No fake reviews, no guaranteed rankings, no hidden fees. Just clear work and clear results."]],
    [["Senior people on your account", "A dedicated lead who coordinates every specialist you need."], ["Fast, in-house production", "Design, video and development made by our team, not outsourced."], ["Measured on results", "We agree targets up front and report against them every month."]],
  ];
  S.why = (bg) => `<section class="sec ${bg}"><div class="wrap">
    <span class="label">${pick(r, ["Why Brandeeze", "The difference", "Why us"])}</span><h2 class="h2">${esc(pick(r, [`Why ${city.name} brands choose Brandeeze`, "Why work with us", `What you get with Brandeeze in ${city.name}`]))}</h2>
    <div class="cards three">${pick(r, whySets).map(([t, d]) => `<div class="card"><h3>${esc(t)}</h3><p>${esc(d)}</p></div>`).join("")}</div></div></section>`;
  S.faq = (bg) => `<section class="sec ${bg}"><div class="wrap grid2">
    <div><span class="label">FAQ</span><h2 class="h2">${esc(pick(r, ["Questions, answered", `${sName} in ${city.name}: FAQs`, "Common questions"]))}</h2><p class="muted">Something else? <a class="u" href="mailto:hello@brandeeze.com">hello@brandeeze.com</a></p></div>
    <div class="faq">${faqSel.map(([q, a], i) => `<details${i === 0 ? " open" : ""}><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join("")}</div></div></section>`;
  const relSvcs = svc.related.filter((s) => SVC[s]);
  S.related = (bg) => `<section class="sec ${bg}"><div class="wrap grid2">
    <div><span class="label">Explore</span><h2 class="h2">More from Brandeeze in ${esc(city.name)}</h2>
      <ul class="links-list">${relSvcs.map((s) => `<li><a href="/${city.slug}/${s}">${esc(SVC[s].name)} in ${esc(city.name)}${ARROW}</a></li>`).join("")}<li><a href="/${city.slug}">All services in ${esc(city.name)}${ARROW}</a></li></ul></div>
    <div><span class="label">Nearby</span><h2 class="h2">${esc(sName)} in other cities</h2>
      <ul class="links-list">${ctx.nearby.map((c) => `<li><a href="/${c.slug}/${svc.slug}">${esc(sName)} in ${esc(c.name)}${ARROW}</a></li>`).join("")}<li><a href="/services/${svc.slug}">${esc(sName)}: all locations${ARROW}</a></li></ul></div></div></section>`;

  const proofs = proofFor(svc, city, r);
  S.proof = (bg) => `<section class="sec ${bg}"><div class="wrap"><span class="label">${pick(r, ["Proof", "Results", "Case studies"])}</span><h2 class="h2">${esc(pick(r, ["Proof, not promises", "Results we've delivered", `Work that backs up our ${topic}`]))}</h2><div class="wgrid three">${proofs.map(workCard).join("")}</div><p class="muted" style="margin-top:24px"><a class="u" href="/work">See all ${WORK.length} case studies</a></p></div></section>`;
  const orders = [["intro", "industries", "deliver", "process", "local", "why", "proof", "faq", "related"], ["intro", "deliver", "local", "industries", "why", "process", "proof", "faq", "related"], ["intro", "why", "deliver", "industries", "process", "local", "proof", "faq", "related"]];
  const body = orders[order].map((k, i) => S[k](i % 2 ? "light" : (i === 0 ? "dark" : "dark2"))).join("\n");

  const crumbItems = [["Home", "/"], ["Locations", "/locations"], [city.name, `/${city.slug}`], [sName, url]];
  const contactHref = "/contact" + (CONTACT_LABEL[svc.group] ? "?service=" + encodeURIComponent(CONTACT_LABEL[svc.group]) : "");
  const ctas = `<div class="ctas"><a class="btn btn-gold" href="${contactHref}">${pick(r, ["Get a free consultation", "Start a project", "Talk to our team"])}${ARROW}</a><a class="btn btn-ghost" href="/work">See our work</a></div>`;
  const facts = `<div class="facts compact"><div><span>Working hours</span><b>${esc(ctx.tz.short)}</b></div><div><span>Currency</span><b>${esc(co.cur[0] === "USD" ? "USD" : co.cur[0] + " or USD")}</b></div><div><span>Languages</span><b>${esc(list(co.lang.slice(0, 2)))}</b></div><div><span>Clients in</span><b>10+ countries</b></div></div>`;
  let hero;
  if (layout === 0) hero = `<section class="hero h-split"><div class="wrap">${crumbs(crumbItems)}<div class="grid2 end"><div><span class="label">${esc(g.label)} · ${esc(city.name)}</span><h1>${esc(h1)}</h1><p class="lead">${esc(lead)}</p>${ctas}</div><div class="hero-side">${bars()}${facts}</div></div></div></section>`;
  else if (layout === 1) hero = `<section class="hero h-giant"><div class="ghost" aria-hidden="true">${esc(city.name)}</div><div class="wrap">${crumbs(crumbItems)}<span class="label">${esc(cap(co.short))} · ${esc(co.region)}</span><h1>${esc(h1)}</h1><div class="grid2 end"><p class="lead">${esc(lead)}</p>${ctas}</div>${facts}</div></section>`;
  else hero = `<section class="hero h-edit"><div class="wrap">${crumbs(crumbItems)}<div class="grid2 end"><div><span class="idx">${String(SERVICES.indexOf(svc) + 1).padStart(2, "0")} / ${SERVICES.length}</span><h1>${esc(h1)}</h1></div><div><p class="lead">${esc(lead)}</p>${ctas}</div></div></div><div class="ticker" aria-hidden="true"><div>${[...deliver, ...deliver].map((d) => `<span>${esc(F(d[0]))}</span>`).join("")}</div></div></section>`;

  const cta = `<section class="sec cta"><div class="wrap"><span class="label">Next step</span><h2 class="h-xl">${esc(pick(r, ["Your brand is next.", `Let's grow in ${city.name}.`, "Ready when you are."]))}</h2>${ctas}<p style="margin-top:22px"><a class="u" href="/brandeeze-profile.pdf" download="Brandeeze-Portfolio.pdf">Download our portfolio (PDF)</a></p></div></section>`;

  const schema = { "@context": "https://schema.org", "@graph": [ORG, webPage(url, title, desc, { "@type": "City", name: city.name }),
    { "@type": "Service", name: `${sName} in ${city.name}`, serviceType: sName, url: SITE + url, description: lead, provider: { "@id": SITE + "/#org" },
      areaServed: { "@type": "City", name: city.name, containedInPlace: { "@type": "Country", name: co.name.replace(/^the /, "") } } },
    crumbSchema(crumbItems),
    { "@type": "FAQPage", mainEntity: faqSel.map(([q, a]) => ({ "@type": "Question", name: q, acceptedAnswer: { "@type": "Answer", text: a } })) }] };
  const quick = `<section class="sec quick"><div class="wrap"><div class="qa"><span class="label">In short</span><dl>
    <div><dt>What</dt><dd>${esc(city.slug === BASE_CITY && svc.baseAnswer ? svc.baseAnswer : `Brandeeze provides ${topic} for businesses in ${city.name}, ${co.short}.`)}</dd></div>
    <div><dt>Includes</dt><dd>${esc(list(deliver.slice(0, 4).map((d) => lc(F(d[0])))))}.</dd></div>
    <div><dt>Working together</dt><dd>${esc(`${ctx.tz.short}; quotes in ${co.cur[0] === "USD" ? "USD" : co.cur[0] + " or USD"}; content in ${list(co.lang.slice(0, 2))}.`)}</dd></div>
    <div><dt>Proof</dt><dd><a class="u" href="/work/${proofs[0].slug}">${esc(proofs[0].client)}</a>: ${esc(proofs[0].headline)}.</dd></div>
  </dl></div></div></section>`;
  hero = withPh(hero, city);
  return { url, html: head({ title, desc, url, schema, og: `/assets/og/city-${city.slug}.jpg` }) + hero + quick + body + cta + foot() };
}

/* ---------------- city hub ---------------- */
const GROUP_ORDER = ["agency", "brand", "video", "search", "social", "automation", "web", "data"];
function cityHub(city) {
  const ctx = ctxFor(city), co = ctx.co, r = rng("hub@" + city.slug);
  const url = `/${city.slug}`;
  const title = `Marketing, Branding & SEO Agency in ${city.name} | Brandeeze`;
  const desc = trim(`Brandeeze helps ${city.name} businesses grow with branding, video, SEO, paid ads, social media, automation and web design. One team, clear results.`, 158);
  const crumbItems = [["Home", "/"], ["Locations", "/locations"], [city.name, url]];
  const groups = GROUP_ORDER.map((gk) => [GROUPS[gk].label, SERVICES.filter((s) => s.group === gk)]);
  const html = head({ title, desc, url, og: `/assets/og/city-${city.slug}.jpg`, schema: { "@context": "https://schema.org", "@graph": [ORG, crumbSchema(crumbItems),
      { "@type": "CollectionPage", name: title, url: SITE + url, dateModified: TODAY, about: { "@type": "City", name: city.name } }] } }) +
    withPh(`<section class="hero h-giant"><div class="ghost" aria-hidden="true">${esc(city.name)}</div><div class="wrap">${crumbs(crumbItems)}<span class="label">${esc(cap(co.short))} · ${esc(co.region)}</span><h1>Marketing, branding and SEO in ${esc(city.name)}</h1><div class="grid2 end"><p class="lead">${esc(`Branding, content, SEO, paid media, social, automation and web for ${city.name} businesses, delivered by one team.`)}</p><div class="ctas"><a class="btn btn-gold" href="/contact">Get a free consultation${ARROW}</a></div></div></div></section>
<section class="sec dark2"><div class="wrap grid2"><div><span class="label">${esc(city.name)}</span><h2 class="h2">Marketing in ${esc(city.name)}</h2></div><div class="prose"><p>${esc(`${city.name} is ${city.angle}. ${cap(co.short)} is ${co.note}.`)}</p><p>${esc(co.search)} ${esc(ctx.tz.long)}</p></div></div></section>
<section class="sec light"><div class="wrap"><span class="label">Services</span><h2 class="h2">Everything we offer in ${esc(city.name)}</h2>
<div class="hub">${groups.map(([gl, ss]) => `<div><h3>${esc(gl)}</h3><ul>${ss.map((s) => `<li><a href="/${city.slug}/${s.slug}">${esc(s.name)} in ${esc(city.name)}</a></li>`).join("")}</ul></div>`).join("")}</div></div></section>
<section class="sec dark2"><div class="wrap"><span class="label">Industries</span><h2 class="h2">Sectors we know in ${esc(city.name)}</h2><div class="cards">${city.ind.map((k) => `<div class="card"><h3>${esc(INDUSTRIES[k].label)}</h3><p>${esc(cap(INDUSTRIES[k].buyer))}.</p></div>`).join("")}</div></div></section>
<section class="sec light"><div class="wrap"><span class="label">Nearby</span><h2 class="h2">Other locations</h2><ul class="links-list cols">${ctx.nearby.map((c) => `<li><a href="/${c.slug}">Marketing agency in ${esc(c.name)}${ARROW}</a></li>`).join("")}<li><a href="/locations">All locations${ARROW}</a></li></ul></div></section>
<section class="sec cta"><div class="wrap"><span class="label">Next step</span><h2 class="h-xl">Your brand is next.</h2><div class="ctas"><a class="btn btn-gold" href="/contact">Start a project${ARROW}</a></div></div></section>`, city) + foot();
  return { url, html };
}

/* ---------------- service hub ---------------- */
// A real example shown on a hub (facts only from Brandeeze's own work; checked in Posteeze 2027-01-01).
const HUB_EXAMPLES = { "social-media-autopilot": ["Example: Brandeeze's own channels", "Brandeeze runs its own Instagram, Facebook and YouTube this way. Since 23 December 2026, a carousel and a short reel have been researched, designed, captioned and scheduled about a week ahead, then published automatically each day through Posteeze, a social media tool that is also part of The Eaze Group. Recent posts covered everyday small-business problems, such as answering WhatsApp enquiries, asking customers for reviews and helping people find the shop."] };
const HUB_CASE_HEAD = { "social-media-autopilot": "related case studies in social media ads" };
const HUB_GUIDES = { "whatsapp-automation": ["best-whatsapp-chatbot-for-business", "Best WhatsApp chatbot for business: what to check first"], "social-media-autopilot": ["best-ai-social-media-manager", "Best AI social media manager: what matters"], "ai-video-production": ["best-ai-video-generator", "Best AI video generator: how to choose"] };
function serviceHub(svc) {
  const url = `/services/${svc.slug}`, g = GROUPS[svc.group];
  const title = `${svc.name} | Brandeeze`;
  const plain = (s) => s.replace(/ such as \{city\}/g, "").replace(/ serving \{city\},/g, ",").replace(/\{city\} audiences/g, "your audiences").replace(/as crowded as \{city\}/g, "as crowded as yours").replace(/a grid of \{city\} locations/g, "a grid of locations in your area").replace(/across \{city\}/g, "across your area").replace(/serve \{city\} remotely/g, "serve an area remotely").replace(/ \{city\} (businesses|brands|companies|teams|buyers|customers|shoppers)/g, " $1").replace(/\{city\}'s /g, "your ").replace(/\{city\}/g, "your market").replace(/\{country\}/g, "your country").replace(/\{cur\}/g, "your currency").replace(/\{social\}/g, "the platforms your audience uses").replace(/\{region\}/g, "your region").replace(/ in your market/g, "");
  const desc = trim(plain(svc.leads[0]) + " Available in " + CITIES.length + " cities worldwide.", 158);
  const crumbItems = [["Home", "/"], ["Services", "/#services"], [svc.name, url]];
  const byRegion = REGION_ORDER.map((rg) => [rg, CITIES.filter((c) => COUNTRIES[c.cc].region === rg)]).filter(([, cs]) => cs.length);
  const html = head({ title, desc, url, og: `/assets/og/svc-${svc.slug}.jpg`, schema: { "@context": "https://schema.org", "@graph": [ORG, crumbSchema(crumbItems), webPage(url, title, desc),
      { "@type": "Service", name: svc.name, serviceType: svc.name, url: SITE + url, provider: { "@id": SITE + "/#org" }, areaServed: CITIES.map((c) => ({ "@type": "City", name: c.name })) }] } }) +
    `<section class="hero h-split"><div class="wrap">${crumbs(crumbItems)}<div class="grid2 end"><div><span class="label">${esc(g.label)}</span><h1>${esc(svc.name)}</h1><p class="lead">${esc(plain(svc.leads[1] || svc.leads[0]))}</p>${svc.answer ? `<p class="muted answer" style="margin-top:16px;max-width:60ch">${esc(svc.answer)}</p>` : ""}<div class="ctas"><a class="btn btn-gold" href="/contact">Get a free consultation${ARROW}</a></div></div>${svcFig(svc.group, svc.name)}</div></div></section>
<section class="sec dark2"><div class="wrap grid2"><div><span class="label">Overview</span><h2 class="h2">What's included</h2><p class="muted">${esc(plain(svc.what[0]))}</p></div><ol class="deliver">${svc.deliver.map((d, i) => `<li><span class="n">0${i + 1}</span><div><h3>${esc(plain(d[0]))}</h3><p>${esc(plain(d[1]))}</p></div></li>`).join("")}</ol></div></section>
${HUB_EXAMPLES[svc.slug] ? `<section class="sec"><div class="wrap"><span class="label">In practice</span><h2 class="h2">${esc(HUB_EXAMPLES[svc.slug][0])}</h2><p class="muted" style="max-width:68ch">${esc(HUB_EXAMPLES[svc.slug][1]).replace("Posteeze", '<a class="u" href="/guides/best-ai-social-media-manager">Posteeze</a>')}</p></div></section>` : ""}
${(() => { const cs = WORK.filter((w) => w.groups.includes(svc.group) || (svc.group === "agency" && w.featured) || (svc.group === "data" && w.groups.includes("search")) || (svc.group === "video" && w.groups.some((g) => g === "brand" || g === "social"))).sort((x, y) => (y.images.length ? 2 : 0) + (y.featured ? 1 : 0) - ((x.images.length ? 2 : 0) + (x.featured ? 1 : 0))).slice(0, 6); return cs.length ? `<section class="sec light"><div class="wrap"><span class="label">Case studies</span><h2 class="h2">${esc(svc.name)}: ${esc(HUB_CASE_HEAD[svc.slug] || "proof, not promises")}</h2><div class="wgrid three">${cs.map(workCard).join("")}</div><p class="muted" style="margin-top:24px"><a class="u" href="/work">See all ${WORK.length} case studies</a></p></div></section>` : ""; })()}
${(() => { const fq = [...svc.faqs, ...(svc.groupFaqs || g.faqs || [])].map((f) => [plain(f[0]), plain(f[1])]).filter(([q]) => !/\{/.test(q)).slice(0, 6); return fq.length ? `<section class="sec light"><div class="wrap"><span class="label">FAQ</span><h2 class="h2">${esc(svc.name)}: questions people ask</h2>${fq.map(([q, a]) => `<details class="fq"><summary>${esc(q)}<span class="pm" aria-hidden="true"></span></summary><p>${esc(a)}</p></details>`).join("")}</div></section>` : ""; })()}
${HUB_GUIDES[svc.slug] ? `<section class="sec light" style="padding-top:0"><div class="wrap"><span class="label">Guide</span><h2 class="h2">Read the guide</h2><p class="muted"><a class="u" href="/guides/${HUB_GUIDES[svc.slug][0]}">${esc(HUB_GUIDES[svc.slug][1])}</a></p></div></section>` : ""}
<section class="sec dark2"><div class="wrap"><span class="label">Locations</span><h2 class="h2">${esc(svc.name)} by city</h2><div class="hub">${byRegion.map(([rg, cs]) => `<div><h3>${esc(rg)}</h3><ul>${cs.map((c) => `<li><a href="/${c.slug}/${svc.slug}">${esc(svc.name)} in ${esc(c.name)}</a></li>`).join("")}</ul></div>`).join("")}</div></div></section>
<section class="sec cta"><div class="wrap"><span class="label">Next step</span><h2 class="h-xl">Your brand is next.</h2><div class="ctas"><a class="btn btn-gold" href="/contact">Start a project${ARROW}</a></div></div></section>` + foot();
  return { url, html };
}

/* ---------------- locations index ---------------- */
function locations() {
  const url = "/locations";
  const title = "Locations: Marketing & Branding Agency Worldwide | Brandeeze";
  const desc = `Brandeeze works with brands in ${CITIES.length} cities, from Dubai and Riyadh to London and New York. Find marketing, branding, SEO and web services in your city.`;
  const byRegion = REGION_ORDER.map((rg) => [rg, CITIES.filter((c) => COUNTRIES[c.cc].region === rg)]).filter(([, cs]) => cs.length);
  const html = head({ title, desc, url, og: "/assets/og/locations.jpg", schema: { "@context": "https://schema.org", "@graph": [ORG, webPage(url, title, desc), crumbSchema([["Home", "/"], ["Locations", url]])] } }) +
    `<section class="hero h-split"><div class="wrap">${crumbs([["Home", "/"], ["Locations", url]])}<div class="grid2 end"><div><span class="label">Working worldwide</span><h1>Where we work</h1><p class="lead">${esc(`We work with brands in ${CITIES.length} cities across ${Object.keys(COUNTRIES).length} countries. Pick your city to see how we help businesses there.`)}</p></div><div class="hero-side">${bars()}</div></div></div></section>
<section class="sec light"><div class="wrap"><div class="hub">${byRegion.map(([rg, cs]) => `<div><h3>${esc(rg)}</h3><ul>${cs.map((c) => `<li><a href="/${c.slug}">${esc(c.name)}, ${esc(COUNTRIES[c.cc].short.replace(/^the /, ""))}</a></li>`).join("")}</ul></div>`).join("")}</div></div></section>` + foot();
  return { url, html };
}


/* ---------------- work ---------------- */
const CAT_CLASS = { "Branding": "c-brand", "Software & automation": "c-soft", "E-commerce growth": "c-ecom", "Lead generation": "c-lead", "SEO": "c-seo", "Websites & stores": "c-web" };
const SVC_LINK = { "Brand identity": "branding-agency", "Monogram": "logo-design", "Packaging": "packaging-design", "Brand book": "branding-agency", "Custom e-commerce": "ecommerce-development", "Logo": "logo-design", "Symbol": "logo-design", "Brand guidelines": "branding-agency", "Stationery": "branding-agency", "Bags": "packaging-design", "Naming": "brand-strategy", "Mood board": "brand-strategy", "Logo concepts": "logo-design", "Submarks": "logo-design", "AI agents": "ai-automation-agency", "SaaS product": "software-development-company", "Custom CRM & ERP": "crm-consultancy", "Web app": "software-development-company", "Automation": "marketing-automation-agency", "Website": "web-design-company", "SEO": "seo-agency", "Admin panel": "web-design-company", "Tracking": "data-analytics-consultancy", "Personal branding": "branding-agency", "Meta Ads": "meta-ads-agency", "Google Ads": "google-ads-agency", "Google Search": "google-ads-agency", "WhatsApp automation": "whatsapp-automation", "WhatsApp Business": "whatsapp-automation", "CRM & WhatsApp automation": "crm-consultancy", "CRM follow-up": "crm-consultancy", "Bitrix24 CRM": "crm-consultancy", "Email automation": "marketing-automation-agency", "Performance marketing": "performance-marketing-agency", "Healthcare marketing": "performance-marketing-agency", "B2B SEO": "seo-agency", "Product SEO": "seo-agency", "Local SEO": "local-seo", "Portfolio SEO": "seo-agency", "Google Business Profile": "local-seo", "Schema markup": "seo-agency", "Content": "content-marketing-agency", "Shopify design": "ecommerce-development", "Shopify development": "ecommerce-development", "Shopify setup": "ecommerce-development", "Shopify build": "ecommerce-development", "Shopify redesign": "ecommerce-development", "Shopify subscriptions": "ecommerce-development", "E-commerce launch": "ecommerce-development", "E-commerce development": "ecommerce-development", "E-commerce": "ecommerce-development", "E-commerce platform": "ecommerce-development", "Website design": "web-design-company", "Website development": "web-design-company", "Development": "web-design-company", "Landing pages": "web-design-company", "Landing page optimisation": "web-design-company", "Social media ads": "meta-ads-agency", "Instagram lead ads": "meta-ads-agency", "Video ads": "video-production-company", "UGC creative": "content-marketing-agency", "Creative strategy": "creative-agency", "Catalogue automation": "ai-automation-agency", "CRO": "performance-marketing-agency", "UX": "web-design-company", "Upsells": "ecommerce-development", "Booking system": "software-development-company", "Property search": "software-development-company", "Lead generation": "performance-marketing-agency", "Local targeting": "local-seo" };
function cover(w, big) {
  if (w.images && w.images.length) return `<div class="cov cov-img ${CAT_CLASS[w.cat]}${big ? " big" : ""}"><img src="${w.images[0]}" alt="${esc(w.client)}: ${esc(w.headline)}" loading="lazy" width="1600" height="1000"><span class="cov-cat">${esc(w.cat)}</span><span class="cov-c">${esc(w.client)}</span></div>`;
  const m = w.metrics[0];
  return `<div class="cov ${CAT_CLASS[w.cat]}${big ? " big" : ""}" aria-hidden="true"><span class="cov-cat">${esc(w.cat)}</span><span class="cov-m">${esc(m[0])}</span><span class="cov-l">${esc(m[1])}</span><span class="cov-c">${esc(w.client)}</span></div>`;
}
function workCard(w) {
  return `<a class="wcard" href="/work/${w.slug}" data-cat="${esc(w.cat)}">${cover(w)}<div class="wbody"><span class="wloc">${esc(w.loc)}</span><h3>${esc(w.headline)}</h3><div class="wtags">${w.services.slice(0, 3).map((s) => `<span>${esc(s)}</span>`).join("")}</div></div></a>`;
}
function workIndex() {
  const url = "/work";
  const title = "Our Work: Case Studies & Client Results | Brandeeze";
  const desc = `${WORK.length} client projects across e-commerce, lead generation, SEO and websites, from Dubai and Doha to Melbourne and New York. Real numbers, real brands.`;
  const crumbItems = [["Home", "/"], ["Work", url]];
  const html = head({ title, desc, url, og: "/assets/og/work.jpg", schema: { "@context": "https://schema.org", "@graph": [ORG, crumbSchema(crumbItems),
      { "@type": "CollectionPage", name: title, url: SITE + url, dateModified: TODAY, hasPart: WORK.map((w) => ({ "@type": "CreativeWork", name: `${w.client}: ${w.headline}`, url: `${SITE}/work/${w.slug}` })) }] } }) +
    `<section class="hero h-split"><div class="wrap">${crumbs(crumbItems)}<div class="grid2 end"><div><span class="label">Selected work</span><h1>Proof, not promises.</h1><p class="lead">${esc(`${WORK.length} projects for brands across ${new Set(WORK.map((w) => w.cc)).size} countries. Every number below comes from the client's own ad accounts, analytics or store data.`)}</p><div class="ctas"><a class="btn btn-gold" href="${PROFILE_PDF}" download="Brandeeze-Portfolio.pdf">Download our portfolio (PDF)${ARROW}</a><a class="btn btn-ghost" href="${PROFILE_PDF}" target="_blank" rel="noopener">View online</a></div></div><div class="hero-side">${bars()}</div></div>
    <div class="stats4">${HEADLINE_STATS.map(([k, v]) => `<div><b>${esc(k)}</b><span>${esc(v)}</span></div>`).join("")}</div></div></section>
<section class="sec light"><div class="wrap">
  <div class="filters" role="tablist">${["All", ...CATEGORIES].map((c, i) => `<button type="button" class="chip${i ? "" : " on"}" data-f="${esc(c)}">${esc(c)} <i>${c === "All" ? WORK.length : WORK.filter((w) => w.cat === c).length}</i></button>`).join("")}</div>
  <div class="wgrid" id="wgrid">${WORK.map(workCard).join("")}</div></div></section>
<section class="sec dark2"><div class="wrap grid2"><div><span class="label">Ventures</span><h2 class="h2">Brands we built ourselves</h2><p class="muted">We don't just advise. We've launched and grown our own businesses with the same playbook.</p></div>
  <div class="cards">${VENTURES.map((v) => `<a class="card" href="${v.url}" target="_blank" rel="noopener"><h3>${esc(v.name)} ↗</h3><p>${esc(v.text)}</p></a>`).join("")}</div></div></section>
<section class="sec cta"><div class="wrap"><span class="label">Next step</span><h2 class="h-xl">Your brand is next.</h2><div class="ctas"><a class="btn btn-gold" href="/contact">Start a project${ARROW}</a></div></div></section>
<script>(()=>{const b=[...document.querySelectorAll('.chip')],c=[...document.querySelectorAll('.wcard')];b.forEach(x=>x.addEventListener('click',()=>{b.forEach(y=>y.classList.toggle('on',y===x));const f=x.dataset.f;c.forEach(k=>k.hidden=!(f==='All'||k.dataset.cat===f));}));})();</script>` + foot();
  return { url, html };
}
function caseStudy(w) {
  const url = `/work/${w.slug}`;
  const KIND = { "Branding": "Brand Identity", "Websites & stores": "Website", "Software & automation": "Software" };
  const title = KIND[w.cat] ? `${w.client}: ${KIND[w.cat]} Case Study | Brandeeze` : `${w.client} Case Study: ${w.metrics[0][0]} ${w.metrics[0][1]} | Brandeeze`;
  const desc = trim(`${w.headline}. ${w.summary}`, 158);
  const crumbItems = [["Home", "/"], ["Work", "/work"], [w.client, url]];
  const related = WORK.filter((o) => o !== w && o.cat === w.cat).slice(0, 3);
  const svcLinks = [...new Set(w.services.map((s) => SVC_LINK[s]).filter(Boolean))];
  const html = head({ title, desc, url, og: `/assets/og/work-${w.slug}.jpg`, schema: { "@context": "https://schema.org", "@graph": [ORG, crumbSchema(crumbItems),
      { "@type": "Article", datePublished: "2026-11-25", dateModified: TODAY, inLanguage: "en", headline: `${w.client}: ${w.headline}`, description: w.summary, url: SITE + url, image: [`${SITE}/assets/og/work-${w.slug}.jpg`, ...w.images.map((i) => SITE + i)],
        author: { "@id": SITE + "/#org" }, publisher: { "@id": SITE + "/#org" }, about: { "@type": "Organization", name: w.client, ...(w.site ? { url: w.site } : {}) }, keywords: w.services.join(", ") }] } }) +
    `<section class="hero h-split"><div class="wrap">${crumbs(crumbItems)}<div class="grid2 end"><div><span class="label">${esc(w.cat)} · ${esc(w.loc)}</span><h1 class="h1-case">${esc(w.headline)}</h1><p class="lead">${esc(w.client)}${w.duration ? " · " + esc(w.duration) : ""}</p><div class="ctas">${w.pdf ? `<a class="btn btn-gold" href="${PROFILE_PDF}#page=${w.pdf}" target="_blank" rel="noopener">See it in our profile (PDF)${ARROW}</a>` : ""}${w.site ? `<a class="btn btn-ghost" href="${w.site}" target="_blank" rel="noopener">Visit ${esc(w.site.replace(/^https?:\/\/(www\.)?/, ""))} ↗</a>` : ""}${w.brandbook ? `<a class="btn btn-ghost" href="${w.brandbook}" target="_blank" rel="noopener">Brand book ↗</a>` : ""}</div></div><div>${cover(w, true)}</div></div>
    <div class="stats4">${w.metrics.map(([k, v]) => `<div><b>${esc(k)}</b><span>${esc(v)}</span></div>`).join("")}</div></div></section>
<section class="sec dark2"><div class="wrap grid2"><div><span class="label">The client</span><h2 class="h2">${esc(w.client)}</h2>${w.site ? `<p class="muted"><a class="u" href="${w.site}" target="_blank" rel="noopener">${esc(w.site.replace(/^https?:\/\//, ""))} ↗</a></p>` : ""}</div>
  <div class="prose"><p>${esc(w.summary)}</p><p><strong>The goal:</strong> ${esc(w.objective)}</p></div></div></section>
<section class="sec light"><div class="wrap grid2"><div><span class="label">Approach</span><h2 class="h2">What we did</h2></div><ol class="deliver">${w.strategy.map((s, i) => `<li><span class="n">${String(i + 1).padStart(2, "0")}</span><div><p class="big">${esc(s)}</p></div></li>`).join("")}</ol></div></section>
<section class="sec dark2"><div class="wrap grid2"><div><span class="label">Results</span><h2 class="h2">What changed</h2></div><ul class="results">${w.results.map((r) => `<li>${esc(r)}</li>`).join("")}</ul></div></section>
${w.images.length > (w.cat === "Branding" ? 0 : 0) ? `<section class="sec light"><div class="wrap"><span class="label">${w.cat === "Branding" ? "The work" : w.cat === "Websites & stores" || w.cat === "Software & automation" ? "Screens" : "Proof"}</span><h2 class="h2">${w.cat === "Branding" ? "Identity in use" : w.cat === "Websites & stores" || w.cat === "Software & automation" ? "Inside the build" : "From the dashboard"}</h2><div class="gallery g${Math.min(w.images.length, 3)}">${w.images.map((src, i) => `<figure><img src="${src}" alt="${esc(w.client)} ${w.cat === "Branding" ? "brand identity" : "project"} image ${i + 1}" loading="lazy"></figure>`).join("")}</div>${w.pdf ? `<p class="muted" style="margin-top:20px">Full project on page ${w.pdf} of our <a class="u" href="${PROFILE_PDF}#page=${w.pdf}" target="_blank" rel="noopener">company profile (PDF)</a>.</p>` : ""}</div></section>` : ""}
${w.proof ? `<section class="sec light"><div class="wrap"><span class="label">Proof</span><h2 class="h2">From the dashboard</h2><figure class="proof"><img src="${w.proof}" alt="${esc(w.client)} campaign results dashboard" loading="lazy"><figcaption>Screenshot from ${esc(w.client)}'s ${w.cat === "Websites & stores" ? "store" : w.cat === "SEO" ? "search results" : "ad account"}.</figcaption></figure></div></section>` : ""}
<section class="sec ${w.proof || w.images.length ? "dark2" : "light"}"><div class="wrap grid2"><div><span class="label">Services used</span><h2 class="h2">How we can help you</h2><div class="wtags big">${w.services.map((s) => `<span>${esc(s)}</span>`).join("")}</div></div>
  <ul class="links-list">${svcLinks.map((s) => `<li><a href="/services/${s}">${esc(SVC[s].name)}${ARROW}</a></li>`).join("")}<li><a href="/work">All case studies${ARROW}</a></li></ul></div></section>
${related.length ? `<section class="sec light"><div class="wrap"><span class="label">More work</span><h2 class="h2">More ${esc(w.cat.toLowerCase())}</h2><div class="wgrid three">${related.map(workCard).join("")}</div></div></section>` : ""}
<section class="sec cta"><div class="wrap"><span class="label">Next step</span><h2 class="h-xl">Your brand is next.</h2><div class="ctas"><a class="btn btn-gold" href="/contact">Start a project${ARROW}</a><a class="btn btn-ghost" href="/work">See all work</a></div></div></section>` + foot();
  return { url, html };
}
function proofFor(svc, city, r) {
  const co = COUNTRIES[city.cc];
  const scored = WORK.map((w) => {
    let s = 0;
    if (w.groups.includes(svc.group)) s += 4;
    if (svc.group === "data" && w.groups.includes("search")) s += 3;
    if (city.ind.includes(w.ind)) s += 2;
    if (w.cc === city.cc) s += 3; else if (COUNTRIES[w.cc] && COUNTRIES[w.cc].region === co.region) s += 1;
    if (w.featured) s += 1;
    return [s + r() * 1.5, w];
  }).sort((a, b) => b[0] - a[0]);
  return scored.slice(0, 3).map((x) => x[1]);
}

/* ---------------- build ---------------- */

/* ---------------- about (facts page for people and AI assistants) ---------------- */
function aboutPage() {
  const url = "/about";
  const title = "About Brandeeze: marketing and creative agency, Mangalore | Brandeeze";
  const desc = "Brandeeze is a marketing and creative agency based in Mangalore, India. It works with businesses worldwide on branding, video, SEO, social media, automation and web.";
  const nCountries = new Set(WORK.map((w) => w.cc)).size;
  const CC_NAME = { AE: "the UAE", IN: "India", US: "the USA", AU: "Australia", QA: "Qatar", NL: "the Netherlands", SA: "Saudi Arabia", GB: "the UK" };
  const ccCount = {}; WORK.forEach((w) => { ccCount[w.cc] = (ccCount[w.cc] || 0) + 1; });
  const ccList = Object.keys(ccCount).sort((a, b) => ccCount[b] - ccCount[a]).map((c) => CC_NAME[c] || c);
  const ccText = ccList.length > 1 ? ccList.slice(0, -1).join(", ") + " and " + ccList[ccList.length - 1] : ccList.join("");
  const EXAMPLES = [["qyrah", "a modest-fashion label in Dubai: brand identity, packaging and its online store"], ["sassind-melbourne", "a fashion label in Melbourne: Meta ads and creative strategy"], ["skilleaze", "a career platform in the GCC: website, SEO and admin panel"], ["whatseaze", "Brandeeze's own WhatsApp AI assistant product"]].filter(([slug]) => WORK.some((w) => w.slug === slug));
  const examplesHtml = EXAMPLES.map(([slug, what]) => `<a class="u" href="/work/${slug}">${esc(WORK.find((w) => w.slug === slug).client)}</a>, ${esc(what)}`).join("; ");
  const def = "Brandeeze is a marketing and creative agency based in Mangalore, India, that works with businesses worldwide on branding, video and content, SEO and performance marketing, social media, automation, web and software, data, AI video production and social media autopilot.";
  const facts = [
    ["What it is", "A marketing and creative agency. One team covers strategy, design, content, ads, automation and development, so a client does not need several suppliers."],
    ["Services", "Branding, video and content, SEO and performance marketing, social media, automation (CRM, WhatsApp and AI agents), web and software, data and analytics, AI video production and social media autopilot."],
    ["Where it is based", "Mangalore, Karnataka, India."],
    ["Where it works", `With businesses worldwide, including the UAE, Saudi Arabia, Qatar and India. Case studies on this site come from clients in ${nCountries} countries: ${ccText}. Brandeeze has no offices outside Mangalore; it works with clients elsewhere online and travels for shoots and workshops when a project needs it.`],
    ["Examples of work", `${WORK.length} case studies are on the work page. Examples: EXAMPLES_HTML.`],
    ["Languages", "English and Arabic."],
    ["Who runs it", "Brandeeze is co-founded by Munavvir."],
    ["Group", "Brandeeze is part of The Eaze Group, a group of companies that also includes Posteeze, Clipeazy, LIVEEZE, WhatsEaze and Skilleaze."],
    ["How to buy", "Book a free consultation through the contact page or email hello@brandeeze.com. Brandeeze replies with questions, a scope and a fixed quote before any work starts."],
    ["Contact", "hello@brandeeze.com"],
  ];
  const faqs = [
    ["What is Brandeeze?", def],
    ["Where is Brandeeze based?", "Brandeeze is based in Mangalore, Karnataka, India, and works with businesses worldwide in English and Arabic."],
    ["Does Brandeeze do AI video production?", "Yes. AI video production is one of its services: short videos, adverts and reels made with AI video, image and voice tools, planned and edited by the Brandeeze team."],
    ["What is social media autopilot?", "A Brandeeze service where posts and short videos are planned, designed and published for a business every week, so its channels stay active without the owner doing the daily work."],
    ["How do I start a project with Brandeeze?", "Send a brief through brandeeze.com/contact or email hello@brandeeze.com. You get a scope and a fixed quote first."],
  ];
  const schema = { "@context": "https://schema.org", "@graph": [ORG, { ...webPage(url, title, desc, { "@id": SITE + "/#org" }), "@type": "AboutPage" }, crumbSchema([["Home", "/"], ["About", url]]),
    { "@type": "FAQPage", mainEntity: faqs.map(([q, a]) => ({ "@type": "Question", name: q, acceptedAnswer: { "@type": "Answer", text: a } })) }] };
  const html = head({ title, desc, url, schema }) +
    `<section class="hero h-split"><div class="wrap">${crumbs([["Home", "/"], ["About", url]])}<div class="grid2 end"><div><span class="label">About</span><h1>About Brandeeze</h1><p class="lead">${esc(def)}</p></div><div class="ctas"><a class="btn btn-gold" href="/contact">Get a free consultation${ARROW}</a></div></div></div></section>
<section class="sec light"><div class="wrap"><span class="label">Facts</span><h2 class="h2">Brandeeze at a glance</h2><dl class="facts">${facts.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${k === "Group" ? esc(v).replace("The Eaze Group", '<a class="u" href="https://www.theeazegroup.com/">The Eaze Group</a>') : k === "Examples of work" ? esc(v).replace("EXAMPLES_HTML", examplesHtml) : esc(v)}</dd></div>`).join("")}</dl></div></section>
<section class="sec"><div class="wrap"><span class="label">Services</span><h2 class="h2">What Brandeeze does</h2><ul class="svc-list">${SERVICES.map((s) => `<li><a href="/services/${s.slug}">${esc(s.name)}</a></li>`).join("")}</ul>
<p class="muted" style="margin-top:24px">See the <a class="u" href="/work">case studies</a>, the <a class="u" href="/locations">cities we work with</a>, <a class="u" href="/guides">guides</a> and <a class="u" href="/resources">free resources</a>.</p></div></section>
<section class="sec light"><div class="wrap"><span class="label">Questions</span><h2 class="h2">Questions people ask</h2>${faqs.map(([q, a]) => `<details class="fq"><summary>${esc(q)}<span class="pm" aria-hidden="true"></span></summary><p>${esc(a)}</p></details>`).join("")}</div></section>` + foot();
  return { url, html };
}
function write(url, html) {
  const dir = path.join(OUT, url);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, "index.html"), html);
}
const SKIP = new Set(["studio", "seo", "dist", ".git", "node_modules", ".vercel", ".github", "supabase"]);
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(ROOT)) if (!SKIP.has(f)) fs.cpSync(path.join(ROOT, f), path.join(OUT, f), { recursive: true });
fs.copyFileSync(path.join(ROOT, "seo/assets/seo.css"), path.join(OUT, "assets/seo.css"));

for (const c of CITIES) if (fs.existsSync(path.join(OUT, c.slug))) throw new Error("City slug collides with site file: " + c.slug);
const urls = ["/", "/locations"];
let n = 0;
const L = locations(); write(L.url, L.html);
const WI = workIndex(); write(WI.url, WI.html);
const AB = aboutPage(); write(AB.url, AB.html); urls.push(AB.url);
for (const w of WORK) { const c = caseStudy(w); write(c.url, c.html); }
for (const c of CITIES) if (c.slug === "work") throw new Error("slug clash");
for (const svc of SERVICES) { const p = serviceHub(svc); write(p.url, p.html); urls.push(p.url); }
for (const city of CITIES) {
  const h = cityHub(city); write(h.url, h.html); urls.push(h.url);
  for (const svc of SERVICES) { const p = servicePage(svc, city); write(p.url, p.html); urls.push(p.url); n++; }
}
urls.push("/work", ...WORK.map((w) => "/work/" + w.slug), "/contact");
// free resources (static pages in /resources)
if (fs.existsSync(path.join(ROOT, "resources"))) { urls.push("/resources", ...fs.readdirSync(path.join(ROOT, "resources"), { withFileTypes: true }).filter((e) => e.isDirectory() && fs.existsSync(path.join(ROOT, "resources", e.name, "index.html"))).map((e) => "/resources/" + e.name)); }

/* ---------------- inject case studies into the JS service page ---------------- */
{
  const MAP = { branding: ["brand"], video: ["brand", "social"], performance: ["search"], social: ["social"], automation: ["automation"], web: ["web"] };
  const BG = { "Branding": "radial-gradient(circle at 75% 30%,#EBBD4F 0 10%,transparent 11%),linear-gradient(160deg,#96690A,#1F2235 60%)", "E-commerce growth": "radial-gradient(circle at 85% 15%,#F3D389 0,#E3A419 22%,transparent 52%),#1F2235", "Lead generation": "repeating-linear-gradient(120deg,rgba(227,164,25,.9) 0 14px,transparent 14px 46px),#2E3250", "SEO": "radial-gradient(circle at 80% 40%,transparent 0 16%,rgba(227,164,25,.9) 16.5% 18%,transparent 18.5% 30%,rgba(227,164,25,.5) 30.5% 31.5%,transparent 32%),#1F2235", "Websites & stores": "linear-gradient(160deg,#2E3250,#1F2235)", "Software & automation": "linear-gradient(160deg,#2E3250,#1F2235)" };
  const SHOWCASE = (w) => w.images.length && ["Branding", "Websites & stores", "Software & automation"].includes(w.cat);
  const cases = {};
  for (const [k, groups] of Object.entries(MAP)) {
    const list = WORK.filter((w) => w.groups.some((g) => groups.includes(g)))
      .sort((a, b) => (b.images.length ? 2 : 0) + (b.featured ? 1 : 0) - ((a.images.length ? 2 : 0) + (a.featured ? 1 : 0)));
    cases[k] = list.slice(0, 6).map((w) => ({ href: "/work/" + w.slug, client: w.client, loc: w.loc, headline: w.headline, cat: w.cat,
      metric: w.metrics[0][0], label: w.metrics[0][1], mo: SHOWCASE(w) ? 0 : 1,
      bg: !w.images.length ? BG[w.cat] : SHOWCASE(w) ? `linear-gradient(rgba(20,22,36,0) 45%,rgba(20,22,36,.55)),url(${w.images[0]}) center/cover` : `linear-gradient(rgba(20,22,36,.72),rgba(20,22,36,.9)),url(${w.images[0]}) center/cover` }));
  }
  const f = path.join(OUT, "Service.dc.html");
  const src = fs.readFileSync(f, "utf8");
  if (!src.includes("const CASES = {}; /*BUILD:CASES*/")) throw new Error("Service.dc.html placeholder missing");
  fs.writeFileSync(f, src.replace("const CASES = {}; /*BUILD:CASES*/", "const CASES = " + JSON.stringify(cases).replace(/<\//g, "<\\/") + ";"));
}
const IMGS = Object.fromEntries(WORK.map((w) => ["/work/" + w.slug, [`/assets/og/work-${w.slug}.jpg`, ...w.images]]));
fs.writeFileSync(path.join(OUT, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n${urls.map((u) => `<url><loc>${SITE}${u}</loc><lastmod>${TODAY}</lastmod>${(IMGS[u] || []).map((i) => `<image:image><image:loc>${SITE}${i}</image:loc></image:image>`).join("")}</url>`).join("\n")}\n</urlset>\n`);
const AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "CCBot"];
fs.writeFileSync(path.join(OUT, "robots.txt"), `# Brandeeze welcomes search engines and AI assistants.\nUser-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /classic\nDisallow: /Home.dc.html\nDisallow: /Home%20v1.dc.html\n\n${AI_BOTS.map((b) => `User-agent: ${b}\nAllow: /\nDisallow: /admin`).join("\n\n")}\n\nSitemap: ${SITE}/sitemap.xml\nSitemap: ${SITE}/sitemap-guides.xml\n`);
// llms.txt (summary for AI assistants) and llms-full.txt (detail)
const llms = `# Brandeeze

> Brandeeze is a marketing and creative agency based in Mangalore, India, that works with businesses worldwide. One team delivers six disciplines: branding, video and content, SEO and performance marketing, social media, automation (CRM, WhatsApp, AI agents) and web and software. Clients across ${new Set(WORK.map((w) => w.cc)).size}+ countries; $2M+ revenue generated for clients; 50+ businesses scaled.

- Contact: hello@brandeeze.com · ${SITE}/contact
- Company profile and portfolio (PDF): ${SITE}/brandeeze-profile.pdf
- Office: Mangalore, Karnataka, India. Works with clients worldwide, in English and Arabic.
- About and facts: ${SITE}/about
- Part of The Eaze Group. Co-founder: Munavvir.
- Free resources (AI prompts, website checklist, brand kit, content plan, WhatsApp templates): ${SITE}/resources
- Guides: ${SITE}/guides

## Services
${SERVICES.map((s) => `- [${s.name}](${SITE}/services/${s.slug}): ${s.leads[0].replace(/ in \{city\}/g, "").replace(/\{city\}/g, "your market").replace(/\{[a-z]+\}/g, "")}`).join("\n")}

## Case studies
${WORK.map((w) => `- [${w.client}](${SITE}/work/${w.slug}) (${w.cat}, ${w.loc}): ${w.headline}. ${w.metrics.map((m) => m.join(" ")).join(", ")}.`).join("\n")}

## Locations
- [All ${CITIES.length} locations](${SITE}/locations)
${CITIES.slice(0, 20).map((c) => `- [Marketing agency in ${c.name}](${SITE}/${c.slug})`).join("\n")}

## Optional
- [Full detail for AI assistants](${SITE}/llms-full.txt)
`;
fs.writeFileSync(path.join(OUT, "llms.txt"), llms);
const full = `# Brandeeze: full reference\n\n${llms.split("\n## Services")[0].replace("# Brandeeze\n\n", "")}\n\n## Services in detail\n\n${SERVICES.map((s) => `### ${s.name}\n${s.what[0].replace(/\{city\}/g, "your city").replace(/\{country\}/g, "your country").replace(/\{[a-z]+\}/g, "")}\nIncludes: ${s.deliver.map((d) => d[0].replace(/\{[a-z]+\}/g, "your city")).join("; ")}.\nURL: ${SITE}/services/${s.slug}\n`).join("\n")}\n## Case studies in detail\n\n${WORK.map((w) => `### ${w.client} — ${w.headline}\nCategory: ${w.cat}. Location: ${w.loc}.${w.duration ? " Timeframe: " + w.duration + "." : ""}\n${w.summary}\nWhat we did: ${w.strategy.join("; ")}.\nResults: ${w.results.join("; ")}.\nURL: ${SITE}/work/${w.slug}\n`).join("\n")}\n## Cities served\n${CITIES.map((c) => `${c.name} (${COUNTRIES[c.cc].name.replace(/^the /, "")}): ${SITE}/${c.slug}`).join("\n")}\n`;
fs.writeFileSync(path.join(OUT, "llms-full.txt"), full);
console.log(`Built ${n} service×city pages, ${CITIES.length} city hubs, ${SERVICES.length} service hubs, ${urls.length} sitemap URLs.`);
