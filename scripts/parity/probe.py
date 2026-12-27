"""probe.py live|stg name... -> <site>/<name>.probe.json : icons, pointers, reveal, animations, errors (motion ON, 1440)"""
import sys, json, time
from playwright.sync_api import sync_playwright
site=sys.argv[1]; B={'live':'https://hrideone.com','stg':'https://new.hrideone.com','loc':'http://127.0.0.1:8899/wp'}[site]
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
PRE=r"""(()=>{const m=document.querySelector('main,.elementor[data-elementor-type=wp-page],#content')||document.body;let hid=0,tr=0;
 m.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2||r.top<innerHeight)return;const s=getComputedStyle(e);if(s.opacity==='0')hid++;else if(s.transform!=='none'&&/matrix\(1, 0, 0, 1, 0, [1-9-]/.test(s.transform))tr++});return {hid,tr}})()"""
POST=r"""(async()=>{
 let maxAnim=0,trans=0;document.addEventListener('transitionrun',()=>trans++,true);document.addEventListener('animationstart',()=>trans++,true);
 for(let y=0;y<document.documentElement.scrollHeight;y+=450){scrollTo(0,y);await new Promise(r=>setTimeout(r,160));maxAnim=Math.max(maxAnim,document.getAnimations().length)}
 await new Promise(r=>setTimeout(r,800));
 const m=document.querySelector('main,.elementor[data-elementor-type=wp-page],#content')||document.body;
 const inHF=e=>e.closest('header,footer,.elementor-location-header,.elementor-location-footer');
 const icons=[],pseudo=[],ptr=[],stuck=[],zero=[];
 document.querySelectorAll('svg').forEach(e=>{if(inHF(e))return;const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden')return;if(r.width<1||r.height<1){zero.push((e.getAttribute('class')||'')+'|'+(e.parentElement.className||'').toString().slice(0,30));return}if(r.width<=64)icons.push(Math.round(r.width))});
 m.querySelectorAll('*').forEach(e=>{if(inHF(e))return;const r=e.getBoundingClientRect();if(r.width<1&&r.height<1)return;
  for(const p of ['::before','::after']){const s=getComputedStyle(e,p);if(s.content==='none'||s.content==='normal')continue;const mk=s.maskImage&&s.maskImage!=='none'||s.webkitMaskImage&&s.webkitMaskImage!=='none';const bi=s.backgroundImage.includes('url(');const g=/[^\x00-\x7f"]/.test(s.content)&&s.content.length<8;if((mk||bi||g)&&parseFloat(s.width)!==0)pseudo.push((mk?'mask':bi?'bg':'glyph'+s.content)+' '+Math.round(parseFloat(s.width)||0))}
  const s=getComputedStyle(e);if(s.cursor==='pointer'&&!e.closest('a,button,summary,label,input,select')&&(!e.parentElement||getComputedStyle(e.parentElement).cursor!=='pointer'))ptr.push(e.tagName.toLowerCase()+'.'+(e.getAttribute('class')||'').toString().split(' ')[0]+':'+(e.textContent||'').trim().slice(0,20));
  if(s.opacity==='0'&&r.width>20&&r.height>10&&!e.closest('[hidden],[aria-hidden=true]'))stuck.push(e.tagName.toLowerCase()+'.'+(e.getAttribute('class')||'').toString().slice(0,40));
  if((e.tagName==='I'||/(^|\s)(fa[srb]?|eicon|icon)[-\s]/.test(e.getAttribute('class')||''))&&r.width<2)zero.push('i.'+e.className)});
 const glyph=[];const w=document.createTreeWalker(m,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.nodeValue;const g=t.match(/[→←↓↑✓›↻★✗✦▶◀✔✕×]/g);if(g&&n.parentElement.getBoundingClientRect().width>0)glyph.push(g.join(''))}
 return {icons:icons.length,iconSizes:icons.reduce((a,x)=>(a[x]=(a[x]||0)+1,a),{}),pseudo:pseudo.reduce((a,x)=>(a[x]=(a[x]||0)+1,a),{}),zero:zero.slice(0,15),zeroN:zero.length,ptr:ptr.slice(0,60),ptrN:ptr.length,stuck:stuck.slice(0,20),stuckN:stuck.length,glyph:glyph.join('').slice(0,80),maxAnim,trans,btn:m.querySelectorAll('button,[role=tab],[role=button],details').length};
})()"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1440,'height':900},user_agent=UA)
    for name in sys.argv[2:]:
        path='/' if name=='home' else '/'+name.replace('__','/')+'/'
        pg=ctx.new_page(); errs=[]; bad=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:140]))
        pg.on('response',lambda r: bad.append(f'{r.status} {r.url[-60:]}') if r.status>=400 and 'hrideone.com' in r.url else None)
        try:
            pg.goto(B+path,wait_until='load',timeout=120000); pg.wait_for_timeout(1500)
            pre=pg.evaluate(PRE); res=pg.evaluate(POST); res['pre']=pre; res['errs']=errs[:5]; res['bad']=bad[:8]
            json.dump(res,open(f'/tmp/px/{site}/{name}.probe.json','w'),ensure_ascii=False)
            print(site,name,'icons',res['icons'],'pseudo',sum(res['pseudo'].values()),'zero',res['zeroN'],'ptr',res['ptrN'],'pre',pre,'stuck',res['stuckN'],'anim',res['maxAnim'],'trans',res['trans'],'errs',len(errs),'bad',len(bad),flush=True)
        except Exception as ex: print(site,name,'FAIL',str(ex)[:200],flush=True)
        pg.close()
        time.sleep(2)
    b.close()
