/* Brandeeze proposal page. Reads /proposals/<slug>, renders the proposal content and records the client's signature.
   Content comes from bz_proposals.content (JSON). All text is inserted with textContent, never as HTML.
   Expected content shape (all keys optional except title):
   {
     title, eyebrow, intro, date,
     stats: [{value, label}],
     sections: [{no, title, body, items: [{title, body}]}],
     pricing: {total, note, lines: [{label, amount}]},
     payments: [{label, amount, note}],
     timeline: {heading, body},
     needs: [string],
     terms: string
   } */
(() => {
  'use strict';
  const SUPA = 'https://ojshkwpvkzrkiwannqkk.supabase.co';
  const KEY = 'sb_publishable_m8RvHOepsDfqbMQxLDH_NA_qfv6Vc5G';
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  const slug = decodeURIComponent(location.pathname.replace(/\/+$/, '').split('/').pop() || '');

  const rpc = async (fn, body) => {
    const r = await fetch(`${SUPA}/rest/v1/rpc/${fn}`, { method: 'POST', headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const data = await r.json().catch(() => null);
    if (!r.ok) throw new Error((data && (data.message || data.hint)) || 'REQUEST_FAILED');
    return data;
  };
  const money = (cur, n) => {
    if (n == null || n === '') return '';
    if (typeof n === 'string') return n;
    return (cur === 'AED' ? 'AED ' : '₹') + Number(n).toLocaleString('en-IN');
  };

  function render(p) {
    const c = p.content || {};
    const cur = p.currency;
    document.title = `${c.title || 'Proposal'} · Brandeeze`;
    $('pv-date').textContent = c.date || '';
    $('pv-eyebrow').textContent = c.eyebrow || 'Proposal';
    $('pv-title').textContent = c.title || 'Proposal';
    $('pv-intro').textContent = c.intro || '';
    $('pv-client').textContent = p.client_name || '';

    (c.stats || []).forEach(s => { const d = el('div'); d.append(el('b', '', s.value), el('span', '', s.label)); $('pv-stats').append(d); });

    (c.sections || []).forEach(s => {
      const sec = el('section', 'pv-sec');
      if (s.no) sec.append(el('p', 'eyebrow', s.no));
      sec.append(el('h2', '', s.title || ''));
      if (s.body) sec.append(el('p', 'pv-body', s.body));
      if (s.items && s.items.length) {
        const grid = el('div', 'pv-cards');
        s.items.forEach(it => { const a = el('article'); a.append(el('h3', '', it.title || ''), el('p', '', it.body || '')); grid.append(a); });
        sec.append(grid);
      }
      $('pv-sections').append(sec);
    });

    const pr = c.pricing || {};
    $('pv-total').textContent = money(cur, pr.total);
    $('pv-total-note').textContent = pr.note || '';
    (pr.lines || []).forEach(l => { const li = el('li'); li.append(el('span', '', l.label), el('span', '', money(cur, l.amount))); $('pv-lines').append(li); });
    (c.payments || []).forEach(x => {
      const d = el('div'); d.append(el('small', '', x.label), el('b', '', money(cur, x.amount)));
      if (x.note) d.append(el('span', '', x.note));
      $('pv-pay').append(d);
    });

    if (c.timeline) { $('pv-timeline-h').textContent = c.timeline.heading || 'Timeline'; $('pv-timeline-p').textContent = c.timeline.body || ''; }
    (c.needs || []).forEach(n => $('pv-needs').append(el('li', '', n)));
    if (c.terms) $('pv-sign-block').insertBefore(el('p', 'pv-body', c.terms), $('pv-form'));

    if (p.signed_at) {
      const when = new Date(p.signed_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' });
      $('pv-form').hidden = true;
      $('pv-signed').hidden = false;
      $('pv-signed-p').textContent = `Signed by ${p.signed_by_name || 'the client'} on ${when}. We will be in touch with the next steps.`;
    }
    $('pv-loading').hidden = true;
    $('pv-doc').hidden = false;
  }

  // Signature pad: pointer events cover mouse, touch and stylus.
  function setupPad() {
    const cv = $('pv-pad');
    const ctx = cv.getContext('2d');
    let drawing = false, dirty = false, last = null;
    const fit = () => {
      const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
      const keep = dirty ? cv.toDataURL() : null;
      cv.width = r.width * dpr; cv.height = r.height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.lineWidth = 2.4; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = '#1F2235';
      if (keep) { const img = new Image(); img.onload = () => ctx.drawImage(img, 0, 0, r.width, r.height); img.src = keep; }
    };
    const pos = e => { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
    cv.addEventListener('pointerdown', e => { drawing = true; last = pos(e); cv.setPointerCapture(e.pointerId); e.preventDefault(); });
    cv.addEventListener('pointermove', e => {
      if (!drawing) return;
      const p = pos(e);
      ctx.beginPath(); ctx.moveTo(last.x, last.y); ctx.lineTo(p.x, p.y); ctx.stroke();
      last = p; dirty = true;
    });
    const stop = () => { drawing = false; };
    cv.addEventListener('pointerup', stop);
    cv.addEventListener('pointercancel', stop);
    $('pv-clear').addEventListener('click', () => { const r = cv.getBoundingClientRect(); ctx.clearRect(0, 0, r.width, r.height); dirty = false; });
    window.addEventListener('resize', fit);
    fit();
    return { isEmpty: () => !dirty, toBlob: () => new Promise(res => cv.toBlob(res, 'image/png')) };
  }

  function showErr(msg) { const e = $('pv-error'); e.textContent = msg; e.hidden = false; }

  async function sign(pad) {
    const btn = $('pv-submit');
    $('pv-error').hidden = true;
    const name = $('pv-name').value.trim();
    if (!name) return showErr('Please enter your full name.');
    if (pad.isEmpty()) return showErr('Please sign in the box.');
    if (!$('pv-terms').checked) return showErr('Please tick the box to accept the terms.');
    btn.disabled = true;
    btn.firstChild.textContent = 'Signing… ';
    try {
      const blob = await pad.toBlob();
      const path = `signatures/${slug}-${Date.now()}.png`;
      const up = await fetch(`${SUPA}/storage/v1/object/proposal-signatures/${path}`, {
        method: 'POST', headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'image/png' }, body: blob
      });
      if (!up.ok) throw new Error('SIGNATURE_UPLOAD_FAILED');
      await rpc('bz_proposal_sign', {
        p_slug: slug, p_name: name, p_designation: $('pv-desig').value.trim(), p_signature_path: path,
        p_accept_terms: true, p_ip: null, p_user_agent: navigator.userAgent
      });
      location.reload();
    } catch (e) {
      btn.disabled = false;
      btn.firstChild.textContent = 'Sign and accept ';
      showErr(e.message === 'ALREADY_SIGNED' ? 'This proposal has already been signed.' : 'Something went wrong while saving. Please try again.');
    }
  }

  async function init() {
    const showMissing = () => { $('pv-loading').hidden = true; $('pv-missing').hidden = false; };
    if (!slug) return showMissing();
    try {
      const p = await rpc('bz_proposal_public', { p_slug: slug });
      if (!p) return showMissing();
      render(p);
      if (!p.signed_at) {
        const pad = setupPad();
        $('pv-form').addEventListener('submit', e => { e.preventDefault(); sign(pad); });
      }
    } catch (_) { showMissing(); }
  }
  init();
})();
