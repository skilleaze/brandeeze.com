"""Daily value carousels: 30 x 7 slides, 1080x1350, six rotating creative layouts.
Layouts: classic, behind (giant word behind cut-out), editorial (serif magazine), bold (black/gold poster),
fullbleed (photo on every slide, glass cards), split (photo panel + side rail)."""
import glob, html, json, os, re
E = html.escape
import os as _o
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(_o.path.dirname(HERE))
F = glob.glob(ROOT + '/_ds/*/assets/fonts/')[0]
FACES = ''.join(f'@font-face{{font-family:Archivo;src:url(file://{F}archivo-latin-{w}-normal.woff2) format("woff2");font-weight:{w}}}' for w in (400, 500, 600, 700, 800, 900))
R = HERE
D = json.load(open(f'{R}/daily.json'))
BIG = {'restaurants': 'TASTE', 'fashion': 'STYLE', 'video-first': 'VIDEO', 'institutes': 'LEARN', 'manufacturers': 'BUILD'}

def plain(s): return re.sub('<[^>]+>', '', s)
def fs(s, big, small, lo=18, hi=40):
    n = len(plain(s)); t = min(1, max(0, (n - lo) / (hi - lo)))
    return int(big - (big - small) * t)

CSS = FACES + """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Archivo,Arial,sans-serif;-webkit-font-smoothing:antialiased}
.s{width:1080px;height:1350px;position:relative;overflow:hidden;padding:64px 70px 58px;display:flex;flex-direction:column}
.top,.bot{position:relative;z-index:5;display:flex;justify-content:space-between;align-items:center;flex:none}
.top{font-size:19px;letter-spacing:.16em;text-transform:uppercase;font-weight:500}
.top img{height:26px}
.bot{padding-top:24px;font-size:20px}
.main{flex:1;display:flex;flex-direction:column;position:relative;z-index:3;min-height:0}
.dots{display:flex;gap:8px}.dots i{width:26px;height:4px;border-radius:4px;background:currentColor;opacity:.22}.dots i.on{opacity:1}
.swipe{font-weight:600}
em{font-style:normal}
.k{font-size:20px;letter-spacing:.2em;text-transform:uppercase;font-weight:600}
h1,h2{font-weight:400;letter-spacing:-.045em;line-height:1}
.lead{font-size:30px;line-height:1.42}
/* palettes */
.navy{background:#1F2235;color:#F4F4F6}.navy .top span,.navy .muted{color:#A9ACBD}.navy em,.navy .k,.navy .acc{color:#EBBD4F}.navy .dots i.on{background:#EBBD4F}
.ivory{background:#F4F2EE;color:#1F2235}.ivory .top span,.ivory .muted{color:#5A5F75}.ivory em,.ivory .k,.ivory .acc{color:#8a6410}
.white{background:#fff;color:#1F2235}.white .top span,.white .muted{color:#6b6f82}.white em,.white .k,.white .acc{color:#8a6410}
.gold{background:#EBBD4F;color:#16182a}.gold .top span,.gold .muted{color:#4d3a0c}.gold em,.gold .k,.gold .acc{color:#16182a}
.black{background:#0E0F16;color:#F4F2EE}.black .top span,.black .muted{color:#9a9cab}.black em,.black .k,.black .acc{color:#EBBD4F}.black .dots i.on{background:#EBBD4F}
/* shared blocks */
.steps{display:flex;flex-direction:column;flex:1;margin-top:40px}
.step{display:grid;grid-template-columns:110px 1fr;gap:18px;flex:1;align-content:center;border-top:1.5px solid rgba(127,127,127,.28);padding:22px 0}
.step .no{font-size:58px;letter-spacing:-.04em;line-height:1}
.step h3{font-size:40px;font-weight:500;letter-spacing:-.03em;line-height:1.08}
.step p{font-size:25px;line-height:1.4;margin-top:8px}
.xl{list-style:none;display:flex;flex-direction:column;flex:1;margin-top:40px}
.xl li{display:flex;gap:24px;align-items:center;font-size:40px;letter-spacing:-.025em;line-height:1.12;flex:1;max-height:190px;border-top:1.5px solid rgba(127,127,127,.3)}
.xl li b{flex:none;width:58px;height:58px;border-radius:50%;display:grid;place-items:center;font-size:30px;font-weight:600}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;flex:1;margin-top:40px;grid-auto-rows:1fr}
.cell{border-radius:24px;padding:30px;display:flex;flex-direction:column}
.cell .n{font-size:18px;font-weight:600;letter-spacing:.14em}
.cell .big{font-size:84px;letter-spacing:-.05em;line-height:1;margin-top:6px;opacity:.9}
.L-behind .cell .big{font-family:Anton,Impact,sans-serif;letter-spacing:0}.L-editorial .cell .big{font-family:Lora,serif;font-style:italic}.L-bold .cell .big{font-weight:900}
.cell h3{font-size:38px;font-weight:500;letter-spacing:-.03em;margin-top:auto;line-height:1.05}
.cell p{font-size:23px;line-height:1.4;margin-top:10px}
.ck{list-style:none;display:flex;flex-direction:column;flex:1;margin-top:36px}
.ck li{display:flex;gap:22px;align-items:center;font-size:37px;letter-spacing:-.02em;flex:1;max-height:150px;border-top:1.5px solid rgba(127,127,127,.3)}
.ck li::before{content:"";flex:none;width:42px;height:42px;border-radius:50%;background:#1F2235 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23EBBD4F' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 12.5l4 4 8-9'/%3E%3C/svg%3E") center/22px no-repeat}
.navy .ck li::before,.black .ck li::before{background-color:#EBBD4F;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%231F2235' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 12.5l4 4 8-9'/%3E%3C/svg%3E")}
.btns{display:flex;gap:14px;margin-top:44px;flex-wrap:wrap}
.btn{font-size:27px;font-weight:600;padding:20px 34px;border-radius:999px}
.btn.p{background:#EBBD4F;color:#1F2235}.btn.g{border:1.5px solid currentColor;opacity:.85}
.gold .btn.p,.white .btn.p,.ivory .btn.p{background:#1F2235;color:#EBBD4F}
.sv{margin-top:48px;padding-top:28px;border-top:1.5px solid rgba(127,127,127,.3);font-size:22px;line-height:1.6}

/* ---------- classic ---------- */
.L-classic .ph{margin-top:44px;height:620px;border-radius:30px;overflow:hidden;position:relative}
.L-classic .ph img{width:100%;height:100%;object-fit:cover}
.L-classic .tag{position:absolute;left:24px;bottom:24px;background:rgba(31,34,53,.86);color:#fff;font-size:21px;font-weight:500;padding:12px 22px;border-radius:999px}
.L-classic .cell{background:rgba(127,127,127,.12)}.L-classic.navy .cell{background:#2A2E45}
.L-classic .xl li b{background:#1F2235;color:#EBBD4F}

/* ---------- behind ---------- */
.L-behind .giant{position:absolute;left:0;right:0;top:150px;text-align:center;font-family:Anton,Impact,sans-serif;font-size:400px;line-height:.9;letter-spacing:.01em;color:#1F2235;z-index:1;white-space:nowrap}
.L-behind .giant.o{-webkit-text-stroke:4px #EBBD4F;color:transparent;z-index:3}
.L-behind .obj{position:absolute;left:50%;transform:translateX(-50%);z-index:2;object-fit:contain;filter:drop-shadow(0 30px 40px rgba(0,0,0,.28))}
.L-behind .cap{position:relative;z-index:4;margin-top:auto}
.L-behind h1.hd{font-family:Anton,Impact,sans-serif;text-transform:uppercase;letter-spacing:.005em;line-height:.95;font-weight:400}
.L-behind h2{font-family:Anton,Impact,sans-serif;text-transform:uppercase;letter-spacing:.005em;line-height:.98}
.L-behind .ghost{position:absolute;right:-30px;bottom:-60px;font-family:Anton,Impact,sans-serif;font-size:640px;line-height:1;opacity:.07;z-index:0}
.L-behind .cell{background:rgba(127,127,127,.12);border-radius:0;border-left:6px solid #EBBD4F}
.L-behind .xl li b{background:#EBBD4F;color:#1F2235}
.L-behind .step .no{font-family:Anton,Impact,sans-serif;font-size:66px;letter-spacing:0}

/* ---------- editorial ---------- */
.L-editorial h1,.L-editorial h2{font-family:Lora,'Crimson Text',Georgia,serif;letter-spacing:-.02em;font-weight:400}
.L-editorial em{font-family:Lora,Georgia,serif;font-style:italic}
.L-editorial .mast{display:flex;justify-content:space-between;border-top:2px solid currentColor;border-bottom:1px solid currentColor;padding:12px 0;margin-top:34px;font-size:19px;letter-spacing:.18em;text-transform:uppercase;font-weight:600}
.L-editorial .arch{margin:38px auto 0;width:640px;height:640px;border-radius:320px 320px 24px 24px;overflow:hidden}
.L-editorial .arch img{width:100%;height:100%;object-fit:cover}
.L-editorial .step .no,.L-editorial .cell .n{font-family:Lora,Georgia,serif;font-style:italic;font-weight:400}
.L-editorial .step{border-top:1px solid currentColor}
.L-editorial .cell{border:1px solid rgba(31,34,53,.35);border-radius:0;background:transparent}
.L-editorial .xl li{border-top:1px solid currentColor}
.L-editorial .xl li b{border:1.5px solid currentColor;font-family:Lora,serif;font-style:italic;font-weight:400}
.L-editorial .rule2{height:2px;background:currentColor;margin-top:28px}

/* ---------- bold ---------- */
.L-bold h1,.L-bold h2{font-family:Archivo;font-weight:900;text-transform:uppercase;letter-spacing:-.045em;line-height:.88}
.L-bold .circ{position:absolute;right:-90px;top:120px;width:540px;height:540px;border-radius:50%;overflow:hidden;border:14px solid #EBBD4F;z-index:1}
.L-bold .circ img{width:100%;height:100%;object-fit:cover}
.L-bold .sticker{position:absolute;left:70px;top:190px;z-index:3;background:#EBBD4F;color:#0E0F16;font-weight:800;font-size:26px;letter-spacing:.06em;text-transform:uppercase;padding:16px 26px;transform:rotate(-6deg)}
.L-bold .cap{position:relative;z-index:4;margin-top:auto}
.L-bold .cell{background:rgba(0,0,0,.08);border-radius:0}.L-bold.black .cell{background:#1b1d29}
.L-bold .step .no{font-weight:900}
.L-bold .xl li b{background:#0E0F16;color:#EBBD4F}.L-bold.black .xl li b{background:#EBBD4F;color:#0E0F16}

/* ---------- fullbleed ---------- */
.L-fullbleed{color:#fff}
.L-fullbleed .bg{position:absolute;inset:0;z-index:0}
.L-fullbleed .bg img{width:100%;height:100%;object-fit:cover}
.L-fullbleed .bg::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,17,28,.6) 0%,rgba(15,17,28,.05) 30%,rgba(15,17,28,.75) 58%,rgba(15,17,28,.97) 100%)}
.L-fullbleed .bg.dim img{filter:blur(18px) brightness(.55);transform:scale(1.1)}
.L-fullbleed .bg.dim::after{background:rgba(15,17,28,.55)}
.L-fullbleed .top,.L-fullbleed .bot,.L-fullbleed .body{position:relative;z-index:3}
.L-fullbleed .top span{color:rgba(255,255,255,.75)}
.L-fullbleed em,.L-fullbleed .k{color:#EBBD4F}
.L-fullbleed .muted{color:rgba(255,255,255,.72)}
.L-fullbleed .dots i.on{background:#EBBD4F}
.L-fullbleed .glass{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);backdrop-filter:blur(14px);border-radius:28px}
.L-fullbleed .step{border-top:1px solid rgba(255,255,255,.2)}
.L-fullbleed .cell{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18)}
.L-fullbleed .xl li{border-color:rgba(255,255,255,.2)}.L-fullbleed .xl li b{background:#EBBD4F;color:#1F2235}
.L-fullbleed .ck li{border-color:rgba(255,255,255,.2)}
.L-fullbleed .ck li::before{background-color:#EBBD4F;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%231F2235' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 12.5l4 4 8-9'/%3E%3C/svg%3E")}

/* ---------- split ---------- */
.L-split{padding-left:150px}
.L-split .rail{position:absolute;left:0;top:0;bottom:0;width:96px;background:#EBBD4F;color:#1F2235;display:flex;align-items:center;justify-content:center;z-index:4}
.L-split .rail span{transform:rotate(-90deg);white-space:nowrap;font-size:20px;font-weight:700;letter-spacing:.3em;text-transform:uppercase}
.L-split .half{position:absolute;left:96px;right:0;top:0;height:640px;z-index:0}
.L-split .half img{width:100%;height:100%;object-fit:cover}
.L-split .half::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(31,34,53,.35),rgba(31,34,53,0) 40%,rgba(31,34,53,.2) 80%,#1F2235)}
.L-split.cov .top{color:#fff}.L-split.cov .top span{color:rgba(255,255,255,.8)}
.L-split .cap{position:relative;z-index:3;margin-top:auto}
.L-split .cell{background:rgba(127,127,127,.12);border-radius:18px}.L-split.navy .cell{background:#2A2E45}
.L-split .xl li b{background:#EBBD4F;color:#1F2235}
.L-split .thumb{height:230px;border-radius:20px;overflow:hidden;margin-top:30px}.L-split .thumb img{width:100%;height:100%;object-fit:cover}
"""

PAL = {
    'classic':   ['navy', 'ivory', 'navy', 'gold', 'ivory', 'navy', 'navy'],
    'behind':    ['gold', 'ivory', 'navy', 'ivory', 'navy', 'gold', 'navy'],
    'editorial': ['ivory', 'white', 'ivory', 'white', 'ivory', 'white', 'ivory'],
    'bold':      ['black', 'gold', 'black', 'gold', 'black', 'gold', 'black'],
    'fullbleed': ['fb', 'fb', 'fb', 'fb', 'fb', 'fb', 'fb'],
    'split':     ['navy', 'ivory', 'navy', 'ivory', 'navy', 'ivory', 'navy'],
}


def wrap(lay, bg, car, i, body, last=False, extra=''):
    dark_logo = bg in ('ivory', 'white', 'gold')
    logo = 'wordmark-on-marigold.svg' if dark_logo else 'wordmark-on-dark.svg'
    if lay == 'split' and i == 1: logo = 'wordmark-on-dark.svg'
    dots = ''.join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(1, 8))
    right = '<span class="swipe">brandeeze.com</span>' if last else '<span class="swipe">Swipe →</span>'
    cls = f'L-{lay} {"" if bg == "fb" else bg}' + (' cov' if i == 1 else '')
    rail = f'<div class="rail"><span>Brandeeze · {E(car["ind"])}</span></div>' if lay == 'split' else ''
    return f'''<section class="s {cls}">{rail}{extra}<div class="top"><img src="{logo}" alt="Brandeeze"><span>{E(car["ind"])} · {i:02d}/07</span></div><div class="main">{body}</div>
<div class="bot"><div class="dots">{dots}</div>{right}</div></section>'''


def fbbg(car, dim=True):
    return f'<div class="bg{" dim" if dim else ""}"><img src="gen/jpg/{car["slug"]}.jpg"></div>'


def cover(car, lay, bg):
    s, h, sub = car['slug'], car['h'], car['sub']
    img = f'gen/jpg/{s}.jpg'
    if lay == 'classic':
        b = f'<div class="ph"><img src="{img}"><span class="tag">{E(car["ind"])}</span></div><h1 style="font-size:{fs(h,100,84)}px;margin-top:44px">{h}</h1><p class="lead muted" style="margin-top:22px">{E(sub)}</p>'
        return wrap(lay, bg, car, 1, b)
    if lay == 'behind':
        from PIL import Image
        im = Image.open(f'{R}/gen/cut/{s}.png'); w, hh = im.size
        wide = w / hh > 1.3
        if wide: W = 920; H = int(hh * W / w); top = 925 - H
        else:
            H = 660; W = int(w * H / hh); top = 262
            if W > 900: W = 900; H = int(hh * W / w)
        word = BIG[s]
        b = f'''<div class="giant">{word}</div><img class="obj" src="gen/cut/{s}.png" style="top:{top}px;width:{W}px;height:{H}px">{'' if s in ('fashion','institutes') else f'<div class="giant o">{word}</div>'}
<div class="cap"><p class="k" style="margin-bottom:16px">{E(car["ind"])} · Brandeeze guide</p><h1 class="hd" style="font-size:{fs(h,88,72)}px">{h}</h1><p class="lead muted" style="margin-top:14px;font-size:26px">{E(sub)}</p></div>'''
        return wrap(lay, bg, car, 1, b)
    if lay == 'editorial':
        b = f'''<div class="mast"><span>The Brandeeze Edit</span><span>No. {car["day"] + 1:02d}</span></div><div class="arch"><img src="{img}"></div>
<h1 style="font-size:{fs(h,92,74)}px;margin-top:40px;text-align:center">{h}</h1><p class="lead muted" style="text-align:center;margin-top:18px;font-size:27px">{E(sub)}</p>'''
        return wrap(lay, bg, car, 1, b)
    if lay == 'bold':
        b = f'''<div class="circ"><img src="{img}"></div><div class="sticker">{E(car["ind"])}</div>
<div class="cap"><h1 style="font-size:{fs(h,124,96)}px">{h}</h1><p class="lead muted" style="margin-top:24px;max-width:860px">{E(sub)}</p></div>'''
        return wrap(lay, bg, car, 1, b)
    if lay == 'fullbleed':
        b = f'''<div class="body" style="margin-top:auto"><p class="k">{E(car["ind"])}</p><h1 style="font-size:{fs(h,112,90)}px;margin-top:18px">{h}</h1><p class="lead muted" style="margin-top:22px">{E(sub)}</p></div>'''
        return wrap(lay, bg, car, 1, b, extra=fbbg(car, dim=False))
    if lay == 'split':
        b = f'''<div class="cap"><p class="k">{E(car["ind"])}</p><h1 style="font-size:{fs(h,96,80)}px;margin-top:18px">{h}</h1><p class="lead muted" style="margin-top:20px;font-size:28px">{E(sub)}</p></div>'''
        return wrap(lay, bg, car, 1, b, extra=f'<div class="half"><img src="{img}"></div>')


def head(lay, k, h, size=70):
    if lay == 'behind': size = int(size * 1.12)
    if lay == 'bold': size = int(size * 1.06)
    return f'<p class="k" style="margin-top:50px">{E(k)}</p><h2 style="font-size:{size}px;margin-top:16px">{h}</h2>'


def slides(car):
    lay = car['lay']; P = PAL[lay]; out = [cover(car, lay, P[0])]
    ex = lambda i: fbbg(car) if lay == 'fullbleed' else ''
    gh = lambda n: f'<div class="ghost">{n}</div>' if lay == 'behind' else ''
    # 2 statement
    sh = car['sh']
    rule = '<div class="rule2"></div>' if lay == 'editorial' else '<div style="width:90px;height:6px;border-radius:6px;background:currentColor;opacity:.9;margin-top:40px" class="acc"></div>'
    b = f'''<p class="k" style="margin-top:60px">Why it matters</p><h1 style="font-size:{fs(sh,116,92,14,34)}px;margin-top:auto">{sh}</h1>{rule}<p class="lead muted" style="margin-top:30px">{E(car["sb"])}</p>'''
    if lay == 'fullbleed': b = f'<div class="body" style="display:flex;flex-direction:column;flex:1">{b}</div>'
    out.append(wrap(lay, P[1], car, 2, b, extra=ex(2) + gh('?')))
    # 3 tips
    st = ''.join(f'<div class="step"><span class="no acc">{n:02d}</span><div><h3>{E(a)}</h3><p class="muted">{E(p)}</p></div></div>' for n, (a, p) in enumerate(car['tips'], 1))
    b = head(lay, car.get('tipk','Do this'), car.get('tiph','Four moves that <em>work.</em>')) + f'<div class="steps">{st}</div>'
    if lay == 'fullbleed': b = f'<div class="body glass" style="display:flex;flex-direction:column;flex:1;padding:10px 40px 20px;margin-top:30px">{b}</div>'
    out.append(wrap(lay, P[2], car, 3, b, extra=ex(3)))
    # 4 mistakes
    li = ''.join(f'<li><b>✕</b>{E(x)}</li>' for x in car['mist'])
    b = head(lay, 'Avoid this', 'Mistakes that cost you <em>customers.</em>', 66) + f'<ul class="xl">{li}</ul>'
    if lay == 'fullbleed': b = f'<div class="body" style="display:flex;flex-direction:column;flex:1">{b}</div>'
    out.append(wrap(lay, P[3], car, 4, b, extra=ex(4) + gh('✕')))
    # 5 ideas
    cells = ''.join(f'<div class="cell"><span class="n acc">IDEA</span><span class="big acc">{n:02d}</span><h3>{E(a)}</h3><p class="muted">{E(p)}</p></div>' for n, (a, p) in enumerate(car['ideas'], 1))
    b = head(lay, 'Steal these', 'Post ideas for <em>this week.</em>') + f'<div class="grid">{cells}</div>'
    if lay == 'fullbleed': b = f'<div class="body" style="display:flex;flex-direction:column;flex:1">{b}</div>'
    out.append(wrap(lay, P[4], car, 5, b, extra=ex(5)))
    # 6 how we help
    li = ''.join(f'<li>{E(x)}</li>' for x in car['helps'])
    thumb = f'<div class="thumb"><img src="gen/jpg/{car["slug"]}.jpg"></div>' if lay == 'split' else ''
    b = head(lay, 'How Brandeeze helps', 'We do the <em>heavy lifting.</em>') + thumb + f'<ul class="ck">{li}</ul>'
    if lay == 'fullbleed': b = f'<div class="body" style="display:flex;flex-direction:column;flex:1">{b}</div>'
    out.append(wrap(lay, P[5], car, 6, b, extra=ex(6)))
    # 7 cta
    ch = car['ch']
    b = f'''<p class="k" style="margin-top:60px">Ready when you are</p><h1 style="font-size:{fs(ch,118,96,16,34)}px;margin-top:auto">{ch}</h1><p class="lead muted" style="margin-top:24px">Comment <b>{E(car["ckw"])}</b> below and we’ll DM you {E(car["gift"])}.</p>
<div class="btns"><span class="btn p">Comment “{E(car["ckw"])}”</span><span class="btn g">brandeeze.com/resources</span></div>
<p class="sv muted">Branding · Websites · Video & content · SEO & ads · Social media · AI & automation</p>'''
    if lay == 'fullbleed': b = f'<div class="body" style="display:flex;flex-direction:column;flex:1">{b}</div>'
    out.append(wrap(lay, P[6], car, 7, b, last=True, extra=ex(7)))
    return out


jobs = []
for car in D:
    d = f'{R}/dhtml/{car["day"] + 1:02d}-{car["slug"]}'
    os.makedirs(d, exist_ok=True)
    for i, sec in enumerate(slides(car), 1):
        n = f'{car["day"] + 1:02d}-{car["slug"]}/{car["slug"]}-{i:02d}'
        open(f'{R}/dhtml/{n}.html', 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><base href="file://{R}/"><style>{CSS}</style></head><body>{sec}</body></html>')
        jobs.append(n)
json.dump(jobs, open(f'{R}/djobs.json', 'w'))
print(len(jobs))
