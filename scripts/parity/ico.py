"""ico.py site name... : list every small icon (inline svg, mask icon, pseudo-element icon) with its shape signature,
size, colour and stroke. ico.py cmp a b name... shows icons whose shape or size differs between two sites."""
import json, re, sys, collections
from playwright.sync_api import sync_playwright
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
BASE = {'live': 'https://hrideone.com/', 'stg': 'https://new.hrideone.com/', 'loc': 'http://127.0.0.1:8899/wp/'}
JS = r"""(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,100))}scrollTo(0,0);await new Promise(r=>setTimeout(r,400));
const out=[];const ctx=e=>{let p=e;for(let i=0;i<4&&p;i++){const t=(p.textContent||'').trim().replace(/\s+/g,' ');if(t.length>1)return t.slice(0,28);p=p.parentElement}return ''};
const zone=e=>e.closest('header,[data-elementor-type=header]')?'H':e.closest('footer,[data-elementor-type=footer]')?'F':'M';
const dsig=s=>{const m=[...s.matchAll(/\sd=(?:"|'|%22|%27)([^"'%]+(?:%20[^"'%]+)*)/g)].map(x=>decodeURIComponent(x[1]).replace(/[\s,]+/g,' ').trim());const o=[...s.matchAll(/<(circle|rect|line|polyline|polygon|ellipse)\b([^>]*)/g)].map(x=>x[1]+x[2].replace(/\s+/g,' ').replace(/(class|style|fill|stroke[\w-]*)="[^"]*"/g,'').trim());return m.concat(o).join(' ; ')};
const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>=6&&r.height>=6&&r.width<=72&&r.height<=72&&s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>0.05};
document.querySelectorAll('body svg').forEach(e=>{if(e.closest('#wpadminbar,[class*=cookieadmin]')||!vis(e))return;const s=getComputedStyle(e);const r=e.getBoundingClientRect();
 const p=e.querySelector('path,circle,line,polyline,rect');const ps=p?getComputedStyle(p):s;const sw=parseFloat(ps.strokeWidth)||0;const vb=(e.getAttribute('viewBox')||'').split(/[\s,]+/);const scale=vb.length===4&&+vb[2]?r.width/+vb[2]:1;
 out.push({z:zone(e),k:'svg',sig:dsig(e.innerHTML),w:Math.round(r.width),h:Math.round(r.height),stroke:ps.stroke==='none'?0:Math.round(sw*scale*100)/100,fill:ps.fill==='none'?'none':'fill',ctx:ctx(e),y:Math.round(r.y+scrollY)})});
document.querySelectorAll('body *').forEach(e=>{if(e.closest('#wpadminbar,[class*=cookieadmin],svg'))return;for(const ps of [null,'::before','::after']){const s=getComputedStyle(e,ps);const m=s.maskImage&&s.maskImage!=='none'?s.maskImage:(s.webkitMaskImage&&s.webkitMaskImage!=='none'?s.webkitMaskImage:'');
  const bg=!m&&/data:image\/svg/.test(s.backgroundImage)?s.backgroundImage:'';const c=ps&&s.content&&s.content!=='none'&&s.content!=='normal'&&s.content!=='""'?s.content:'';
  if(!m&&!bg&&!(c&&/[^\x00-\x7f]/.test(c)&&c.length<6))continue;
  const r=e.getBoundingClientRect();const es=getComputedStyle(e);if(r.width<1||es.visibility==='hidden'||es.display==='none')continue;
  let w=parseFloat(s.width)||r.width,h=parseFloat(s.height)||r.height;if(!ps){w=r.width;h=r.height}
  if(m||bg){if(w>72||h>72||w<6)continue;let src=m||bg;try{src=decodeURIComponent(src)}catch(_){}
   const swm=src.match(/stroke-width=['"]([\d.]+)/);const vbm=src.match(/viewBox=['"]([\d.\s-]+)/);const vw=vbm?+vbm[1].trim().split(/\s+/)[2]:24;
   out.push({z:zone(e),k:m?'mask':'bg',sig:dsig(src),w:Math.round(w),h:Math.round(h),stroke:swm?Math.round(+swm[1]*w/vw*100)/100:0,fill:/fill=['"]none/.test(src)?'none':'fill',ctx:ctx(e),y:Math.round(r.y+scrollY)})}
  else out.push({z:zone(e),k:'glyph',sig:c,w:Math.round(parseFloat(s.fontSize)),h:0,stroke:0,fill:'',ctx:ctx(e),y:Math.round(r.y+scrollY)})}});
// typed glyph arrows left in text
const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=tw.nextNode()){const m=n.nodeValue.match(/[→←↓↑✓›‹✗★✦↻▶◀▸▾▴►◄✔✕×+−]/g);if(!m)continue;const pe=n.parentElement;if(!pe||pe.closest('script,style,#wpadminbar,[class*=cookieadmin],article .entry-content,.wp-block-post-content p')||!pe.offsetParent)continue;const t=n.nodeValue.trim();if(t.length>3)continue;const cs=getComputedStyle(pe);if(cs.maskImage&&cs.maskImage!=='none')continue;if(parseFloat(cs.fontSize)<2||cs.color==='rgba(0, 0, 0, 0)')continue;out.push({z:zone(pe),k:'text',sig:t,w:Math.round(parseFloat(cs.fontSize)),h:0,stroke:0,fill:'',ctx:ctx(pe.parentElement||pe),y:0})}
return out})()"""
def run(site, names):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for n in names:
            pg = b.new_page(viewport={'width': 1440, 'height': 900}, user_agent=UA)
            pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' and 'admin-ajax' not in r.request.url else r.continue_())
            try:
                pg.goto(BASE[site] + ('' if n == 'home' else n.replace('__', '/') + '/'), wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
                res = pg.evaluate(JS)
            except Exception as e:
                res = [{'err': str(e)[:100]}]
            json.dump(res, open(f'{site}/{n}.ico.json', 'w'), ensure_ascii=False, indent=0)
            print(site, n, len(res), 'icons', flush=True); pg.close()
        b.close()
def key(i): return (i['z'], i['sig'][:400], i['w'], i['stroke'] if i['fill'] == 'none' else 'f')
def cmp(a, b, names):
    T = 0
    for n in names:
        try: A = json.load(open(f'{a}/{n}.ico.json')); B = json.load(open(f'{b}/{n}.ico.json'))
        except OSError: print(n, 'missing'); continue
        ca = collections.Counter(key(i) for i in A if 'sig' in i); cb = collections.Counter(key(i) for i in B if 'sig' in i)
        ex = {k: (i['ctx'], i['k']) for i in A + B if 'sig' in i for k in [key(i)]}
        da = ca - cb; db = cb - ca
        T += sum(da.values()) + sum(db.values())
        print(f'== {n}: {a} only {sum(da.values())}, {b} only {sum(db.values())}')
        for k, c in sorted(da.items(), key=lambda x: str(x)): print(f'   {a:4} x{c} {k[0]} w{k[2]} s{k[3]} [{ex[k][1]}] "{ex[k][0]}" {k[1][:70]}')
        for k, c in sorted(db.items(), key=lambda x: str(x)): print(f'   {b:4} x{c} {k[0]} w{k[2]} s{k[3]} [{ex[k][1]}] "{ex[k][0]}" {k[1][:70]}')
    print('TOTAL differing', T)
if __name__ == '__main__':
    if sys.argv[1] == 'cmp': cmp(sys.argv[2], sys.argv[3], sys.argv[4:])
    else: run(sys.argv[1], sys.argv[2:])
