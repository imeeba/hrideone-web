import sys, hov
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in ('live','loc'):
      for vw in (1440, 390):
        pg = b.new_page(viewport={'width':vw,'height':900}, user_agent=hov.UA)
        pg.goto(hov.BASE[site]+sys.argv[1], wait_until='load', timeout=120000); pg.wait_for_timeout(1500)
        pg.mouse.wheel(0, 2500); pg.wait_for_timeout(1500)
        print(site, vw, pg.evaluate("""(ids)=>ids.map(i=>{const e=document.getElementById(i);if(!e)return i+': none';const r=e.getBoundingClientRect(),c=getComputedStyle(e);return i+': '+[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height),c.opacity,c.display,c.position].join(' ')})""", sys.argv[2:]))
        if site=='loc' and vw==1440: pg.screenshot(path='hs/fab.png')
        pg.close()
    b.close()
