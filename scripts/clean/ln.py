#!/usr/bin/env python3
"""Builds the clean-block page of the course Lean Transformation in 7 Weeks from live.

    python3 scripts/clean/ln.py      writes content/pages/public-training__lean-transformation-in-7-weeks.html

The live page (root #lean) is drawn by its own script from a template, with the styles on every element.
Here it is the component "ln" of the light template:

- page menu, the opening (tags, title, claim, buttons, a quote, the drawing, three facts), the red quote
- "pain": five kinds of business, each a small card with the name of one job, its eight steps (the ones
  that add nothing carry a mark) and four sentences about waste. The page script turns the five cards
  into tabs and one moving picture (all steps, the marked ones, what is left) and writes the chosen
  business' sentences under the four waste drawings
- client logos, the framework (three terms beside the house drawing), the seven weeks in three phases
  with the day-by-day table in a details block
- reviews: a gallery of clip covers linking to YouTube (the script makes the moving row) and three quotes
- who it is for, the trainers, a photo gallery (moving row), price with a seat counter the script adds,
  questions, the contact band, the floating buttons and the enquiry form the script opens as a dialog

The enquiry form is not in the frozen markup (live draws it when it is opened), so its three lines of
heading are written here.
"""
import json
import os
import re

import light
from rt import FORM, RoundTable, kids

SLUG = 'public-training__lean-transformation-in-7-weeks'
ASK = '#ln-ask'
ASK_HEAD = ('Lean Transformation in 7 Weeks รุ่นที่ 3', 'ขอคุยก่อนว่าเหมาะกับเราไหม', 'ฝากข้อมูลไว้ ทีมงานจะติดต่อกลับ')


class Lean(RoundTable):
    def button(self, a, cls=None, text=None):
        block = super().button(a, cls, text)
        if a.name == 'button':
            block[1]['url'] = ASK
        return block

    def title(self, box):
        """Heading of a part and, where live has one, the paragraph under it."""
        out = [self.heading(box.find('h2'))]
        if box.find('p'):
            out.append(self.para(box.find('p')))
        return out

    def card(self, cls, c, level=3):
        return self.step(cls, [self.drawing(c.find('svg')), self.heading(c.find('h3'), level)] + ([self.para(c.find('p'))] if c.find('p') else []))

    # --- parts ---------------------------------------------------------------------------------
    def menu(self, s):
        links = ['<a href="%s">%s</a>' % (a['href'], self.text(a)) for a in s.select('nav a')]
        return self.group('lt-ln-menu', [self.para(s.select_one('div > span'), 'lt-ln-menu__name'), self.items(links),
                                         ['core/buttons', {}, [self.button(s.select_one('a.btn'))]]],
                          'nav', templateLock='contentOnly', ariaLabel='ส่วนต่าง ๆ ของหน้านี้')

    def hero(self, s):
        grid, strip = kids(s)
        left, art = kids(grid)
        tags, title, cta, said = kids(left)
        name, claim = kids(title)
        first, second, third = kids(name)
        h1 = '<strong>%s</strong> %s<br>%s' % (self.text(first), self.text(second), self.words(third))
        quote = ['core/quote', {'citation': self.text(said.find('figcaption'))}, [self.make(self.text(said.find('blockquote')))]]
        words = self.group('lt-ln-hero__words', [
            self.items([self.words(t) for t in kids(tags)], 'lt-ln-hero__tags'),
            ['core/heading', {'content': h1, 'level': 1}, []],
            self.para(claim, 'lt-ln-hero__claim'),
            ['core/buttons', {}, [self.button(cta.find_all('a')[0]), self.button(cta.find_all('a')[1], 'is-line')]],
            quote])
        facts = []
        for f in strip.select('.istrip > div:not(.idiv)'):
            label, value = kids(f.find('div', recursive=False))
            facts.append(self.step('lt-ln-fact', [self.drawing(f.find('svg')), self.make('<em>%s</em><strong>%s</strong>' % (self.text(label), self.text(value)))]))
        return self.group('lt-ln-hero', [words, self.drawing(art.find('svg'), 'lt-ln-hero__art'), self.group('lt-ln-hero__facts', facts)],
                          'section', templateLock='contentOnly')

    def quote(self, s):
        said = s.find('figure')
        return self.group('lt-ln-quote', [self.drawing(s.find('svg', recursive=False)),
                                          ['core/quote', {'citation': self.words(said.find('figcaption'))}, [self.para(said.find('blockquote'))]]],
                          'section', templateLock='contentOnly')

    def pain(self, s):
        top, _tabs, two = kids(s.find('div', recursive=False))
        view, cards = kids(two)
        jobs = []
        for job in self.jobs:
            steps = [text + (' <em>%s</em>' % mark if mark else '') for text, mark in job['r']]
            jobs.append(self.step('lt-ln-job', [self.make(job['n'], 'lt-ln-job__name'), self.make(job['p'], 'lt-ln-job__task'),
                                                self.items(steps, 'lt-ln-job__steps'), self.items(job['w'], 'lt-ln-job__waste')]))
        note = view.find_all('span')[-1]
        jobs += [self.items(self.captions, 'lt-ln-jobs__captions'), self.make(self.text(note), 'lt-ln-jobs__note')]
        wastes = [self.step('lt-ln-waste', [self.drawing(c.find('svg')), self.heading(c.find('h3'), 3)]) for c in kids(cards)]
        body = self.group('lt-ln-pain__body', [self.group('lt-ln-jobs', jobs), self.group('lt-ln-wastes', wastes)])
        return self.group('lt-ln-pain', self.title(top) + [body], 'section', anchor='pain', templateLock='contentOnly')

    def clients(self, s):
        top, row = kids(s.find('div', recursive=False))
        logos = ['core/gallery', {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': False}, [self.picture(i) for i in row.find_all('img')]]
        return self.group('lt-ln-clients', self.title(top) + [logos], 'section', anchor='clients', templateLock='contentOnly')

    def framework(self, s):
        words, house = kids(s.find('div', recursive=False))
        terms = ['<strong>%s</strong>%s' % (self.text(r.find('b')), self.text(r.find('span'))) for r in kids(words.find('div', recursive=False))]
        left = self.group('lt-ln-framework__words', self.title(words) + [self.items(terms, 'lt-ln-terms')])
        roof, *rows = kids(house)
        rooms = []
        for room in [r for row in rows for r in kids(row)]:
            parts = kids(room)
            if len(parts) == 2 and parts[0].name == 'div':
                rooms.append('<strong>%s</strong>%s' % (self.text(parts[0]), self.text(parts[1])))
            else:
                rooms.append(self.words(room))
        right = self.group('lt-ln-house', [self.drawing(roof.find('svg')), self.para(roof.find('div'), 'lt-ln-house__roof'), self.items(rooms, 'lt-ln-house__rooms')])
        return self.group('lt-ln-framework', [left, right], 'section', anchor='framework', templateLock='contentOnly')

    def journey(self, s):
        top, phases, days, last = kids(s.find('div', recursive=False))
        inner = self.title(top)
        for p in kids(phases):
            box = p.find('div', recursive=False)
            week = kids(kids(box)[0])
            dates = []
            for r in box.select('.phr'):
                what, where = kids(r.find('div', recursive=False))
                dates.append('<strong>%s</strong>%s<em>%s</em>' % (self.text(r.find('b')), self.text(what), self.text(where)))
            words = self.group('lt-ln-phase__words', [self.make('%s <strong>%s</strong>' % (self.text(week[0]), self.text(week[1])), 'lt-ln-phase__week'),
                                                      self.heading(box.find('h3'), 3), self.para(box.find('p')), self.items(dates, 'lt-ln-phase__dates')])
            inner.append(self.step('lt-ln-phase' + (' is-red' if 'php' in p['class'] else ''), [self.picture(p.find('img')), words]))
        rows = []
        for d in kids(days.find('div', recursive=False)):
            head, text = kids(d)
            rows.append('<strong>%s</strong><em>%s</em><br>%s' % (self.text(head.find('b')), self.text(head.find('span')), self.text(text)))
        inner.append(['core/details', {'summary': self.text(days.find('summary')), 'className': 'lt-ln-days'}, [self.items(rows)]])
        inner.append(self.group('lt-ln-journey__last', [['core/buttons', {}, [self.button(last.find('a'))]], self.make(self.text(last.find('span')), 'lt-ln-journey__note')]))
        return self.group('lt-ln-journey', inner, 'section', anchor='journey', templateLock='contentOnly')

    def reviews(self, s):
        top, track, bar, cards = kids(s)
        covers = []
        for link in track.find_all('a')[4:8]:                   # the row is three copies of the four clips
            cover = self.picture(link.find('img'))
            cover[1].update({'href': link['href'], 'linkDestination': 'custom', 'linkTarget': '_blank', 'rel': 'noopener',
                             'alt': 'คลิปจาก ' + link['aria-label'].split('จาก ')[1],
                             'caption': link['aria-label'].split('จาก ')[1]})
            covers.append(cover)
        inner = self.title(top) + [['core/gallery', {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': True, 'className': 'lt-ln-clips'}, covers],
                                   self.make(self.text(kids(bar.find('div', recursive=False))[1]), 'lt-ln-reviews__from')]
        said = []
        for f in cards.find_all('figure'):
            who = f.find('figcaption').find('span')
            said.append(['core/quote', {'citation': self.words(who), 'className': 'lt-ln-review'},
                         [self.make(self.text(f.find('blockquote'))), self.picture(f.find('img'))]])
        inner.append(self.group('lt-ln-reviews__said', said))
        return self.group('lt-ln-reviews', inner, 'section', anchor='reviews', templateLock='contentOnly')

    def who(self, s):
        top, row = kids(s.find('div', recursive=False))
        return self.group('lt-ln-who', self.title(top) + [self.card('lt-ln-seat', c) for c in kids(row)], 'section', anchor='who', templateLock='contentOnly')

    def coach(self, s):
        top, row, guest = kids(s.find('div', recursive=False))
        inner = self.title(top)
        for c in kids(row):
            lines = [self.words(li.find_all('span', recursive=False)[1]) for li in c.find_all('li')]
            inner.append(self.step('lt-ln-trainer', [self.picture(c.find('img')), self.heading(c.find('h3'), 3),
                                                     self.make(self.text(c.find('h3').find_next_sibling('div')), 'lt-ln-trainer__role'), self.items(lines)]))
        who, what = kids(guest)
        left = self.group('lt-ln-guest__who', [self.make(self.text(kids(who)[0]), 'lt-ln-guest__tag'), self.picture(who.find('img')), self.heading(who.find('h3'), 3),
                                               self.make(self.text(who.find('h3').find_next_sibling('div')), 'lt-ln-trainer__role'), self.para(who.find('p'))])
        topics = []
        for t in kids(what.select_one('.dsg')):
            name, text = kids(t.find('div', recursive=False))
            topics.append('<strong>%s</strong>%s' % (self.text(name), self.text(text)))
        inner.append(self.group('lt-ln-guest', [left, self.para(kids(what)[0], 'lt-ln-guest__title'), ['core/list', {'ordered': True, 'className': 'lt-ln-guest__topics'},
                                                                                                      [['core/list-item', {'content': t}, []] for t in topics]]]))
        return self.group('lt-ln-coach', inner, 'section', anchor='coach', templateLock='contentOnly')

    def gallery(self, s):
        shots = [f.find('img') for f in s.select('figure')[10:20]]
        return self.group('lt-ln-gallery', [self.heading(s.find('h2')), ['core/gallery', {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': True}, [self.picture(i) for i in shots]]],
                          'section', templateLock='contentOnly')

    def price(self, s):
        title, grid = s.find('h2', recursive=False), s.find('div', recursive=False)
        gets, card = kids(grid)
        head, got, info = kids(gets)
        when = []
        for r in kids(info):
            label, value = kids(r)
            if value.name == 'b':
                when.append('<em>%s</em><strong>%s</strong>' % (self.text(label), self.words(value)))
            else:                                                # a value with a lighter note under it
                main = value.find('b').extract()
                when.append('<em>%s</em><strong>%s<br><em>%s</em></strong>' % (self.text(label), self.text(main), self.text(value)))
        left = self.group('lt-ln-price__gets', [self.heading(head, 3), self.items([self.text(r) for r in kids(got)], 'lt-ln-price__list'), self.items(when, 'lt-ln-price__when')])
        top, amount, rule, seats, apply, ask = kids(card)
        name, only = kids(top)
        figure, unit = kids(amount)
        right = self.group('lt-ln-price__card', [
            self.make('%s <em>%s</em>' % (self.text(name), self.text(only)), 'lt-ln-price__title'),
            self.make('<strong>%s</strong> %s' % (self.text(figure), self.text(unit)), 'lt-ln-price__amount'),
            self.para(rule, 'lt-ln-price__rule'),
            self.make(self.text(seats.find('span')), 'lt-ln-price__seats'),
            ['core/buttons', {}, [self.button(apply), self.button(ask, 'is-line')]]])
        inner = [self.drawing(s.find('svg', recursive=False), 'lt-ln-price__art'), self.heading(title), left, right]
        runs = re.search(r'<!-- wp:hri/course-runs (\{.*?\}) /-->', self.source)
        if runs:
            inner.append(['hri/course-runs', json.loads(runs.group(1)), []])
        return self.group('lt-ln-price', inner, 'section', anchor='price', templateLock='contentOnly')

    def faq(self, s):
        top, grid = kids(s.find('div', recursive=False))
        parts = [['core/details', {'summary': self.text(d.find('summary'))}, [self.para(d.find('p'))]] for d in grid.find_all('details')]
        return self.group('lt-ln-faq', self.title(top) + parts, 'section', anchor='faq')

    def band(self, s):
        words, buttons = kids(s.find('div', recursive=False))
        looks = ['is-ask', 'is-line', 'is-line is-phone']
        return self.group('lt-ln-band', [self.para(words, 'lt-ln-band__title'),
                                         ['core/buttons', {}, [self.button(b, looks[n]) for n, b in enumerate(kids(buttons))]]],
                          'section', templateLock='contentOnly')

    def fabs(self, s):
        bar = s.select_one('.mbar')
        return ['core/buttons', {'className': 'lt-ln-fabs'}, [self.button(bar.find('a'), 'lt-ln-fabs__apply'), self.button(bar.find('button'), 'is-ask is-short'), self.button(s.select_one('.fab'), 'is-ask')]]

    def ask(self):
        tag, title, text = ASK_HEAD
        head = self.group('lt-ln-form__head', [self.make(tag, 'lt-ln-form__tag'), ['core/heading', {'content': title, 'level': 2}, []], self.make(text)])
        form = dict(FORM, submitLabel='ส่งข้อมูล')
        return self.group('lt-ln-form', [self.group('lt-ln-form__box', [head, ['hri/lead-form', form, []]])], anchor=ASK[1:])

    def header(self):
        head = super().header()
        head['slug'] = self.old['slug']
        return head

    def story(self):
        """The five businesses and the three captions, which live keeps in its script."""
        script = next(str(x) for x in self.data['scripts'] if 'const D=' in str(x))
        self.jobs = json.loads(re.search(r'const D=(\[.*?\]); const cur', script, re.S).group(1))
        self.captions = re.findall(r"'([^']+)'", re.search(r'pLab: \[(.*?)\]', script).group(1))

    def tree(self):
        self.source = open(os.path.join(light.ROOT, 'content', 'pages', SLUG + '.html'), encoding='utf-8').read()
        self.story()
        parts = [k for k in kids(self.soup.select_one('#lean > div')) if k.name != 'dc-b' or k.find(True)]
        names = ['menu', 'hero', 'quote', 'pain', 'clients', 'framework', 'journey', 'reviews', 'who', 'coach', 'gallery', 'price', 'faq', 'band', 'fabs']
        return [getattr(self, name)(part) for name, part in zip(names, parts)] + [self.ask()]


if __name__ == '__main__':
    light.main([SLUG], Lean)
