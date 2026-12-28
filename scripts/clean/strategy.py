#!/usr/bin/env python3
"""Builds a clean-block Strategy page (Transformation Solutions) from the live page.

    python3 scripts/clean/strategy.py <slug> [<slug> ...]   writes content/pages/transformation-solutions__<slug>.html

Same rules as course.py: it reads the *content* of the live page (words, drawings, links) and writes it again
as core blocks; no class, wrapper or style of the live markup is copied. The look comes from
assets/css/strategy.css, the markup is written by the WordPress editor of the local test site.

The four pages share their opening picture, scope menu, introduction, sibling cards and closing line. What
sits between differs per page, so every kind of middle section has its own small builder below.

The live page is read from /tmp/ts-cache/transformation-solutions__<slug>.json (kept by an earlier run), or
from the frozen copy named by STRATEGY_DOM; without either it is loaded from hrideone.com.
"""
import json
import os
import re
import sys

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import course
from course import Page, count

ROOT = course.ROOT
LIVE = 'https://hrideone.com/transformation-solutions/%s/'
CACHE = '/tmp/ts-cache'
FROZEN = os.environ.get('STRATEGY_DOM', '/mnt/project-files/parity-baseline/live-dom-2026-12-28/')
GRAB = """()=>({html:document.querySelector('[data-elementor-type=wp-page]').outerHTML,title:document.title,
 desc:(document.querySelector('meta[name=description]')||{}).content||''})"""
INLINE = {'strong', 'em', 'br', 'a', 'mark'}


class Strategy(Page):
    def rich(self, el):
        """Inner HTML with the inline marks an editor can make: bold, italic (the highlighted words), link."""
        el = BeautifulSoup(el.decode_contents(), 'html.parser')
        for node in el.find_all(True):
            if node.decomposed:
                continue
            if node.name == 'svg':
                node.decompose()
            elif node.name in ('i', 'em') or 'it' in (node.get('class') or []) or 'ga-it' in (node.get('class') or []):
                node.name, node.attrs = 'em', {}
            elif node.name == 'b':
                node.name, node.attrs = 'strong', {}
            elif node.name == 'a':
                node.attrs = {k: v for k, v in node.attrs.items() if k in ('href', 'target', 'rel')}
            elif node.name not in INLINE:
                node.unwrap()
            else:
                node.attrs = {}
        return re.sub(r'\s+', ' ', str(el)).strip()

    @staticmethod
    def text(el):
        return re.sub(r'\s+', ' ', el.get_text(' ', strip=True))

    def link(self, el, text=None, cls=None):
        href = re.sub(r'^https?://hrideone\.com', '', el['href'])
        attrs = {'text': text if text is not None else self.rich(el), 'url': href}
        if cls:
            attrs['className'] = cls
        return ['core/button', attrs, []]

    def step(self, cls, inner):
        return ['hri/step', {'className': cls} if cls else {}, inner]

    # --- shared sections -----------------------------------------------------------------------
    def hero(self, s):
        url = re.sub(r'-\d+x\d+(?=\.\w+$)', '', self.old.get('featured', ''))
        return ['core/cover', {
            'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': True, 'hasParallax': True, 'tagName': 'section',
            'className': 'ts-hero', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, [
            self.p(s.select_one('.ga-kick .elementor-heading-title'), 'ts-kicker'),
            self.h(s.select_one('h1'), 1),
            self.p(s.select_one('.ga-sub p'), 'ts-hero__sub'),
            self.p(s.select_one('.ga-side .elementor-heading-title'), 'ts-hero__side'),
            self.p(s.select_one('.ga-cue .elementor-heading-title'), 'ts-hero__cue'),
        ]]

    def ring(self, s):
        links = []
        for a in s.select('.ps a'):
            links.append(self.link(a, cls='is-current' if 'on' in a.get('class', []) else None))
        label = s.select_one('.lb')
        return self.group('ts-ring', [
            self.svg(s.select_one('svg'), 'ts-ring__mark'),
            self.p(label, 'ts-ring__label'),
            ['core/buttons', {}, links],
        ], templateLock='contentOnly')

    def intro(self, s):
        g = s.select_one('.g')
        inner = [self.p(g.select_one('.kk'), 'ts-kicker'), self.h(g.select_one('h2'), 2), self.p(g.select_one('p'))]
        for ix in s.select('.idx .ix'):
            inner.append(self.p(ix, 'ts-intro__item'))
        return self.group('ts-intro', inner, 'section', templateLock='contentOnly')

    def siblings(self, s):
        cards = []
        for a in s.select('.cs a'):
            card = BeautifulSoup('<p></p>', 'html.parser').p
            link = BeautifulSoup('', 'html.parser').new_tag('a', href=re.sub(r'^https?://hrideone\.com', '', a['href']))
            card.append(link)
            for tag, name in (('i', 'em'), ('em', 'mark'), ('b', 'strong')):
                piece = BeautifulSoup('', 'html.parser').new_tag(name)
                piece.string = self.text(a.find(tag))
                link.append(piece)
            cards.append(['core/paragraph', {'content': card.decode_contents(), 'className': 'ts-sibling' + (' is-current' if 'on' in a.get('class', []) else '')}, []])
        return self.group('ts-siblings', [self.p(s.select_one('.kk'), 'ts-kicker'), self.h(s.select_one('h3'), 2)] + cards, 'section', templateLock='contentOnly')

    def close(self, s):
        return self.group('ts-close', [
            self.h(s.select_one('h2'), 2),
            ['core/buttons', {}, [self.link(s.select_one('a'), text=self.text(s.select_one('a')))]],
        ], 'section', templateLock='contentOnly')

    # --- figures (the dark interactive sections) -----------------------------------------------
    def figure_head(self, s):
        head = s.select_one('.hd')
        out = [self.p(head.select_one('.k'), 'ts-kicker'), self.h(head.find(['h2', 'h3']), 2)]
        if head.select_one('.sub'):
            out.append(self.p(head.select_one('.sub'), 'ts-figure__sub'))
        return self.group('ts-figure__head', out)

    def figure_foot(self, s):
        foot = s.select_one('.ft')
        return self.group('ts-figure__foot', [self.p(foot.select_one('p'), 'ts-figure__note'), ['core/buttons', {}, [self.link(foot.select_one('a'))]]])

    def cycle(self, s):
        """Culture: five stages on a ring; a stage shows its card."""
        ring = s.select_one('.cy')
        centre = ring.select_one('.ct')
        centre.small.name = 'b'
        steps = [self.step('ts-cycle__step', [
            self.h(dt.select_one('h4'), 3), self.p(dt.select_one('.s'), 'ts-cycle__tag'), self.p(dt.select_one('p'))])
            for dt in s.select('.dts .dt')]
        return self.group('ts-figure ts-cycle', [
            self.figure_head(s),
            self.group('ts-cycle__ring', [self.svg(ring, 'ts-cycle__arcs'), self.p(centre, 'ts-cycle__centre')]),
            self.group('ts-cycle__steps', steps),
            self.figure_foot(s),
        ], 'section', templateLock='contentOnly')

    # --- parts (the light sections between figure and siblings) --------------------------------
    def framework(self, s):
        """Culture: the same five stages as a numbered list."""
        steps = [self.step('ts-steps__step', [
            self.h(row.select_one('b'), 3), self.p(row.select_one('small'), 'ts-steps__tag'), self.p(row.select_one('p'))])
            for row in s.select('.stp .s')]
        return self.group('ts-part ts-steps', [
            self.p(s.select_one('.kk'), 'ts-kicker'), self.h(s.select_one('h3'), 2), self.p(s.select_one('.ld'), 'ts-lead'),
        ] + steps, 'section', templateLock='contentOnly')

    FIGURES = {'ccyc': 'cycle'}
    PARTS = {'fw': 'framework'}

    def tree(self):
        root = self.soup
        hero, out = self.hero(root.select_one('.ga-hero')), []
        for node in root.select_one('#mk').find_all(recursive=False):
            classes = node.get('class', [])
            if 'tsxw-ring' in classes:
                out.append(self.ring(node.select_one('#tsring')))
            elif 'intro' in classes:
                out.append(self.intro(node))
            elif 'sib' in classes:
                out.append(self.siblings(node))
            elif 'tsxw' in classes:
                section = node.find('section')
                kind = next((v for k, v in self.FIGURES.items() if k in section.get('class', []) or section.get('id') == k), None)
                if kind is None:
                    print('  no builder for figure', section.get('class'), section.get('id'))
                    continue
                out.append(getattr(self, kind)(section))
            elif node.name == 'section':
                kind = next((v for k, v in self.PARTS.items() if k in classes), None)
                if kind is None:
                    print('  no builder for part', classes)
                    continue
                out.append(getattr(self, kind)(node))
        # The scope menu sticks while the middle of the page is on screen, so the middle is one group. The
        # menu sits in a plain holder that does the sticking: a bar that is sticky itself, with its blurred
        # backdrop, is drawn again each time the group's end pushes it and its text comes out a shade off live's.
        out[0] = self.group('ts-stick', [out[0]])
        return [hero, self.group('ts-scope', out), self.close(root.select_one('.ga-close'))]

    def header(self):
        head = dict(self.old)
        head.update({'title': self.text(self.soup.select_one('.ga-hero h1')), 'slug': self.slug, 'seoTitle': self.data['title'],
                     'parent': 'transformation-solutions', 'template': 'page-strategy', 'images': self.images})
        head['featured'] = re.sub(r'-\d+x\d+(?=\.\w+$)', '', head.get('featured', ''))
        return head


def load(slug, live):
    name = f'transformation-solutions__{slug}.json'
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
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/step')&&wp.blocks.getBlockType('core/cover')", timeout=90000)
        for slug in slugs:
            path = os.path.join(ROOT, 'content', 'pages', f'transformation-solutions__{slug}.html')
            page = Strategy(slug, load(slug, live))
            was = re.match(r'<!-- hri-page (\{.*?\}) -->', open(path, encoding='utf-8').readline())
            page.old = json.loads(was.group(1))
            tree = page.tree()
            markup, bad = editor.evaluate(course.SERIALIZE, tree)
            for line in bad:
                print('  INVALID', line)
            leftovers = sorted(set(re.findall(r'\b(?:elementor|e-con|el-)[\w-]*', markup)))
            if leftovers:
                print('  ELEMENTOR CLASSES', leftovers[:8])
            with open(path, 'w', encoding='utf-8') as out:
                out.write('<!-- hri-page ' + json.dumps(page.header(), ensure_ascii=False) + ' -->\n' + markup + '\n')
            blocks = count(tree)
            total = sum(blocks.values())
            print(f'{slug}: {total} blocks, {blocks.get("core/group", 0)} groups ({100 * blocks.get("core/group", 0) / total:.0f}%), {len(bad)} invalid, {len(markup)} bytes')
        browser.close()


if __name__ == '__main__':
    main(sys.argv[1:])
