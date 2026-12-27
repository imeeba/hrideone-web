import sys, hov, json
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in sys.argv[1:]:
        pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
        pg.goto(hov.BASE[site], wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        el = pg.locator('.hri-header .wp-block-navigation__container > li > a').filter(has_text='In-House').first
        bb = el.bounding_box(); pg.mouse.move(bb['x']+20, bb['y']+bb['height']/2, steps=5); pg.wait_for_timeout(900)
        print(site, json.dumps(pg.evaluate("""()=>{const u=document.querySelector('.hri-header .hri-pane');if(!u)return 'no pane';const f=e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return [e.className.slice(0,60),Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height),c.position,c.display,c.minWidth,c.width,c.inset,c.backgroundImage.slice(0,40),c.overflow].join(' | ')};const n=u.querySelector('li.is-on > ul')||u.querySelector('li > ul');return {pane:f(u),on:document.querySelectorAll('.hri-pane li.is-on').length,nested:n?f(n):null,li:f(u.querySelector(':scope>li')),css:[...document.styleSheets].map(s=>(s.href||'inline').split('/').pop().slice(0,40)).join(', ').slice(0,700)}}"""), ensure_ascii=False, indent=0)[:2200])
        pg.close()
    b.close()
