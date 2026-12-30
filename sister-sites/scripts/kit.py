"""Shared by one7.py and tenx.py: reads a frozen copy of a live page and writes clean blocks.

The content of the live page (words, links, pictures) is written again as core blocks and a few blocks of the
hri-blocks plugin; no class, wrapper or style of the live markup is copied. The markup itself is written by the
WordPress editor of the local test site, so every block is valid.
"""
import collections
import json
import os
import re

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOM = os.environ.get('SISTER_DOM', '/mnt/project-files/parity-baseline/sister-dom-2026-12-30')
KEEP = {'strong', 'b', 'em', 'i', 'br', 'a', 'small', 'sup', 'sub'}
SERIALIZE = """(tree)=>{const mk=([n,a,i])=>wp.blocks.createBlock(n,a,(i||[]).map(mk));const s=wp.blocks.serialize(tree.map(mk));
 const bad=[];const walk=l=>l.forEach(x=>{if(!x.isValid||x.name==='core/missing')bad.push(x.name+' '+(x.originalContent||'').slice(0,160));walk(x.innerBlocks)});walk(wp.blocks.parse(s));return [s,bad]}"""


def load(name):
    return BeautifulSoup(open(os.path.join(DOM, name + '.html'), encoding='utf-8').read(), 'lxml')


def words(el):
    return re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip()


def rich(el, site=''):
    """Inner HTML with only the inline tags an editor can make; links into the same site lose the domain."""
    el = BeautifulSoup(el.decode_contents(), 'html.parser')
    for node in el.find_all(True):
        if node.name not in KEEP:
            node.unwrap()
            continue
        keep = {'href', 'target', 'rel'} if node.name == 'a' else set()
        node.attrs = {k: (' '.join(v) if isinstance(v, list) else v) for k, v in node.attrs.items() if k in keep}
        if node.name == 'a' and site:
            node['href'] = re.sub(r'^https?://' + re.escape(site), '', node['href'])
    return re.sub(r'\s+', ' ', str(el)).replace('<br/>', '<br>').strip()


def phrases(el):
    """A heading whose phrases live keeps on one line each (span.n): the space inside a phrase becomes non-breaking."""
    parts = el.select('span.n')
    return ' '.join(words(p).replace(' ', '\u00a0') for p in parts)


def group(cls, inner, tag='div', **attrs):
    return ['core/group', dict({'className': cls, 'tagName': tag, 'layout': {'type': 'default'}}, **attrs), inner]


def section(cls, inner, **attrs):
    """A section: its words, links and pictures can be edited, its layout cannot."""
    return group('dk-section ' + cls, inner, 'section', templateLock='contentOnly', **attrs)


def h(text, level=2, cls=None, **attrs):
    return ['core/heading', dict({'content': text, 'level': level}, **({'className': cls} if cls else {}), **attrs), []]


def p(text, cls=None):
    return ['core/paragraph', dict({'content': text}, **({'className': cls} if cls else {})), []]


def button(text, url, outline=False, cls=None, blank=False):
    names = ' '.join(x for x in ('is-style-outline' if outline else '', cls or '') if x)
    attrs = {'text': text, 'url': url}
    if names:
        attrs['className'] = names
    if blank:
        attrs.update({'linkTarget': '_blank', 'rel': 'noopener'})
    return ['core/button', attrs, []]


def buttons(items, cls=''):
    return ['core/buttons', {'className': ('dk-buttons ' + cls).strip()}, items]


def columns(items, cls=''):
    return ['core/columns', {'className': ('dk-pair ' + cls).strip(), 'isStackedOnMobile': False}, [['core/column', {'className': c} if c else {}, inner] for c, inner in items]]


def image(img, cls=None, size='full', href=None):
    attrs = {'url': img['src'], 'alt': img.get('alt', ''), 'sizeSlug': size, 'linkDestination': 'none'}
    found = re.search(r'wp-image-(\d+)', ' '.join(img.get('class', [])))
    if found:
        attrs['id'] = int(found.group(1))
    if cls:
        attrs['className'] = cls
    if href:
        attrs.update({'href': href, 'linkDestination': 'custom'})
    return ['core/image', attrs, []]


def pictures(items, cls, size='full', **attrs):
    """A gallery: items are (live picture, caption) pairs."""
    inner = []
    for img, caption in items:
        block = image(img, size=size)
        if caption:
            block[1]['caption'] = caption
        block[1].update(attrs)
        inner.append(block)
    return ['core/gallery', {'className': cls, 'linkTo': 'none', 'imageCrop': False, 'sizeSlug': size}, inner]


def svg(el, cls=None, label=None):
    """The drawing without live's class on the outside; parts inside keep the short names the script uses."""
    code = str(el)
    for low, right in (('viewbox', 'viewBox'), ('radialgradient', 'radialGradient'), ('lineargradient', 'linearGradient'), ('clippath', 'clipPath'), ('attributename', 'attributeName'), ('calcmode', 'calcMode'), ('keysplines', 'keySplines'), ('keytimes', 'keyTimes'), ('repeatcount', 'repeatCount')):
        code = re.sub(r'(?<=[\s<\/])' + low + r'(?=[\s=>])', right, code)
    head, body = re.match(r'(<svg[^>]*>)(.*)', code, re.S).groups()
    head = '<svg xmlns="http://www.w3.org/2000/svg" ' + re.search(r'viewBox="[^"]*"', head).group(0) + '>'
    attrs = {'code': head + body}
    if cls:
        attrs['className'] = cls
    if label:
        attrs['label'] = label
    return ['hri/svg', attrs, []]


def count(tree):
    total = collections.Counter()
    for name, _, inner in tree:
        total[name] += 1
        total += count(inner or [])
    return total


def write(site, port, pages):
    """pages: { file name: (settings, tree) } → sister-sites/content/<site>/<file name>.html"""
    folder = os.path.join(ROOT, 'content', site)
    os.makedirs(folder, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        editor = browser.new_page()
        local = f'http://127.0.0.1:{port}/wp/'
        editor.goto(local + 'wp-login.php')
        editor.fill('#user_login', 'admin')
        editor.fill('#user_pass', 'admin')
        editor.click('#wp-submit')
        editor.wait_for_load_state()
        editor.goto(local + 'wp-admin/post-new.php?post_type=page', wait_until='domcontentloaded')
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/form')&&wp.blocks.getBlockType('core/gallery')", timeout=60000)
        for name, (settings, tree) in pages.items():
            markup, bad = editor.evaluate(SERIALIZE, tree)
            for line in bad:
                print('  INVALID', line)
            left = sorted(set(re.findall(r'\b(?:elementor|e-con|eicon)[\w-]*', markup)))
            if left:
                print('  LIVE CLASSES', left[:8])
            os.makedirs(os.path.dirname(os.path.join(folder, name)), exist_ok=True)
            with open(os.path.join(folder, name + '.html'), 'w', encoding='utf-8') as out:
                out.write('<!-- hri-page ' + json.dumps(settings, ensure_ascii=False) + ' -->\n' + markup + '\n')
            blocks = count(tree)
            total = sum(blocks.values())
            print(f'{name}: {total} blocks, {blocks["core/group"]} groups ({100 * blocks["core/group"] / total:.0f}%), {len(bad)} invalid, {len(markup)} bytes')
        browser.close()
