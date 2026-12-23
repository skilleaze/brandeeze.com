import json, os, sys
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(f'{R}/djobs.json'))
only = sys.argv[1:]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    for n in J:
        if only and not any(n.startswith(o) for o in only): continue
        os.makedirs(os.path.dirname(f'{R}/dout/{n}.jpg'), exist_ok=True)
        pg.goto(f'file://{R}/dhtml/{n}.html'); pg.wait_for_timeout(200)
        ov = pg.evaluate("(()=>{const s=document.querySelector('.s');return s.scrollHeight-s.clientHeight})()")
        if ov > 0: print('OVERFLOW', n, ov)
        pg.screenshot(path=f'{R}/dout/{n}.jpg', type='jpeg', quality=92)
    b.close()
