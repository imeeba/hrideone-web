"""near.py site... : where does the pointer open a header menu? Scans a grid around the menu bar; reports points
that open a menu although they are outside every top-level menu item."""
import sys, os, hov, json
from playwright.sync_api import sync_playwright
OPEN = """()=>{const u=[...document.querySelectorAll('.hri-header .wp-block-navigation__container > li > ul, [data-elementor-type=header] nav ul.sub-menu')].filter(u=>{const c=getComputedStyle(u),r=u.getBoundingClientRect();return c.visibility!=='hidden'&&c.display!=='none'&&parseFloat(c.opacity)>0.05&&r.height>20&&r.width>20});return u.length?u[0].parentElement.querySelector('a').textContent.trim().slice(0,14):''}"""
ITEMS = """()=>[...document.querySelectorAll('.hri-header .wp-block-navigation__container > li, [data-elementor-type=header] nav.elementor-nav-menu--main > ul > li')].filter(e=>e.offsetParent).map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.right,r.bottom].map(Math.round)})"""
css = None
if os.environ.get('INJ'): css = open('/home/user/hrideone-web/wp-content/themes/hri-theme/assets/css/base.min.css').read()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in sys.argv[1:]:
        pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
        if css and site != 'live': pg.route('**/base.min.css*', lambda r: r.fulfill(body=css, content_type='text/css'))
        pg.goto(hov.BASE[site], wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        items = pg.evaluate(ITEMS); print(site, 'items', items[:7])
        bad = []
        for y in (4, 14, 90, 110, 140, 180, 240, 300):
            for x in range(300, 1300, 40):
                pg.mouse.move(700, 600); pg.wait_for_timeout(260)
                pg.mouse.move(x, y); pg.wait_for_timeout(330)
                o = pg.evaluate(OPEN)
                inside = any(a <= x <= c and b0 <= y <= d for a, b0, c, d in items)
                if o and not inside: bad.append((x, y, o))
        print(site, 'opens outside items:', len(bad), bad[:40])
        pg.close()
    b.close()
