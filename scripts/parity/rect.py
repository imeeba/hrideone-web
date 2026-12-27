"""rect.py <spec> <side> <name> <width> <root> <sel> [<sel> ...]

Boxes of elements, measured from the top left of <root>, after the page has been scrolled once and its
animations have ended. Use it on both sides of a spec to find which box moved when an image diff fails:
    rect.py course-inhouse live b2b-selling-masterclass 1440 '#crsx .rs' '.ring' '.ring svg' 'h2'
    rect.py course-inhouse loc  b2b-selling-masterclass 1440 '.crs-reasons' '.crs-ring' 'h2'
A selector is looked up inside <root>; add '@prop,prop' to print computed styles too.
"""
import json, os, sys
from playwright.sync_api import sync_playwright
import shot

JS = """([root,sels])=>{const R=document.querySelector(root);if(!R)return 'no root';const o=R.getBoundingClientRect();
 return sels.map(s=>{const [sel,props]=s.split('@');const e=sel==='.'?R:R.querySelector(sel);if(!e)return s+'  (none)';const r=e.getBoundingClientRect(),c=getComputedStyle(e);
 const f=n=>Math.round(n*100)/100;return s.padEnd(34)+' x '+f(r.x-o.x)+' y '+f(r.y-o.y)+' w '+f(r.width)+' h '+f(r.height)+(props?'  '+props.split(',').map(p=>p+': '+c.getPropertyValue(p)).join('; '):'')})}"""

spec_name, side, name, width, root = sys.argv[1:6]
spec = json.load(open(os.path.join(shot.HERE, 'specs', spec_name + '.json'), encoding='utf-8'))
conf = spec['sides'][side]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--font-render-hinting=none'])
    pg = b.new_context(viewport={'width': int(width), 'height': shot.SIZES[int(width)]}, user_agent=shot.UA, device_scale_factor=1).new_page()
    pg.goto(conf['base'] + conf['path'].replace('{name}', name), wait_until='load', timeout=180000)
    pg.wait_for_timeout(1500)
    pg.evaluate(shot.SCROLL)
    pg.evaluate(shot.SETTLE)
    out = pg.evaluate(JS, [root, sys.argv[6:]])
    print(out if isinstance(out, str) else '\n'.join(out))
    b.close()
