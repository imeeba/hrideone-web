#!/usr/bin/env python3
"""Builds the clean-block page "Transformation Solutions" (the page above the four Strategy pages) from live.

    python3 scripts/clean/grand.py transformation-solutions      writes content/pages/<slug>.html

Same rules as strategy.py, whose opening picture and closing line it reuses: the *content* of the live page
(words, drawings, links, pictures) is written again as core blocks, and no class, wrapper or style of the
live markup is copied. The look comes from assets/css/src/strategy.css (components stats, quote, diagram,
pillars, partners); the markup is written by the WordPress editor of the local test site.

The live page is read from /tmp/ts-cache/<slug>.json (kept by an earlier run), or from the frozen copy named
by STRATEGY_DOM; without either it is loaded from hrideone.com.
"""
import json
import os
import re
import sys

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import course
import strategy
from course import count
from strategy import CACHE, FROZEN, GRAB, ROOT, UPLOADS, Strategy

LIVE = 'https://hrideone.com/%s/'
PICTURES = {
    'transformation-solutions': {
        'hero': '2026/09/8291.webp',
        'pillars': ['2026/09/8291.webp', '2026/09/103088.webp', '2026/09/7380.webp', '2026/09/10002.webp'],
    },
}
# Names inside the drawing: live's → ours.
DRAWING = {'ga-node': 'ts-diagram__node', 'ga-nn': 'ts-diagram__number', 'ga-nl': 'ts-diagram__name', 'ga-ns': 'ts-diagram__sub',
           'ga-spin': 'ts-diagram__ring'}


def local(href):
    return re.sub(r'^https?://hrideone\.com', '', href)


class Grand(Strategy):
    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def stats(self, s):
        """Each figure is two paragraphs, the number with its unit and the line under it; the grid pairs them."""
        inner = []
        for stat in s.select('.ga-stat'):
            title = stat.select_one('.ga-n .elementor-heading-title')
            unit = title.find('small')
            unit_text = self.text(unit)
            unit.decompose()
            inner.append(self.make('%s<em>%s</em>' % (self.text(title), unit_text), 'ts-stat'))
            inner.append(self.p(stat.select_one('.ga-l p'), 'ts-stat__line'))
        return self.group('ts-stats', inner, 'section', templateLock='contentOnly')

    def quote(self, s):
        left = s.select('.ga-ql .ga-qp p')
        chips = []
        for a in s.select('.ga-qch a.ga-qc'):
            parts = [self.text(a.select_one(k)) for k in ('.ga-qn', '.ga-qe', '.ga-qt')]
            chips.append(self.make('<a href="%s"><em>%s</em><mark>%s</mark><strong>%s</strong></a>' % ((local(a['href']),) + tuple(parts)), 'ts-chip'))
        return self.group('ts-quote', [
            self.p(s.select_one('.ga-ql .ga-kick .elementor-heading-title'), 'ts-kicker'),
            self.p(left[0]),
            self.p(left[1], 'ts-quote__note'),
            self.h(s.select_one('.ga-q h2'), 2),
            self.group('ts-chips', chips),
        ], 'section', templateLock='contentOnly')

    def diagram(self, s):
        drawing = s.select_one('svg.ga-dia')
        del drawing['class']
        for node in drawing.find_all(True):
            classes = [DRAWING[c] for c in node.get('class', []) if c in DRAWING]
            for name in [k for k in node.attrs if k == 'class' or k.startswith('data-')]:
                del node[name]
            if classes:
                node['class'] = classes
        return self.group('ts-diagram', [
            self.p(s.select_one('.ga-kick .elementor-heading-title'), 'ts-kicker'),
            self.h(s.select_one('.ga-dt h2'), 2),
            self.p(s.select_one('.ga-dp p')),
            self.svg(drawing, 'ts-diagram__drawing'),
        ], 'section', templateLock='contentOnly')

    def pillars(self, s):
        """Four picture cards. The heading holds the link; the style sheet stretches it over the whole card."""
        cards = []
        for a, path in zip(s.select('a.ga-pc'), PICTURES[self.slug]['pillars']):
            url = UPLOADS + path
            title = self.text(a.select_one('.ga-ct h3'))
            cards.append(['core/cover', {'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': True, 'isRepeated': True,
                                         'className': 'ts-pillar', 'layout': {'type': 'default'}}, [
                self.p(a.select_one('.ga-num .elementor-heading-title'), 'ts-pillar__number'),
                ['core/heading', {'content': '<a href="%s">%s</a>' % (local(a['href']), title), 'level': 3}, []],
                self.p(a.select_one('.ga-cp p')),
                self.p(a.select_one('.ga-ex .elementor-heading-title'), 'ts-pillar__more'),
            ]])
        return self.group('ts-pillars', cards, 'section', templateLock='contentOnly')

    def partners(self, s):
        logos, seen = [], set()
        for img in s.select('.gallery-item img'):
            url = re.sub(r'\.webp$', '.png', img['src']) if os.environ.get('GRAND_PNG') else img['src']
            if url in seen:
                continue
            seen.add(url)
            logos.append(['core/image', {'url': url, 'alt': img.get('alt', ''), 'id': self.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'none'}, []])
        return self.group('ts-partners', [
            self.p(s.select_one('.ga-kick .elementor-heading-title'), 'ts-kicker'),
            self.h(s.select_one('.ga-big h2'), 2),
            ['core/gallery', {'linkTo': 'none', 'className': 'ts-logos', 'columns': 8, 'imageCrop': False}, logos],
        ], 'section', templateLock='contentOnly')

    def tree(self):
        root = self.soup
        strategy.PICTURES[self.slug] = PICTURES[self.slug]
        return [
            self.hero(root.select_one('.ga-hero')),
            self.stats(root.select_one('.ga-stats')),
            self.quote(root.select_one('.ga-quote')),
            self.diagram(root.select_one('.ga-diasec')),
            self.pillars(root.select_one('.ga-pil')),
            self.partners(root.select_one('.ga-partner')),
            self.close(root.select_one('.ga-close')),
        ]

    def header(self):
        head = dict(self.old)
        head.update({'title': self.text(self.soup.select_one('.ga-hero h1')), 'slug': self.slug, 'seoTitle': self.data['title'],
                     'template': 'page-grand', 'images': self.images})
        head.pop('parent', None)
        return head


def load(slug, live):
    name = f'{slug}.json'
    for folder in (CACHE, FROZEN):
        if os.path.exists(os.path.join(folder, name)):
            return json.load(open(os.path.join(folder, name), encoding='utf-8'))
    live.goto(LIVE % slug, wait_until='domcontentloaded', timeout=180000)
    live.wait_for_selector('.ga-close', timeout=120000)
    live.wait_for_timeout(1500)
    data = live.evaluate(GRAB)
    os.makedirs(CACHE, exist_ok=True)
    json.dump(data, open(os.path.join(CACHE, name), 'w', encoding='utf-8'), ensure_ascii=False)
    return data


def main(slugs):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        live = browser.new_page(user_agent=course.UA, viewport={'width': 1440, 'height': 900})
        editor = browser.new_page()
        editor.goto(course.LOCAL + 'wp-login.php')
        editor.fill('#user_login', 'admin')
        editor.fill('#user_pass', 'admin')
        editor.click('#wp-submit')
        editor.wait_for_load_state()
        editor.goto(course.LOCAL + 'wp-admin/post-new.php?post_type=page', wait_until='domcontentloaded')
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/svg')&&wp.blocks.getBlockType('core/gallery')", timeout=90000)
        for slug in slugs:
            path = os.path.join(ROOT, 'content', 'pages', f'{slug}.html')
            page = Grand(slug, load(slug, live))
            was = re.match(r'<!-- hri-page (\{.*?\}) -->', open(path, encoding='utf-8').readline())
            page.old = json.loads(was.group(1))
            tree = page.tree()
            markup, bad = editor.evaluate(course.SERIALIZE, tree)
            for line in bad:
                print('  INVALID', line)
            leftovers = sorted(set(re.findall(r'\b(?:elementor|e-con|el-|ga-)[\w-]*', markup)))
            if leftovers:
                print('  LIVE CLASSES', leftovers[:8])
            with open(path, 'w', encoding='utf-8') as out:
                out.write('<!-- hri-page ' + json.dumps(page.header(), ensure_ascii=False) + ' -->\n' + markup + '\n')
            blocks = count(tree)
            total = sum(blocks.values())
            print(f'{slug}: {total} blocks, {blocks.get("core/group", 0)} groups ({100 * blocks.get("core/group", 0) / total:.0f}%), {len(bad)} invalid, {len(markup)} bytes')
        browser.close()


if __name__ == '__main__':
    main(sys.argv[1:])
