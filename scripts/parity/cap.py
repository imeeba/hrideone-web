"""cap.py live|stg name ...  -> /tmp/px/<site>/<name>.json : text items + images with computed style at 1440/768/390"""
import sys, json, time, os
from playwright.sync_api import sync_playwright
site=sys.argv[1]; B={'live':'https://hrideone.com','stg':'https://new.hrideone.com','loc':'http://127.0.0.1:8899/wp'}[site]
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
JS=r"""
(async()=>{
 for(let y=0;y<document.documentElement.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,80))}
 scrollTo(0,0);await new Promise(r=>setTimeout(r,400));
 const out=[];const sy=scrollY;
 const vis=e=>{const s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden')return false;const r=e.getBoundingClientRect();return r.width>1&&r.height>1};
 const bgOf=e=>{let n=e,d=0;while(n&&n!==document.documentElement){const s=getComputedStyle(n);if(s.backgroundColor!=='rgba(0, 0, 0, 0)'||s.backgroundImage!=='none'){const r=n.getBoundingClientRect();return {bg:s.backgroundImage!=='none'?'img/grad':s.backgroundColor,rad:s.borderTopLeftRadius,bw:Math.round(r.width),pad:[s.paddingTop,s.paddingRight,s.paddingBottom,s.paddingLeft].map(parseFloat).map(Math.round).join(' '),d,bord:s.borderTopWidth!=='0px'?s.borderTopWidth+' '+s.borderTopColor:''}}n=n.parentElement;d++}return {bg:'page'}};
 const zone=e=>e.closest('header,.elementor-location-header')?'header':e.closest('footer,.elementor-location-footer')?'footer':'main';
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_ELEMENT);let e;
 while(e=w.nextNode()){
  if(['SCRIPT','STYLE','NOSCRIPT','SVG','OPTION'].includes(e.tagName.toUpperCase()))continue;
  if(e.tagName==='IMG'){if(!vis(e))continue;const r=e.getBoundingClientRect(),s=getComputedStyle(e);out.push({k:'img',t:(e.currentSrc||e.src).split('/').pop().split('?')[0].replace(/-\d+x\d+(?=\.)/,'').replace(/\.(webp|jpe?g|png|avif)$/,''),x:Math.round(r.x),y:Math.round(r.y+scrollY),w:Math.round(r.width),h:Math.round(r.height),rad:s.borderTopLeftRadius,fit:s.objectFit,z:zone(e)});continue}
  let txt='';for(const c of e.childNodes)if(c.nodeType===3)txt+=c.nodeValue;txt=txt.replace(/\s+/g,' ').trim();
  if(txt.length<2||!vis(e))continue;
  const s=getComputedStyle(e),r=e.getBoundingClientRect();const rg=document.createRange();rg.selectNodeContents(e);const tr=rg.getBoundingClientRect();
  out.push({k:'txt',tag:e.tagName.toLowerCase(),t:txt.slice(0,70),ff:s.fontFamily.split(',')[0].replace(/["']/g,''),fs:parseFloat(s.fontSize),fw:s.fontWeight,lh:s.lineHeight==='normal'?'normal':Math.round(parseFloat(s.lineHeight)*10)/10,col:s.color,ls:s.letterSpacing,ta:s.textAlign,tt:s.textTransform,x:Math.round(tr.x),y:Math.round(tr.y+scrollY),w:Math.round(r.width),h:Math.round(r.height),z:zone(e),...bgOf(e)});
 }
 return {H:document.documentElement.scrollHeight,items:out};
})()
"""
os.makedirs(f'/tmp/px/{site}',exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1440,'height':900},user_agent=UA,reduced_motion='reduce')
    for name in sys.argv[2:]:
        path='/' if name=='home' else '/'+name.replace('__','/')+'/'
        pg=ctx.new_page(); res={}
        try:
            r=pg.goto(B+path,wait_until='load',timeout=120000); pg.wait_for_timeout(1500)
            for w in (1440,768,390):
                pg.set_viewport_size({'width':w,'height':900}); pg.wait_for_timeout(700)
                res[str(w)]=pg.evaluate(JS)
                pg.screenshot(path=f'/tmp/px/{site}/{name}-{w}.jpg',type='jpeg',quality=60,full_page=True)
            json.dump(res,open(f'/tmp/px/{site}/{name}.json','w'),ensure_ascii=False)
            print(site,name,r.status,{k:(v['H'],len(v['items'])) for k,v in res.items()},flush=True)
        except Exception as ex: print(site,name,'FAIL',str(ex)[:200],flush=True)
        pg.close()
        if site=='live': time.sleep(3)
    b.close()
