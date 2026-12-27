import sys, json
from playwright.sync_api import sync_playwright
BASE={'live':'https://hrideone.com/','loc':'http://127.0.0.1:8899/wp/'}
JS='''(starts)=>{const out=[];for(const s of document.querySelectorAll('body svg')){const d=(s.querySelector('path')||{getAttribute(){return ''}}).getAttribute('d')||'';if(!starts.some(x=>d.startsWith(x)))continue;const r=s.getBoundingClientRect();const cs=getComputedStyle(s);const chain=[];let e=s;for(let i=0;i<4&&e;i++){const rr=e.getBoundingClientRect();chain.push(e.tagName+'.'+(e.getAttribute('class')||'')+' '+Math.round(rr.width)+'x'+Math.round(rr.height)+' d='+getComputedStyle(e).display);e=e.parentElement}out.push({w:r.width,h:r.height,cw:cs.width,attr:[s.getAttribute('width'),s.getAttribute('height'),s.getAttribute('style')],sw:cs.strokeWidth,chain})}return out}'''
site,path=sys.argv[1],sys.argv[2]; starts=sys.argv[3:]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg=b.new_page(viewport={'width':1440,'height':900},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36')
    pg.goto(BASE[site]+path,wait_until='load',timeout=90000); pg.wait_for_timeout(2500)
    for o in pg.evaluate(JS,starts)[:6]: print(site,json.dumps(o,ensure_ascii=False)[:900])
    b.close()
