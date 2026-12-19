/* Brandeeze site script */
(function () {
  "use strict";
  // WhatsApp number in international format, digits only (e.g. "971501234567"). Leave empty to hide WhatsApp options.
  var WA = "";
  var RM = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Mobile menu */
  var nav = document.getElementById("nav");
  if (nav) {
    var btn = nav.querySelector(".menu-btn"), sheet = document.getElementById("mnav");
    var setOpen = function (o) {
      nav.classList.toggle("open", o);
      btn.setAttribute("aria-expanded", o ? "true" : "false");
      btn.setAttribute("aria-label", o ? "Close menu" : "Open menu");
      sheet.hidden = !o;
    };
    btn.addEventListener("click", function () { setOpen(sheet.hidden); });
    sheet.addEventListener("click", function (e) { if (e.target.closest("a")) setOpen(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") setOpen(false); });
  }

  /* Hero word rotation */
  var rot = document.getElementById("rot");
  if (rot && !RM) {
    var words = ["choose.", "remember.", "follow.", "find.", "trust."], i = 0;
    setInterval(function () {
      rot.classList.add("out");
      setTimeout(function () { i = (i + 1) % words.length; rot.textContent = words[i]; rot.classList.remove("out"); }, 450);
    }, 2600);
  }

  /* Client names */
  var cl = document.getElementById("clients");
  if (cl) {
    var names = ["QYRAH", "Alia Gold & Diamonds", "Kaye & Co Real Estate", "House of Jersey", "Yallatoys", "Sassind", "Dubai Smile Dental", "Travlen", "Alwafa Furniture", "Lana Life Care", "Compass Jewelry", "Vythiri Mist Resort"];
    var html = names.map(function (n) { return "<span>" + n.replace(/&/g, "&amp;") + "</span>"; }).join("");
    cl.innerHTML = html + html;
  }

  /* Service cards */
  var sv = document.getElementById("svcs");
  if (sv) {
    var S = [
      ["branding", "branding-agency", "Branding", "Strategy, naming and identity systems that make you recognisable at a glance and consistent everywhere."],
      ["video", "video-production-company", "Video & content", "Films, motion and photography made for launches, feeds and screens of every size."],
      ["performance", "seo-agency", "SEO & performance", "Get found on Google and in AI answers, then turn attention into sales with paid media measured on revenue."],
      ["social", "social-media-agency", "Social media", "Always-on channels with a voice people follow, plan for and share."],
      ["automation", "marketing-automation-agency", "Automation", "CRM, WhatsApp flows and AI agents that take busywork off your sales and operations teams."],
      ["web", "web-design-company", "Web & software", "Websites, stores and apps engineered to load fast, convert and scale with you."]
    ];
    sv.innerHTML = S.map(function (s, k) {
      var name = s[2].replace(/&/g, "&amp;");
      return '<a class="svc rv" href="/services/' + s[1] + '"><div class="svc-img"><img src="/assets/photos/svc-' + s[0] + '.webp" alt="" loading="lazy" decoding="async"></div>' +
        '<div class="svc-b"><span class="num">0' + (k + 1) + '</span><h3>' + name + '</h3><p>' + s[3] + '</p><span class="go">Explore ' + name.toLowerCase().replace("seo", "SEO") + ' <span aria-hidden="true">→</span></span></div></a>';
    }).join("");
  }

  /* WhatsApp links */
  if (WA) {
    var waURL = "https://wa.me/" + WA;
    document.querySelectorAll(".wa-only").forEach(function (el) { el.hidden = false; });
    document.querySelectorAll(".wa-link").forEach(function (a) { a.href = waURL; });
    var f = document.createElement("a");
    f.className = "wa-float"; f.href = waURL; f.target = "_blank"; f.rel = "noopener"; f.setAttribute("aria-label", "Chat with Brandeeze on WhatsApp");
    f.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.8 11.8 0 0 0 4.6 4c1.7.7 2.3.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.4-.3z"/></svg>';
    document.body.appendChild(f);
  }

  /* Enquiry form */
  document.querySelectorAll(".contact-card").forEach(function (card) {
    var form = card.querySelector(".cc-form");
    var email = card.getAttribute("data-email") || "hello@brandeeze.com";
    var steps = form.querySelectorAll(".cc-step");
    var show = function (n) {
      steps.forEach(function (s) { s.hidden = s.getAttribute("data-step") !== String(n); });
      var first = form.querySelector('.cc-step[data-step="' + n + '"] input, .cc-step[data-step="' + n + '"] button');
      if (first && n > 1) first.focus({ preventScroll: true });
    };
    // Preselect from ?service=
    try {
      var q = new URLSearchParams(location.search).get("service");
      if (q) form.querySelectorAll('input[name="svc"]').forEach(function (c) { if (c.value.toLowerCase().indexOf(q.toLowerCase()) === 0) c.checked = true; });
    } catch (e) {}
    var picked = function () { return Array.prototype.map.call(form.querySelectorAll('input[name="svc"]:checked'), function (c) { return c.value; }); };
    form.querySelector("[data-next]").addEventListener("click", function () {
      var ok = picked().length > 0;
      form.querySelector('[data-err="1"]').hidden = ok;
      if (ok) show(2);
    });
    form.querySelector("[data-back]").addEventListener("click", function () { show(1); });
    form.querySelector("[data-reset]").addEventListener("click", function () { form.reset(); show(1); });
    var buildMsg = function (d) {
      return ["New enquiry from brandeeze.com", "", "Name: " + d.name, "Email: " + d.email, "Phone: " + (d.phone || "-"), "Company: " + (d.company || "-"),
        "Services: " + picked().join(", "), "", "Project brief:", d.brief || "-"].join("\n");
    };
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var d = {
        name: form.name.value.trim(), email: form.email.value.trim(), phone: form.phone.value.trim(),
        company: form.company.value.trim(), brief: form.brief.value.trim()
      };
      var okName = d.name.length > 1, okMail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email);
      form.name.setAttribute("aria-invalid", okName ? "false" : "true");
      form.email.setAttribute("aria-invalid", okMail ? "false" : "true");
      form.querySelector('[data-err="2"]').hidden = okName && okMail;
      if (!(okName && okMail)) return;
      var msg = buildMsg(d);
      var subject = "Project enquiry: " + picked().join(", ") + " (" + d.name + ")";
      if (WA) { var ws = form.querySelector(".wa-send"); if (ws) ws.href = "https://wa.me/" + WA + "?text=" + encodeURIComponent(msg); }
      var done = form.querySelector(".cc-done");
      var mail = function () {
        if (done) done.setAttribute("data-mode", "mail");
        window.location.href = "mailto:" + email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(msg);
        show(3);
      };
      // Save the enquiry straight into the Brandeeze admin (CRM). Email is the fallback if this fails.
      var ss = function (k) { try { return sessionStorage.getItem(k) || ""; } catch (x) { return ""; } };
      var src = {}; try { src = JSON.parse(ss("bz_src") || "{}"); } catch (x) {}
      var btn = form.querySelector('[type="submit"]'); if (btn) btn.disabled = true;
      var K = "sb_publishable_m8RvHOepsDfqbMQxLDH_NA_qfv6Vc5G";
      fetch("https://ojshkwpvkzrkiwannqkk.supabase.co/rest/v1/rpc/bz_web_enquiry", {
        method: "POST", headers: { "Content-Type": "application/json", apikey: K, Authorization: "Bearer " + K },
        body: JSON.stringify({ p: { name: d.name, email: d.email, phone: d.phone, company: d.company, service: picked().join(", "), type: d.company ? "Company" : "",
          message: d.brief, sid: ss("bz_sid"), hp: form.website ? form.website.value : "", src: src.src || "", med: src.med || "", camp: src.camp || "",
          term: src.term || "", ref: ss("bz_ref"), page: location.pathname } })
      }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function () { if (done) done.setAttribute("data-mode", "sent"); show(3); })
        .catch(mail)
        .then(function () { if (btn) btn.disabled = false; });
    });
  });

  /* Reveal on scroll */
  var rv = document.querySelectorAll(".sec-head, .stat, .case-txt, .hstep, .fqs, .contact-card, .rv");
  if (!RM && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    rv.forEach(function (el) { el.classList.add("rv"); io.observe(el); });
  }
})();

// Work by service filter
(function(){var g=document.getElementById('wkgrid');if(!g)return;var cards=[].slice.call(g.querySelectorAll('.wk')),tabs=[].slice.call(document.querySelectorAll('.wk-tab'));
function show(f){cards.forEach(function(c){c.hidden=f==='all'?!c.hasAttribute('data-lead'):c.getAttribute('data-seg')!==f});tabs.forEach(function(t){var on=t.getAttribute('data-f')===f;t.classList.toggle('on',on);t.setAttribute('aria-selected',on)})}
tabs.forEach(function(t){t.setAttribute('role','tab');t.addEventListener('click',function(){show(t.getAttribute('data-f'))})});})();
(function(){var g=document.getElementById('wkgrid');if(!g)return;[].forEach.call(document.querySelectorAll('.wk-tab'),function(t){t.addEventListener('click',function(){g.scrollLeft=0})})})();
