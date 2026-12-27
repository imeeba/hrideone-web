import sys, json
from playwright.sync_api import sync_playwright
import hov
site = sys.argv[1]
SEL = {'live': ('[data-elementor-type=header] nav:visible a.elementor-item', 'ul.sub-menu', 'a'),
       'x': ('.hri-header .wp-block-navigation__container > li > a', 'ul', 'a')}
top, sub, _ = SEL['live' if site == 'live' else 'x']
P = "['color','backgroundColor','backgroundImage','backgroundSize','backgroundPosition','backgroundRepeat','fontSize','fontWeight','lineHeight','fontFamily','padding','borderRadius','boxShadow','border','letterSpacing','textTransform','display','gap','transform','filter','opacity','width','height']"
ST = "(e,ps)=>{const s=getComputedStyle(e,ps);const o={};for(const p of %s)o[p]=s[p];const r=e.getBoundingClientRect();o.rect=[r.x,r.y,r.width,r.height].map(v=>Math.round(v*10)/10).join(',');return o}" % P
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900}, user_agent=hov.UA)
    pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' and 'admin-ajax' not in r.request.url else r.continue_())
    pg.goto(hov.BASE[site], wait_until='load', timeout=120000); pg.wait_for_timeout(3000)
    out = {}
    for lab in ('In-House','Public','Transformation Solutions','Japanese Concept','Blog','About Us','Contact Us'):
        el = pg.locator(top).filter(has_text=lab).first
        pg.mouse.move(700, 700); pg.wait_for_timeout(500)
        o = {'rest': el.evaluate(ST, None)}
        bb = el.bounding_box(); pg.mouse.move(bb['x']+20, bb['y']+bb['height']/2, steps=5); pg.wait_for_timeout(700)
        o['hover'] = el.evaluate(ST, None)
        o['arrow'] = el.evaluate("e=>{const a=e.querySelector('.sub-arrow svg')||e.parentElement.querySelector(':scope>.wp-block-navigation__submenu-icon svg, :scope>a svg');if(!a)return null;const s=getComputedStyle(a);const r=a.getBoundingClientRect();return [a.getAttribute('viewBox'),a.innerHTML.slice(0,120),s.width,s.height,s.fill,s.stroke,s.strokeWidth,s.color,s.opacity,getComputedStyle(a.parentElement).opacity,getComputedStyle(a.parentElement).transform,Math.round(r.x*10)/10,Math.round(r.y*10)/10].join(' | ')}")
        if site == 'live' and lab not in ('About Us','Contact Us'): el.click()
        pg.wait_for_timeout(900)
        pg.screenshot(path=f'hs/m5o-{site}-{lab.split()[0]}.jpg', quality=75, clip={'x':200,'y':0,'width':1000,'height':420})
        o['menu'] = el.evaluate("""(e)=>{const u=e.parentElement.querySelector(':scope>ul');if(!u)return null;const f=%s;const res={ul:f(u,null),items:[]};u.querySelectorAll('a').forEach(a=>{if(a.offsetParent)res.items.push([a.textContent.trim().slice(0,30),f(a,null)])});u.querySelectorAll('ul').forEach(x=>{if(x.offsetParent)res.items.push(['UL',f(x,null),f(x,'::before')])});return res}""" % ST)
        if o['menu'] and o['menu']['items']:
            # hover 2nd sub item
            its = el.locator('xpath=..').locator('ul a:visible')
            n = its.count()
            if n > 1:
                bb = its.nth(1).bounding_box(); pg.mouse.move(bb['x']+15, bb['y']+bb['height']/2, steps=4); pg.wait_for_timeout(600)
                try: o['subhover'] = its.nth(1).evaluate(ST, None, timeout=3000)
                except Exception as e: print('subhover fail', lab)
                pg.screenshot(path=f'hs/m5-{site}-{lab.split()[0]}.jpg', quality=75, clip={'x':200,'y':0,'width':1000,'height':420})
        out[lab] = o
    json.dump(out, open(f'hs/mm5-{site}.json','w'), ensure_ascii=False, indent=1)
    b.close()
