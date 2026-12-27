import sys, hov, json
from playwright.sync_api import sync_playwright
JS = """(t)=>{const els=[...document.querySelectorAll('a')].filter(a=>a.textContent.replace(/\\s+/g,'').startsWith(t)&&a.offsetParent);return els.slice(0,2).map(a=>{const r=a.getBoundingClientRect(),c=getComputedStyle(a);const kids=[...a.querySelectorAll('*')].map(k=>{const q=k.getBoundingClientRect(),s=getComputedStyle(k);return k.tagName+'.'+(k.getAttribute('class')||'').slice(0,30)+' x'+(q.x-r.x).toFixed(1)+' w'+q.width.toFixed(1)+' ml'+s.marginLeft+' d='+s.display});return {w:r.width.toFixed(1),h:r.height.toFixed(1),pad:c.padding,gap:c.gap,disp:c.display,html:a.innerHTML.slice(0,160),kids}})}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in ('live','loc'):
        pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
        pg.goto(hov.BASE[site]+sys.argv[1], wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        for o in pg.evaluate(JS, sys.argv[2]): print(site, json.dumps(o, ensure_ascii=False)[:900])
        pg.close()
    b.close()
