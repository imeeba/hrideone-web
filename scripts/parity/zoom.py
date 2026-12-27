"""zoom.py name text... : crop each element holding the text (smallest match) at 3x on live and loc, stacked."""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
import hov
name = sys.argv[1]; texts = sys.argv[2:]
sites = ('live', 'loc')
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in sites:
        pg = b.new_page(viewport={'width': 1440, 'height': 900}, user_agent=hov.UA, device_scale_factor=3)
        pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' and 'admin-ajax' not in r.request.url else r.continue_())
        pg.goto(hov.BASE[site] + ('' if name == 'home' else name.replace('__', '/') + '/'), wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        pg.evaluate("(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,100))}})()"); pg.wait_for_timeout(500)
        for i, t in enumerate(texts):
            sel, _, nth = t.partition('@')
            ok = pg.evaluate("""([t,n])=>{const z=t.startsWith('css:')?[...document.querySelectorAll(t.slice(4))].filter(e=>e.offsetParent):[...document.querySelectorAll('main *, [data-elementor-type=wp-page] *, [data-elementor-type=wp-post] *, header *, footer *, [data-elementor-type=header] *,[data-elementor-type=footer] *')].filter(e=>e.offsetParent&&e.textContent.replace(/\\s+/g,' ').trim().replace(/[→←↓↑]/g,'').trim()===t&&![...e.children].some(c=>c.textContent.replace(/\\s+/g,' ').trim().replace(/[→←↓↑]/g,'').trim()===t));const e=z[n];if(!e)return false;document.querySelectorAll('[data-zz]').forEach(x=>x.removeAttribute('data-zz'));e.setAttribute('data-zz','1');e.scrollIntoView({block:'center'});return true}""", [sel, int(nth or 0)])
            if not ok: print(site, 'no', t); continue
            pg.wait_for_timeout(900)
            bb = pg.locator('[data-zz]').bounding_box()
            pg.mouse.move(3, 500); pg.wait_for_timeout(200)
            clip = {'x': max(0, bb['x'] - 12), 'y': max(0, bb['y'] - 12), 'width': min(bb['width'] + 24, 420), 'height': min(bb['height'] + 24, 120)}
            pg.screenshot(path=f'hs/z-{site}-{i}-a.png', clip=clip)
            pg.mouse.move(bb['x'] + min(bb['width'] / 2, 40), bb['y'] + bb['height'] / 2, steps=3); pg.wait_for_timeout(700)
            pg.screenshot(path=f'hs/z-{site}-{i}-b.png', clip=clip)
        pg.close()
    b.close()
rows = []
for i in range(len(texts)):
    try: ims = [Image.open(f'hs/z-{s}-{i}-{k}.png') for s in sites for k in 'ab']
    except OSError: continue
    w = max(x.width for x in ims); h = max(x.height for x in ims)
    row = Image.new('RGB', (w * 4 + 30, h), 'red')
    for j, x in enumerate(ims): row.paste(x, (j * (w + 10), 0))
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height + 10 for r in rows)
out = Image.new('RGB', (W, H), 'red'); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height + 10
if out.width > 2600: out = out.resize((2600, int(out.height * 2600 / out.width)))
out.save('hs/zoom.png'); print(out.size)
