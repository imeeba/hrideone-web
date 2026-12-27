import sys,json
from playwright.sync_api import sync_playwright
site,zone,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); name=sys.argv[4] if len(sys.argv)>4 else 'about'
B={'live':'https://hrideone.com','stg':'https://new.hrideone.com','loc':'http://127.0.0.1:8899/wp'}[site]
JS=r"""(zone)=>{const root=document.querySelector(zone=='header'?'header,.elementor-location-header':'footer,.elementor-location-footer');const R=root.getBoundingClientRect();const o=[['ROOT',Math.round(R.width)+'x'+Math.round(R.height),getComputedStyle(root).backgroundColor]];
root.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(r.width<1||r.height<1||s.display==='none'||s.visibility==='hidden')return;if(['path','g','rect','circle','line','polyline','defs','use'].includes(e.tagName.toLowerCase()))return;
 let t='';for(const c of e.childNodes)if(c.nodeType===3)t+=c.nodeValue;t=t.trim().slice(0,22);const deco=s.backgroundColor!=='rgba(0, 0, 0, 0)'||s.borderTopWidth!=='0px'||s.borderBottomWidth!=='0px';const leaf=['IMG','SVG','svg','A','BUTTON'].includes(e.tagName);
 if(!t&&!deco&&!leaf)return;
 o.push([e.tagName.toLowerCase()+'.'+(e.getAttribute('class')||'').split(' ').slice(0,2).join('.').slice(0,34),t,`${Math.round(r.x-R.x)},${Math.round(r.y-R.y)} ${Math.round(r.width)}x${Math.round(r.height)}`,t?`${s.fontSize}/${s.fontWeight}/${s.lineHeight} ${s.color}`:'',deco?`bg ${s.backgroundColor} bd ${s.borderTopWidth} ${s.borderTopColor} r ${s.borderTopLeftRadius}`:'',`pad ${s.paddingTop} ${s.paddingRight} ${s.paddingBottom} ${s.paddingLeft}`,e.tagName.toLowerCase()==='svg'?`stroke ${s.stroke} fill ${s.fill} sw ${s.strokeWidth}`:''])});return o}"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':w,'height':900},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
    pg.goto(B+'/'+name+'/',wait_until='load',timeout=120000); pg.wait_for_timeout(1500)
    if zone=='footer': pg.evaluate("scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(800)
    for r in pg.evaluate(JS,zone): print(' | '.join(x for x in r if x))
    b.close()
