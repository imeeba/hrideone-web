#!/usr/bin/env python3
"""Builds the clean-block page of the course The Next Director from live.

    python3 scripts/clean/nd.py      writes content/pages/public-training__the-next-director.html

The live page has a dark look of its own (root #ndx). Here it is the component "nd" of the light template:

- the opening is a cover with the facts of the course as a list, then the page menu
- "shift": text, the two modes as a list (the script makes them buttons) and the drawing with its labels
- "pain": four details blocks (one open at a time) beside a gallery of four pictures
- "out": the ring drawing and four cards, one shown at a time
- the journey: the stairs drawing and six cards, a day each, with a drawing, topics and pictures
- speaker, price card (plain text an editor changes; the class dates stay in the hidden schedule block),
  questions as details blocks, the closing band and the floating button

The live page is read from /tmp/ts-cache/public-training__the-next-director.json, or from the frozen copy
named by STRATEGY_DOM.
"""
import json
import re

import light
from light import Light
from strategy import UPLOADS

HERO = UPLOADS + '2026/09/Asset-340.jpg'
SLUG = 'public-training__the-next-director'
# What a button is for; its sign is drawn by the styles.
WAYS = {'p': 'is-style-arrow', 'o': 'is-line', 'l': 'is-chat'}


class Director(Light):
    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def words(self, el):
        html = self.rich(el)
        html = re.sub(r'</?(?:span|div)[^>]*>', '', html).replace('<b>', '<strong>').replace('</b>', '</strong>')
        return re.sub(r'\s+', ' ', html).strip()

    def heading(self, el, level=2):
        return ['core/heading', {'content': self.words(el), 'level': level}, []]

    def button(self, a, cls=None):
        attrs = {'text': self.text(a), 'url': a['href']}
        if a.get('target') == '_blank':
            attrs.update({'linkTarget': '_blank', 'rel': 'noopener'})
        look = cls if cls is not None else next((WAYS[c] for c in a['class'] if c in WAYS), '')
        if look:
            attrs['className'] = look
        return ['core/button', attrs, []]

    def items(self, els, cls=None, ordered=False):
        attrs = {'className': cls} if cls else {}
        if ordered:
            attrs['ordered'] = True
        return ['core/list', attrs, [['core/list-item', {'content': html}, []] for html in els]]

    def kicker(self, el):
        # "Manager → Director": live draws the arrow as an icon between the two words.
        if el.find('svg'):
            el.find('svg').replace_with(' [to] ')
            return self.make(re.sub(r'\s+', ' ', self.text(el)).replace('[to]', '<em>to</em>'), 'lt-nd-kicker')
        return self.make(self.text(el), 'lt-nd-kicker')

    def head(self, s):
        return [self.kicker(s.select_one('.k')), self.heading(s.select_one('h2'))]

    def shots(self, imgs, cls=None):
        attrs = {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': True}
        if cls:
            attrs['className'] = cls
        return ['core/gallery', attrs, [['core/image', {'url': i['src'], 'alt': i.get('alt', ''), 'id': self.image_id(i['src']), 'sizeSlug': 'full',
                                                         'linkDestination': 'none'}, []] for i in imgs]]

    def drawing(self, el, cls):
        block = self.svg(el, cls)
        # Live's script writes these while the page runs; the styles and the page script own them here.
        block[1]['code'] = re.sub(r'\s(?:data-nf|style)="[^"]*"', '', block[1]['code'])
        return block

    def menu(self, s):
        links = ['<a href="%s">%s</a>' % (a['href'], self.text(a)) for a in s.select('a.lk')]
        return self.group('lt-nd-menu', [self.make(self.text(s.select_one('.nm')), 'lt-nd-menu__name'), self.items(links),
                                         ['core/buttons', {}, [self.button(s.select_one('a.btn'), '')]]],
                          'nav', templateLock='contentOnly', ariaLabel='ส่วนต่าง ๆ ของหน้านี้')

    def hero(self, s):
        title = s.select_one('h1')
        facts = []
        for b in s.select('.facts b'):
            label = b.find_next_sibling(string=True) or b.parent.get_text(' ', strip=True).replace(self.text(b), '', 1)
            facts.append('<strong>%s</strong>%s' % (self.text(b), str(label).strip()))
        inner = [
            self.make(self.text(s.select_one('.k')), 'lt-nd-kicker'),
            ['core/heading', {'content': '%s<br><em>%s</em>' % (self.text(title.select_one('.fr')), self.text(title.select_one('.it'))), 'level': 1}, []],
            self.make(self.text(s.select_one('.sub')), 'lt-nd-hero__lead'),
            ['core/buttons', {}, [self.button(a, 'is-style-arrow' if n == 0 else 'is-line is-down') for n, a in enumerate(s.select('.cta a'))]],
            self.items(facts, 'lt-nd-hero__facts'),
        ]
        return ['core/cover', {'url': HERO, 'id': self.image_id(HERO), 'dimRatio': 0, 'isDark': True, 'focalPoint': {'x': 0.7, 'y': 0.3}, 'tagName': 'section',
                               'className': 'lt-nd-hero', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, inner]

    def shift(self, s):
        view = s.select_one('.zm')
        labels = [self.text(lab) for lab in view.select('.lab')]
        inner = self.head(s) + [
            self.make(self.words(s.select_one('.rv > .mkw p, .rv p'))),
            self.items([self.text(b) for b in s.select('.tg button')], 'lt-nd-shift__modes'),
            self.group('lt-nd-shift__view', [self.drawing(view, 'lt-nd-shift__grid'), self.items(labels), self.make(self.text(view.select_one('.cap')))]),
        ]
        return self.group('lt-nd-shift', inner, 'section', anchor='nd-shift', templateLock='contentOnly')

    def pain(self, s):
        top = s.select_one('.top')
        parts = [['core/details', {'summary': self.text(li.select_one('h3')), 'name': 'nd-pain', 'showContent': n == 0}, [self.make(self.words(li.select_one('p')))]]
                 for n, li in enumerate(s.select('.pl li'))]
        return self.group('lt-nd-pain', self.head(top) + [self.make(self.words(top.select_one('p')))] + parts + [self.shots(s.select('.pv img'), 'lt-nd-pain__views')],
                          'section', anchor='nd-pain')

    def out(self, s):
        top = s.select_one('.top')
        cards = [['hri/step', {'className': 'lt-nd-outcome'}, [self.heading(p.select_one('h3'), 3), self.heading(p.select_one('h4'), 4), self.make(self.words(p.select_one('p')))]]
                 for p in s.select('.od .pnl')]
        return self.group('lt-nd-out', self.head(top) + [self.make(self.words(top.select_one('p'))), self.drawing(s.select_one('.ring'), 'lt-nd-ring')] + cards,
                          'section', anchor='nd-out', templateLock='contentOnly')

    def quote(self, s):
        return self.group('lt-nd-quote', [['core/quote', {}, [self.make(self.text(s.select_one('blockquote')))]], self.make(self.text(s.select_one('p')))],
                          'section', templateLock='contentOnly')

    def journey(self, s):
        top = s.select_one('.top')
        days = []
        for p in s.select('.dp .pnl'):
            topics = []
            for li in p.select('li'):
                name = li.select_one('b')
                title = self.text(name)
                name.decompose()
                topics.append('<strong>%s</strong>%s' % (title, self.text(li)))
            inner = [self.drawing(p.select_one('.il'), 'lt-nd-day__sign'), self.make(self.text(p.select_one('.dn')), 'lt-nd-day__no'), self.heading(p.select_one('h3'), 3),
                     self.make(self.text(p.select_one('.ds')), 'lt-nd-day__aim'), self.items(topics)]
            if p.select('.ph img'):
                inner.append(self.shots(p.select('.ph img')))
            days.append(['hri/step', {'className': 'lt-nd-day'}, inner])
        return self.group('lt-nd-journey', self.head(top) + [self.make(self.words(top.select_one('p'))), self.drawing(s.select_one('.stairs'), 'lt-nd-stairs')] + days,
                          'section', anchor='nd-jr', templateLock='contentOnly')

    def speaker(self, s):
        img = s.select_one('.ph img')
        name = self.text(s.select_one('.nm'))
        inner = [['core/image', {'url': img['src'], 'alt': name, 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []]] + self.head(s) + [
            self.make(self.words(s.select_one('.rv p'))), self.make(name, 'lt-nd-speaker__name'), self.make(self.text(s.select_one('.rl')), 'lt-nd-speaker__role')]
        return self.group('lt-nd-speaker', inner, 'section', anchor='nd-spk', templateLock='contentOnly')

    def price(self, s):
        card = s.select_one('.card')
        amount = card.select_one('.pz')
        unit = self.text(amount.select_one('small'))
        amount.select_one('small').decompose()
        when = card.select_one('.sc')
        cal = when.select_one('.cal')
        day = '<em>%s</em><strong>%s</strong>' % (self.text(cal.select_one('i')), self.text(cal.select_one('b')))
        cal.decompose()
        dates = self.text(when.select_one('b'))
        when.select_one('b').decompose()
        note = card.select_one('.eb')
        old = note.select_one('s')
        was = self.text(old) if old else ''
        if old:
            old.decompose()  # the helper drops the struck-out price: carry it by hand
        early = self.text(note) + (' <s>%s</s>' % was if was else '')
        box = [
            self.make(self.text(card.select_one('.lb')), 'lt-nd-price__label'),
            self.make('%s<em>%s</em>' % (self.text(amount), unit), 'lt-nd-price__amount'),
            self.make(early, 'lt-nd-price__early'),
            self.make(day, 'lt-nd-price__day'),
            self.make('<strong>%s</strong><br><em>%s</em>' % (dates, self.text(when)), 'lt-nd-price__when'),
            ['core/buttons', {}, [self.button(a) for a in card.select('.bt a')]],
        ]
        runs = re.search(r'<!-- wp:hri/course-runs (\{.*?\}) /-->', self.source)
        inner = self.head(s) + [self.make(self.words(s.select_one('.rv p'))), self.group('lt-nd-price__card', box)]
        if runs:
            inner.append(['hri/course-runs', json.loads(runs.group(1)), []])
        return self.group('lt-nd-price', inner, 'section', anchor='nd-pr', templateLock='contentOnly')

    def faq(self, s):
        parts = []
        for item in s.select('details'):
            body = []
            for el in item.select_one('div').find_all(['p', 'ul'], recursive=False):
                body.append(self.items([self.words(li) for li in el.select('li')]) if el.name == 'ul' else self.make(self.words(el)))
            attrs = {'summary': self.text(item.select_one('summary'))}
            if item.has_attr('open'):
                attrs['showContent'] = True
            parts.append(['core/details', attrs, body])
        return self.group('lt-nd-faq', self.head(s) + parts, 'section', anchor='nd-fq')

    def band(self, s):
        title = s.select_one('h2')
        name = self.text(title.select_one('.it'))
        title.select_one('.it').decompose()
        inner = [['core/heading', {'content': '%s <em>%s</em>' % (self.text(title), name), 'level': 2}, []], self.make(self.words(s.select_one('p'))),
                 ['core/buttons', {}, [self.button(a) for a in s.select('.bt a')]]]
        return self.group('lt-nd-band', inner, 'section', templateLock='contentOnly')

    def header(self):
        head = super().header()
        head['slug'] = self.old['slug']
        return head

    def tree(self):
        import os
        self.source = open(os.path.join(light.ROOT, 'content', 'pages', SLUG + '.html'), encoding='utf-8').read()
        root = self.soup.select_one('#ndx')
        fab = self.soup.select_one('#ndfab')
        return [self.hero(root.select_one('section.hero')), self.menu(root.select_one('.sn')), self.shift(root.select_one('#nd-shift')), self.pain(root.select_one('#nd-pain')),
                self.out(root.select_one('#nd-out')), self.quote(root.select_one('section.qt')), self.journey(root.select_one('#nd-jr')),
                self.speaker(root.select_one('#nd-spk')), self.price(root.select_one('#nd-pr')), self.faq(root.select_one('#nd-fq')), self.band(root.select_one('section.cl')),
                ['core/buttons', {'className': 'lt-nd-fab'}, [self.button(fab, 'is-style-arrow')]]]


if __name__ == '__main__':
    light.main([SLUG], Director)
