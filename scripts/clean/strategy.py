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
UPLOADS = 'https://hrideone.com/wp-content/uploads/'
# Live sets its section pictures in the page's own style sheet, not in the markup, so they are listed here
# (read from the computed styles of the live pages on 28 Dec 2026, in page order).
PICTURES = {
    'culture-strategy': {'hero': '2026/09/10002.webp'},
    'business-strategy': {'hero': '2026/09/8291.webp', 'solution': ['2026/09/31275.webp', '2026/09/582.webp', '2026/09/101994.webp']},
    'technology-strategy': {'hero': '2026/09/103088.webp', 'chapter': ['2026/09/24158.webp', '2026/09/2151966698.webp']},
    'people-strategy': {'hero': '2026/12/people-strategy-hero-team.webp',
                        'problems': ['2026/09/63887.webp', '2026/03/79514.webp', '2026/03/196.webp', '2026/03/26517.webp'],
                        'solution': ['2026/09/Predictive-Index-Screenshot-6.png'],
                        'powered': ['2026/09/Picture1-1.png', '2026/09/TOE-3x-768x793.png.webp']},
}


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
        url = UPLOADS + PICTURES[self.slug]['hero']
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
            item = BeautifulSoup('<p><em>%s</em><strong>%s</strong>%s</p>' % (self.text(ix.span), self.text(ix.b), self.text(ix.small)), 'html.parser').p
            inner.append(self.p(item, 'ts-intro__item'))
        if s.select_one('.plb'):
            # People: the problems as a list beside their pictures; the picture follows the chosen line.
            shots = [self.shot(UPLOADS + path, 'ts-problems__picture') for path in PICTURES[self.slug]['problems']]
            lines = [['core/list-item', {'content': self.text(item.select_one('.t'))}, []] for item in s.select('.plb .pit')]
            inner.append(self.group('ts-problems', [self.group('ts-problems__pictures', shots), ['core/list', {'className': 'ts-problems__list'}, lines]]))
        if s.select_one('.stmt'):
            inner.append(self.p(s.select_one('.stmt'), 'ts-intro__statement'))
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

    def path(self, s):
        """Business: three steps on a line beside a ring of ninety days that fills as the page scrolls."""
        head = s.select_one('.hd')
        kicker = head.select_one('.k')
        for arrow in kicker.find_all('svg'):
            arrow.replace_with(' → ')
        steps = [self.step('ts-path__step' + (' is-gold' if 'g' in bst.get('class', []) else ''), [
            self.h(bst.select_one('h4'), 3), self.p(bst.select_one('.bt'), 'ts-path__tag'), self.p(bst.select_one('p'))])
            for bst in s.select('.bst')]
        ring = s.select_one('.ring')
        days = BeautifulSoup('<p><strong>90</strong> %s</p>' % self.text(ring.select_one('.u')), 'html.parser').p
        facts = []
        for fact in s.select('.facts > div'):
            facts.append(self.p(BeautifulSoup('<p><strong>%s</strong><em>%s</em></p>' % (self.text(fact.b), self.text(fact.span)), 'html.parser').p, 'ts-path__fact'))
        return self.group('ts-figure ts-path', [
            self.group('ts-figure__head', [self.p(kicker, 'ts-kicker ts-kicker--arrows'), self.h(head.find(['h2', 'h3']), 2)]),
            self.group('ts-path__steps', steps),
            self.group('ts-path__days', [self.svg(ring, 'ts-path__dots'), self.p(days, 'ts-path__count'), self.p(ring.select_one('.cap'), 'ts-path__cap')]),
            self.group('ts-path__facts', facts),
            self.figure_foot(s),
        ], 'section', templateLock='contentOnly')

    def solution(self, s):
        """Business: one solution = heading, a picture with its number and a quote, three points."""
        url = UPLOADS + PICTURES[self.slug]['solution'][self.seen('solution')]
        points = []
        for box in s.select('.tri > *'):
            key = box.select_one('p.k') is not None
            points.append(self.step('ts-solution__point' + (' is-key' if key else ''), [self.h(box.select_one('small'), 3), self.p(box.select_one('p'))]))
        return self.group('ts-part ts-solution', [
            # The heading is as wide as the tag beside it leaves room for, so the two share a group.
            self.group('ts-solution__head', [self.p(s.select_one('.kk'), 'ts-kicker'), self.h(s.select_one('h2'), 2), self.p(s.select_one('.mtg'), 'ts-solution__tag')]),
            ['core/cover', {'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': True, 'isRepeated': True, 'layout': {'type': 'default'},
                            'className': 'ts-solution__picture' + (' is-screen' if 'fit' in s.select_one('.big').get('class', []) else '')}, [
                self.p(s.select_one('.big span'), 'ts-solution__number'), self.p(s.select_one('p.gl'), 'ts-solution__quote')]],
        ] + points, 'section', templateLock='contentOnly')

    def flow(self, s):
        """Technology: seven stops on a line, from Lean through AI to the result; the line fills with the scroll."""
        head = s.select_one('.hd')
        kicker = head.select_one('.k')
        for arrow in kicker.find_all('svg'):
            arrow.replace_with(' → ')
        groups = [self.p(g, 'ts-flow__group') for g in s.select('.grp > div')]
        nodes = []
        for nd in s.select('.rail .nd'):
            classes = nd.get('class', [])
            kind = ' is-ai' if 'ai' in classes else ' is-goal' if 'gl' in classes else ''
            inner = [self.h(nd.select_one('h4'), 3)]
            if nd.p and nd.p.get_text(strip=True):
                inner.append(self.p(nd.p))
            nodes.append(self.step('ts-flow__node' + kind, inner))
        return self.group('ts-figure ts-flow', [
            self.group('ts-figure__head', [self.p(kicker, 'ts-kicker ts-kicker--arrows'), self.h(head.find('h2'), 2), self.p(head.select_one('.sub'), 'ts-figure__sub')]),
            self.group('ts-flow__groups', groups),
            self.group('ts-flow__rail', nodes),
            self.figure_foot(s),
        ], 'section', templateLock='contentOnly')

    def chapter(self, s):
        """Technology: a solution told beside its picture (the picture fills the other side of the section)."""
        url = UPLOADS + PICTURES[self.slug]['chapter'][self.seen('chapter')]
        cls = 'ts-part ts-chapter' + (' is-flipped' if 'r' in s.get('class', []) else '')
        return ['core/cover', {'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': True, 'isRepeated': True, 'tagName': 'section',
                               'className': cls, 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, [
            self.p(s.select_one('.kk'), 'ts-kicker'), self.h(s.select_one('h2'), 2), self.p(s.select_one('.mtg'), 'ts-chapter__tag'),
            self.p(s.select_one('p.q'), 'ts-chapter__quote'), self.p(s.select_one('p.k'), 'ts-chapter__key'), self.p(s.select_one('p.p')),
            self.p(s.select_one('.e'), 'ts-chapter__note')]]

    def shot(self, url, cls):
        """A picture that fills its box the way live's does (as a background, not as an image element)."""
        return ['core/cover', {'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': False, 'isRepeated': True, 'className': cls,
                               'layout': {'type': 'default'}}, []]

    def converge(self, s):
        """People: four symptoms drift towards the one cause in the middle as the page scrolls."""
        chips = []
        for chip in s.select('.cst .ch'):
            chip.i.decompose()
            chips.append(self.p(chip, 'ts-converge__symptom'))
        core = s.select_one('.core > div')
        core.small.name = 'em'
        links = s.select('.bt a')
        return self.group('ts-figure ts-converge', [
            self.p(s.select_one('.k'), 'ts-kicker'), self.h(s.select_one('.h'), 2),
            self.group('ts-converge__stage', chips + [self.p(core, 'ts-converge__cause')]),
            self.p(s.select_one('.msg'), 'ts-converge__message'),
            ['core/buttons', {}, [self.link(links[0]), self.link(links[1], cls='is-style-outline')]],
        ], 'section', templateLock='contentOnly')

    def index(self, s):
        """People: three people on the four scales of the Predictive Index."""
        text = s.select_one('.gr > div')
        legend = BeautifulSoup('<p>%s</p>' % ' '.join('<em>%s</em>' % self.text(span) for span in s.select('.lg span')), 'html.parser').p
        chart = [self.p(legend, 'ts-index__legend')]
        for row in s.select('.rw'):
            dots = ''.join('<circle cx="%s%%" cy="50%%" r="9" fill="%s"/>' % (dot['data-v'], re.search(r'background:(#\w+)', dot['style']).group(1))
                           for dot in row.select('.dt'))
            track = BeautifulSoup('<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true">%s</svg>' % dots, 'html.parser').svg
            chart += [self.p(row.select_one('.nm'), 'ts-index__scale'), self.svg(track, 'ts-index__track')]
        return self.group('ts-figure ts-index', [
            self.group('ts-index__text', [self.p(text.select_one('.k'), 'ts-kicker'), self.p(text.select_one('.big'), 'ts-index__big'),
                                          self.p(text.select_one('.tg'), 'ts-index__tag'), self.p(text.select_one('.sub'), 'ts-figure__sub')]),
            self.group('ts-index__chart', chart),
            self.figure_foot(s),
        ], 'section', templateLock='contentOnly', anchor='ppi')

    def powered(self, s):
        """People: the tool behind the method, with two of its screens."""
        stat = s.select_one('.st')
        line = BeautifulSoup('<p><strong>%s</strong><em>%s</em></p>' % (self.text(stat.span), self.text(stat.small)), 'html.parser').p
        return self.group('ts-part ts-powered', [
            self.p(s.select_one('.kk'), 'ts-kicker'), self.h(s.select_one('h3'), 2), self.p(s.select_one('p')), self.p(line, 'ts-powered__stat'),
            self.group('ts-powered__screens', [self.shot(UPLOADS + path, 'ts-powered__screen') for path in PICTURES[self.slug]['powered']]),
        ], 'section', templateLock='contentOnly')

    def seen(self, kind):
        """How many sections of this kind came before on the page (their pictures are listed in order)."""
        self.counts = getattr(self, 'counts', {})
        self.counts[kind] = self.counts.get(kind, 0) + 1
        return self.counts[kind] - 1

    FIGURES = {'ccyc': 'cycle', 'bpath': 'path', 'tflow': 'flow', 'cvx': 'converge', 'ppi': 'index'}
    PARTS = {'fw': 'framework', 'st': 'solution', 'ch': 'chapter', 'pi': 'powered'}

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
