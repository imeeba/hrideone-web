"""itest.py site name... : click every in-page control (tabs, toggles, steps, drawings) and record whether the page reacts.

For each page: every element with a pointer cursor or a <button> that is not a link away, not in a form and not in
the header/footer is clicked once; the number of DOM changes (class, style, attributes, added nodes) in the next
700 ms is stored under its visible text. Compare two sites with: itest.py cmp name...
"""
import json, re, sys
from playwright.sync_api import sync_playwright

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
BASE = {'live': 'https://hrideone.com/', 'stg': 'https://new.hrideone.com/', 'loc': 'http://127.0.0.1:8899/wp/'}

FIND = """(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}scrollTo(0,0);
const out=[];let i=0;const seen=new Set();
document.querySelectorAll('body *').forEach(e=>{
 if(e.closest('header,footer,form,[data-elementor-type=header],[data-elementor-type=footer],#wpadminbar,.cookieadmin_law_container,[class*=cookieadmin]'))return;
 const s=getComputedStyle(e);const tag=e.tagName.toLowerCase();
 const isBtn=tag==='button'||e.getAttribute('role')==='button'||e.getAttribute('role')==='tab'||tag==='summary';
 if(!(isBtn||s.cursor==='pointer'))return;
 const a=e.closest('a[href]');if(a){const h=a.getAttribute('href')||'';if(!h.startsWith('#'))return}
 if(e.parentElement&&getComputedStyle(e.parentElement).cursor==='pointer'&&!isBtn)return;
 const r=e.getBoundingClientRect();if(r.width<8||r.height<8||s.visibility==='hidden'||s.display==='none')return;
 let t=(e.getAttribute('aria-label')||e.textContent||'').trim().replace(/\\s+/g,' ').slice(0,26);
 if(!t)t=tag+'.'+String(e.className.baseVal??e.className).split(' ')[0];
 let k=t,n=1;while(seen.has(k)){n++;k=t+' #'+n}seen.add(k);
 e.setAttribute('data-it',String(i));out.push([i,k]);i++});
return out})()"""

CLICK = """async(i)=>{const e=document.querySelector('[data-it="'+i+'"]');if(!e)return -1;e.scrollIntoView({block:'center'});await new Promise(r=>setTimeout(r,150));
const y0=scrollY;let n=0;const mo=new MutationObserver(m=>{n+=m.length});mo.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style','open','hidden','aria-expanded','aria-pressed','aria-selected','aria-hidden']});
const r=e.getBoundingClientRect();const o={bubbles:true,cancelable:true,clientX:r.x+r.width/2,clientY:r.y+r.height/2,view:window};
e.dispatchEvent(new PointerEvent('pointerenter',o));e.dispatchEvent(new MouseEvent('mouseenter',o));e.dispatchEvent(new MouseEvent('mouseover',o));
e.dispatchEvent(new PointerEvent('pointerdown',o));e.dispatchEvent(new MouseEvent('mousedown',o));e.dispatchEvent(new PointerEvent('pointerup',o));e.dispatchEvent(new MouseEvent('mouseup',o));
if(e.click)e.click();else e.dispatchEvent(new MouseEvent('click',o));
await new Promise(r=>setTimeout(r,700));mo.disconnect();if(!n&&Math.abs(scrollY-y0)>40)n=1;return n}"""


def run(site, names):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for n in names:
            pg = b.new_page(viewport={'width': 1440, 'height': 900}, user_agent=UA)
            pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' and 'admin-ajax' not in r.request.url else r.continue_())
            url = BASE[site] + ('' if n == 'home' else n.replace('__', '/') + '/')
            res = {}
            try:
                pg.goto(url, wait_until='load', timeout=120000)
                pg.wait_for_timeout(2000)
                for i, k in pg.evaluate(FIND):
                    try:
                        res[k] = pg.evaluate(CLICK, i)
                    except Exception as e:
                        res[k] = 'ERR ' + str(e)[:40]
                    if pg.url.split('#')[0].rstrip('/') != url.rstrip('/'):
                        res[k] = 'NAV'
                        pg.goto(url, wait_until='load', timeout=120000)
                        pg.wait_for_timeout(1500)
                        pg.evaluate(FIND)
            except Exception as e:
                res['__error'] = str(e)[:100]
            json.dump(res, open(f'{site}/{n}.itest.json', 'w'), ensure_ascii=False, indent=0)
            dead = [k for k, v in res.items() if v == 0]
            print(site, n, len(res), 'controls,', len(dead), 'with no reaction', flush=True)
            pg.close()
        b.close()


def cmp(a, b, names):
    for n in names:
        try:
            A = json.load(open(f'{a}/{n}.itest.json'))
            B = json.load(open(f'{b}/{n}.itest.json'))
        except OSError:
            print(n, 'missing')
            continue
        def norm(d):
            out = {}
            for k, v in d.items():
                m = re.match(r'(.*?)( #\d+)?$', k)
                t = re.sub(r'[\s→←↓↑•✓›‹]', '', m.group(1))[:18] + (m.group(2) or '').replace(' ', '')
                while t in out:
                    t += "'"
                out[t] = v
            return out
        A, B = norm(A), norm(B)
        live_ok = {k for k, v in A.items() if isinstance(v, int) and v > 0}
        dead = sorted(k for k in live_ok if k in B and B[k] == 0)
        gone = sorted(k for k in live_ok if k not in B)
        print(f'{n} | {a} reacts {len(live_ok)} | {b} same control reacts {len([k for k in live_ok if isinstance(B.get(k), int) and B[k] > 0])} | dead on {b}: {dead[:12]} | not found on {b}: {gone[:14]} | only on {b}: {sorted(k for k in B if k not in A)[:14]}')


if __name__ == '__main__':
    if sys.argv[1] == 'cmp':
        cmp('live', sys.argv[2], sys.argv[3:])
    else:
        run(sys.argv[1], sys.argv[2:])
