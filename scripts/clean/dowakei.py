#!/usr/bin/env python3
"""Builds the clean-block page "DO WA KEI" (/japanese-concept/do-wa-kei/) from live.

    python3 scripts/clean/dowakei.py      writes content/pages/japanese-concept__do-wa-kei.html

Same rules as strategy.py and grand.py: the *content* of the live page (words, drawings, links, pictures) is
written again as core blocks, and no class, wrapper or style of the live markup is copied. The look comes
from assets/css/src/strategy.css (components gate, facts, ask, check, bowl, motto, journey, apply, dock);
what reacts is in assets/js/strategy.js; the markup is written by the WordPress editor of the local test site.

The live page is read from /tmp/ts-cache/<slug>.json (kept by an earlier run), or from the frozen copy named
by STRATEGY_DOM; without either it is loaded from hrideone.com.
"""
import json
import os
import re

from playwright.sync_api import sync_playwright

import course
from course import count
from strategy import CACHE, FROZEN, GRAB, ROOT, UPLOADS, Strategy

SLUG = 'japanese-concept__do-wa-kei'
LIVE = 'https://hrideone.com/japanese-concept/do-wa-kei/'
# The name of every drawing of the three parts, in live's order. Live keeps them in its script, not in the page.
NAMES = [
    [('生き甲斐', 'Ikigai'), ('金継ぎ', 'Kintsugi'), ('初心', 'Shoshin')],
    [('三方よし', 'Sanpo-Yoshi'), ('おもてなし', 'Omotenashi'), ('根回し', 'Nemawashi')],
    [('百年', '100-Year Vision'), ('暖簾', 'Noren Value'), ('絆', 'Kizuna Ecosystem')],
]
# Names inside the drawings: live's → ours.
BOWL = {'bc': 'ts-bowl__crack', 'gc': 'ts-bowl__gold', 'cnt': 'ts-bowl__count'}
PATH = {'ln0': 'ts-journey__track', 'ln': 'ts-journey__line', 'nd': 'ts-journey__stop', 'lb': 'ts-journey__label', 'pl': 'ts-journey__place'}


def picture_of(el):
    return re.search(r'url\(["\']?([^"\')]+)', el['style']).group(1)


def rename(drawing, names):
    """Class names of a drawing swapped for ours; anything a script wrote into it (styles, data) is dropped."""
    for node in [drawing] + drawing.find_all(True):
        classes = [names[c] for c in node.get('class', []) if c in names]
        for name in [k for k in node.attrs if k == 'class' or k.startswith('data-')]:
            del node[name]
        if node.get('style'):
            # What live's script left behind after drawing a line goes; a look written into the drawing stays.
            kept = [d.strip() for d in node['style'].split(';') if d.strip() and not d.strip().startswith(('transition', 'stroke-dash'))]
            node['style'] = ';'.join(kept).replace('Fraunces,serif', 'Fraunces Live,Fraunces,serif')
            if not kept:
                del node['style']
        if classes:
            node['class'] = classes
    return drawing


class DoWaKei(Strategy):
    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def cover(self, url, cls, inner, **more):
        attrs = {'url': url, 'id': self.image_id(url), 'dimRatio': 0, 'isDark': True, 'isRepeated': True, 'className': cls, 'layout': {'type': 'default'}}
        attrs.update(more)
        return ['core/cover', attrs, inner]

    def link(self, el, text=None, cls=None):
        block = super().link(el, text, cls)
        if el.get('target') == '_blank':
            block[1].update({'linkTarget': '_blank', 'rel': 'noopener'})
        return block

    def head(self, s):
        """Kicker, heading and the text beside it."""
        out = [self.p(s.select_one('.ey'), 'ts-kicker'), self.h(s.select_one('h2'), 2)]
        lead = self.p(s.select_one('.lead'), 'ts-brief')
        if s.select_one('.hd h3'):
            # A small heading over the text: the two stand together beside the large heading.
            lead = self.group('ts-brief-box', [self.h(s.select_one('.hd h3'), 3), lead])
        return out + [lead]

    def gate(self, s):
        buttons = s.select('.hb a')
        return self.cover(picture_of(s.select_one('.hbg')), 'ts-gate', [
            self.p(s.select_one('.kick'), 'ts-kicker'),
            self.h(s.select_one('h1'), 1),
            self.p(s.select_one('.hs'), 'ts-gate__sub'),
            ['core/buttons', {}, [self.link(buttons[0]), self.link(buttons[1], cls='is-style-outline')]],
            self.p(s.select_one('.seal'), 'ts-gate__seal'),
        ], tagName='section', templateLock='contentOnly')

    def facts(self, s):
        """Each figure is one paragraph: the number, then the two lines beside it."""
        inner = self.head(s)
        for fact in s.select('.facts .elementor-heading-title > div'):
            number = fact.i
            mark = number.find('sup')
            small = ''
            if mark:
                small = '<sup>%s</sup>' % self.text(mark)
                mark.decompose()
            inner.append(self.make('<em>%s%s</em>%s' % (self.text(number), small, self.rich(fact.span)), 'ts-fact'))
        return self.group('ts-facts', inner, 'section', templateLock='contentOnly')

    def ask(self, s):
        """Four cards with two sides and the switch that turns them all."""
        modes = [['core/button', {'text': self.text(b), 'tagName': 'button'}, []] for b in s.select('.tg button')]
        cards = []
        for card in s.select('.pg .pc'):
            front, back = card.select_one('.fa'), card.select_one('.fb')
            cards.append(self.group('ts-turn', [
                self.cover(picture_of(front.select_one('.pi')), 'ts-turn__front', [
                    self.make(self.text(front.select_one('.pt i')), 'ts-turn__number'),
                    self.h(front.select_one('h4'), 4),
                    self.p(front.select_one('.pt p')),
                ]),
                self.group('ts-turn__back', [
                    self.make(self.text(back.select_one('.pt i')), 'ts-turn__number'),
                    self.h(back.select_one('h4'), 4),
                    self.p(back.select_one('h5'), 'ts-turn__line'),
                    self.p(back.select_one('.pt p')),
                ]),
            ]))
        return self.group('ts-ask', self.head(s) + [['core/buttons', {'className': 'ts-ask__modes'}, modes], self.group('ts-ask__cards', cards)],
                          'section', templateLock='contentOnly')

    def check(self, s):
        """One question. The answers are a list; what an answer leads to is read from the back of its card above."""
        result = s.select_one('.qres')
        return self.group('ts-check', self.head(s) + [self.group('ts-check__box', [
            ['core/list', {'className': 'ts-check__options'}, [['core/list-item', {'content': self.text(label)}, []] for label in s.select('.qopt label')]],
            self.group('ts-check__result', [
                self.p(result.select_one('.ql'), 'ts-check__label'),
                self.h(result.select_one('h3'), 3),
                ['core/buttons', {}, [self.link(result.select_one('a'))]],
            ]),
        ])], 'section', templateLock='contentOnly')

    def bowl(self, s):
        dims = []
        for dim in s.select('.dims .dim'):
            dims.append(self.step('ts-dim', [self.h(dim.b, 4), self.p(dim.small, 'ts-dim__line'), self.p(dim.p)]))
        drawing = rename(s.select_one('.bowl svg'), BOWL)
        return self.group('ts-bowl', self.head(s) + [self.group('ts-bowl__stage', [self.svg(drawing, 'ts-bowl__drawing')] + dims)],
                          'section', templateLock='contentOnly')

    def motto(self, s):
        return self.cover(picture_of(s.select_one('.qbg')), 'ts-motto', [self.h(s.select_one('h2'), 2), self.p(s.select_one('p'))],
                          tagName='section', templateLock='contentOnly')

    def journey(self, s):
        parts = []
        for index, part in enumerate(s.select('.jp')):
            scene = part.select_one('.ji')
            inner = [self.p(scene.select_one('.kj'), 'ts-leg__sign')]
            for drawing, (sign, name) in zip(scene.select('.jvs .sc svg'), NAMES[index]):
                inner.append(self.svg(rename(drawing, {}), 'ts-leg__drawing'))
                inner.append(self.make('<strong>%s</strong>%s' % (sign, name), 'ts-leg__name'))
            text = part.select_one('.jt')
            parts.append(self.group('ts-leg', [
                self.cover(picture_of(scene), 'ts-leg__scene', inner),
                self.p(text.select_one('.jm'), 'ts-leg__meta'),
                self.h(text.select_one('h3'), 3),
                self.p(text.select_one('.js'), 'ts-leg__sub'),
                ['core/list', {}, [['core/list-item', {'content': self.rich(item)}, []] for item in text.select('li')]],
            ]))
        path = rename(s.select_one('.path svg'), PATH)
        return self.group('ts-journey', self.head(s) + [self.svg(path, 'ts-journey__path')] + parts, 'section',
                          templateLock='contentOnly', anchor='journey')

    def apply(self, s):
        links = s.select('.btns a')
        return self.group('ts-apply', [
            self.p(s.select_one('.ey'), 'ts-kicker'),
            self.h(s.select_one('h2'), 2),
            self.p(s.select_one('p')),
            ['core/buttons', {}, [self.link(links[0]), self.link(links[1], cls='ts-apply__line'), self.link(links[2], cls='is-style-outline')]],
        ], 'section', templateLock='contentOnly', anchor='apply')

    def dock(self, bar):
        """The apply button that floats on a wide screen; on a phone a bar with the same three ways to reach us."""
        links = bar.select('a')
        return ['core/buttons', {'className': 'ts-dock'}, [self.link(links[0]), self.link(links[1], cls='ts-apply__line'),
                                                             self.link(links[2], cls='is-style-outline')]]

    def tree(self):
        root = self.soup.select_one('#mk')
        makers = [('hero', self.gate), ('intro', self.facts), ('prob', self.ask), ('qz', self.check), ('out', self.bowl),
                  ('quote', self.motto), ('jr', self.journey), ('cta', self.apply)]
        out = []
        for name, maker in makers:
            out.append(maker(root.select_one('section.' + name)))
        out.append(self.dock(self.soup.select_one('#mkbar')))
        return out

    def header(self):
        head = dict(self.old)
        head.update({'slug': 'do-wa-kei', 'parent': 'japanese-concept', 'seoTitle': self.data['title'], 'template': 'page-grand',
                     'images': self.images})
        return head


def load(live):
    name = f'{SLUG}.json'
    for folder in (CACHE, FROZEN):
        if os.path.exists(os.path.join(folder, name)):
            return json.load(open(os.path.join(folder, name), encoding='utf-8'))
    live.goto(LIVE, wait_until='domcontentloaded', timeout=180000)
    live.wait_for_selector('#mk .jp .jvs .sc', timeout=120000)   # the drawings of the parts are placed by a script
    live.wait_for_timeout(2500)
    data = live.evaluate(GRAB)
    os.makedirs(CACHE, exist_ok=True)
    json.dump(data, open(os.path.join(CACHE, name), 'w', encoding='utf-8'), ensure_ascii=False)
    return data


def main():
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
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/svg')&&wp.blocks.getBlockType('hri/step')", timeout=90000)
        path = os.path.join(ROOT, 'content', 'pages', f'{SLUG}.html')
        page = DoWaKei(SLUG, load(live))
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
        print(f'{SLUG}: {total} blocks, {blocks.get("core/group", 0)} groups ({100 * blocks.get("core/group", 0) / total:.0f}%), {len(bad)} invalid, {len(markup)} bytes')
        browser.close()


if __name__ == '__main__':
    main()
