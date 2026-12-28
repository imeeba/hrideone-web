#!/usr/bin/env python3
"""Builds the clean-block page of the course AHEAD: Cambridge from live.

    python3 scripts/clean/ahead.py      writes content/pages/public-training__ahead.html

The page has a look of its own on live (root #ah). Here it is the component "ah" of the light template:

- the page menu, the opening (a cover with the facts of the course as a list) and the row of figures
- "pain" is a numbered list, "keys" a list beside its heading, then a row of pictures (a gallery)
- the agenda is five details blocks, the speakers and the three packages are cards an editor can change
- the closing band is a cover with the three ways to apply

The live page is read from /tmp/ts-cache/public-training__ahead.json, or from the frozen copy named by
STRATEGY_DOM.
"""
import re

import light
from light import Light
from strategy import UPLOADS

# Live sets these pictures in its style sheet, not in the markup.
HERO = UPLOADS + '2026/12/ahead-cambridge-kings-college.webp'
BAND = UPLOADS + '2026/12/ahead-cambridge-punting.webp'
ANCHORS = {'#pain': '#pain', '#keys': '#keys', '#agenda': '#agenda', '#speaker': '#speakers', '#price': '#price'}
# What each button of the closing band is for (its sign is drawn by the styles).
WAYS = ['is-apply', 'is-chat', 'is-phone']


class Ahead(Light):
    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def words(self, el):
        html = self.rich(el)
        html = re.sub(r'</?(?:span|div)[^>]*>', '', html)
        return re.sub(r'\s+', ' ', html).strip()

    def button(self, a, cls=None):
        attrs = {'text': self.text(a), 'url': ANCHORS.get(a['href'], a['href'])}
        if a.get('target') == '_blank':
            attrs.update({'linkTarget': '_blank', 'rel': 'noopener'})
        if cls:
            attrs['className'] = cls
        return ['core/button', attrs, []]

    def items(self, els, cls=None):
        attrs = {'className': cls} if cls else {}
        return ['core/list', attrs, [['core/list-item', {'content': html}, []] for html in els]]

    def head(self, s):
        return [self.make(self.text(s.select_one('.ah-ey')), 'lt-ah-kicker'), ['core/heading', {'content': self.text(s.select_one('.ah-h2')), 'level': 2}, []]]

    def menu(self, s):
        name = s.select_one('.ah-snt .elementor-heading-title').decode_contents().replace('<i>', '<em>').replace('</i>', '</em>')
        links = ['<a href="%s">%s</a>' % (ANCHORS[a['href']], self.text(a)) for a in s.select('.ah-links a')]
        return self.group('lt-ah-menu', [self.make(name, 'lt-ah-menu__name'), self.items(links), ['core/buttons', {}, [self.button(s.select_one('a.hri-btn'))]]],
                          'nav', templateLock='contentOnly', ariaLabel=s.select_one('nav')['aria-label'])

    def hero(self, s):
        facts = ['%s <strong>%s</strong>' % (self.text(row.select_one('.ah-fl')), self.text(row.select_one('.ah-fv'))) for row in s.select('.ah-fr')]
        buttons = s.select('.ah-bt a')
        inner = [
            self.make(self.text(s.select_one('.ah-ey')), 'lt-ah-hero__label'),
            ['core/heading', {'content': self.words(s.select_one('h1')), 'level': 1}, []],
            self.make(self.text(s.select_one('.ah-lead')), 'lt-ah-hero__lead'),
            self.make(self.text(s.select_one('.ah-p'))),
            ['core/buttons', {}, [self.button(buttons[0], 'is-style-arrow'), self.button(buttons[1], 'is-line')]],
            self.items(facts, 'lt-ah-hero__facts'),
        ]
        return ['core/cover', {'url': HERO, 'id': self.image_id(HERO), 'dimRatio': 0, 'isDark': True, 'focalPoint': {'x': 0.5, 'y': 0.4}, 'tagName': 'section',
                               'className': 'lt-ah-hero', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, inner]

    def stats(self, s):
        out = []
        for box in s.select('.st'):
            figure = box.select_one('.gxs-n .elementor-heading-title').decode_contents().replace('<i>', '<em>').replace('</i>', '</em>')
            out.append('<strong>%s</strong>%s' % (re.sub(r'\s+', '', figure), self.text(box.select_one('.gxs-l'))))
        return self.items(out, 'lt-ah-stats')

    def pain(self, s):
        cards = ['core/list', {'ordered': True}, [['core/list-item', {'content': self.text(card.select_one('.ah-pt'))}, []] for card in s.select('.ah-pc')]]
        return self.group('lt-ah-pain', self.head(s) + [cards], 'section', anchor='pain', templateLock='contentOnly')

    def keys(self, s):
        return self.group('lt-ah-keys', self.head(s) + [self.make(self.text(s.select_one('.ah-kp'))), self.items([self.text(li) for li in s.select('.ah-kul li')])],
                          'section', anchor='keys', templateLock='contentOnly')

    def strip(self, s):
        shots = []
        for box in s.select('.gx-strip > div'):
            url = re.search(r'url\(([^)]+)\)', box['style']).group(1)
            shots.append(['core/image', {'url': url, 'alt': '', 'id': self.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'none'}, []])
        return ['core/gallery', {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': True, 'className': 'lt-ah-strip'}, shots]

    def agenda(self, s):
        parts = []
        for item in s.select('.elementor-toggle-item'):
            parts.append(['core/details', {'summary': self.text(item.select_one('.elementor-tab-title'))}, [self.make(self.text(item.select_one('.elementor-tab-content')))]])
        return self.group('lt-ah-agenda', self.head(s) + parts, 'section', anchor='agenda')

    def speakers(self, s):
        cards = []
        for card in s.select('.ah-spc'):
            img = card.select_one('img')
            text = card.select_one('.ah-spt p')
            name = self.text(text.select_one('strong'))
            text.select_one('strong').decompose()
            cards.append(['hri/step', {'className': 'lt-ah-speaker'}, [
                ['core/image', {'url': img['src'], 'alt': name, 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []],
                ['core/heading', {'content': name, 'level': 3}, []],
                self.make(re.sub(r'\s*<br\s*/?>\s*', '<br>', text.decode_contents()).strip()),
            ]])
        return self.group('lt-ah-speakers', self.head(s) + cards, 'section', anchor='speakers', templateLock='contentOnly')

    def price(self, s):
        cards = []
        for n, card in enumerate(s.select('.ah-pcd')):
            price = card.select_one('.ah-prp .elementor-heading-title')
            unit = self.text(price.select_one('small'))
            price.select_one('small').decompose()
            inner = [
                ['core/heading', {'content': self.text(card.select_one('h3')), 'level': 3}, []],
                self.make('%s <em>%s</em>' % (self.text(price), unit), 'lt-ah-plan__price'),
                self.items([self.text(li) for li in card.select('li')]),
                ['core/buttons', {}, [self.button(card.select_one('a.hri-btn'), 'is-line' if 'hri-btn-o' in card.select_one('a.hri-btn')['class'] else None)]],
            ]
            look = 'lt-ah-plan'
            if card.select_one('.ah-rb'):
                inner.insert(0, self.make(self.text(card.select_one('.ah-rb')), 'lt-ah-plan__badge'))
                look += ' is-pick'
            elif n == 2:
                look += ' is-dark'
            cards.append(['hri/step', {'className': look}, inner])
        return self.group('lt-ah-price', self.head(s) + cards, 'section', anchor='price', templateLock='contentOnly')

    def band(self, s):
        buttons = [self.button(a, WAYS[i]) for i, a in enumerate(s.select('.ah-ctr a'))]
        inner = [['core/heading', {'content': self.text(s.select_one('h2')), 'level': 2}, []], self.make(self.text(s.select_one('.ah-cthp'))), ['core/buttons', {}, buttons]]
        return ['core/cover', {'url': BAND, 'id': self.image_id(BAND), 'dimRatio': 0, 'isDark': True, 'tagName': 'section', 'anchor': 'contact',
                               'className': 'lt-ah-band', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, inner]

    def header(self):
        head = super().header()
        head['slug'] = self.old['slug']
        return head

    def tree(self):
        root = self.soup.select_one('#ah')
        return [self.menu(root.select_one('.ah-sn')), self.hero(root.select_one('.ah-hero')), self.stats(root.select_one('.gx-stats')), self.pain(root.select_one('#pain')),
                self.keys(root.select_one('#keys')), self.strip(root.select_one('.gx-stripw')), self.agenda(root.select_one('#agenda')),
                self.speakers(root.select_one('#speaker')), self.price(root.select_one('#price')), self.band(root.select_one('#contact'))]


if __name__ == '__main__':
    light.main(['public-training__ahead'], Ahead)
