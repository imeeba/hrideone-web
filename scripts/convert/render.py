"""Saves the rendered DOM (after scripts ran) and the page's style blocks of live pages.

Usage: python3 scripts/convert/render.py <out-dir> <path> [<path> ...]   e.g. "" about/ in-house/
One page at a time, on purpose: the live host is slow under parallel load.
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright

SITE = os.environ.get('HRI_LIVE', 'https://hrideone.com/')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36'
BLOCK = re.compile(r'googletagmanager|google-analytics|facebook|doubleclick|recaptcha|gstatic\.com/recaptcha|youtube\.com|ytimg')
GRAB = r"""()=>{
  // Style sources in document order: inline blocks, and linked Elementor files (their text is fetched below).
  const styles=[...document.querySelectorAll('style, link[rel=stylesheet]')].filter(s=>!s.closest('svg')).map(s=>s.tagName==='LINK'
    ? {id:s.id||'',href:s.href,css:''}
    : {id:s.id||'',inBody:!!s.closest('body'),css:s.textContent}).filter(s=>!s.href||!/wpml|cookieadmin|gf-local|fonts\\.googleapis|hri-g-fl/.test(s.id+' '+s.href));
  const chrome=[...document.querySelectorAll('[data-elementor-type=header],[data-elementor-type=footer]')].map(e=>e.dataset.elementorId);
  const vars={};const cs=getComputedStyle(document.documentElement);
  for(const sh of document.styleSheets){try{for(const r of sh.cssRules){if(r.style)for(const p of r.style){if(p.startsWith('--')&&!/^--(wp|e-|cookieadmin|swiper)/.test(p))vars[p]=cs.getPropertyValue(p).trim()}}}catch(e){}}
  return {html:document.documentElement.outerHTML,styles,vars,chrome,title:document.title,
    desc:(document.querySelector('meta[name=description]')||{}).content||'',
    og:(document.querySelector('meta[property="og:image"]')||{}).content||''};
}"""

CSS = {}

RECTS = r"""() => {
  const root = document.querySelector('[data-elementor-type="wp-page"]') || document.querySelector('main') || document.body;
  const box = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top + scrollY), Math.round(r.width), Math.round(r.height)]; };
  const out = { ids: {}, top: [], height: document.documentElement.scrollHeight };
  root.querySelectorAll('[data-id]').forEach((e) => { out.ids[e.getAttribute('data-id')] = box(e); });
  [...root.children].forEach((e) => out.top.push(box(e)));
  return out;
}"""


def slug(path):
    return path.strip('/').replace('/', '__') or 'home'

def main(out, paths):
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900}, user_agent=UA)
        pg.route(BLOCK, lambda r: r.abort())
        for path in paths:
            try:
                pg.goto(SITE + path, wait_until='load', timeout=60000)
                # Scroll through the page so lazy images and reveal-on-scroll states are in their final form.
                h = pg.evaluate('document.documentElement.scrollHeight')
                for y in range(0, h, 700):
                    pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(120)
                pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(500)
                d = pg.evaluate(GRAB)
                for st in d['styles']:
                    if st.get('href'):
                        if st['href'] not in CSS:
                            r = pg.request.get(st['href'])
                            CSS[st['href']] = r.text() if r.ok else ''
                        st['css'] = CSS[st['href']]
                # Where every Elementor element sits, on a desktop and on a phone: the converted page is checked against these.
                d['rects'] = {'1440': pg.evaluate(RECTS)}
                pg.screenshot(path=f'{out}/{slug(path)}.jpg', full_page=True, type='jpeg', quality=60)
                pg.set_viewport_size({'width': 390, 'height': 844})
                pg.wait_for_timeout(700)
                h = pg.evaluate('document.documentElement.scrollHeight')
                for y in range(0, h, 700):
                    pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(100)
                pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(400)
                d['rects']['390'] = pg.evaluate(RECTS)
                pg.screenshot(path=f'{out}/{slug(path)}.m.jpg', full_page=True, type='jpeg', quality=60)
                pg.set_viewport_size({'width': 1440, 'height': 900})
                # The page as the server sends it (before any script): build.py reads it to tell a class the
                # page really has from a state a script sets.
                raw = pg.request.get(SITE + path)
                if raw.ok:
                    open(f'{out}/{slug(path)}.raw.html', 'w').write(raw.text())
                json.dump(d, open(f'{out}/{slug(path)}.json', 'w'), ensure_ascii=False)
                print(slug(path), len(d['html']), len(d['styles']))
            except Exception as e:
                print('FAIL', path, str(e)[:200])
        b.close()

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
