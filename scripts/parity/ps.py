import sys, hov, json
from playwright.sync_api import sync_playwright
JS = """(t)=>{const a=[...document.querySelectorAll('a')].filter(a=>a.textContent.replace(/\\s+/g,'')===t&&a.offsetParent)[0];const out=[];for(const e of [a,...a.querySelectorAll('*')])for(const p of ['::before','::after']){const c=getComputedStyle(e,p);if(c.content!=='none')out.push(e.tagName+'.'+(e.getAttribute('class')||'').slice(0,28)+p+' w'+c.width+' ml'+c.marginLeft+' mr'+c.marginRight+' disp='+c.display+' pos='+c.position+' gapOfHost='+getComputedStyle(e).gap+' hostdisp='+getComputedStyle(e).display)}return out}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in ('live','loc'):
        pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
        pg.goto(hov.BASE[site]+sys.argv[1], wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        for o in pg.evaluate(JS, sys.argv[2]): print(site, o)
        pg.close()
    b.close()
