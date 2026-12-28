#!/usr/bin/env python3
"""Builds a clean-block In-House course page from the live page.

    python3 scripts/clean/course.py <slug> [<slug> ...]        writes content/pages/proto__<slug>.html

It reads the *content* of the live page (words, pictures, drawings, links) and writes the page again as
core blocks in the shape docs/CLEAN-BLOCKS.md describes. It copies no class, wrapper or style of the live
markup: the look comes from assets/css/course-inhouse.css alone. The markup is written by the WordPress
editor itself (wp.blocks.serialize in the local test site), so every block is valid by construction.

Needs the local test site (scripts/local-setup.sh). The live page is kept in /tmp/clean-cache so a second
run does not load it again; delete the file to read the live page afresh.
"""
import json
import os
import re
import sys
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOCAL = os.environ.get('HRI_LOCAL', 'http://127.0.0.1:8899/wp/')
LIVE = 'https://hrideone.com/courses/%s/'
CACHE = '/tmp/clean-cache'
# 'proto' writes the hidden trial pages; CLEAN_PARENT=courses writes the real course pages (content/pages/courses__*).
PARENT = os.environ.get('CLEAN_PARENT', 'proto')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36'
GRAB = """()=>({html:document.querySelector('#crsx').outerHTML,title:document.title,
 desc:(document.querySelector('meta[name=description]')||{}).content||''})"""
SERIALIZE = """(tree)=>{const mk=([n,a,i])=>wp.blocks.createBlock(n,a,i.map(mk));const s=wp.blocks.serialize(tree.map(mk));
 const bad=[];const walk=l=>l.forEach(x=>{if(!x.isValid||x.name==='core/missing')bad.push(x.name+' '+(x.originalContent||'').slice(0,160));walk(x.innerBlocks)});walk(wp.blocks.parse(s));return [s,bad]}"""
KEEP = {'strong', 'b', 'em', 'i', 'br', 'a', 'mark', 'sup', 'sub', 'u'}


class Page:
    def __init__(self, slug, data):
        self.slug = slug
        self.data = data
        self.soup = BeautifulSoup(data['html'], 'html.parser')
        self.images = {}

    # --- small helpers -------------------------------------------------------------------------
    def image_id(self, url):
        for key, value in self.images.items():
            if value['url'] == url:
                return int(key)
        key = 990001 + len(self.images)
        self.images[str(key)] = {'url': url}
        return key

    def rich(self, el):
        """Inner HTML of a text element, with only the inline tags an editor can make."""
        el = BeautifulSoup(el.decode_contents(), 'html.parser')
        for node in el.find_all(True):
            if node.decomposed:
                continue
            if node.name == 'span' and 'hl' in (node.get('class') or []):
                if not node.get_text(strip=True):
                    node.decompose()
                    continue
                node.name = 'mark'
                node.attrs = {}
            elif node.name == 'svg' or (node.name == 'span' and node.find('svg')):
                node.decompose()
            elif node.name not in KEEP:
                node.unwrap()
            elif node.name == 'a':
                node.attrs = {k: v for k, v in node.attrs.items() if k in ('href', 'target', 'rel')}
            else:
                node.attrs = {}
        return re.sub(r'\s+', ' ', str(el)).strip()

    def p(self, el, cls=None):
        attrs = {'content': self.rich(el)}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def h(self, el, level, cls=None):
        attrs = {'content': self.rich(el), 'level': level}
        if cls:
            attrs['className'] = cls
        return ['core/heading', attrs, []]

    @staticmethod
    def group(cls, inner, tag=None, **more):
        attrs = {'className': cls, 'layout': {'type': 'default'}}
        if tag:
            attrs['tagName'] = tag
        attrs.update(more)
        return ['core/group', attrs, inner]

    @staticmethod
    def svg(el, cls):
        drawing = el.find('svg') if el.name != 'svg' else el
        for node in [drawing] + drawing.find_all(True):
            style = node.get('style') or ''
            if '--' in style and 'var(--vs' not in style:
                del node['style']                      # a length the page script measures
        return ['hri/svg', {'code': str(drawing), 'className': cls}, []]

    def picture(self, img, cls=None, href=None):
        url = urljoin(LIVE % self.slug, img['src'])
        attrs = {'url': url, 'alt': img.get('alt', ''), 'id': self.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'custom' if href else 'none'}
        if cls:
            attrs['className'] = cls
        if href:
            attrs['href'] = re.sub(r'^https?://hrideone\.com', '', href)
        return ['core/image', attrs, []]

    def button(self, el, cls=''):
        text = self.rich(el)
        if el.name == 'button':
            return ['core/button', {'text': text, 'tagName': 'button', 'className': ('crs-ask ' + cls).strip()}, []]
        attrs = {'text': text, 'url': el['href']}
        if cls:
            attrs['className'] = cls
        if el.get('target'):
            attrs['linkTarget'] = '_blank'
            attrs['rel'] = 'noopener'
        return ['core/button', attrs, []]

    def cover(self, section, cls, inner):
        url = re.search(r"url\(['\"]?([^'\")]+)", section.select_one('.bg')['style']).group(1)
        return ['core/cover', {'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': True, 'hasParallax': True, 'tagName': 'section', 'className': cls, 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, inner]

    # --- sections ------------------------------------------------------------------------------
    def hero(self, s):
        text = self.group('crs-hero__text', [
            self.p(s.select_one('.ey'), 'crs-eyebrow'),
            self.h(s.select_one('h1'), 1),
            self.p(s.select_one('.tg'), 'crs-hero__tag'),
            ['core/buttons', {}, [self.button(s.select_one('button.btn'), 'is-style-arrow')]],
        ])
        return self.cover(s, 'crs-hero', [text, self.picture(s.select_one('.po img'), 'crs-hero__poster')])

    def concept(self, s):
        text = self.group('crs-concept__text', [
            # Not every course opens with a lead line (Strategic Selling has none).
            *([self.p(s.select_one('.lead'), 'crs-lead')] if s.select_one('.lead') else []),
            self.group('crs-clip', [self.p(p) for p in s.select('.tx > p') if p.get_text(strip=True)]),
        ])
        return self.group('crs-concept', [text, self.svg(s.select_one('.viz'), 'crs-viz')], 'section', templateLock='contentOnly')

    def problems(self, s):
        cards = []
        for card in s.select('.cd'):
            front, back = card.select('.fc')
            cards.append(['hri/problem-card', {
                'frontLabel': front.select_one('.tag').get_text(strip=True),
                'backLabel': back.select_one('.tag').get_text(strip=True),
            }, [
                self.picture(front.select_one('img')),
                self.h(front.select_one('h3'), 3), self.p(front.select_one('p')),
                self.h(back.select_one('h3'), 3), self.p(back.select_one('p')),
            ]])
        toggle = ['core/buttons', {'className': 'crs-toggle'}, [
            ['core/button', {'text': b.get_text(strip=True), 'tagName': 'button'}, []] for b in s.select('.tgl button')]]
        return self.group('crs-problems', [
            self.p(s.select_one('.kk'), 'crs-kicker'),
            self.group('crs-head', [self.h(s.select_one('h2'), 2), toggle]),
            self.group('crs-cards', cards),
        ], 'section', templateLock='contentOnly')

    def outcomes(self, s):
        items = [self.group('crs-outcome', [self.h(o.select_one('h3'), 3), self.p(o.select_one('p'))]) for o in s.select('.o')]
        return self.group('crs-outcomes', [
            self.p(s.select_one('.kk'), 'crs-kicker'), self.h(s.select_one('h2'), 2), self.p(s.select_one('.intro'), 'crs-intro'),
            self.svg(s.select_one('.crv'), 'crs-curve'),
            self.group('crs-outcomes__list', items),
        ], 'section', templateLock='contentOnly')

    def reasons(self, s):
        ring = s.select_one('.ring')
        for seg in ring.select('.sg'):                 # the page script lights the first one itself
            seg['stroke'], seg['stroke-width'] = 'rgba(255,255,255,.14)', '12'
        items = [self.group('crs-reason', [self.h(li.select_one('h3'), 3), self.p(li.select_one('p'))]) for li in s.select('.rsl > li')]
        body = self.group('crs-reasons__body', [
            self.p(s.select_one('.kk'), 'crs-kicker'), self.h(s.select_one('h2'), 2), self.p(s.select_one('.intro'), 'crs-intro')] + items)
        return self.group('crs-reasons', [self.svg(ring, 'crs-ring'), body], 'section', templateLock='contentOnly')

    def answer(self, el):
        blocks = []
        for node in el.find_all(recursive=False):
            if node.name in ('ul', 'ol'):
                blocks.append(['core/list', {'ordered': node.name == 'ol'}, [['core/list-item', {'content': self.rich(li)}, []] for li in node.find_all('li', recursive=False)]])
            elif node.get_text(strip=True):
                blocks.append(self.p(node))
        return blocks or [['core/paragraph', {'content': el.get_text(' ', strip=True)}, []]]

    def faq(self, s):
        rows = []
        for i, item in enumerate(s.select('.elementor-accordion-item')):
            attrs = {'summary': self.rich(item.select_one('.elementor-accordion-title')), 'name': 'faq'}
            if i == 0:
                attrs['showContent'] = True
            rows.append(['core/details', attrs, self.answer(item.select_one('.elementor-tab-content'))])
        return self.group('crs-faq', [
            self.p(s.select_one('.kk'), 'crs-kicker'), self.h(s.select_one('h2'), 2),
            self.group('crs-faq__list', rows, templateLock=False),
        ], 'section', templateLock='contentOnly')

    def cta(self, s):
        styles = {'ln': 'is-style-line', 'ol': 'is-style-outline'}
        buttons = [self.button(b, next((v for k, v in styles.items() if k in b.get('class', [])), '')) for b in s.select('.bt > *')]
        return self.cover(s, 'crs-cta', [
            self.p(s.select_one('.kk'), 'crs-kicker'), self.h(s.select_one('h2'), 2), self.p(s.select_one('.sub'), 'crs-cta__sub'),
            ['core/buttons', {}, buttons],
        ])

    def related(self, s):
        cards = []
        for link in s.select('a[href]'):
            img = link.find('img')
            if img:
                cards.append(self.picture(img, href=link['href']))
        # Ten live pages still show these cards with the old posts widget, which draws the picture 1px off.
        # Jimmi chose one look for all 15 pages (28 Dec 2026, exception 5), so the widget is not copied.
        return self.group('crs-related', [self.h(s.select_one('h2'), 2)] + cards, 'section', templateLock='contentOnly')

    def tree(self):
        parts = (('hero', self.hero), ('cp', self.concept), ('pb', self.problems), ('oc2', self.outcomes),
                 ('rs', self.reasons), ('fq', self.faq), ('cta', self.cta), ('rl', self.related))
        out = []
        for cls, make in parts:
            section = self.soup.select_one('#crsx > section.' + cls)
            if section is None:
                print('  no section', cls)
                continue
            out.append(make(section))
        return out

    def header(self):
        title = re.sub(r'\s+', ' ', self.soup.select_one('.hero h1').get_text(' ', strip=True))
        head = {
            'title': title, 'slug': self.slug, 'seoTitle': self.data['title'], 'parent': PARENT, 'parentTitle': 'Prototype',
            'excerpt': self.data['desc'], 'featured': self.soup.select_one('.hero .po img')['src'],
            'template': 'page-course-inhouse', 'images': self.images,
        }
        if PARENT != 'proto':
            del head['parentTitle']
            # The page being replaced keeps its excerpt (course lists show it).
            old = os.path.join(ROOT, 'content', 'pages', f'{PARENT}__{self.slug}.html')
            if os.path.exists(old):
                was = re.match(r'<!-- hri-page (\{.*?\}) -->', open(old, encoding='utf-8').readline())
                if was and json.loads(was.group(1)).get('excerpt'):
                    head['excerpt'] = json.loads(was.group(1))['excerpt']
        return head


def count(tree, acc=None):
    acc = {} if acc is None else acc
    for name, _, inner in tree:
        acc[name] = acc.get(name, 0) + 1
        count(inner, acc)
    return acc


def main(slugs):
    os.makedirs(CACHE, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        live = browser.new_page(user_agent=UA, viewport={'width': 1440, 'height': 900})
        editor = browser.new_page()
        editor.goto(LOCAL + 'wp-login.php')
        editor.fill('#user_login', 'admin')
        editor.fill('#user_pass', 'admin')
        editor.click('#wp-submit')
        editor.wait_for_load_state()
        editor.goto(LOCAL + 'wp-admin/post-new.php?post_type=page', wait_until='domcontentloaded')
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/problem-card')&&wp.blocks.getBlockType('core/cover')", timeout=90000)
        for slug in slugs:
            cache = os.path.join(CACHE, slug + '.json')
            if not os.path.exists(cache):
                live.goto(LIVE % slug, wait_until='domcontentloaded', timeout=180000)
                live.wait_for_selector('#crsx section.rl', timeout=120000)
                live.wait_for_timeout(1500)
                json.dump(live.evaluate(GRAB), open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
            page = Page(slug, json.load(open(cache, encoding='utf-8')))
            tree = page.tree()
            markup, bad = editor.evaluate(SERIALIZE, tree)
            for line in bad:
                print('  INVALID', line)
            leftovers = sorted(set(re.findall(r'\b(?:elementor|e-con|el-)[\w-]*', markup)))
            if leftovers:
                print('  ELEMENTOR CLASSES', leftovers[:8])
            path = os.path.join(ROOT, 'content', 'pages', f'{PARENT}__{slug}.html')
            with open(path, 'w', encoding='utf-8') as out:
                out.write('<!-- hri-page ' + json.dumps(page.header(), ensure_ascii=False) + ' -->\n' + markup + '\n')
            blocks = count(tree)
            total = sum(blocks.values())
            print(f'{slug}: {total} blocks, {blocks.get("core/group", 0)} groups ({100 * blocks.get("core/group", 0) / total:.0f}%), {len(bad)} invalid, {len(markup)} bytes')
        browser.close()


if __name__ == '__main__':
    main(sys.argv[1:])
