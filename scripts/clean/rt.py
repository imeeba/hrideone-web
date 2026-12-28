#!/usr/bin/env python3
"""Builds the clean-block page of the course The Round Table from live.

    python3 scripts/clean/rt.py      writes content/pages/public-training__the-round-table.html

The live page is hand-written HTML with its styles on every element (root #rt). Here it is the component
"rt" of the light template:

- page menu, then the opening: text, the sample result board (a drawing, a card with four labelled bars the
  styles draw, a phone note) and the three facts of the class
- "pain": text beside a cover, then five cards with a drawing each
- the mission panel: text, four figures, the seven characters (drawings and a list of their names)
- four steps, the quote with the sum (three cards and the two signs), three result cards with bars
- the 4C framework: four cards around the wheel drawing and a details block with the twelve behaviours
- key results as a table, who it is for, the coach, a gallery the page script turns into a moving row
- price (what you get, the price card), questions as details blocks, the contact card, the floating
  buttons and the enquiry form, which the page script opens as a dialog

Phrases live keeps on one line are marked with the format "hri-keep" (hri-core registers it for the editor).

The live page is read from /tmp/ts-cache/public-training__the-round-table.json, or from the frozen copy
named by STRATEGY_DOM.
"""
import json
import os
import re

from bs4 import BeautifulSoup

import light
from light import Light

SLUG = 'public-training__the-round-table'
SITE = 'https://hrideone.com'
FORM = {'submitLabel': 'ส่งข้อมูล ให้ทีมงานติดต่อกลับ', 'plain': True, 'fields': [
    {'k': 'name', 'l': 'ชื่อ-นามสกุล', 'w': 100, 'p': 'ชื่อ นามสกุล', 'r': True},
    {'k': 'company', 'l': 'บริษัท', 'w': 50, 'p': 'ชื่อบริษัท', 'r': True},
    {'k': 'position', 'l': 'ตำแหน่ง', 'w': 50, 'p': 'ตำแหน่งงาน', 'r': True},
    {'k': 'phone', 'l': 'เบอร์โทร', 'w': 50, 'p': '08x-xxx-xxxx', 'r': True},
    {'k': 'email', 'l': 'อีเมล', 'w': 50, 'p': 'name@company.com', 'r': True},
    {'k': 'pdpa', 'l': 'ยินยอมให้ HRI DeOne เก็บและใช้ข้อมูลเพื่อติดต่อกลับและแจ้งข่าวสารหลักสูตร ตาม <a href="/privacy-notice/" target="_blank" rel="noopener">Privacy Notice</a>', 'w': 100, 'r': True}]}
ASK = '#rt-ask'


def kids(el):
    return el.find_all(recursive=False)


class RoundTable(Light):
    def words(self, el):
        """Inner HTML with the marks an editor can make: bold, the highlighted words, a phrase kept on one line."""
        el = BeautifulSoup(el.decode_contents(), 'html.parser')
        for node in el.find_all(True):
            if node.decomposed:
                continue
            style = (node.get('style') or '').replace(' ', '')
            if node.name == 'svg':
                node.decompose()
            elif node.name == 'br':
                node.attrs = {}
            elif node.name == 'b':
                node.name, node.attrs = 'strong', {}
            elif node.name == 'span' and 'white-space:nowrap' in style:
                if 'gt' in (node.get('class') or []):           # highlighted and kept on one line
                    node.wrap(el.new_tag('em'))
                node.attrs = {'class': 'hri-keep'}
            elif node.name == 'span' and ('gt' in (node.get('class') or []) or 'color:' in style):
                node.name, node.attrs = 'em', {}
            elif node.name == 'a':
                node.attrs = {k: v for k, v in node.attrs.items() if k in ('href', 'target', 'rel')}
            else:
                node.unwrap()
        html = re.sub(r'\s+', ' ', str(el)).strip()
        return re.sub(r'\s*<br/?>\s*', '<br>', html)

    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def para(self, el, cls=None):
        return self.make(self.words(el), cls)

    def heading(self, el, level=2, cls=None):
        attrs = {'content': self.words(el), 'level': level}
        if cls:
            attrs['className'] = cls
        return ['core/heading', attrs, []]

    def items(self, els, cls=None):
        return ['core/list', {'className': cls} if cls else {}, [['core/list-item', {'content': html}, []] for html in els]]

    def picture(self, img, cls=None):
        src = img['src'] if img['src'].startswith('http') else SITE + img['src']
        attrs = {'url': src, 'alt': img.get('alt', ''), 'id': self.image_id(src), 'sizeSlug': 'full', 'linkDestination': 'none'}
        if cls:
            attrs['className'] = cls
        return ['core/image', attrs, []]

    def drawing(self, el, cls=None):
        drawing = el if el.name == 'svg' else el.find('svg')
        # A line icon: live sets the line width from a variable on the icon; here it is the icon's own attribute.
        width = re.search(r'--hs:\s*([\d.]+)', drawing.get('style') or '')
        if width:
            drawing['stroke-width'] = width.group(1).rstrip('0').rstrip('.')
        if 'hri-ln' in (drawing.get('class') or []):
            del drawing['class']
        block = self.svg(drawing, cls or '')
        block[1]['code'] = re.sub(r'^(<svg\b[^>]*?)\sstyle="[^"]*"', r'\1', block[1]['code'])
        if not cls:
            del block[1]['className']
        return block

    def button(self, a, cls=None, text=None):
        attrs = {'text': text or self.text(a), 'url': a.get('href') or ASK}
        if a.get('target') == '_blank' or attrs['url'].startswith('https://forms.'):
            attrs.update({'linkTarget': '_blank', 'rel': 'noopener'})
        if cls:
            attrs['className'] = cls
        return ['core/button', attrs, []]

    def head(self, box):
        """Small label, heading and (sometimes) a paragraph."""
        out = [self.make(self.text(box.find('div', recursive=False)), 'lt-rt-kicker'), self.heading(box.find('h2'))]
        if box.find('p', recursive=False):
            out.append(self.para(box.find('p', recursive=False)))
        return out

    # --- parts ---------------------------------------------------------------------------------
    def menu(self, s):
        links = ['<a href="%s">%s</a>' % (a['href'], self.text(a)) for a in s.select('nav a')]
        return self.group('lt-rt-menu', [self.para(s.select_one('.sub > div > span'), 'lt-rt-menu__name'), self.items(links),
                                         ['core/buttons', {}, [self.button(s.select_one('a.btn'))]]],
                          'nav', templateLock='contentOnly', ariaLabel='ส่วนต่าง ๆ ของหน้านี้')

    def hero(self, s):
        grid, strip = [k for k in kids(s) if 'blob' not in (k.get('class') or [])]
        left, board = kids(grid)
        by, badge, title, cta = kids(left)
        lines = kids(title)
        text = self.group('lt-rt-hero__text', [
            self.group('lt-rt-hero__by', [self.picture(i) for i in by.select('img')] + [self.make(self.text(by.find_all('span')[-1]))]),
            self.para(badge.find('span'), 'lt-rt-hero__batch'),
            ['core/heading', {'content': self.words(lines[0]), 'level': 1}, []],
            self.para(lines[1], 'lt-rt-hero__claim'),
            self.para(lines[2], 'lt-rt-hero__lead'),
            ['core/buttons', {}, [self.button(a, 'is-line' if n else '') for n, a in enumerate(cta.select('a'))]],
        ])
        card = board.select_one('.hcard')
        top, rows = kids(card)
        sample = self.group('lt-rt-board', [
            self.drawing(board.find('svg', recursive=False), 'lt-rt-board__table'),
            self.group('lt-rt-board__card', [self.make(self.text(top.find('b')), 'lt-rt-board__title'), self.make(self.text(top.find('span')), 'lt-rt-board__live'),
                                             self.items([self.text(kids(r)[0]) for r in kids(rows)], 'lt-rt-bars')]),
            self.group('lt-rt-board__phone', [self.para(board.select_one('.hph > div > div'))]),
        ])
        facts = ['<em>%s</em><strong>%s</strong>' % tuple(self.text(d) for d in kids(it.find('div', recursive=False))) for it in strip.select('.it')]
        promo = kids(strip.select_one('.pro'))
        strip = self.group('lt-rt-hero__facts', [self.items(facts), self.make('%s<br><strong>%s</strong>' % (self.text(promo[0]), self.text(promo[1])))])
        return self.group('lt-rt-hero', [text, sample, strip], 'section', templateLock='contentOnly')

    def pain(self, s):
        top, row = kids(s.find('div', recursive=False))
        words, view = kids(top)
        img = view.find('img')
        src = SITE + img['src']
        cover = ['core/cover', {'url': src, 'id': self.image_id(src), 'alt': img.get('alt', ''), 'dimRatio': 60, 'customOverlayColor': '#081420', 'isDark': True,
                                'className': 'lt-rt-pain__view', 'layout': {'type': 'default'}}, [self.para(view.find('div').find('span'))]]
        traps = [self.step('lt-rt-trap', [self.make(self.text(c.find('span', recursive=False)), 'lt-rt-trap__tag'), self.drawing(c.find('svg')),
                                          self.heading(c.find('h3'), 3), self.para(c.find('p'))]) for c in kids(row)]
        return self.group('lt-rt-pain', self.head(words) + [cover, self.group('lt-rt-pain__traps', traps)], 'section', anchor='pain', templateLock='contentOnly')

    def mission(self, s):
        top, panel = kids(s.find('div', recursive=False))
        upper, lower = kids(panel)
        story, facts = kids(upper)
        figures = ['<strong>%s</strong>%s' % tuple(self.text(d) for d in kids(f)) for f in kids(facts)]
        note, cast, closing = kids(lower)
        knights = kids(cast)
        quest = self.group('lt-rt-quest', [
            self.make(self.text(story.find('div')), 'lt-rt-kicker'), self.heading(story.find('h2'), 3), self.para(story.find('p')),
            self.items(figures, 'lt-rt-quest__figures'),
            self.make(self.text(note), 'lt-rt-quest__note'),
            self.group('lt-rt-cast', [self.drawing(k.find('svg')) for k in knights] + [self.items([self.text(kids(k)[1]) for k in knights])]),
            self.para(closing, 'lt-rt-quest__moral'),
        ])
        return self.group('lt-rt-mission', self.head(top) + [quest], 'section', anchor='mission', templateLock='contentOnly')

    def how(self, s):
        top, row = kids(s.find('div', recursive=False))
        steps = []
        for st in row.select('.js'):
            no, name, text = kids(kids(st)[1])
            steps.append(self.step('lt-rt-stage', [self.drawing(st.find('svg')), self.make(self.text(no), 'lt-rt-stage__no'), self.heading(name, 3), self.para(text)]))
        return self.group('lt-rt-how', self.head(top) + [self.group('lt-rt-how__steps', steps)], 'section', anchor='how', templateLock='contentOnly')

    def turn(self, s):
        box = [k for k in kids(s) if 'blob' not in (k.get('class') or [])][0]
        quote, title, row = kids(box)
        said = [self.make(self.text(kids(quote)[0])), self.make(self.text(kids(quote)[1]))]
        parts = []
        for el in kids(row):
            if el.name == 'span':
                parts.append(self.make(self.text(el), 'lt-rt-sum__sign'))
            else:
                parts.append(self.step('lt-rt-sum__part', [self.drawing(el.find('svg')), self.make(self.text(kids(el)[1]), 'lt-rt-sum__name'), self.make(self.text(kids(el)[2]))]))
        return self.group('lt-rt-turn', [['core/quote', {}, said], self.heading(title), self.group('lt-rt-sum', parts)], 'section', anchor='turn', templateLock='contentOnly')

    def measure(self, s):
        top, row = kids(s.find('div', recursive=False))
        cards = []
        for c in kids(row):
            lines = []
            for r in kids(kids(kids(c)[2])[0]):
                first = kids(r)[0]
                lines.append('%s<strong>%s</strong>' % (self.text(first.find('span')), self.text(first.find('b'))) if first.find('b') else self.text(first))
            cards.append(self.step('lt-rt-answer', [self.heading(c.find('h3'), 3), self.items(lines, 'lt-rt-bars' if '<strong>' not in lines[0] else 'lt-rt-scores')]))
        return self.group('lt-rt-measure', self.head(top) + cards, 'section', anchor='measure', templateLock='contentOnly')

    def framework(self, s):
        top, row = kids(s.find('div', recursive=False))
        left, wheel, right, more = kids(row)

        def ways(col):
            out = []
            for c in kids(col):
                name, text = kids(kids(c)[1])
                out.append(self.step('lt-rt-way', [self.drawing(c.find('svg')), self.make(self.text(name), 'lt-rt-way__name'), self.para(text)]))
            return out
        habits = []
        for col in kids(kids(more)[1]):
            parts = kids(col)
            habits.append(self.group('lt-rt-habit', [['core/heading', {'content': self.text(parts[0]), 'level': 3}, []],
                                                     self.items(['<strong>%s</strong>%s' % tuple(self.text(d) for d in kids(p)) for p in parts[1:]])]))
        details = ['core/details', {'summary': self.text(more.find('summary'))}, [self.group('lt-rt-habits', habits)]]
        inner = self.head(top) + [self.group('lt-rt-framework__ways', ways(left)), self.drawing(wheel.find('svg'), 'lt-rt-wheel'),
                                  self.group('lt-rt-framework__ways', ways(right)), details]
        return self.group('lt-rt-framework', inner, 'section', anchor='framework')

    def results(self, s):
        top, card = kids(s.find('div', recursive=False))
        rows = kids(card)

        def cell(el, tag):
            return {'content': self.words(el) if el is not None else '', 'tag': tag}
        first = kids(rows[0])
        heads = []
        for el in (first[0], None, first[2]):
            if el is None:
                heads.append({'content': '', 'tag': 'th'})
            else:
                heads.append({'content': '<strong>%s</strong>%s' % (self.text(el.find('h3')), self.words(kids(el)[2])), 'tag': 'th'})
        body = [{'cells': [cell(c, 'td') for c in kids(r)]} for r in rows[1:]]
        table = ['core/table', {'hasFixedLayout': False, 'head': [{'cells': heads}], 'body': body}, []]
        return self.group('lt-rt-results', self.head(top) + [table], 'section', templateLock='contentOnly')

    def who(self, s):
        top, row = kids(s.find('div', recursive=False))
        seats = [self.step('lt-rt-seat', [self.drawing(c.find('svg')), self.make(self.text(c.find('div', recursive=False)), 'lt-rt-seat__tag'),
                                          self.heading(c.find('h3'), 3), self.para(c.find('p'))]) for c in kids(row)]
        return self.group('lt-rt-who', self.head(top) + seats, 'section', templateLock='contentOnly')

    def coach(self, s):
        photo, words = kids(s.find('div', recursive=False))
        parts = kids(words)
        inner = [self.picture(photo.find('img')), self.make(self.text(parts[0]), 'lt-rt-kicker'), self.heading(parts[1]), self.make(self.text(parts[2]), 'lt-rt-coach__role')]
        inner += [self.para(p) for p in words.find_all('p', recursive=False)]
        inner.append(self.items([self.text(c) for c in kids(parts[-1])], 'lt-rt-coach__past'))
        return self.group('lt-rt-coach', inner, 'section', anchor='coach', templateLock='contentOnly')

    def gallery(self, s):
        shots = [f.find('img') for f in s.select('figure') if not f.has_attr('aria-hidden')]
        images = []
        for i in shots:
            block = self.picture(i)
            images.append(block)
        return self.group('lt-rt-gallery', [self.heading(s.find('h2')), ['core/gallery', {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': True}, images]],
                          'section', templateLock='contentOnly')

    def price(self, s):
        top, grid = kids(s)
        gets, card = kids(grid)
        title, got, info = kids(gets)
        when = []
        for r in kids(info):
            label, value = kids(r)
            when.append('<em>%s</em>%s' % (self.text(label), self.words(value) if value.name == 'span' else '<strong>%s</strong>' % self.text(value)))
        left = self.group('lt-rt-price__gets', [self.make(self.text(title), 'lt-rt-price__title'), self.items([self.text(r) for r in kids(got)], 'lt-rt-price__list'),
                                                self.items(when, 'lt-rt-price__when')])
        strip, amount, member, _gap, apply, ask = kids(card)
        deal = '<strong>%s</strong><em>%s</em>' % (self.text(strip.find('b', recursive=False)), self.words(strip.find('span', recursive=False)))
        figures = kids(amount)
        cost = '%s <strong>%s</strong> %s' % tuple(self.text(f) for f in figures)
        mspans = member.find_all('span', recursive=False)
        box = self.group('lt-rt-price__member', [self.picture(member.find('img')), self.para(mspans[0]), self.make(self.text(mspans[1]), 'lt-rt-price__with')])
        right = self.group('lt-rt-price__card', [self.make(deal, 'lt-rt-price__deal'), self.make(cost, 'lt-rt-price__amount'), box,
                                                 ['core/buttons', {}, [self.button(apply), self.button(ask, 'is-line')]]])
        inner = self.head(top) + [left, right]
        runs = re.search(r'<!-- wp:hri/course-runs (\{.*?\}) /-->', self.source)
        if runs:
            inner.append(['hri/course-runs', json.loads(runs.group(1)), []])
        return self.group('lt-rt-price', inner, 'section', anchor='price', templateLock='contentOnly')

    def faq(self, s):
        top, grid = kids(s.find('div', recursive=False))
        parts = [['core/details', {'summary': self.text(d.find('summary'))}, [self.para(d.find('p'))]] for d in kids(grid)]
        return self.group('lt-rt-faq', self.head(top) + parts, 'section', anchor='faq')

    def band(self, s):
        card = s.find('div', recursive=False)
        words, buttons = kids(card)
        looks = ['is-ask', 'is-chat', 'is-line is-phone']
        inner = [self.make(self.text(kids(words)[0]), 'lt-rt-band__title'), self.make(self.text(kids(words)[1])),
                 ['core/buttons', {}, [self.button(b, looks[n]) for n, b in enumerate(kids(buttons))]]]
        return self.group('lt-rt-band', [self.group('lt-rt-band__card', inner)], 'section', templateLock='contentOnly')

    def fabs(self, s):
        bar = s.select_one('.mbar')
        return ['core/buttons', {'className': 'lt-rt-fabs'}, [self.button(bar.find('a'), 'lt-rt-fabs__apply'), self.button(s.select_one('.fab'), 'is-ask')]]

    def ask(self, s):
        top = kids(kids(s)[0])[0]
        tag, title, text = top.find_all('div', recursive=False)
        head = self.group('lt-rt-form__head', [self.make(self.text(tag), 'lt-rt-form__tag'), self.heading(title, 2), self.make(self.text(text))])
        box = self.group('lt-rt-form__box', [head, ['hri/lead-form', FORM, []]])
        return self.group('lt-rt-form', [box], anchor=ASK[1:])

    def header(self):
        head = super().header()
        head['slug'] = self.old['slug']
        return head

    def tree(self):
        self.source = open(os.path.join(light.ROOT, 'content', 'pages', SLUG + '.html'), encoding='utf-8').read()
        parts = kids(self.soup.select_one('#rt'))
        names = ['menu', 'hero', 'pain', 'mission', 'how', 'turn', 'measure', 'framework', 'results', 'who', 'coach', 'gallery', 'price', 'faq', 'band', 'fabs', 'ask']
        return [getattr(self, name)(part) for name, part in zip(names, parts)]


if __name__ == '__main__':
    light.main([SLUG], RoundTable)
