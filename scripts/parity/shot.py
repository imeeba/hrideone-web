"""shot.py <spec> <side> <outdir> name...  : screenshots of every section of a page in every state, for image diff.

  spec   scripts/parity/specs/<spec>.json: sections and states, with one selector per side
  side   live | loc | stg | proto-loc | proto-stg (a key of "sides" in the spec)
  outdir folder for <name>/<width>/<state>.png and <name>/images.json

Rules that make two captures comparable pixel by pixel:
- one page load per width; states run in order and each one undoes itself
- after every step all running animations and transitions are finished (endless ones are held at their start)
- overlays that sit on top of the sections (header, cookie bar, floating button) are hidden, see "hide" in the spec
- "blank" in the spec lists parts that keep their room but are not drawn
- "unstick" in the spec lists parts that stay on screen while the page scrolls (a page menu): they are left where
  they start, so they are not drawn over the sections below
- "wake" in the spec (milliseconds): the pointer moves once after loading and the page gets that long to run
  scripts that wait for the first move
- the page's scroll padding is set to 0: with it a section a little lower than the screen is brought into view
  only in part, and the rest of its picture stays white
- with --images <baseline>/<name>/images.json every picture is served from the exact file the baseline side used,
  so a diff shows position and cropping, not a different resize of the same photo

Experiments (environment variables, for finding the cause of a diff; never for a baseline):
  SHOT_ONLY=<prefix>   only the states whose name starts with it (e.g. 00-rest)
  SHOT_PRE=<file.js>   a function evaluated in the page after load, before the first picture
  SHOT_ARGS="<flags>"  extra browser flags
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
SIZES = {1440: 900, 768: 1024, 390: 844}
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = '/tmp/shot-img'

SETTLE = """async()=>{
 await document.fonts.ready;
 // Motion written inside a drawing (SMIL) never ends: hold it at its start so two captures show the same frame.
 document.querySelectorAll('svg').forEach(s=>{try{s.pauseAnimations();s.setCurrentTime(0)}catch(e){}});
 await new Promise(r=>setTimeout(r,60));
 // Short animations and transitions are left to end by themselves (a browser paints a transition that was
 // cut short a little differently from one that ended); only what is long or endless is ended by hand.
 const left=a=>{try{const t=a.effect.getComputedTiming();return t.endTime-(a.currentTime||0)}catch(e){return Infinity}};
 for(let k=0;k<60&&document.getAnimations().some(a=>a.playState==='running'&&left(a)<5000);k++)await new Promise(r=>setTimeout(r,100));
 for(let k=0;k<3;k++){
  document.getAnimations().forEach(a=>{try{a.finish()}catch(e){try{a.currentTime=0;a.pause()}catch(_){}}});
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 }
}"""

SCROLL = """async()=>{
 const H=()=>document.documentElement.scrollHeight;
 for(let y=0;y<H();y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}
 scrollTo(0,H());await new Promise(r=>setTimeout(r,400));scrollTo(0,0);await new Promise(r=>setTimeout(r,300));
 await Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r;setTimeout(r,8000)})));
}"""

IMAGES = """()=>{
 const out={};const add=u=>{if(!u||u.startsWith('data:'))return;out[u]=1};
 document.querySelectorAll('img').forEach(i=>add(i.currentSrc||i.src));
 document.querySelectorAll('*').forEach(e=>{const b=getComputedStyle(e).backgroundImage;(b.match(/url\\(["']?([^"')]+)["']?\\)/g)||[]).forEach(m=>add(m.replace(/^url\\(["']?/,'').replace(/["']?\\)$/,'')))});
 return Object.keys(out)}"""


def stem(url):
    """Name of an upload without size, scale or copy-number suffix."""
    name = url.split('?')[0].rsplit('/', 1)[-1]
    name = re.sub(r'\.(webp|jpe?g|png|avif|gif|svg)$', '', name, flags=re.I)
    # WordPress adds "-scaled", a size, or a copy number ("-1") when it stores a file; a local copy can carry
    # several of them in a row (photo-1536x1024-1-1024x683), so strip until nothing is left to strip.
    while True:
        short = re.sub(r'-(\d+x\d+|scaled|\d)$', '', name)
        if short == name:
            return name.lower()
        name = short


def whole(url, sized=True):
    """Name of an upload as it stands, without its extension; with sized=False also without a size at its end.
    Photos numbered by hand (trainer-1, trainer-2) are different photos, so this name is tried first."""
    name = re.sub(r'\.(webp|jpe?g|png|avif|gif|svg)$', '', url.split('?')[0].rsplit('/', 1)[-1], flags=re.I).lower()
    return name if sized else re.sub(r'-\d+x\d+$', '', name)


def folder(url):
    """The month an upload is stored under (2025/12/)."""
    found = re.search(r'/uploads/(\d{4}/\d{2}/)', url)
    return found.group(1) if found else ''


def exact(url):
    """Name of an upload with its size kept: only the extension, "-scaled" and a copy number are dropped."""
    name = re.sub(r'\.(webp|jpe?g|png|avif|gif|svg)$', '', url.split('?')[0].rsplit('/', 1)[-1], flags=re.I)
    return re.sub(r'-(scaled|\d)$', '', name).lower()


def cached(url):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + os.path.splitext(url.split('?')[0])[1])
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, 'wb') as f:
            f.write(r.read())
    return path


def sel(step, side_key):
    v = step.get(side_key)
    if v is None:
        v = step.get('sel')
    return v


def run_steps(pg, steps, key):
    for st in steps:
        s = sel(st, key)
        op = st['op']
        if op in ('hover', 'click'):
            # An element that never stops moving (a button with an endless glow) is never "stable":
            # after a short wait, scroll to it directly.
            try:
                pg.locator(s).first.scroll_into_view_if_needed(timeout=4000)
            except Exception:
                pg.locator(s).first.evaluate("e => e.scrollIntoView({block: 'center'})")
                pg.wait_for_timeout(300)
        if op == 'hover':
            pg.locator(s).first.hover(force=True)
        elif op == 'click':
            pg.locator(s).first.click(force=True)
        elif op == 'js':
            pg.evaluate(s)
        elif op == 'away':
            pg.mouse.move(1, 1)
        elif op == 'scroll':
            pg.evaluate('y=>scrollTo(0,document.documentElement.scrollHeight*y)', st['y'])
        elif op == 'focus':
            pg.keyboard.press('Tab')
            pg.locator(s).first.focus()
        pg.wait_for_timeout(st.get('wait', 500))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = [a for a in sys.argv[1:] if a.startswith('--')]
    spec_name, side, out = args[0], args[1], args[2]
    names = args[3:]
    spec = json.load(open(os.path.join(HERE, 'specs', spec_name + '.json'), encoding='utf-8'))
    conf = spec['sides'][side]
    key = conf['key']
    widths = [int(o.split('=')[1]) for o in opts if o.startswith('--width=')] or list(SIZES)
    base_dir = next((o.split('=', 1)[1] for o in opts if o.startswith('--images=')), None)
    hide = ','.join(spec['hide'])
    # Parts that keep their room but are not drawn (a map from another site is never the same twice).
    blank = ','.join(spec.get('blank', [])) or '.hri-parity-none'
    unstick = ','.join(spec.get('unstick', [])) or '.hri-parity-none'
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--font-render-hinting=none'] + os.environ.get('SHOT_ARGS', '').split())
        for name in names:
            url = conf['base'] + conf['path'].replace('{name}', name)
            for w in widths:
                # The baseline's own picture files at this width (a narrow screen gets a smaller file from srcset).
                swap, same, named, full = {}, {}, {}, {}
                if base_dir:
                    listed = os.path.join(base_dir, name, f'images-{w}.json')
                    if not os.path.exists(listed):
                        listed = os.path.join(base_dir, name, 'images.json')
                    for u in json.load(open(listed)):
                        # Live can show two sizes of one photo (photo.webp and photo-768x512.webp). A request for
                        # exactly one of them gets that one; any other size of the photo gets the plain file.
                        # Two folders can hold different photos of the same name: the whole path is tried first.
                        full[folder(u) + whole(u)] = u
                        same[exact(u)] = u
                        named[whole(u)] = u
                        if stem(u) not in swap or len(u) < len(swap[stem(u)]):
                            swap[stem(u)] = u
                ctx = b.new_context(viewport={'width': w, 'height': SIZES[w]}, user_agent=UA, device_scale_factor=1)
                pg = ctx.new_page()
                pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' else r.fallback())
                if swap:
                    def serve(route):
                        asked = route.request.url
                        u = full.get(folder(asked) + whole(asked)) or full.get(folder(asked) + whole(asked, False)) or named.get(whole(asked)) or named.get(whole(asked, False)) or same.get(exact(asked)) or swap.get(stem(asked))
                        if u and route.request.resource_type == 'image':
                            try:
                                return route.fulfill(path=cached(u))
                            except Exception:
                                pass
                        return route.fallback()
                    pg.route(re.compile(r'\.(webp|jpe?g|png|avif)(\?.*)?$', re.I), serve)
                errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
                d = os.path.join(out, name, str(w))
                os.makedirs(d, exist_ok=True)
                try:
                    pg.goto(url, wait_until='load', timeout=120000)
                    pg.wait_for_timeout(1500)
                    if spec.get('wake'):
                        # Live holds its page scripts back until the visitor first moves (a cache plugin does):
                        # without this the parts a script draws stay empty.
                        pg.mouse.move(240, 300)
                        pg.mouse.move(260, 320)
                        pg.wait_for_timeout(spec['wake'])
                    # scroll-margin off: a section that is also a jump target would be shot from another scroll position
                    pg.add_style_tag(content=f'{hide}{{display:none!important}} {blank}{{visibility:hidden!important}} {unstick}{{position:relative!important;top:auto!important}} html{{scroll-behavior:auto!important;scroll-padding:0!important}} *{{caret-color:transparent!important;scroll-margin:0!important}}')
                    if os.environ.get('SHOT_PRE'):
                        pg.evaluate(open(os.environ['SHOT_PRE'], encoding='utf-8').read())  # an experiment: change the page first
                    pg.evaluate(SCROLL)
                    if not base_dir:
                        json.dump(pg.evaluate(IMAGES), open(os.path.join(out, name, f'images-{w}.json'), 'w'), indent=0)
                    n = 0
                    for state in spec['states']:
                        if w not in state.get('widths', list(SIZES)) or not state['name'].startswith(os.environ.get('SHOT_ONLY', '')):
                            continue
                        if name not in state.get('pages', [name]):
                            continue                       # a state only some pages of the template have
                        try:
                            run_steps(pg, state.get('do', []), key)
                            pg.evaluate(SETTLE)
                            for sec in state['shoot']:
                                s = spec['sections'][sec][key]
                                loc = pg.locator(s).first
                                if spec.get('optional') and not (pg.locator(s).count() and loc.evaluate('e=>e.getClientRects().length>0')):
                                    continue               # pages of this template differ in their sections
                                loc.scroll_into_view_if_needed()
                                pg.evaluate(SETTLE)
                                loc.screenshot(path=os.path.join(d, f"{state['name']}--{sec}.png"), animations='allow', caret='hide')
                                n += 1
                            run_steps(pg, state.get('undo', []), key)
                            pg.evaluate(SETTLE)
                        except Exception as e:
                            print('  STATE FAIL', name, w, state['name'], str(e)[:160], flush=True)
                    print(side, name, w, n, 'shots', ('errors: ' + '; '.join(errs[:3])) if errs else '', flush=True)
                except Exception as e:
                    print(side, name, w, 'FAIL', str(e)[:200], flush=True)
                ctx.close()
                if conf.get('slow'):
                    time.sleep(3)
        b.close()


if __name__ == '__main__':
    main()
