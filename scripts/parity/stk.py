"""stk.py path [site...] : sticky/fixed bars after scrolling down and up (header + page menu), with rects."""
import sys, hov, json
from playwright.sync_api import sync_playwright
JS = """()=>{const out=[];for(const e of document.querySelectorAll('body *')){const c=getComputedStyle(e);if((c.position==='sticky'||c.position==='fixed')&&e.offsetWidth>300&&e.offsetHeight>20&&e.offsetHeight<200){const r=e.getBoundingClientRect();if(r.bottom>0&&r.top<300)out.push([e.tagName+'#'+e.id+'.'+(e.getAttribute('class')||'').slice(0,50),c.position,'top='+c.top,'y='+Math.round(r.y),'h='+Math.round(r.height),'z='+c.zIndex,'tf='+c.transform.slice(0,30),'op='+c.opacity].join(' '))}}return out}"""
path = sys.argv[1]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in sys.argv[2:]:
        for vw in (1440, 390):
            pg = b.new_page(viewport={'width':vw,'height':900}, user_agent=hov.UA)
            pg.goto(hov.BASE[site]+path, wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
            for step, dy in (('down', 400), ('down2', 400), ('down3', 400), ('down4', 400), ('up', -150)):
                for _ in range(4): pg.mouse.wheel(0, dy/1 if dy<0 else dy); pg.wait_for_timeout(250)
                pg.wait_for_timeout(700)
                print(site, vw, step, 'scrollY', pg.evaluate('scrollY'))
                for l in pg.evaluate(JS): print('    ', l)
                if step in ('down4','up'): pg.screenshot(path=f'hs/stk-{site}-{vw}-{step}.png', clip={'x':0,'y':0,'width':vw,'height':220})
            pg.close()
    b.close()
