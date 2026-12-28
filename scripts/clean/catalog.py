#!/usr/bin/env python3
"""Builds the clean-block course catalog pages under /in-house/ from live.

    python3 scripts/clean/catalog.py business-development leadership-development

Same rules as strategy.py and dowakei.py: the *content* of the live page (words, links, pictures) is written
again as core blocks, and no class, wrapper or style of the live markup is copied. The look comes from
assets/css/src/strategy.css (components gate, preface, catalog, apply); what reacts (the tabs, the counts, the
tag on every picture) is in assets/js/strategy.js; the markup is written by the WordPress editor of the local
test site.

The live page is read from /tmp/ts-cache/in-house__<slug>.json (kept by an earlier run), or from the frozen
copy named by STRATEGY_DOM; without either it is loaded from hrideone.com.
"""
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

import course
from course import count
from dowakei import DoWaKei, picture_of
from strategy import CACHE, FROZEN, GRAB, ROOT

LIVE = 'https://hrideone.com/in-house/%s/'


class Catalog(DoWaKei):
    def picture(self, img, cls=None, href=None, caption=None):
        url = img['src']
        attrs = {'url': url, 'alt': img.get('alt', ''), 'id': self.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'custom'}
        attrs['href'] = re.sub(r'^https?://hrideone\.com', '', href)
        if cls:
            attrs['className'] = cls
        if caption:
            attrs['caption'] = caption
        return ['core/image', attrs, []]

    def gate(self, s):
        """Opening picture: the name of the catalog, its figures, and a way down to every part that has courses."""
        figures = []
        for stat in s.select('.st1'):
            label = stat.b.decode_contents().strip()
            figures.append(self.make(f'<em>{self.text(stat.i)}</em><strong>{label}</strong>', 'ts-gate__figure'))
        jumps = []
        for a in s.select('.jump a'):
            label = ''.join(str(node) for node in a.contents if getattr(node, 'name', None) not in ('em', 'span')).strip()
            jumps.append(['core/button', {'text': f'<em>{self.text(a.em)}</em>{label}', 'url': a['href'], 'className': 'is-style-outline'}, []])
        return self.cover(picture_of(s.select_one('.hbg')), 'ts-gate ts-gate--catalog', [
            self.p(s.select_one('.kick'), 'ts-kicker'),
            self.h(s.select_one('h1'), 1),
            self.p(s.select_one('.hs'), 'ts-gate__sub'),
        ] + figures + [['core/buttons', {'className': 'ts-gate__jump'}, jumps]], tagName='section', templateLock='contentOnly')

    def preface(self, s):
        return self.group('ts-preface', [
            self.p(s.select_one('.ey'), 'ts-kicker'), self.h(s.select_one('h2'), 2), self.p(s.select_one('.lead'), 'ts-brief'),
        ], 'section', templateLock='contentOnly')

    def catalog(self, s):
        """A group of courses: its areas (each can be chosen), and under them the courses, kept area by area."""
        inner = []
        head = s.select_one('.gh')
        if head:
            inner += [self.p(head.select_one('.num'), 'ts-catalog__number'), self.p(head.select_one('.ey'), 'ts-kicker'),
                      self.h(head.select_one('h2'), 2), self.p(head.find_all('p')[-1], 'ts-brief')]
        areas, shelves = [], []
        for area, shelf in zip(s.select('.pil .pc'), s.select('.row .ps')):
            attrs = {'className': 'ts-area'}
            if area.get('id'):
                attrs['anchor'] = area['id']
            areas.append(['hri/step', attrs, [self.h(area.select_one('h3'), 3), self.p(area.select_one('p'))]])
            cards = []
            for article in shelf.select('article'):
                link = article.select_one('h3 a')
                href = re.sub(r'^https?://hrideone\.com', '', link['href'])
                cards.append(self.picture(article.select_one('img'), 'ts-course', href, f'<a href="{href}">{self.text(link)}</a>'))
            # The shelf of an area is what its tab shows; an area with no course yet has an empty one.
            shelves.append(['hri/step', {'className': 'ts-shelf'}, cards])
        inner += [self.group('ts-catalog__areas', areas), self.group('ts-catalog__courses', shelves)]
        more = {'templateLock': 'contentOnly'}
        if s.get('id'):
            more['anchor'] = s['id']
        return self.group('ts-catalog' + (' ts-catalog--alt' if 'alt' in s.get('class', []) else ''), inner, 'section', **more)

    def apply(self, s):
        links = s.select('.btns a')
        return self.group('ts-apply ts-apply--close', [
            self.h(s.select_one('h2'), 2),
            ['core/buttons', {}, [self.link(links[0]), self.link(links[1], cls='ts-apply__line'), self.link(links[2], cls='is-style-outline')]],
        ], 'section', templateLock='contentOnly')

    def tree(self):
        root = self.soup.select_one('#mk')
        out = [self.gate(root.select_one('section.hero')), self.preface(root.select_one('section.intro'))]
        out += [self.catalog(s) for s in root.select('section.grp')]
        out.append(self.apply(root.select_one('section.close')))
        return out

    def header(self):
        head = dict(self.old)
        head.update({'slug': self.slug, 'parent': 'in-house', 'seoTitle': self.data['title'], 'template': 'page-grand', 'images': self.images})
        return head


def load(slug, live):
    name = f'in-house__{slug}.json'
    for folder in (CACHE, FROZEN):
        if os.path.exists(os.path.join(folder, name)):
            return json.load(open(os.path.join(folder, name), encoding='utf-8'))
    live.goto(LIVE % slug, wait_until='domcontentloaded', timeout=180000)
    live.wait_for_selector('#mk .tbar', timeout=120000)   # the tabs are placed by a script
    live.wait_for_timeout(2500)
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
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/step')&&wp.blocks.getBlockType('core/cover')", timeout=90000)
        for slug in slugs:
            path = os.path.join(ROOT, 'content', 'pages', f'in-house__{slug}.html')
            page = Catalog(slug, load(slug, live))
            was = re.match(r'<!-- hri-page (\{.*?\}) -->', open(path, encoding='utf-8').readline())
            page.old = json.loads(was.group(1))
            tree = page.tree()
            markup, bad = editor.evaluate(course.SERIALIZE, tree)
            for line in bad:
                print('  INVALID', line)
            leftovers = sorted(set(re.findall(r'\b(?:elementor|e-con|el-|ga-|mk)[\w-]*', markup)))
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
