import sys, hov, json
from playwright.sync_api import sync_playwright
JS = """()=>{const h=document.querySelector('[data-elementor-type=header], header.wp-block-template-part');let e=h,o=[];while(e&&e!==document.documentElement){const c=getComputedStyle(e),r=e.getBoundingClientRect();o.push([e.tagName+'.'+(e.getAttribute('class')||'').slice(0,60),c.position,'top='+c.top,'y='+Math.round(r.y),'h='+Math.round(r.height),'tf='+c.transform,'disp='+c.display,'vis='+c.visibility].join(' '));e=e.parentElement}return {chain:o.slice(0,3),body:document.body.className.split(' ').filter(c=>/hri|hide|scroll|course|page-id/.test(c)).join(' '),html:document.documentElement.className.slice(0,80)}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in sys.argv[2:]:
        pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
        pg.goto(hov.BASE[site]+sys.argv[1], wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        print(site, 'top', json.dumps(pg.evaluate(JS), ensure_ascii=False))
        for _ in range(6): pg.mouse.wheel(0, 400); pg.wait_for_timeout(250)
        pg.wait_for_timeout(800); print(site, 'down', json.dumps(pg.evaluate(JS), ensure_ascii=False))
        for _ in range(2): pg.mouse.wheel(0, -200); pg.wait_for_timeout(250)
        pg.wait_for_timeout(800); print(site, 'up', json.dumps(pg.evaluate(JS), ensure_ascii=False))
        pg.close()
    b.close()
