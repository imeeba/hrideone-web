#!/usr/bin/env python3
"""Builds the clean-block Public Training page from live.

    python3 scripts/clean/public.py      writes content/pages/public-training.html

The page has a look of its own on live (root #hdpt). Here it is the component "pub" of the light template:

- the opening is a cover; the card of the next class and the three figures beside it are plain text that the
  page script (assets/js/light/pub.js) fills from the class dates
- every course is a row an editor can change: picture, kind, name, sentence, link. Its colour is the "tone" of
  the row. The script adds the next class to each row, puts the course that starts first on top and builds the
  filter from the kinds
- the class dates are not on this page: each course page keeps its own (block "รอบเรียนและราคา"), courses
  without a page here keep theirs in the schedule block of this page (scripts/convert/data/public-runs.json,
  keys starting with @). The schedule block prints them as a table and hands them to the script, which draws the
  year chart in its place

The live page is read from /tmp/ts-cache/public-training.json, or from the frozen copy named by STRATEGY_DOM. It
must be a copy taken after the first pointer move: live draws the rows only then.
"""
import json
import os
import re

import light
from light import Light
from strategy import UPLOADS

RUNS = os.path.join(os.path.dirname(__file__), '..', 'convert', 'data', 'public-runs.json')
SITE = re.compile(r'^https?://hrideone\.com(?=/)')
# The order of the courses on the page (live's own list; the script reorders the rows by date) and the address
# of a row (a link from the opening or from the year chart leads to it).
ORDER = ['The New Manager', 'The Next Director', 'Oxygen Leadership', 'The Round Table', 'Negotiation Mastery', 'Winning Negotiation 7 Weeks',
         'Driving Growth with AI × Skooldio', 'Lean Transformation in 7 Weeks', 'KEI Japan 100-Year Company', 'TEN X']


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


class Public(Light):
    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def words(self, el):
        """Text with its line breaks; the words live sets in another colour become emphasis."""
        for mark in el.select('.hl2'):
            mark.name, mark.attrs = 'em', {}
        html = self.rich(el)
        html = re.sub(r'</?(?:span|div)[^>]*>', '', html)
        return re.sub(r'\s+', ' ', html).strip()

    def heading(self, el, level):
        return ['core/heading', {'content': self.words(el), 'level': level}, []]

    def button(self, a, cls=None):
        attrs = {'text': self.text(a), 'url': SITE.sub('', a['href'])}
        if a['href'].startswith('#'):
            attrs['url'] = {'#hdCourses': '#courses', '#hdYear': '#schedule'}[a['href']]
        if a.get('target') == '_blank':
            attrs.update({'linkTarget': '_blank', 'rel': 'noopener'})
        if cls:
            attrs['className'] = cls
        return ['core/button', attrs, []]

    def hero(self, s):
        big = s.select_one('h1 .big')
        name = big.decode_contents().replace('<br/>', '<br>')
        name = re.sub(r'<span[^>]*>(.*?)</span>', r'<em>\1</em>', name)
        stats = []
        for box in s.select('.st3 > div'):
            stats.append(['core/list-item', {'content': '<strong>%s</strong>%s' % (self.text(box.select_one('.t-b')), self.words(box.select_one('.t-span')))}, []])
        side = self.group('lt-pubhero__side', [
            self.make('<a href="#courses">%s</a>' % self.text(s.select_one('#hdNp small')), 'lt-pubhero__next'),
            ['core/list', {'className': 'lt-pubhero__stats'}, stats],
        ])
        inner = [
            ['core/heading', {'content': name, 'level': 1}, []],
            self.make(self.words(s.select_one('h1 .sm')), 'lt-pubhero__line'),
            self.make(self.words(s.select_one('.lead')), 'lt-pubhero__lead'),
            ['core/buttons', {}, [self.button(s.select_one('.btn.p a')), self.button(s.select_one('.btn.o a'), 'is-line')]],
            side,
        ]
        url = UPLOADS + '2026/12/866A3029.webp'
        return ['core/cover', {'url': url, 'id': self.image_id(url), 'dimRatio': 60, 'customOverlayColor': '#08161e', 'isUserOverlayColor': True, 'isDark': True,
                               'focalPoint': {'x': 0.58, 'y': 0.35}, 'tagName': 'section', 'className': 'lt-pubhero', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, inner]

    def why(self, s):
        cards = []
        for card in s.select('.wc'):
            icon = card.select_one('svg')
            for key in ('class', 'style'):
                del icon[key]
            icon['stroke-width'] = '1.5'
            cards.append(['hri/step', {'className': 'lt-pubwhy__card'}, [
                ['hri/svg', {'code': str(icon), 'className': 'lt-pubwhy__icon'}, []],
                self.heading(card.select_one('h3'), 3),
                self.make(self.words(card.select_one('.t-p'))),
            ]])
        return self.group('lt-pubwhy', [self.make(self.text(s.select_one('.ey')), 'lt-pubkicker'), self.heading(s.select_one('h2'), 2)] + cards, 'section', templateLock='contentOnly')

    def courses(self, s):
        rows = {}
        for row in s.select('#hdGrid .rw'):
            name = self.text(row.select_one('h3'))
            inner = []
            img = row.select_one('.th img')
            if img:
                inner.append(['core/image', {'url': img['src'], 'alt': name, 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []])
            link = row.select_one('.ga a')
            inner += [
                self.make(self.text(row.select_one('.tag')), 'lt-pubrow__kind'),
                ['core/heading', {'content': name, 'level': 3}, []],
                self.make(self.words(row.select_one('.ptr-b .t-p'))),
                ['core/buttons', {}, [self.button(link)]],
            ]
            tone = re.search(r'--k:\s*(#[0-9a-fA-F]+)', row['style']).group(1).lower()
            rows[name] = ['hri/step', {'className': 'lt-pubrow', 'anchor': slug(name), 'tone': tone}, inner]
        assert sorted(rows) == sorted(ORDER), sorted(rows)
        head = self.group('lt-pubcourses__head', [self.make(self.text(s.select_one('.ey')), 'lt-pubkicker'), self.heading(s.select_one('h2'), 2)])
        return self.group('lt-pubcourses', [head] + [rows[name] for name in ORDER], 'section', anchor='courses', templateLock='contentOnly')

    def year(self, s):
        runs = json.load(open(RUNS, encoding='utf-8'))
        links = {self.text(row.select_one('h3')): row.select_one('.ga a')['href'] for row in self.soup.select('#hdGrid .rw')}
        extra = [{'title': name, 'link': links[name], 'runs': runs['@' + name]} for name in ORDER if '@' + name in runs]
        # Live starts the first line with a square sign from a font the visitor may not have: the styles draw it.
        key = [['core/list-item', {'content': self.text(item).lstrip('■ ')}, []] for item in s.select('.gkey .t-span')]
        return self.group('lt-pubyear', [
            self.make(self.text(s.select_one('.ey')), 'lt-pubkicker'),
            self.heading(s.select_one('h2'), 2),
            ['hri/public-schedule', {'extra': extra}, []],
            ['core/list', {'className': 'lt-pubyear__key'}, key],
        ], 'section', anchor='schedule')

    def band(self, s):
        buttons = [self.button(a, None if i else 'is-dark') for i, a in enumerate(s.select('.ctb a'))]
        return self.group('lt-pubband', [self.heading(s.select_one('h2'), 2), self.make(self.words(s.select_one('.lead'))), ['core/buttons', {}, buttons]],
                          'section', templateLock='contentOnly')

    def tree(self):
        root = self.soup.select_one('#hdpt')
        return [self.hero(root.select_one('.hp')), self.why(root.select_one('.why')), self.courses(root.select_one('#hdCourses')),
                self.year(root.select_one('#hdYear')), self.band(root.select_one('.ct'))]


if __name__ == '__main__':
    light.main(['public-training'], Public)
