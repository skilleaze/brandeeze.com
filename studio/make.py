"""Make a dialogue reel: free Kokoro voices -> timed audio -> motion-graphics HTML -> MP4.
usage: python3 make.py <slug> [...]   (slugs from scripts.py)"""
import html, json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vgen2 import CSS as CSS2, mock
from vgen import FACES
from scripts import SCRIPTS
E = html.escape
ST = os.path.dirname(os.path.abspath(__file__))
TTS = os.environ.get('KOKORO_DIR', os.path.join(ST, '.tts'))
LOGO = os.path.join(os.path.dirname(ST), 'assets', 'wordmark-on-dark.svg')
FPS = 25; SR = 24000
VOICE = {'O': ('am_michael', 1.02), 'B': ('af_heart', 1.06)}
NAME = {'O': 'Business owner', 'B': 'Brandeeze'}
GLOWS = [('#EBBD4F', '#5B4BFF'), ('#EBBD4F', '#13B5A6'), ('#EBBD4F', '#E0447A'), ('#EBBD4F', '#2F7BFF')]
_k = None


def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        os.makedirs(TTS, exist_ok=True)
        for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            if not os.path.exists(f'{TTS}/{f}'):
                subprocess.run(['curl', '-sSL', '-o', f'{TTS}/{f}', f'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}'], check=True)
        _k = Kokoro(f'{TTS}/kokoro-v1.0.onnx', f'{TTS}/voices-v1.0.bin')
    return _k


def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    return a[max(0, idx[0] - 600): idx[-1] + 1200] if len(idx) else a


def say(sc):
    """Synthesize every line; return audio and line timings."""
    out = []; t = 0.35; parts = [np.zeros(int(SR * 0.35), dtype=np.float32)]
    for i, ln in enumerate(sc['lines']):
        who, text = ln[0], ln[1]
        v, sp = VOICE[who]
        a, sr = kokoro().create(text, voice=v, speed=sp, lang='en-us'); assert sr == SR
        a = trim(a.astype(np.float32))
        d = len(a) / SR
        out.append({'who': who, 'text': text, 'card': ln[2] if len(ln) > 2 else None, 't0': round(t, 3), 't1': round(t + d, 3)})
        nxt = sc['lines'][i + 1][0] if i + 1 < len(sc['lines']) else None
        gap = 0.32 if nxt and nxt != who else 0.22
        parts += [a, np.zeros(int(SR * gap), dtype=np.float32)]
        t += d + gap
    audio = np.concatenate(parts)
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.9
    return audio, out


def words(ln):
    ws = ln['text'].split(); let = [max(2, len(re.sub(r'[^A-Za-z0-9]', '', w))) for w in ws]
    L = sum(let); d = ln['t1'] - ln['t0']; acc = 0; out = []
    for w, l in zip(ws, let):
        out.append((w, round(ln['t0'] + d * acc / L * 0.97, 3))); acc += l
    return out


EXTRA = """
#stage{position:absolute;left:0;right:0;top:640px;height:560px}
.av{position:absolute;top:120px;width:300px;height:300px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:110px;letter-spacing:-.04em}
.avO{left:150px;background:linear-gradient(150deg,#3b3f5c,#262838);color:#F4F4F6;border:6px solid rgba(255,255,255,.25)}
.avB{right:150px;background:linear-gradient(150deg,#F3CF73,#EBBD4F);color:#14152a}
.ring{position:absolute;inset:-26px;border-radius:50%;border:5px solid #EBBD4F;opacity:0}
.lab{position:absolute;top:440px;width:300px;text-align:center;font-size:28px;font-weight:700;letter-spacing:.06em;opacity:.8}
.wave{position:absolute;left:0;right:0;top:20px;height:80px;display:flex;justify-content:center;gap:9px;align-items:center}
.wave i{width:12px;border-radius:6px;background:#EBBD4F;height:10px}
#who{position:absolute;left:90px;top:1275px;display:flex;align-items:center;gap:16px;font-size:30px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
#who span{width:20px;height:20px;border-radius:50%}
.ln{position:absolute;left:90px;right:90px;top:1335px;font-size:68px;font-weight:800;line-height:1.08;letter-spacing:-.03em;display:none}
.ln .kw{opacity:.3}.ln .kw.on{opacity:1}
#hook{position:absolute;left:90px;right:90px;top:290px}
.cardz{position:absolute;left:0;right:0;top:40px;height:1400px;transform:scale(.9);transform-origin:50% 0;display:none}
#cta{position:absolute;inset:0;display:none}
"""


def page(sc, lines, env, total, day):
    ga, gb = GLOWS[day % 4]
    lns = ''.join(f'<div class="ln" id="l{i}">{" ".join(f"<span class=kw data-t={t}>{E(w)}</span>" for w, t in words(l))}</div>' for i, l in enumerate(lines))
    cards = ''
    for i, l in enumerate(lines):
        if l['card']:
            k, title, det = l['card']
            cards += f'<div class="cardz" id="c{i}" data-kind="{k}">{mock(k, (title, det), {"ind": ""}, i)}</div>'
    kw = sc['kw']
    gift = 'Free 20-minute call' if kw == 'FREE' else 'Free PDF in your DMs'
    cta = f'''<div id="cta"><div style="position:absolute;left:90px;right:90px;top:330px;text-align:center">
<div class="pill" style="margin:0 auto"><span class="dot"></span>{E(gift)}</div>
<div class="H" style="font-size:120px;margin-top:40px">Comment</div>
<div id="kwp" style="display:inline-block;margin-top:24px;background:#EBBD4F;color:#14152a;font-weight:900;font-size:120px;letter-spacing:-.03em;padding:18px 56px;border-radius:40px">{E(kw)}</div>
<div style="margin-top:60px;height:110px;border-radius:55px;background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);display:flex;align-items:center;padding:0 40px;font-size:40px;text-align:left">
<div style="width:62px;height:62px;border-radius:50%;background:#3b3f5c;margin-right:24px;flex:none"></div><span id="typ" data-s="{E(kw)}"></span><span id="caret" style="width:4px;height:46px;background:#EBBD4F;margin-left:6px"></span>
<span id="post" style="margin-left:auto;color:#EBBD4F;font-weight:800">Post</span></div>
<div id="dm" style="margin-top:40px;font-size:36px;opacity:0">✓ Sent to your DMs</div><div style="margin-top:120px;font-size:34px;opacity:.75">More free guides: <b style="color:#EBBD4F">brandeeze.com/resources</b></div></div></div>'''
    js = f"""
const L={json.dumps([{'t0': l['t0'], 't1': l['t1'], 'who': l['who'], 'card': bool(l['card'])} for l in lines])},ENV={json.dumps(env)},END={total:.2f};
const cl=x=>Math.min(1,Math.max(0,x)),ease=x=>1-Math.pow(1-cl(x),3),back=x=>{{x=cl(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
const pts=[...document.querySelectorAll('.pt')];const waves=[...document.querySelectorAll('.wave i')];
function type(el,t,t0,sp){{const s=el.dataset.s;el.textContent=s.slice(0,Math.max(0,Math.min(s.length,Math.floor((t-t0)/sp))));}}
function anim(m,kind,lt,D){{
  const q=x=>cl((lt-x*D)/0.35);
  if(kind=='chat'){{const a=['.a1','.a2','.a3','.a4','.a5'].map(s=>m.querySelector(s));
    a[0].style.opacity=q(0.02);a[1].style.opacity=(lt>0.15*D&&lt<0.3*D)?1:0;
    [2,3,4].forEach((j,n)=>{{const v=q(0.3+n*0.18);a[j].style.opacity=v;a[j].style.transform=`translateY(${{(1-ease(v))*40}}px)`;}});}}
  if(kind=='browser'){{type(m.querySelector('.url'),lt,0.1,0.03);m.querySelector('.ld').style.width=(ease((lt-0.6)/0.7)*100)+'%';
    ['.b1','.b2','.b3','.b4','.b5'].forEach((s,n)=>{{const v=q(0.15+n*0.08);const el=m.querySelector(s);el.style.opacity=v;el.style.transform=`translateY(${{(1-ease(v))*30}}px)`;}});
    m.querySelector('.badge').style.transform=`scale(${{Math.max(0,back((lt-0.7*D)/0.35))}})`;}}
  if(kind=='dash'){{m.querySelector('.ln').style.strokeDashoffset=1000*(1-ease((lt-0.2)/(D*0.6)));
    m.querySelectorAll('.bar2').forEach((b,n)=>{{b.style.height=(+b.dataset.h*ease((lt-0.25-n*0.15)/0.5))+'px';}});
    m.querySelector('.badge').style.transform=`scale(${{Math.max(0,back((lt-0.7*D)/0.4))}})`;}}
  if(kind=='notif'){{[0,1,2].forEach(n=>{{const v=q(0.08+n*0.22);const el=m.querySelector('.n'+n);el.style.opacity=v;el.style.transform=`translateY(${{(1-ease(v))*-120}}px)`;}});}}
  if(kind=='grid'){{for(let n=0;n<9;n++){{const v=cl((lt-0.1-n*0.07)/0.3);const el=m.querySelector('.g'+n);el.style.transform=`scale(${{back(v)}})`;el.style.opacity=v;}}
    const h=m.querySelector('.heart');const hv=cl((lt-0.55*D)/0.25);h.style.opacity=hv<1?hv:Math.max(0,1-(lt-0.55*D-0.25)*2);h.style.transform=`scale(${{back(hv)}})`;}}
  if(kind=='checklist'){{m.querySelectorAll('.row').forEach((r,n)=>{{const v=q(0.08+n*0.25);r.style.opacity=0.25+0.75*v;r.querySelector('.ckp').style.strokeDashoffset=24*(1-ease(cl((lt-(0.08+n*0.25)*D-0.15)/0.3)));}});}}
}}
function render(t){{
  document.getElementById('o1').style.transform=`translate(${{-300+Math.sin(t*0.35)*260}}px,${{-250+Math.cos(t*0.27)*220}}px)`;
  document.getElementById('o2').style.transform=`translate(${{150+Math.cos(t*0.31)*240}}px,${{900+Math.sin(t*0.22)*260}}px)`;
  document.getElementById('grid').style.backgroundPosition=`0 ${{(t*90)%120}}px`;
  pts.forEach(p=>{{const s=+p.dataset.s;p.style.transform=`translate(${{+p.dataset.x+Math.sin(t*s+s*9)*30}}px,${{((+p.dataset.y-t*60*s)%1920+1920)%1920}}px)`;}});
  let k=0;for(let i=0;i<L.length;i++)if(t>=L[i].t0-0.15)k=i;
  const last=L.length-1, ctaOn=t>=L[last].t0-0.15;
  const amp=ENV[Math.min(ENV.length-1,Math.max(0,Math.round(t*{FPS})))]||0;
  // hook title: first two lines
  const hk=document.getElementById('hook');hk.style.opacity=k<2&&!ctaOn?1:Math.max(0,1-(t-L[Math.min(2,last)].t0+0.15)*3);
  hk.style.transform=`translateY(${{(1-ease(t/0.5))*30}}px)`;
  // card or stage
  let cardEl=null;document.querySelectorAll('.cardz').forEach(c=>c.style.display='none');
  if(L[k].card&&!ctaOn){{cardEl=document.getElementById('c'+k);cardEl.style.display='block';const lt=t-L[k].t0,D=L[k].t1-L[k].t0;
    const m=cardEl.querySelector('.m');m.style.opacity=ease((lt+0.15)/0.35);m.style.transform=`translateY(${{(1-ease((lt+0.15)/0.5))*200}}px) scale(${{0.92+0.08*back((lt+0.15)/0.5)}})`;anim(m,cardEl.dataset.kind,lt,D);}}
  const stage=document.getElementById('stage');stage.style.display=(cardEl||ctaOn)?'none':'block';
  stage.style.top=k<2?'780px':'640px';
  const speaking=t>=L[k].t0&&t<=L[k].t1+0.05;
  ['O','B'].forEach(w=>{{const a=document.getElementById('av'+w);const act=L[k].who==w;
    const s=act?1.08+(speaking?amp*0.25:0):0.82;a.style.transform=`scale(${{s}})`;a.style.opacity=act?1:0.45;
    a.querySelector('.ring').style.opacity=act&&speaking?0.25+amp*0.9:0;a.querySelector('.ring').style.transform=`scale(${{1+amp*0.18}})`;}});
  const wv=document.getElementById('wave');wv.style.left=L[k].who=='O'?'-240px':'240px';
  waves.forEach((w,i)=>{{const v=speaking?amp*(0.55+0.45*Math.sin(t*23+i*1.7)):0;w.style.height=(10+v*120)+'px';}});
  // speech text
  const who=document.getElementById('who');who.style.display=(ctaOn&&t>L[last].t1)||t<L[0].t0-0.15?'none':'flex';
  who.querySelector('b').textContent=L[k].who=='O'?'{NAME['O']}':'{NAME['B']}';who.querySelector('span').style.background=L[k].who=='O'?'#9aa0c0':'#EBBD4F';
  document.querySelectorAll('div.ln').forEach((el,i)=>{{el.style.display=i==k?'block':'none';}});
  const cur=document.getElementById('l'+k);const lt=t-L[k].t0;cur.style.opacity=ease((lt+0.15)/0.25);cur.style.transform=`translateY(${{(1-ease((lt+0.15)/0.3))*30}}px)`;
  cur.querySelectorAll('.kw').forEach(w=>w.classList.toggle('on',t>=+w.dataset.t-0.04));
  if(ctaOn){{const ct=document.getElementById('cta');ct.style.display='block';const lt=t-L[last].t0;ct.style.opacity=ease((lt+0.15)/0.4);
    document.getElementById('kwp').style.transform=`scale(${{Math.max(0,back((lt-0.2)/0.5))*(1+0.03*Math.sin(t*5))}})`;
    const kwt=L[last].t1-L[last].t0;type(document.getElementById('typ'),lt,kwt*0.45,0.12);document.getElementById('caret').style.opacity=Math.sin(t*9)>0?1:0;
    const sent=kwt*0.45+'{kw}'.length*0.12+0.4;document.getElementById('post').style.transform=`scale(${{lt>sent-0.2&&lt<sent?1.25:1}})`;
    if(lt>sent)document.getElementById('typ').textContent='';document.getElementById('dm').style.opacity=cl((lt-sent-0.2)/0.4);
    cur.style.display=t>L[last].t1+0.1?'none':'block';}}
  else document.getElementById('cta').style.display='none';
}}
render(0);"""
    rnd = __import__('random').Random(day)
    pts = ''.join(f'<i class="pt" data-x="{rnd.random()*1080:.0f}" data-y="{rnd.random()*1920:.0f}" data-s="{rnd.random()*0.6+0.2:.2f}" style="opacity:{rnd.random()*0.5+0.15:.2f}"></i>' for _ in range(26))
    bg = f'''<div id="bgw"><div class="orb" id="o1" style="background:radial-gradient(circle,{ga}55 0%,transparent 62%)"></div>
<div class="orb" id="o2" style="background:radial-gradient(circle,{gb}66 0%,transparent 62%)"></div><div id="grid"></div>{pts}</div>'''
    stage = f'''<div id="stage"><div class="wave" id="wave">{"<i></i>" * 14}</div>
<div class="av avO" id="avO"><div class="ring"></div>You</div><div class="lab" style="left:150px">{NAME['O']}</div>
<div class="av avB" id="avB"><div class="ring"></div>B</div><div class="lab" style="right:150px">{NAME['B']}</div></div>'''
    hook = f'''<div id="hook"><div class="pill"><span class="dot"></span>Brandeeze · Real talk</div>
<h1 class="H" style="font-size:{104 if len(sc['hook']) < 42 else 90}px;margin-top:36px">{E(sc['hook'])}</h1></div>'''
    chrome = f'<img id="logo" src="file://{LOGO}" style="position:absolute;left:90px;top:84px;height:40px;z-index:30">'
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS2}{EXTRA}</style></head><body style="--bg:#0B0C14">
{bg}{hook}{stage}{cards}<div id="who"><span></span><b></b></div>{lns}{cta}{chrome}<script>{js}</script></body></html>'''


def build(sc, day):
    d = f'{ST}/out'; os.makedirs(d, exist_ok=True)
    wav = f'{d}/{sc["slug"]}.wav'
    audio, lines = say(sc)
    sf.write(wav, audio, SR)
    total = len(audio) / SR + 1.6
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(audio[i:i + hop] ** 2))) for i in range(0, len(audio), hop)]
    mx = max(env) or 1; env = [round(min(1, e / mx * 1.4), 3) for e in env]
    h = page(sc, lines, env, total, day)
    hp = f'{d}/{sc["slug"]}.html'; open(hp, 'w').write(h)
    json.dump({'lines': lines, 'total': total}, open(f'{d}/{sc["slug"]}.json', 'w'), indent=1)
    return hp, wav, total


def render(slug, hp, wav, total, day, preview=False):
    from playwright.sync_api import sync_playwright
    d = f'{ST}/out'; silent = f'{d}/{slug}.silent.mp4'; out = f'{d}/{slug}.mp4'
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto(f'file://{hp}'); pg.wait_for_timeout(500)
        if preview:
            meta = json.load(open(f'{d}/{slug}.json'))
            ts = [0] + [(l['t0'] + l['t1']) / 2 for l in meta['lines']] + [total - 0.3]
            for i, t in enumerate(ts):
                pg.evaluate(f'render({t})'); pg.screenshot(path=f'{d}/{slug}-p{i:02d}.jpg', type='jpeg', quality=70)
            b.close(); return ts
        N = int(total * FPS)
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
        for i in range(N):
            pg.evaluate(f'render({i / FPS:.4f})'); ff.stdin.write(pg.screenshot(type='jpeg', quality=88))
        ff.stdin.close(); ff.wait(); b.close()
    bed = f'{ST}/music/bed{day % 3 + 1}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-stream_loop', '-1', '-i', bed, '-filter_complex',
        f'[1:a]apad=whole_dur={total:.2f},aresample=44100,aformat=channel_layouts=stereo,asplit=2[vo][vo2];'
        f'[2:a]atrim=0:{total:.2f},asetpts=N/SR/TB,volume=0.16,afade=t=out:st={total - 1.6:.2f}:d=1.6[bg];[bg][vo]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[duck];'
        f'[duck][vo2]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    os.remove(silent)
    return out


if __name__ == '__main__':
    prev = '--preview' in sys.argv
    for i, sc in enumerate(SCRIPTS):
        if sc['slug'] not in sys.argv: continue
        t0 = time.time(); hp, wav, total = build(sc, i)
        r = render(sc['slug'], hp, wav, total, i, preview=prev)
        print(sc['slug'], round(total, 1), 's', r if prev else '', round(time.time() - t0, 1), flush=True)
