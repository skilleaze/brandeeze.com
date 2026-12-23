"""Build one motion-graphics HTML page per day, timed to its voiceover. render(t) draws frame t."""
import glob, html, json, re, subprocess, sys
E = html.escape
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
R = HERE; V = HERE
F = glob.glob(ROOT + '/_ds/*/assets/fonts/')[0]
FACES = ''.join(f'@font-face{{font-family:Archivo;src:url(file://{F}archivo-latin-{w}-normal.woff2) format("woff2");font-weight:{w}}}' for w in (400, 500, 600, 700, 800, 900))
D = []
BIG = {'restaurants': 'TASTE', 'fashion': 'STYLE', 'video-first': 'VIDEO', 'institutes': 'LEARN', 'manufacturers': 'BUILD'}
pl = lambda s: re.sub('<[^>]+>', '', s)

THEME = {  # bg A, bg B, fg on A, fg on B, accent, head font, weight, transform, logoA, logoB
    'classic':   ('#1F2235', '#F4F2EE', '#F4F4F6', '#1F2235', '#EBBD4F', 'Archivo', 400, 'none', 'dark', 'light'),
    'behind':    ('#EBBD4F', '#1F2235', '#16182a', '#F4F4F6', '#1F2235', 'Anton', 400, 'uppercase', 'light', 'dark'),
    'editorial': ('#F4F2EE', '#1F2235', '#1F2235', '#F4F2EE', '#8a6410', 'Lora', 400, 'none', 'light', 'dark'),
    'bold':      ('#0E0F16', '#EBBD4F', '#F4F2EE', '#0E0F16', '#EBBD4F', 'Archivo', 900, 'uppercase', 'dark', 'light'),
    'fullbleed': ('#14162a', '#1F2235', '#ffffff', '#ffffff', '#EBBD4F', 'Archivo', 400, 'none', 'dark', 'dark'),
    'split':     ('#1F2235', '#F4F2EE', '#F4F4F6', '#1F2235', '#EBBD4F', 'Archivo', 500, 'none', 'dark', 'light'),
}


def silences(mp3):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp3, '-af', 'silencedetect=noise=-35dB:d=0.24', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout)
    return list(zip(st, en)), dur


def timing(car):
    mp3 = f'{V}/vo/{car["slug"]}.mp3'
    sil, dur = silences(mp3)
    vo = car['vo']
    # boundaries as character positions in the script
    marks = [vo.index(pl(car['sh'])[:12]), vo.index('Here are four'), vo.index('One:'), vo.index('Two:'), vo.index('Three:'), vo.index('Four:'), vo.index('Want it done')]
    # speech timeline: linear map chars -> time between first speech and last speech, then snap to silence midpoints
    # speech intervals
    sp = []; prev = 0.0
    for a, b in sil:
        if a > prev + 0.01: sp.append((prev, a))
        prev = b
    if dur > prev + 0.05: sp.append((prev, dur))
    sp = [c for c in sp if c[1] - c[0] > 0.08]
    S = sum(b - a for a, b in sp)
    def real(x):
        acc = 0.0
        for a, b in sp:
            if acc + (b - a) >= x: return a + (x - acc)
            acc += b - a
        return dur
    # weight characters: ignore punctuation-heavy bias by using letters only
    letters = lambda s: len(re.sub(r'[^A-Za-z0-9]', '', s))
    L = letters(vo)
    out = []
    for m in marks:
        est = real(S * letters(vo[:m]) / L)
        cands = [(a + b) / 2 for a, b in sil if a > 0.05 and b < dur - 0.05]
        best = min(cands, key=lambda c: abs(c - (est - 0.25))) if cands else est
        out.append(best if abs(best - est) < 1.2 else est)
    # preferred: piece/chunk counting
    pieces = [p for p in re.split(r'(?<=[.?:!])\s+', vo) if p.strip()]
    starts_pc = []; pos = 0
    for p in pieces:
        j = vo.index(p, pos); starts_pc.append(j); pos = j + len(p)
    nums_ok = lambda: all(sp[pieces.index(w)][1] - sp[pieces.index(w)][0] < 0.7 for w in ('One:', 'Two:', 'Three:', 'Four:'))
    if len(sp) >= len(pieces) - 1 and len(sp) >= 12 and nums_ok():
        out2 = []
        for m in marks:
            pi = max(k for k, st in enumerate(starts_pc) if st <= m)
            if pi < len(sp) and pi > 0:
                out2.append((sp[pi - 1][1] + sp[pi][0]) / 2)
        if len(out2) == len(marks): out = out2
    # DP alignment: groups of 1-3 pieces <-> groups of 1-3 speech chunks
    let = lambda p: max(3, len(re.sub(r'[^A-Za-z0-9]', '', p)))
    PL = [let(p) for p in pieces]
    rate = (S - 0.22 * len(pieces)) / sum(PL)
    n, m = len(pieces), len(sp)
    INF = 1e9
    best = [[INF] * (m + 1) for _ in range(n + 1)]; prv = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for a in range(n + 1):
        for b in range(m + 1):
            if best[a][b] >= INF: continue
            for da in (1, 2, 3):
                for db in (1, 2, 3):
                    if a + da > n or b + db > m: continue
                    exp = rate * sum(PL[a:a + da]) + 0.22 * da; got = sp[b + db - 1][1] - sp[b][0]
                    c = best[a][b] + abs(got - exp) + 0.35 * (da - 1) + 0.35 * (db - 1) + (0.6 if da > 1 and db > 1 else 0)
                    if c < best[a + da][b + db]: best[a + da][b + db] = c; prv[a + da][b + db] = (a, b)
    if best[n][m] < INF:
        pstart = {}; a, b = n, m
        while (a, b) != (0, 0):
            pa, pb = prv[a][b]; pstart[pa] = pb; a, b = pa, pb
        res = []
        for mk in marks:
            pi = max(k for k, st in enumerate(starts_pc) if st <= mk)
            if pi in pstart and pstart[pi] > 0:
                k = pstart[pi]; res.append((sp[k - 1][1] + sp[k][0]) / 2)
            else:
                # piece merged inside a chunk: interpolate within chunk
                k0 = max(k for k in pstart if k <= pi); c = pstart[k0]
                nxt = min([k for k in pstart if k > k0], default=n)
                cend = pstart.get(nxt, m) - 1
                frac = sum(PL[k0:pi]) / max(1, sum(PL[k0:nxt]))
                res.append(sp[c][0] + frac * (sp[cend][1] - sp[c][0]) - 0.1)
        out = res
    for i in range(1, len(out)):
        if out[i] <= out[i - 1] + 0.6: out[i] = out[i - 1] + 0.8
    return out, dur


CSS = FACES + """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000}
body{font-family:Archivo,sans-serif;-webkit-font-smoothing:antialiased}
.sc{position:absolute;inset:0;overflow:hidden;will-change:transform}
.ph{position:absolute;inset:0}.ph img{width:100%;height:100%;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,15,22,.55) 0%,rgba(14,15,22,.05) 28%,rgba(14,15,22,.6) 55%,rgba(14,15,22,.95) 100%)}
.logo{position:absolute;left:80px;top:120px;height:40px;z-index:20}
.tag{position:absolute;right:80px;top:126px;font-size:24px;letter-spacing:.2em;text-transform:uppercase;font-weight:600;z-index:20}
.H{font-family:var(--hf);font-weight:var(--hw);text-transform:var(--tt);letter-spacing:-.04em;line-height:1}
.w{display:inline-block;will-change:transform,opacity}
.k{font-size:30px;letter-spacing:.22em;text-transform:uppercase;font-weight:600}
.acc{color:var(--acc)}
em{font-style:normal;color:var(--acc)}
.edit em{font-family:Lora,serif;font-style:italic}
.btn{display:inline-block;font-size:44px;font-weight:700;padding:30px 54px;border-radius:999px;background:#EBBD4F;color:#1F2235}
.bar{position:absolute;left:80px;right:80px;top:200px;height:6px;display:flex;gap:10px;z-index:21}
.bar i{flex:1;background:rgba(127,127,127,.3);border-radius:6px;overflow:hidden;position:relative}
.bar i b{position:absolute;left:0;top:0;bottom:0;background:var(--acc2)}
.wipe{position:absolute;left:0;right:0;height:1920px;background:#EBBD4F;z-index:30}
.giant{position:absolute;left:0;right:0;text-align:center;font-family:Anton,Impact,sans-serif;line-height:.86;white-space:nowrap}
.num{font-size:460px;line-height:.8;letter-spacing:-.06em;position:absolute;left:60px;top:300px}
.ghostnum{-webkit-text-stroke:4px var(--acc);color:transparent}
"""


def accfor(bg, lay=''):
    if lay == 'fullbleed': return '#EBBD4F'
    return '#1F2235' if bg == '#EBBD4F' else ('#8a6410' if bg in ('#F4F2EE', '#ffffff') else '#EBBD4F')


def page(car):
    lay = car['lay']; T = THEME[lay]
    bgA, bgB, fgA, fgB, acc, hf, hw, tt, la, lb = T
    hf_css = {'Anton': 'Anton,Impact,sans-serif', 'Lora': 'Lora,Georgia,serif'}.get(hf, 'Archivo,sans-serif')
    logo = lambda kind: f'file://{R}/wordmark-on-{"dark" if kind == "dark" else "marigold"}.svg'
    times, dur = timing(car)
    total = dur + 2.2
    s = car['slug']; img = f'file://{R}/gen/jpg/{s}.jpg'
    edit = ' edit' if lay == 'editorial' else ''
    words = lambda txt, cls='': ' '.join(f'<span class="w {cls}">{w}</span>' for w in re.split(r'\s+', txt.strip()))
    def emwords(h):  # keep <em> around words
        out = []
        for part in re.split(r'(<em>.*?</em>)', h):
            if part.startswith('<em>'): out += [f'<span class="w"><em>{w}</em></span>' for w in pl(part).split()]
            else: out += [f'<span class="w">{w}</span>' for w in part.split()]
        return ' '.join(out)

    # Scene 1: hook
    if lay == 'behind':
        s1 = f'''<div class="sc" id="s1" style="background:{bgA};color:{fgA};--acc:{accfor(bgA, lay)}">
<div class="giant" id="giant" style="top:330px;font-size:470px;color:#1F2235">{BIG[s]}</div>
<img id="obj" src="file://{R}/gen/cut/{s}.png" style="position:absolute;left:50%;top:560px;width:900px;height:760px;object-fit:contain;transform:translateX(-50%);filter:drop-shadow(0 40px 50px rgba(0,0,0,.3))">
<div style="position:absolute;left:80px;right:80px;top:1390px"><p class="k" style="color:#1F2235">{E(car["ind"])}</p><h1 class="H" style="font-size:96px;margin-top:18px;line-height:.95">{emwords(car["h"])}</h1></div></div>'''
    elif lay == 'editorial':
        s1 = f'''<div class="sc{edit}" id="s1" style="background:{bgA};color:{fgA};--acc:{accfor(bgA, lay)}">
<div style="position:absolute;left:80px;right:80px;top:250px;border-top:3px solid #1F2235;border-bottom:1px solid #1F2235;padding:16px 0;display:flex;justify-content:space-between;font-size:24px;letter-spacing:.2em;font-weight:600;text-transform:uppercase"><span>The Brandeeze Edit</span><span>No. {car["day"] + 1:02d}</span></div>
<div id="arch" style="position:absolute;left:140px;right:140px;top:360px;height:900px;border-radius:400px 400px 30px 30px;overflow:hidden"><img id="kb" src="{img}" style="width:100%;height:100%;object-fit:cover"></div>
<h1 class="H" style="position:absolute;left:70px;right:70px;top:1320px;text-align:center;font-size:96px;letter-spacing:-.02em;line-height:1.05">{emwords(car["h"])}</h1></div>'''
    elif lay == 'bold':
        s1 = f'''<div class="sc" id="s1" style="background:{bgA};color:{fgA};--acc:{accfor(bgA, lay)}">
<div id="circ" style="position:absolute;right:-140px;top:300px;width:820px;height:820px;border-radius:50%;overflow:hidden;border:18px solid #EBBD4F"><img id="kb" src="{img}" style="width:100%;height:100%;object-fit:cover"></div>
<div style="position:absolute;left:80px;top:420px;background:#EBBD4F;color:#0E0F16;font-weight:800;font-size:34px;letter-spacing:.06em;text-transform:uppercase;padding:18px 30px;transform:rotate(-6deg)">{E(car["ind"])}</div>
<h1 class="H" style="position:absolute;left:80px;right:80px;top:1180px;font-size:118px;line-height:.9">{emwords(car["h"])}</h1></div>'''
    else:  # classic, fullbleed, split: photo hero
        s1 = f'''<div class="sc" id="s1" style="background:{bgA};color:#fff">
<div class="ph"><img id="kb" src="{img}"></div><div class="shade"></div>
{'<div style="position:absolute;left:0;top:0;bottom:0;width:26px;background:#EBBD4F"></div>' if lay == 'split' else ''}
<div style="position:absolute;left:80px;right:80px;top:1080px"><p class="k acc">{E(car["ind"])}</p><h1 class="H" style="font-size:112px;margin-top:22px">{emwords(car["h"])}</h1></div></div>'''

    # Scene 2: statement
    s2 = f'''<div class="sc{edit}" id="s2" style="background:{bgB};color:{fgB};--acc:{accfor(bgB, lay)}">
{'<div class="ph" style="filter:blur(20px) brightness(.45);transform:scale(1.1)"><img src="' + img + '"></div>' if lay == 'fullbleed' else ''}
<p class="k" style="position:absolute;left:80px;top:420px;color:{'#8a6410' if bgB in ('#F4F2EE', '#EBBD4F') and lay != 'behind' else '#EBBD4F'}">Why it matters</p>
<h1 class="H" style="position:absolute;left:80px;right:80px;top:560px;font-size:{120 if len(pl(car["sh"])) < 30 else 100}px;line-height:1">{emwords(car["sh"])}</h1>
<div id="rule" style="position:absolute;left:80px;top:1240px;height:10px;width:0;background:#EBBD4F;border-radius:10px"></div></div>'''

    # Scene 3: four moves
    s3 = f'''<div class="sc{edit}" id="s3" style="background:{bgA};color:{fgA};--acc:{accfor(bgA, lay)}">
<div class="giant H" id="four" style="top:420px;font-size:900px;color:{'#1F2235' if bgA == '#EBBD4F' else '#EBBD4F'};font-family:{hf_css}">4</div>
<h1 class="H" style="position:absolute;left:80px;right:80px;top:1300px;font-size:104px;text-align:center">{'signs' if 'signs' in car['vo'] else 'moves'} that <em>{'matter' if 'signs' in car['vo'] else 'work.'}</em></h1></div>'''

    # Scenes 4-7: tips
    tips = ''
    for i, (a, p) in enumerate(car['tips']):
        bg, fg = (bgB, fgB) if i % 2 == 0 else (bgA, fgA)
        photo = ''
        if i in (0, 2) and lay != 'behind':
            photo = f'<div style="position:absolute;left:80px;right:80px;top:1240px;height:420px;border-radius:36px;overflow:hidden"><img class="kb2" src="{img}" style="width:100%;height:100%;object-fit:cover;object-position:center {30 + i * 20}%"></div>'
        if not photo and lay != 'fullbleed':
            if lay == 'behind':
                photo = f'<img class="kb2c" src="file://{R}/gen/cut/{s}.png" style="position:absolute;right:-60px;bottom:250px;width:560px;height:480px;object-fit:contain;opacity:.95">'
            else:
                photo = f'<div class="circ2" style="position:absolute;right:-160px;top:1260px;width:640px;height:640px;border-radius:50%;overflow:hidden;border:12px solid #EBBD4F"><img class="kb2" src="{img}" style="width:100%;height:100%;object-fit:cover"></div>'
        bgextra = f'<div class="ph" style="filter:blur(20px) brightness(.45);transform:scale(1.1)"><img src="{img}"></div>' if lay == 'fullbleed' else ''
        tips += f'''<div class="sc{edit}" id="t{i}" style="background:{bg};color:{fg};--acc:{accfor(bg, lay)}">{bgextra}
<div class="num H ghostnum" style="font-family:{hf_css}">0{i + 1}</div>
<h1 class="H" style="position:absolute;left:80px;right:80px;top:760px;font-size:{108 if len(a) < 22 else 92}px;line-height:1">{words(E(a))}</h1>
<p class="pp" style="position:absolute;left:80px;right:120px;top:{1060 if len(a) < 22 else 1080}px;font-size:40px;line-height:1.4;opacity:.8">{E(p)}</p>{photo}</div>'''

    # Scene 8: CTA
    s8 = f'''<div class="sc" id="s8" style="background:#1F2235;color:#F4F4F6;--acc:#EBBD4F">
<img src="{logo('dark')}" id="biglogo" style="position:absolute;left:50%;top:430px;width:640px;transform:translateX(-50%)">
<h1 class="H" style="position:absolute;left:80px;right:80px;top:640px;font-size:104px;text-align:center;font-family:{hf_css if lay != 'behind' else 'Anton,Impact,sans-serif'};font-weight:{hw}">{emwords(car["ch"])}</h1>
<div id="btn" style="position:absolute;left:0;right:0;top:1120px;text-align:center"><span class="btn">DM “{E(car["kw"])}”</span></div>
<p style="position:absolute;left:0;right:0;top:1290px;text-align:center;font-size:44px;font-weight:600;letter-spacing:.02em">brandeeze.com</p>
<p style="position:absolute;left:100px;right:100px;top:1400px;text-align:center;font-size:30px;line-height:1.6;color:#A9ACBD">Branding · Websites · Video · SEO & ads · Social media · AI & automation</p></div>'''

    chrome = f'''<img class="logo" id="lg" src="{logo(la)}"><div class="tag" id="tg" style="color:{fgA};opacity:.75">{E(car["ind"])}</div>
<div class="bar" id="bar" style="--acc2:#EBBD4F">{''.join('<i><b></b></i>' for _ in range(4))}</div><div class="wipe" id="wipe"></div>'''

    js = f"""
const T={json.dumps(times)}, END={total:.3f}, LAY='{lay}';
const sc=['s1','s2','s3','t0','t1','t2','t3','s8'].map(i=>document.getElementById(i));
const starts=[0,...T];
const ease=x=>1-Math.pow(1-Math.min(1,Math.max(0,x)),3);
const back=x=>{{x=Math.min(1,Math.max(0,x));const c=1.70158;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
const darkBg={json.dumps([bgA, bgB, bgA, bgB, bgA, bgB, bgA, '#1F2235'])};
const lightLogo='{logo('light')}', darkLogo='{logo('dark')}';
function rev(el,t,stag,dur){{ // word reveal
  el.querySelectorAll('.w').forEach((w,i)=>{{const p=ease((t-i*stag)/dur);w.style.opacity=p;w.style.transform=`translateY(${{(1-p)*60}}px)`;}});
}}
function render(t){{
  let k=0; for(let i=0;i<starts.length;i++) if(t>=starts[i]) k=i;
  sc.forEach((s,i)=>{{s.style.display=(i==k||i==k-1)?'block':'none';s.style.zIndex=i==k?2:1;}});
  const lt=t-starts[k];
  const cur=sc[k]; const enter=ease(lt/0.45);
  if(k>0){{cur.style.transform=`translateX(${{(1-enter)*100}}%)`; const prev=sc[k-1]; prev.style.transform=`translateX(${{-enter*30}}%)`; if(enter>=1) prev.style.display='none';}}
  else cur.style.transform='none';
  // wipe accent
  const wp=document.getElementById('wipe'); if(k>0&&lt<0.45){{wp.style.display='block';wp.style.width='26px';wp.style.left=`${{(1-enter)*1080-26}}px`;}} else wp.style.display='none';
  // logo colour
  const bg=darkBg[k]; const light=['#F4F2EE','#EBBD4F','#ffffff'].includes(bg);
  document.getElementById('lg').src= light?lightLogo:darkLogo;
  const tg=document.getElementById('tg'); tg.style.color= light?'#1F2235':'#F4F4F6'; tg.style.display=k==7?'none':'block';
  document.getElementById('lg').style.display=k==7?'none':'block';
  // progress bar during tips
  const bar=document.getElementById('bar'); bar.style.display=(k>=3&&k<=6)?'flex':'none';
  bar.querySelectorAll('b').forEach((b,i)=>{{const st=starts[3+i],en=starts[4+i]; b.style.width=(Math.min(1,Math.max(0,(t-st)/(en-st)))*100)+'%'; b.style.background=light?'#1F2235':'#EBBD4F';}});
  // scene specifics
  if(k==0){{
    const kb=document.getElementById('kb'); if(kb) kb.style.transform=`scale(${{1.06+0.12*t/starts[1]}})`;
    rev(cur,t-0.25,0.09,0.5);
    const g=document.getElementById('giant'); if(g){{g.style.transform=`translateY(${{(1-ease(t/0.8))*-200}}px)`; g.style.opacity=ease(t/0.6);}}
    const o=document.getElementById('obj'); if(o){{o.style.transform=`translateX(-50%) scale(${{0.7+0.3*back(t/0.9)+0.03*t}})`;}}
    const c=document.getElementById('circ'); if(c){{c.style.transform=`scale(${{0.6+0.4*back(t/0.8)}})`;}}
    const a=document.getElementById('arch'); if(a){{a.style.clipPath=`inset(${{(1-ease(t/0.9))*100}}% 0 0 0)`;}}
  }}
  if(k==1){{ rev(cur,lt-0.3,0.07,0.45); document.getElementById('rule').style.width=(ease((lt-0.6)/0.6)*240)+'px'; }}
  if(k==2){{ const f=document.getElementById('four'); f.style.transform=`scale(${{0.4+0.6*back(lt/0.6)}}) rotate(${{(1-ease(lt/0.6))*-12}}deg)`; rev(cur,lt-0.3,0.08,0.4);}}
  if(k>=3&&k<=6){{
    const n=cur.querySelector('.num'); n.style.transform=`translateX(${{(1-ease((lt-0.15)/0.6))*-300}}px)`; n.style.opacity=ease((lt-0.15)/0.5);
    rev(cur.querySelector('h1'),lt-0.3,0.07,0.4);
    const p=cur.querySelector('.pp'); p.style.opacity=0.8*ease((lt-0.7)/0.5); p.style.transform=`translateY(${{(1-ease((lt-0.7)/0.5))*30}}px)`;
    const cc=cur.querySelector('.kb2c'); if(cc){{cc.style.transform=`translateX(${{(1-ease((lt-0.3)/0.7))*400}}px)`;}}
    const k2=cur.querySelector('.kb2'); if(k2&&k2.parentElement.classList.contains('circ2')){{k2.parentElement.style.transform=`scale(${{Math.max(0,back((lt-0.3)/0.7))}})`;k2.style.transform=`scale(${{1.1+0.05*lt}})`;}} else if(k2){{k2.style.transform=`scale(${{1.15-0.08*Math.min(1,lt/3)}})`; k2.parentElement.style.clipPath=`inset(0 ${{(1-ease((lt-0.4)/0.7))*100}}% 0 0 round 36px)`;}}
  }}
  if(k==7){{
    const l=document.getElementById('biglogo'); l.style.opacity=ease(lt/0.5); l.style.transform=`translateX(-50%) translateY(${{(1-ease(lt/0.5))*-40}}px)`;
    rev(cur.querySelector('h1'),lt-0.3,0.07,0.4);
    const b=document.getElementById('btn'); const bp=back((lt-1.0)/0.5); b.style.transform=`scale(${{Math.max(0,bp)*(1+0.04*Math.sin(lt*5))}})`;
  }}
}}
render(0);
"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="--acc:{acc};--hf:{hf_css};--hw:{hw};--tt:{tt}">{s1}{s2}{s3}{tips}{s8}{chrome}<script>{js}</script></body></html>', total, times


if __name__ == '__main__':
    only = sys.argv[1:]
    meta = {}
    import os; os.makedirs(f'{V}/html', exist_ok=True)
    for car in D:
        if only and car['slug'] not in only: continue
        if not os.path.exists(f'{V}/vo/{car["slug"]}.mp3'): continue
        h, total, times = page(car)
        open(f'{V}/html/{car["slug"]}.html', 'w').write(h)
        meta[car['slug']] = {'total': total, 'times': times, 'day': car['day'], 'lay': car['lay']}
        print(car['slug'], round(total, 1), [round(x, 1) for x in times])
    old = {}
    try: old = json.load(open(f'{V}/meta.json'))
    except Exception: pass
    old.update(meta); json.dump(old, open(f'{V}/meta.json', 'w'), indent=1)
