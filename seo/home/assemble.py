# Assembles index.html and contact.html from seo/home + seo/partials. Run: python3 seo/home/assemble.py
import re, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
P = R / "seo/partials"
head = (R / "seo/home/head.html").read_text()
body = (R / "seo/home/body.html").read_text()
contact = (P / "contact.html").read_text()
footer = (P / "footer.html").read_text()
home = head + body.replace("<!--CONTACT_CARD-->\n", contact).replace("<!--FOOTER-->", footer).replace("<!--WA_FLOAT-->\n", "")
(R / "index.html").write_text(home)
# Contact page: same nav with absolute section links
nav = re.search(r'<header class="nav".*?</header>', body, re.S).group(0).replace('href="#', 'href="/#').replace('href="/#contact"', 'href="/contact"')
chead = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contact Brandeeze | Start a project</title>
<meta name="description" content="Start a project with Brandeeze. Tell us what you need across branding, content, SEO, ads, social, automation and web, and we'll reply with a clear scope and a fixed quote.">
<link rel="canonical" href="https://brandeeze.com/contact">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="Brandeeze"><meta property="og:url" content="https://brandeeze.com/contact">
<meta property="og:title" content="Contact Brandeeze | Start a project"><meta property="og:description" content="Tell us what you need and we'll reply with a clear scope and a fixed quote.">
<meta property="og:image" content="https://brandeeze.com/assets/og/home.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#1F2235">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"ContactPage","@id":"https://brandeeze.com/contact#page","url":"https://brandeeze.com/contact","name":"Contact Brandeeze","about":{"@id":"https://brandeeze.com/#org"}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://brandeeze.com/"},{"@type":"ListItem","position":2,"name":"Contact","item":"https://brandeeze.com/contact"}]}]}</script>
<link rel="stylesheet" href="/_ds/brandeez-design-system-fbe1068f-90f0-4bec-97b9-453ac5cf9fae/tokens/fonts.css">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body class="page-contact">
"""
cbody = nav + """
<main>
<section class="hhero hhero-sm">
  <div class="wrap">
    <p class="eyebrow">Contact</p>
    <h1>Let's talk about<br><span class="accent">your brand.</span></h1>
    <p class="lead">Pick what you need, add a few details, and we'll reply with questions, a clear scope and a fixed quote.</p>
  </div>
</section>
<section class="sec" id="contact" style="padding-top:0">
  <div class="wrap">
""" + contact + """  </div>
</section>
</main>
""" + footer + """
<script src="/assets/site.js" defer></script>
<script src="/assets/bz-track.js" defer></script>
</body>
</html>
"""
(R / "contact.html").write_text(chead + cbody)
print("ok")
