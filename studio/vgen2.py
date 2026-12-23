"""Style 2: dark cinematic motion graphics with animated UI mockups and voice-synced karaoke text.
No carousel photos are used, so the videos look completely different from the carousels."""
import html, json, re, sys, os
from vgen import silences, timing, FACES, D, R, V, pl

E = html.escape
GLOWS = [('#EBBD4F', '#5B4BFF'), ('#EBBD4F', '#13B5A6'), ('#EBBD4F', '#E0447A'), ('#EBBD4F', '#2F7BFF')]
BGS = ['#0B0C14', '#0A0F14', '#120A12', '#0A0D18']

KEYS = [
    ('chat', r'whatsapp|repl|answer|chat|follow|message|respond|hand off|dm|human|welcome|quick-reply'),
    ('browser', r'website|page|store|load|google|seo|schema|search|rank|profile|catalogue|linkedin|pitch|online'),
    ('dash', r'measure|track|review|progress|result|analytic|ads|retarget|time saved|monthly|outcome|source|goal|learn'),
    ('notif', r'book|trial|lead|crm|inbox|assign|enrol|schedule|reminder|easy|fast|tap|buying|delivery|order'),
    ('grid', r'photo|shoot|video|close|show|post|caption|hook|worn|before|story|stories|people|process|visual|3d|colour|pillar|batch'),
]
ROT = ['checklist', 'chat', 'browser', 'dash', 'notif', 'grid']


def pick(tip, day, i, prev):
    t = (tip[0] + ' ' + tip[1]).lower()
    cands = [k for k, rx in KEYS if re.search(rx, tip[0].lower())] + [k for k, rx in KEYS if re.search(rx, t)]
    cands += ROT[(day + i) % 6:] + ROT[:(day + i) % 6]
    for c in cands:
        if c not in prev: return c
    return cands[0]


def phrases(s, n=3, L=34):
    ps = [p.strip() for p in re.split(r'[.,;:]|\band\b', s) if len(p.strip()) > 3]
    out = []
    for p in ps:
        p = p[0].upper() + p[1:]
        out.append(p if len(p) <= L else p[:L - 1].rsplit(' ', 1)[0] + '…')
    while len(out) < n: out.append(['Done right', 'Every week', 'On brand'][len(out) % 3])
    return out[:n]


def words_timed(car):
    """Each spoken word with its start time (s), from the voiceover's speech intervals."""
    sil, dur = silences(f'{V}/vo/{car["slug"]}.mp3')
    sp = []; prev = 0.0
    for a, b in sil:
        if a > prev + 0.01: sp.append((prev, a))
        prev = b
    if dur > prev + 0.05: sp.append((prev, dur))
    sp = [c for c in sp if c[1] - c[0] > 0.08]
    times, _ = timing(car)
    vo = car['vo']
    marks = [vo.index(pl(car['sh'])[:12]), vo.index('Here are four'), vo.index('One:'), vo.index('Two:'), vo.index('Three:'), vo.index('Four:'), vo.index('Want it done')]
    bounds = [0] + marks + [len(vo)]
    tb = [sp[0][0]] + times + [dur]
    segs = []
    for s in range(8):
        text = vo[bounds[s]:bounds[s + 1]]
        t0, t1 = tb[s], tb[s + 1]
        iv = [(max(a, t0), min(b, t1)) for a, b in sp if b > t0 and a < t1]
        iv = [x for x in iv if x[1] - x[0] > 0.03] or [(t0, t1)]
        tot = sum(b - a for a, b in iv)
        ws = text.split()
        let = [max(2, len(re.sub(r'[^A-Za-z0-9]', '', w))) for w in ws]
        L = sum(let); acc = 0; out = []
        for w, l in zip(ws, let):
            x = tot * acc / L; t = iv[-1][1]; c = 0
            for a, b in iv:
                if c + (b - a) >= x: t = a + (x - c); break
                c += b - a
            out.append((w, round(t, 3))); acc += l
        segs.append(out)
    return segs, times, dur


def kw(ws, cls='kw', em=()):
    """Karaoke words. ws: list of (display word, time)."""
    return ' '.join(f'<span class="{cls}{" em" if w.strip(".,?!:").lower() in em else ""}" data-t="{t}">{E(w)}</span>' for w, t in ws)


def align(display, spoken):
    """Give each display word the time of the matching spoken word (by order, fuzzy)."""
    out = []; j = 0
    norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
    for w in display.split():
        n = norm(w); t = None
        for k in range(j, min(j + 4, len(spoken))):
            if norm(spoken[k][0]) == n: t = spoken[k][1]; j = k + 1; break
        if t is None: t = spoken[min(j, len(spoken) - 1)][1] if spoken else 0; j = min(j + 1, len(spoken))
        out.append((w, t))
    return out


CSS = FACES + """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:Archivo,sans-serif;-webkit-font-smoothing:antialiased;color:#F4F4F6;background:var(--bg)}
#bgw{position:absolute;inset:0;overflow:hidden}
.orb{position:absolute;border-radius:50%;width:1300px;height:1300px}
#grid{position:absolute;left:-600px;right:-600px;bottom:-200px;height:900px;transform:perspective(700px) rotateX(62deg);transform-origin:50% 100%;
 background-image:linear-gradient(rgba(235,189,79,.22) 2px,transparent 2px),linear-gradient(90deg,rgba(235,189,79,.22) 2px,transparent 2px);background-size:120px 120px;
 -webkit-mask-image:linear-gradient(0deg,#000 10%,transparent 85%)}
.pt{position:absolute;width:6px;height:6px;border-radius:50%;background:#EBBD4F}
.sc{position:absolute;inset:0;display:none}
.kw{display:inline-block;transition:none;opacity:.32;margin-right:.18em}
.kw.on{opacity:1}.kw.em.on{color:#EBBD4F}
.hk .kw{opacity:1}.hk .kw.em{color:#EBBD4F}
.hk .kw.now{background:#EBBD4F;color:#0B0C14;border-radius:14px;padding:0 .12em;margin:0 .06em .0 -.12em}
.H{font-weight:900;letter-spacing:-.045em;line-height:.98}
.pill{display:inline-flex;align-items:center;gap:14px;border:2px solid rgba(235,189,79,.6);color:#EBBD4F;border-radius:999px;padding:14px 28px;font-size:26px;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.dot{width:14px;height:14px;border-radius:50%;background:#EBBD4F}
.glass{position:absolute;background:linear-gradient(160deg,rgba(255,255,255,.12),rgba(255,255,255,.04));border:2px solid rgba(255,255,255,.16);border-radius:44px;box-shadow:0 40px 120px rgba(0,0,0,.55)}
.phone{position:absolute;left:50%;width:600px;height:880px;margin-left:-300px;border-radius:70px;background:#12131d;border:10px solid #2a2c3c;box-shadow:0 50px 140px rgba(0,0,0,.6),0 0 0 2px rgba(235,189,79,.25);overflow:hidden}
.notch{position:absolute;left:50%;top:14px;width:150px;height:36px;margin-left:-75px;border-radius:20px;background:#000;z-index:5}
.bub{position:absolute;max-width:430px;padding:22px 28px;border-radius:30px;font-size:30px;line-height:1.3;font-weight:500}
.me{right:26px;background:#EBBD4F;color:#14152a;border-bottom-right-radius:8px}
.them{left:26px;background:#262838;color:#F4F4F6;border-bottom-left-radius:8px}
.row{display:flex;align-items:center;gap:22px;font-size:34px;font-weight:600;margin-bottom:34px}
.ck{width:58px;height:58px;border-radius:18px;border:3px solid rgba(235,189,79,.7);flex:none;display:flex;align-items:center;justify-content:center}
.ck svg{width:34px;height:34px}
.ntf{position:absolute;left:26px;right:26px;height:130px;border-radius:30px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.18);padding:22px 26px;display:flex;gap:20px;align-items:center}
.ntf i{width:76px;height:76px;border-radius:20px;background:#EBBD4F;flex:none;display:flex;align-items:center;justify-content:center;color:#14152a;font-style:normal;font-weight:900;font-size:36px}
.ntf b{display:block;font-size:28px}.ntf span{font-size:24px;opacity:.7}
.tile{position:absolute;width:176px;height:176px;border-radius:14px}
.bar2{position:absolute;bottom:120px;width:92px;border-radius:18px 18px 6px 6px;background:linear-gradient(180deg,#EBBD4F,#b8862a)}
#prog{position:absolute;left:90px;right:90px;top:150px;display:flex;gap:12px;z-index:30}
#prog i{flex:1;height:8px;border-radius:8px;background:rgba(255,255,255,.18);overflow:hidden;position:relative}
#prog b{position:absolute;inset:0;width:0;background:#EBBD4F}
#logo{position:absolute;left:90px;top:84px;height:40px;z-index:30}
#ind{position:absolute;right:90px;top:88px;font-size:24px;letter-spacing:.2em;text-transform:uppercase;font-weight:700;opacity:.7;z-index:30}
.flash{position:absolute;inset:0;background:#EBBD4F;z-index:40;pointer-events:none;opacity:0}
"""

CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="#EBBD4F" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path class="ckp" d="M4 12.5l5 5L20 6.5" stroke-dasharray="24" stroke-dashoffset="24"/></svg>'


def mock(kind, tip, car, i):
    title, det = tip
    ph = phrases(det)
    top = 430
    if kind == 'chat':
        return f'''<div class="phone m" style="top:{top}px"><div class="notch"></div>
<div style="height:150px;background:#1b1d2b;display:flex;align-items:flex-end;padding:0 30px 22px;gap:18px"><div style="width:66px;height:66px;border-radius:50%;background:#EBBD4F"></div><div><b style="font-size:30px">Your business</b><div style="font-size:22px;opacity:.6">online</div></div></div>
<div class="bub them a1" style="top:200px">Hi! Can I get more details?</div>
<div class="bub them a2" style="top:330px;padding:24px 30px"><span class="ty" style="font-size:40px;letter-spacing:6px">•••</span></div>
<div class="bub me a3" style="top:330px">{E(ph[0])}</div>
<div class="bub me a4" style="top:470px">{E(ph[1])}</div>
<div class="bub them a5" style="top:610px">Perfect, thank you!</div></div>'''
    if kind == 'browser':
        return f'''<div class="glass m" style="left:70px;right:70px;top:{top + 40}px;height:800px;overflow:hidden">
<div style="height:90px;border-bottom:2px solid rgba(255,255,255,.12);display:flex;align-items:center;gap:14px;padding:0 30px"><i style="width:20px;height:20px;border-radius:50%;background:#ff5f57"></i><i style="width:20px;height:20px;border-radius:50%;background:#febc2e"></i><i style="width:20px;height:20px;border-radius:50%;background:#28c840"></i>
<div style="flex:1;margin-left:20px;height:52px;border-radius:26px;background:rgba(0,0,0,.35);font-size:26px;display:flex;align-items:center;padding:0 26px;opacity:.85"><span class="url" data-s="yourbusiness.com"></span></div></div>
<div class="ld" style="height:6px;width:0;background:#EBBD4F"></div>
<div style="padding:50px 54px">
<div class="b1" style="height:30px;width:220px;border-radius:15px;background:rgba(235,189,79,.5)"></div>
<div class="b2 H" style="font-size:66px;margin-top:30px;line-height:1.02">{E(title)}</div>
<div class="b3" style="margin-top:26px;font-size:30px;opacity:.7;line-height:1.4">{E(ph[0])}.</div>
<div class="b4" style="margin-top:40px;display:inline-block;background:#EBBD4F;color:#14152a;font-weight:800;font-size:30px;padding:22px 40px;border-radius:999px">Get started</div>
<div class="b5" style="margin-top:50px;display:flex;gap:20px">{''.join('<div style="flex:1;height:150px;border-radius:24px;background:rgba(255,255,255,.08)"></div>' for _ in range(3))}</div></div>
<div class="badge" style="position:absolute;right:40px;top:130px;background:#28c840;color:#06210d;font-weight:800;font-size:26px;padding:14px 24px;border-radius:999px">LIVE</div></div>'''
    if kind == 'dash':
        bars = ''.join(f'<div class="bar2" data-h="{h}" style="left:{90 + k * 160}px;height:0"></div>' for k, h in enumerate((150, 230, 300, 420)))
        return f'''<div class="glass m" style="left:90px;right:90px;top:{top + 40}px;height:780px">
<div style="padding:46px 50px"><div style="font-size:26px;letter-spacing:.18em;text-transform:uppercase;opacity:.6;font-weight:700">This month</div>
<div class="H" style="font-size:58px;margin-top:14px">{E(title)}</div></div>
<svg style="position:absolute;left:40px;right:40px;top:240px;width:820px;height:200px" viewBox="0 0 820 200"><path class="ln" d="M10 180 C120 170 160 120 260 130 S420 60 520 80 S700 20 810 10" fill="none" stroke="#EBBD4F" stroke-width="8" stroke-linecap="round" stroke-dasharray="1000" stroke-dashoffset="1000"/></svg>
{bars}
<div class="badge" style="position:absolute;right:50px;top:60px;width:96px;height:96px;border-radius:50%;background:#28c840;display:flex;align-items:center;justify-content:center"><svg viewBox="0 0 24 24" width="54" height="54" fill="none" stroke="#06210d" stroke-width="3.5" stroke-linecap="round"><path d="M5 17L17 5M9 5h8v8"/></svg></div></div>'''
    if kind == 'notif':
        icons = ['✦', '✉', '★', '↻']
        nt = [('New enquiry', ph[0]), ('Booking request', ph[1]), ('New message', ph[2])]
        rows = ''.join(f'<div class="ntf n{k}" style="top:{300 + k * 160}px"><i>{icons[k]}</i><div><b>{E(a)}</b><span>{E(b)}</span></div></div>' for k, (a, b) in enumerate(nt))
        return f'''<div class="phone m" style="top:{top}px;background:linear-gradient(180deg,#2a2550,#12131d)"><div class="notch"></div>
<div style="text-align:center;margin-top:110px;font-size:120px;font-weight:300;letter-spacing:-.04em">9:41</div>{rows}</div>'''
    if kind == 'grid':
        cols = ['#EBBD4F', '#5B4BFF', '#E0447A', '#13B5A6', '#2F7BFF', '#F08A3C']
        tiles = ''.join(f'<div class="tile g{k}" style="left:{26 + (k % 3) * 184}px;top:{250 + (k // 3) * 184}px;background:linear-gradient(140deg,{cols[(k + i) % 6]},{cols[(k + i + 2) % 6]})">{"<svg viewBox=\'0 0 24 24\' width=\'60\' height=\'60\' style=\'margin:58px\'><path d=\'M8 5v14l11-7z\' fill=\'#fff\'/></svg>" if k % 4 == 0 else ""}</div>' for k in range(9))
        return f'''<div class="phone m" style="top:{top}px"><div class="notch"></div>
<div style="display:flex;align-items:center;gap:24px;padding:90px 30px 0"><div style="width:110px;height:110px;border-radius:50%;border:5px solid #EBBD4F;background:#262838"></div>
<div><b style="font-size:30px">yourbusiness</b><div style="display:flex;gap:26px;font-size:22px;opacity:.7;margin-top:8px"><span>Posts</span><span>Followers</span><span>Following</span></div></div></div>{tiles}
<div class="heart" style="position:absolute;left:50%;top:420px;margin-left:-90px;width:180px;height:180px"><svg viewBox="0 0 24 24" width="180" height="180"><path d="M12 21s-7.5-4.6-9.5-9.2C1 8 3.5 4.5 7 4.5c2 0 3.6 1.2 5 3 1.4-1.8 3-3 5-3 3.5 0 6 3.5 4.5 7.3C19.5 16.4 12 21 12 21z" fill="#E0447A"/></svg></div></div>'''
    # checklist
    rows = ''.join(f'<div class="row r{k}"><div class="ck">{CHECK}</div><span>{E(p)}</span></div>' for k, p in enumerate(ph))
    return f'''<div class="glass m" style="left:90px;right:90px;top:{top + 60}px;height:720px;padding:56px 54px">
<div style="font-size:26px;letter-spacing:.18em;text-transform:uppercase;opacity:.6;font-weight:700">Checklist</div>
<div class="H" style="font-size:60px;margin:16px 0 50px">{E(title)}</div>{rows}</div>'''


def page(car):
    segs, times, dur = words_timed(car)
    day = car['day']; ga, gb = GLOWS[day % 4]; bg = BGS[day % 4]
    em = {pl(x).lower().strip('.,?!') for x in re.findall(r'<em>(.*?)</em>', car['h'] + car['sh'] + car['ch'])}
    em = {w for x in em for w in x.split()}
    # scene 0: hook headline (cover frame: fully readable)
    s0 = f'''<div class="sc" id="c0"><div style="position:absolute;left:90px;right:90px;top:560px">
<div class="pill"><span class="dot"></span>Brandeeze Daily · {E(car["ind"])}</div>
<h1 class="H hk" style="font-size:{150 if len(pl(car["h"])) < 28 else 128}px;margin-top:50px">{kw(align(pl(car["h"]), segs[0]), em=em)}</h1>
<div id="swoosh" style="margin-top:44px;height:14px;width:0;border-radius:14px;background:linear-gradient(90deg,{ga},{gb})"></div></div></div>'''
    s1 = f'''<div class="sc" id="c1"><div style="position:absolute;left:90px;right:90px;top:520px">
<div style="font-size:200px;line-height:.6;color:{ga};font-family:Georgia,serif" id="q">“</div>
<h1 class="H" style="font-size:{122 if len(pl(car["sh"])) < 34 else 100}px;margin-top:20px">{kw(align(pl(car["sh"]), segs[1]), em=em)}</h1></div></div>'''
    moves = 'signs' if 'signs' in car['vo'] else 'moves'
    s2 = f'''<div class="sc" id="c2">
<svg id="ring" style="position:absolute;left:50%;top:420px;margin-left:-330px" width="660" height="660" viewBox="0 0 660 660"><circle cx="330" cy="330" r="300" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="22"/>
<circle id="ringp" cx="330" cy="330" r="300" fill="none" stroke="{ga}" stroke-width="22" stroke-linecap="round" stroke-dasharray="1885" stroke-dashoffset="1885" transform="rotate(-90 330 330)"/></svg>
<div id="cnt" class="H" style="position:absolute;left:0;right:0;top:470px;text-align:center;font-size:520px;line-height:1;color:#F4F4F6">1</div>
<h1 class="H" style="position:absolute;left:90px;right:90px;top:1170px;text-align:center;font-size:104px">{kw(align(f"Four {moves} that work.", segs[2][2:] if len(segs[2]) > 3 else segs[2]), em={'work', 'four'})}</h1></div>'''
    tips = ''; prev = []
    for i, tip in enumerate(car['tips']):
        k = pick(tip, day, i, prev[-1:]); prev.append(k)
        spoken = segs[3 + i][1:] if len(segs[3 + i]) > 1 else segs[3 + i]
        tips += f'''<div class="sc tip" id="t{i}" data-kind="{k}">
<div class="pill" style="position:absolute;left:90px;top:260px"><span class="dot"></span>{moves[:-1].title()} 0{i + 1} / 04</div>
{mock(k, tip, car, i)}
<h1 class="H" style="position:absolute;left:90px;right:90px;top:{1360 if k in ('chat', 'notif', 'grid') else 1330}px;font-size:{96 if len(tip[0]) < 24 else 80}px">{kw(align(tip[0], spoken))}</h1></div>'''
    cta_t = segs[7]
    s7 = f'''<div class="sc" id="c7">
<img src="file://{R}/wordmark-on-dark.svg" id="big" style="position:absolute;left:50%;top:250px;width:520px;margin-left:-260px">
<h1 class="H" style="position:absolute;left:90px;right:90px;top:400px;text-align:center;font-size:92px">{kw(align("Want it done for you?", cta_t))}</h1>
<div class="phone" style="top:640px;height:640px;width:640px;margin-left:-320px"><div class="notch"></div>
<div style="height:140px;background:#1b1d2b;display:flex;align-items:flex-end;padding:0 30px 20px;gap:18px"><div style="width:62px;height:62px;border-radius:50%;background:#EBBD4F;display:flex;align-items:center;justify-content:center;color:#14152a;font-weight:900;font-size:34px">B</div><div><b style="font-size:30px">Brandeeze</b><div style="font-size:22px;opacity:.6">Replies fast</div></div></div>
<div class="bub me c1" style="top:190px;font-weight:800;font-size:40px">{E(car["kw"])}</div>
<div class="bub them c2" style="top:320px">Hi! Let’s get started. What’s your business?</div>
<div style="position:absolute;left:24px;right:24px;bottom:24px;height:84px;border-radius:42px;background:#262838;display:flex;align-items:center;padding:0 30px;font-size:30px"><span id="typ" data-s="{E(car["kw"])}"></span><span id="caret" style="width:3px;height:36px;background:#EBBD4F;margin-left:4px"></span></div></div>
<div style="position:absolute;left:0;right:0;top:1340px;text-align:center"><span id="btn" style="display:inline-block;background:#EBBD4F;color:#14152a;font-weight:900;font-size:46px;padding:28px 56px;border-radius:999px">DM “{E(car["kw"])}”</span></div>
<div style="position:absolute;left:0;right:0;top:1490px;text-align:center;font-size:44px;font-weight:700">brandeeze.com</div></div>'''
    rnd = __import__('random').Random(day)
    pts = ''.join(f'<i class="pt" data-x="{rnd.random()*1080:.0f}" data-y="{rnd.random()*1920:.0f}" data-s="{rnd.random()*0.6+0.2:.2f}" style="opacity:{rnd.random()*0.5+0.15:.2f}"></i>' for _ in range(26))
    bgw = f'''<div id="bgw"><div class="orb" id="o1" style="background:radial-gradient(circle,{ga}55 0%,transparent 62%)"></div>
<div class="orb" id="o2" style="background:radial-gradient(circle,{gb}66 0%,transparent 62%)"></div><div id="grid"></div>{pts}</div>'''
    chrome = f'''<img id="logo" src="file://{R}/wordmark-on-dark.svg"><div id="ind">{E(car["ind"])}</div>
<div id="prog">{"".join("<i><b></b></i>" for _ in range(4))}</div><div class="flash" id="fl"></div>'''
    starts = [0] + times
    total = dur + 2.4
    js = f"""
const ST={json.dumps(starts)},END={total:.3f};
const sc=['c0','c1','c2','t0','t1','t2','t3','c7'].map(i=>document.getElementById(i));
const cl=x=>Math.min(1,Math.max(0,x)),ease=x=>1-Math.pow(1-cl(x),3),back=x=>{{x=cl(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
const pts=[...document.querySelectorAll('.pt')];
function kar(root,t){{let last=null;root.querySelectorAll('.kw').forEach(w=>{{const on=t>=+w.dataset.t-0.05;w.classList.toggle('on',on);w.classList.remove('now');if(on)last=w;
  const p=ease((t-(+w.dataset.t)+0.1)/0.22);if(!root.classList.contains('hk')){{w.style.transform=`translateY(${{(1-p)*26}}px) scale(${{1+0.08*(1-p)*(on?1:0)}})`;}}}});
  if(last&&root.classList.contains('hk')&&t<ST[1]-0.1)last.classList.add('now');}}
function type(el,t,t0,sp){{const s=el.dataset.s;el.textContent=s.slice(0,Math.max(0,Math.min(s.length,Math.floor((t-t0)/sp))));}}
function render(t){{
  let k=0;for(let i=0;i<ST.length;i++)if(t>=ST[i])k=i;
  const lt=t-ST[k];
  sc.forEach((s,i)=>{{s.style.display=(i==k||(i==k-1&&lt<0.4))?'block':'none';}});
  const cur=sc[k],e=ease(lt/0.4);
  if(k>0){{cur.style.opacity=e;cur.style.transform=`scale(${{0.86+0.14*e}})`;const p=sc[k-1];p.style.opacity=1-e;p.style.transform=`scale(${{1+0.25*e}})`;p.style.filter=`blur(${{e*8}}px)`;}}
  else{{cur.style.opacity=1;cur.style.transform=`scale(${{1+0.02*t}})`;}}
  cur.style.filter='none';
  document.getElementById('fl').style.opacity=k>0?Math.max(0,0.35-lt*1.4):0;
  // background
  document.getElementById('o1').style.transform=`translate(${{-300+Math.sin(t*0.35)*260}}px,${{-250+Math.cos(t*0.27)*220}}px)`;
  document.getElementById('o2').style.transform=`translate(${{150+Math.cos(t*0.31)*240}}px,${{900+Math.sin(t*0.22)*260}}px)`;
  document.getElementById('grid').style.backgroundPosition=`0 ${{(t*90)%120}}px`;
  pts.forEach(p=>{{const s=+p.dataset.s;p.style.transform=`translate(${{+p.dataset.x+Math.sin(t*s+s*9)*30}}px,${{((+p.dataset.y-t*60*s)%1920+1920)%1920}}px)`;}});
  const pr=document.getElementById('prog');pr.style.display=(k>=3&&k<=6)?'flex':'none';
  pr.querySelectorAll('b').forEach((b,i)=>{{b.style.width=(cl((t-ST[3+i])/(ST[4+i]-ST[3+i]))*100)+'%';}});
  document.getElementById('logo').style.display=k==7?'none':'block';document.getElementById('ind').style.display=k==7?'none':'block';
  kar(cur,t);
  if(k==0){{document.getElementById('swoosh').style.width=(ease((t-0.4)/0.9)*560)+'px';}}
  if(k==1){{const q=document.getElementById('q');q.style.transform=`scale(${{back(lt/0.5)}})`;}}
  if(k==2){{const d=ST[3]-ST[2];const p=cl(lt/(d*0.85));document.getElementById('ringp').style.strokeDashoffset=1885*(1-ease(p));
    document.getElementById('cnt').textContent=Math.max(1,Math.min(4,1+Math.floor(p*4)));document.getElementById('cnt').style.transform=`scale(${{0.9+0.1*back((p*4)%1*2)}})`;}}
  if(k>=3&&k<=6){{
    const m=cur.querySelector('.m');const kind=cur.dataset.kind;const mp=back(lt/0.6);
    m.style.transform=(m.classList.contains('phone')?'':'')+`translateY(${{(1-ease(lt/0.6))*260}}px) scale(${{0.9+0.1*mp}}) rotate(${{(1-ease(lt/0.7))*-4}}deg)`;m.style.opacity=ease(lt/0.4);
    const D=ST[k+1]-ST[k];const q=x=>cl((lt-x*D)/0.35);
    if(kind=='chat'){{const a=['.a1','.a2','.a3','.a4','.a5'].map(s=>m.querySelector(s));
      a[0].style.opacity=q(0.08);a[0].style.transform=`translateY(${{(1-ease(q(0.08)))*40}}px)`;
      a[1].style.opacity=(lt>0.3*D&&lt<0.5*D)?1:0;m.querySelector('.ty').style.opacity=0.4+0.6*Math.abs(Math.sin(lt*8));
      [2,3,4].forEach((j,n)=>{{const v=q(0.5+n*0.15);a[j].style.opacity=v;a[j].style.transform=`translateY(${{(1-ease(v))*40}}px) scale(${{0.9+0.1*ease(v)}})`;}});}}
    if(kind=='browser'){{type(m.querySelector('.url'),lt,0.25,0.045);m.querySelector('.ld').style.width=(ease((lt-0.9)/0.8)*100)+'%';
      ['.b1','.b2','.b3','.b4','.b5'].forEach((s,n)=>{{const v=q(0.3+n*0.09);const el=m.querySelector(s);el.style.opacity=v;el.style.transform=`translateY(${{(1-ease(v))*30}}px)`;}});
      const bd=m.querySelector('.badge');bd.style.transform=`scale(${{Math.max(0,back((lt-0.8*D)/0.35))}})`;}}
    if(kind=='dash'){{m.querySelector('.ln').style.strokeDashoffset=1000*(1-ease((lt-0.3)/(D*0.6)));
      m.querySelectorAll('.bar2').forEach((b,n)=>{{b.style.height=(+b.dataset.h*ease((lt-0.35-n*0.18)/0.6))+'px';}});
      m.querySelector('.badge').style.transform=`scale(${{Math.max(0,back((lt-0.75*D)/0.4))}})`;}}
    if(kind=='notif'){{[0,1,2].forEach(n=>{{const v=q(0.15+n*0.22);const el=m.querySelector('.n'+n);el.style.opacity=v;el.style.transform=`translateY(${{(1-ease(v))*-120}}px) scale(${{0.92+0.08*ease(v)}})`;}});}}
    if(kind=='grid'){{for(let n=0;n<9;n++){{const v=cl((lt-0.2-n*0.08)/0.3);const el=m.querySelector('.g'+n);el.style.transform=`scale(${{back(v)}})`;el.style.opacity=v;}}
      const h=m.querySelector('.heart');const hv=cl((lt-0.6*D)/0.25);h.style.transform=`scale(${{hv<1?back(hv)*1.1:Math.max(0,1.1-(lt-0.6*D-0.25)*2)}})`;h.style.opacity=hv<1?hv:Math.max(0,1-(lt-0.6*D-0.25)*2);}}
    if(kind=='checklist'){{m.querySelectorAll('.row').forEach((r,n)=>{{const v=q(0.15+n*0.22);r.style.opacity=0.25+0.75*v;r.querySelector('.ckp').style.strokeDashoffset=24*(1-ease(cl((lt-(0.15+n*0.22)*D-0.15)/0.3)));
      r.querySelector('.ck').style.background=v>=1?'rgba(235,189,79,.18)':'transparent';}});}}
  }}
  if(k==7){{const b=document.getElementById('big');b.style.opacity=ease(lt/0.5);
    type(document.getElementById('typ'),lt,0.9,0.12);const s=document.getElementById('typ').dataset.s;const sent=0.9+s.length*0.12+0.35;
    if(lt>sent)document.getElementById('typ').textContent='';document.getElementById('caret').style.opacity=Math.sin(lt*9)>0?1:0;
    const c1=cur.querySelector('.c1');const v1=cl((lt-sent)/0.3);c1.style.opacity=v1;c1.style.transform=`translateY(${{(1-ease(v1))*60}}px) scale(${{0.8+0.2*back(v1)}})`;
    const c2=cur.querySelector('.c2');const v2=cl((lt-sent-0.9)/0.3);c2.style.opacity=v2;c2.style.transform=`translateY(${{(1-ease(v2))*40}}px)`;
    document.getElementById('btn').style.transform=`scale(${{Math.max(0,back((lt-0.5)/0.5))*(1+0.035*Math.sin(lt*5))}})`;}}
}}
render(0);"""
    doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="--bg:{bg}">{bgw}{s0}{s1}{s2}{tips}{s7}{chrome}<script>{js}</script></body></html>'
    return doc, total, times, prev


if __name__ == '__main__':
    only = sys.argv[1:]
    os.makedirs(f'{V}/html2', exist_ok=True)
    meta = {}
    try: meta = json.load(open(f'{V}/meta2.json'))
    except Exception: pass
    for car in D:
        if only and car['slug'] not in only: continue
        h, total, times, kinds = page(car)
        open(f'{V}/html2/{car["slug"]}.html', 'w').write(h)
        meta[car['slug']] = {'total': total, 'times': times, 'day': car['day']}
        print(car['slug'], round(total, 1), kinds)
    json.dump(meta, open(f'{V}/meta2.json', 'w'), indent=1)
