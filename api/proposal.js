// Serves the proposal page with server-rendered share tags (title, description, image) so WhatsApp and
// social previews show the proposal. Data comes from the public bz_proposal_public RPC (drafts return nothing).
const fs = require('fs');
const path = require('path');

const SUPA = 'https://ojshkwpvkzrkiwannqkk.supabase.co';
const KEY = 'sb_publishable_m8RvHOepsDfqbMQxLDH_NA_qfv6Vc5G';
const SITE = 'https://brandeeze.com';
const DEFAULT_IMAGE = `${SITE}/assets/og-image.jpg`;

const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

module.exports = async (req, res) => {
  const slug = String((req.query && req.query.slug) || '').replace(/[^a-z0-9-]/gi, '');
  const template = fs.readFileSync(path.join(process.cwd(), 'proposals', 'view.html'), 'utf8');

  let p = null;
  if (slug) {
    try {
      const r = await fetch(`${SUPA}/rest/v1/rpc/bz_proposal_public`, {
        method: 'POST',
        headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ p_slug: slug })
      });
      p = r.ok ? await r.json() : null;
    } catch (_) { p = null; }
  }

  const c = (p && p.content) || {};
  const title = p ? `${c.title || 'Proposal'} · Prepared for ${p.client_name} · Brandeeze` : 'Proposal · Brandeeze';
  const desc = p ? (c.share_description || c.intro || 'Your proposal from Brandeeze. Review and sign online.') : 'Your proposal from Brandeeze.';
  const image = p && c.share_image_url ? c.share_image_url : DEFAULT_IMAGE;
  const url = `${SITE}/proposals/${slug}`;

  const tags = [
    `<meta name="description" content="${esc(desc)}">`,
    `<meta property="og:type" content="website">`,
    `<meta property="og:site_name" content="Brandeeze">`,
    `<meta property="og:title" content="${esc(title)}">`,
    `<meta property="og:description" content="${esc(desc)}">`,
    `<meta property="og:image" content="${esc(image)}">`,
    `<meta property="og:image:width" content="1200">`,
    `<meta property="og:image:height" content="630">`,
    `<meta property="og:url" content="${esc(url)}">`,
    `<meta name="twitter:card" content="summary_large_image">`,
    `<meta name="twitter:title" content="${esc(title)}">`,
    `<meta name="twitter:description" content="${esc(desc)}">`,
    `<meta name="twitter:image" content="${esc(image)}">`
  ].join('\n');

  const html = template
    .replace(/<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`)
    .replace('</head>', `${tags}\n</head>`);

  res.setHeader('Content-Type', 'text/html; charset=utf-8');
  res.setHeader('Cache-Control', 'public, s-maxage=300, stale-while-revalidate=600');
  res.setHeader('X-Robots-Tag', 'noindex, nofollow');
  res.status(200).send(html);
};
