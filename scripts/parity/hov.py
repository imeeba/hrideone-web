"""hov.py site name... : hover every link, button and pointer element (outside header/footer handled too) and record
which computed styles change on the element, its pseudo elements and its descendants.  hov.py cmp a b name... compares."""
import json, re, sys
from playwright.sync_api import sync_playwright
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
BASE = {'live': 'https://hrideone.com/', 'stg': 'https://new.hrideone.com/', 'loc': 'http://127.0.0.1:8899/wp/'}
import os
if os.environ.get('LOC'): BASE['loc'] = os.environ['LOC']
FIND = """(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,100))}scrollTo(0,0);
const out=[];let i=0;const seen=new Set();
document.querySelectorAll('body *').forEach(e=>{
 if(e.closest('#wpadminbar,[class*=cookieadmin],.grecaptcha-badge'))return;
 const s=getComputedStyle(e);const tag=e.tagName.toLowerCase();
 const ok=tag==='a'||tag==='button'||tag==='summary'||e.getAttribute('role')==='button'||e.getAttribute('role')==='tab'||s.cursor==='pointer'||(parseFloat(s.transitionDuration)>0&&/card|item|tile|box|col|step|prog|hl/i.test(String(e.className.baseVal??e.className))&&e.children.length>0);
 if(!ok)return;
 if(e.parentElement&&e.parentElement.hasAttribute('data-hv')&&tag!=='a'&&tag!=='button')return;
 const r=e.getBoundingClientRect();if(r.width<8||r.height<8||s.visibility==='hidden'||s.display==='none'||s.opacity==='0')return;
 let t=(e.textContent||e.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').replace(/[→←↓↑•✓›‹\\s]/g,'').slice(0,22);
 if(!t)t=tag;
 const zone=e.closest('header,[data-elementor-type=header]')?'H:':e.closest('footer,[data-elementor-type=footer]')?'F:':'';
 let k=zone+t,n=1;while(seen.has(k)){n++;k=zone+t+'#'+n}seen.add(k);
 e.setAttribute('data-hv',String(i));out.push([i,k]);i++});
return out})()"""
SNAP = """(i)=>{const e=document.querySelector('[data-hv="'+i+'"]');if(!e)return null;
const P=['color','backgroundColor','backgroundImage','borderTopColor','borderBottomColor','boxShadow','transform','opacity','textDecorationLine','filter','outlineStyle','translate','scale','fill','stroke','width','gap','letterSpacing','backgroundSize','backgroundPosition','clipPath','visibility'];
const o={};const add=(el,ps,name)=>{const s=getComputedStyle(el,ps);for(const p of P){let v=s[p];if(p==='transform'&&v!=='none'){v=v.replace(/-?\\d+\\.\\d+/g,x=>(+x).toFixed(2))}o[name+'|'+p]=v}};
add(e,null,'self');add(e,'::before','self::before');add(e,'::after','self::after');
let j=0;e.querySelectorAll('*').forEach(c=>{if(j>40)return;const tg=c.tagName.toLowerCase();if(['path','g','br','defs'].includes(tg))return;const nm=tg+j;j++;add(c,null,nm);add(c,'::before',nm+'::before');add(c,'::after',nm+'::after')});
return o}"""
def run(site, names, width=1440):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for n in names:
            pg = b.new_page(viewport={'width': width, 'height': 900}, user_agent=UA)
            pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' and 'admin-ajax' not in r.request.url else r.continue_())
            url = BASE[site] + ('' if n == 'home' else n.replace('__', '/') + '/')
            res = {}
            try:
                pg.goto(url, wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
                for i, k in pg.evaluate(FIND):
                    if n != 'home' and k[:2] in ('H:', 'F:'): continue
                    try:
                        el = pg.locator(f'[data-hv="{i}"]').first
                        el.scroll_into_view_if_needed(timeout=3000)
                        pg.mouse.move(2, 450); pg.wait_for_timeout(250)
                        bb = el.bounding_box()
                        if not bb or bb['y'] < 0 or bb['y'] + bb['height'] / 2 > 900: 
                            pg.evaluate("(i)=>document.querySelector('[data-hv=\"'+i+'\"]').scrollIntoView({block:'center'})", i); pg.wait_for_timeout(250); bb = el.bounding_box()
                        if not bb: continue
                        a = pg.evaluate(SNAP, i)
                        pg.mouse.move(bb['x'] + min(bb['width'] / 2, 60), bb['y'] + bb['height'] / 2, steps=3)
                        pg.wait_for_timeout(650)
                        z = pg.evaluate(SNAP, i)
                        cur = pg.evaluate("(i)=>getComputedStyle(document.querySelector('[data-hv=\"'+i+'\"]')).cursor", i)
                        d = {p: [a[p], z[p]] for p in a if p in z and a[p] != z[p]}
                        res[k] = {'cursor': cur, 'd': d}
                    except Exception as e:
                        res[k] = {'err': str(e)[:60]}
            except Exception as e:
                res['__error'] = str(e)[:100]
            json.dump(res, open(f'{site}/{n}.hov.json', 'w'), ensure_ascii=False, indent=0)
            print(site, n, len(res), 'hoverables', sum(1 for v in res.values() if isinstance(v, dict) and v.get('d')), 'react', flush=True)
            pg.close()
        b.close()
def norm(d):
    """Structure differs between the sites, so a change counts by what changes (property, from, to), wherever it sits."""
    s = set(); col = {}
    for p, (a, z) in d.items():
        nm, prop = p.split('|')
        if prop == 'color': col[nm] = (a, z)
    for p, (a, z) in d.items():
        nm, prop = p.split('|')
        if prop in ('borderTopColor', 'borderBottomColor', 'fill', 'stroke') and (col.get(nm) == (a, z) or col.get(nm.split('::')[0]) == (a, z)): continue
        if prop in ('borderBottomColor', 'visibility', 'gap', 'backgroundPosition'): continue
        if prop == 'width' : continue
        if prop == 'opacity' and (0.02 < float(z) < 0.98 or 0.02 < float(a) < 0.98): continue
        if prop == 'transform':
            f = lambda v: 'none' if v == 'none' else 'm(' + ','.join(str(round(float(x), 1)) for i, x in enumerate(re.findall(r'-?[\d.]+', v)) if i in (0, 3)) + ((',y' + str(round(float(re.findall(r'-?[\d.]+', v)[5]))) ) if abs(float(re.findall(r'-?[\d.]+', v)[5])) < 12 and abs(float(re.findall(r'-?[\d.]+', v)[0]) - 1) < 0.001 else '') + ')'
            try: a, z = f(a), f(z)
            except Exception: pass
            if a == z: continue
        s.add((prop, a, z))
    return s
def cmp(a, b, names, verbose=True):
    tot = same = 0
    for n in names:
        try: A = json.load(open(f'{a}/{n}.hov.json')); B = json.load(open(f'{b}/{n}.hov.json'))
        except OSError: print(n, 'missing'); continue
        bad = []
        for k, v in A.items():
            if k.startswith('__') or 'err' in v: continue
            tot += 1
            w = B.get(k)
            if w is None:
                if v['d']: bad.append((k, 'NOT FOUND on ' + b))
                else: same += 1
                continue
            x, y = norm(v['d']), norm(w.get('d', {}))
            if x == y: same += 1
            else:
                bad.append((k, 'live only: ' + '; '.join(f'{q[0]} {q[1][:40]}=>{q[2][:60]}' for q in sorted(x - y)[:6]) + ' || ' + b + ' only: ' + '; '.join(f'{q[0]} {q[1][:40]}=>{q[2][:60]}' for q in sorted(y - x)[:6])))
        print(f'== {n}: {len(bad)} differ')
        if verbose:
            for k, m in bad: print('  ', k, '::', m)
    print('TOTAL', tot, 'same', same)
if __name__ == '__main__' and sys.argv[1] != 'cmp2':
    if sys.argv[1] == 'cmp': cmp(sys.argv[2], sys.argv[3], sys.argv[4:])
    else: run(sys.argv[1], sys.argv[2:])


def cmp2(a, b, names):
    """Per page: hover effects (property, from, to) seen on one site and never on the other, with where they were seen."""
    import collections
    tot = 0
    for n in names:
        try: A = json.load(open(f'{a}/{n}.hov.json')); B = json.load(open(f'{b}/{n}.hov.json'))
        except OSError: print(n, 'missing'); continue
        def trip(D):
            t = collections.defaultdict(list)
            for k, v in D.items():
                if k.startswith('__') or 'err' in v or (n == 'home' and k[:2] == 'H:'): continue
                for q in norm(v.get('d', {})): t[q].append(k)
            return t
        ta, tb = trip(A), trip(B)
        oa = [q for q in ta if q not in tb]; ob = [q for q in tb if q not in ta]
        tot += len(oa) + len(ob)
        print(f'== {n}: {a} only {len(oa)}, {b} only {len(ob)}')
        for q in sorted(oa): print(f'   {a:4} {q[0]} {q[1][:50]} => {q[2][:70]}  @ {", ".join(ta[q][:3])} (x{len(ta[q])})')
        for q in sorted(ob): print(f'   {b:4} {q[0]} {q[1][:50]} => {q[2][:70]}  @ {", ".join(tb[q][:3])} (x{len(tb[q])})')
    print('TOTAL', tot)
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'cmp2': cmp2(sys.argv[2], sys.argv[3], sys.argv[4:])
