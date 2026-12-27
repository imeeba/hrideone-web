import sys,json
from playwright.sync_api import sync_playwright
url,text=sys.argv[1],sys.argv[2]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1440,'height':900},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36')
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.goto(url,wait_until='load',timeout=90000); pg.wait_for_timeout(2500)
    r=pg.evaluate("""(text)=>{const nt=e=>(e.getAttribute('aria-label')||e.textContent||'').replace(/\\s+/g,' ').trim().replace(/^[•→↓ ]+|[•→↓ ]+$/g,'');let els=[...document.querySelectorAll('body *')].filter(e=>!e.closest('header,footer,script,style')&&nt(e).replace(/\\s/g,'')===text.replace(/\\s/g,''));els=els.filter(e=>!els.some(o=>o!==e&&e.contains(o)));els=els.map(e=>{let p=e;while(p&&p!==document.body){if(getComputedStyle(p).cursor==='pointer'||p.tagName==='BUTTON')return p;p=p.parentElement}return e});
      if(!els.length)return 'none';const e=els[0];e.scrollIntoView({block:'center'});window.__m=[];new MutationObserver(l=>l.forEach(x=>window.__m.push(x.type+':'+(x.attributeName||'')+':'+(x.target.className||x.target.nodeName).toString().slice(0,40)))).observe(document.body,{subtree:true,childList:true,attributes:true});
      window.__y=scrollY;const cs=getComputedStyle(e);const info={tag:e.tagName,cls:e.className.toString().slice(0,80),href:e.getAttribute('href'),pe:cs.pointerEvents,n:els.length,html:e.outerHTML.slice(0,260)};e.click();return info}""",text)
    print(r); pg.wait_for_timeout(1200)
    print('none') if r=='none' else print(pg.evaluate("()=>({dy:scrollY-window.__y,m:[...new Set(window.__m)].slice(0,14),n:window.__m.length})")); print(errs[:3]); b.close()
