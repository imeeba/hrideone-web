#!/usr/bin/env python3
"""Builds the clean-block page of the course The New Manager from live.

    python3 scripts/clean/nm.py      writes content/pages/professional-brand-new-manager.html

The live page is the sister of The Next Director (root #nmx, teal and coral). Here it is the component "nm"
of the light template:

- the opening is a cover with the rolling word and the facts of the course as a list, then the page menu
- "shift": text, the two modes as a list (the script makes them buttons) and the drawing with its labels
- "pain": four cards that turn over: a picture, the problem, and on the back the way out with a link to
  the day of the journey that covers it
- "out": four names as a list (the script makes them the four buttons round the hub) and four cards, one
  shown at a time
- the journey: seven cards, a day each, with a drawing; the script adds the letter strip and the day bar
- four speakers (the script shows one biography at a time), four video posters, the price card (plain
  text an editor changes; the class dates stay in the hidden schedule block), questions as details blocks
  with the enquiry form beside a picture, the closing band and the floating button

The live page is read from /tmp/ts-cache/professional-brand-new-manager.json, or from the frozen copy named
by STRATEGY_DOM.
"""
import json
import os
import re

import light
from nd import Director
from strategy import UPLOADS

HERO = UPLOADS + '2026/09/Banner-Template-02.webp'
ASK = UPLOADS + '2026/09/782.webp'
SLUG = 'professional-brand-new-manager'
FORM = {'submitLabel': 'ส่งข้อมูล', 'plain': True, 'fields': [
    {'k': 'name', 'l': 'ชื่อ-นามสกุล', 'w': 50, 'p': 'ชื่อ-นามสกุล', 'r': True},
    {'k': 'company', 'l': 'บริษัท', 'w': 50, 'p': 'บริษัท', 'r': True},
    {'k': 'phone', 'l': 'เบอร์โทร', 'w': 50, 'p': 'เบอร์โทร', 'r': True},
    {'k': 'email', 'l': 'อีเมล', 'w': 50, 'p': 'อีเมล', 'r': True},
    {'k': 'message', 'l': 'ข้อความ', 'w': 100, 'p': 'ข้อความ', 't': 'textarea'}]}


class Manager(Director):
    def drawing(self, el, cls):
        # Live keeps a few facts in style attributes: the lighter lines of the star, each stroke's length, the wait
        # before a stroke is drawn and which words get a shadow. They become plain SVG attributes and a class.
        for part in el.find_all(True):
            style = part.get('style') or ''
            faint = re.search(r'stroke-opacity:\s*([\d.]+)', style)
            length = re.search(r'--l:\s*([\d.]+)', style)
            wait = re.search(r'animation-delay:\s*([\d.]+)s', style)
            if faint:
                part['stroke-opacity'] = faint.group(1)
            if 'dr' in (part.get('class') or []):
                part['stroke-dasharray'] = part['stroke-dashoffset'] = length.group(1) if length else '600'
            if wait:
                part['data-i'] = str(round(float(wait.group(1)) / 0.3))
            if part.name == 'text' and style and 'drop-shadow' not in style:
                # Dark words on a light shape: live gives only the light words a soft shadow.
                part['class'] = (part.get('class') or []) + ['is-dark']
        return super().drawing(el, cls)

    def kicker(self, el):
        pill = el.select_one('.pill')
        if pill:
            tag = self.text(pill)
            pill.decompose()
            return self.make('%s <em>%s</em>' % (self.text(el), tag), 'lt-nm-kicker')
        return self.make(self.text(el), 'lt-nm-kicker')

    def picture(self, img, alt=''):
        return ['core/image', {'url': img['src'], 'alt': img.get('alt') or alt, 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []]

    def menu(self, s):
        links = ['<a href="%s">%s</a>' % (a['href'], self.text(a)) for a in s.select('a.lk')]
        return self.group('lt-nm-menu', [self.make(self.text(s.select_one('.nm')), 'lt-nm-menu__name'), self.items(links),
                                         ['core/buttons', {}, [self.button(s.select_one('a.btn'), '')]]],
                          'nav', templateLock='contentOnly', ariaLabel='ส่วนต่าง ๆ ของหน้านี้')

    def hero(self, s):
        title = s.select_one('h1')
        facts = ['<strong>%s</strong>%s' % (self.text(b), self.text(b.find_next_sibling('span'))) for b in s.select('.facts b')]
        words = [self.text(w) for w in s.select('.rot span')][:3]
        strip = self.items(facts, 'lt-nm-hero__facts')
        for item, figure in zip(strip[2], s.select('.facts b')):
            # A figure with Thai in it is set in the Thai face on live, the others in the serif.
            if 'hri-th' in (figure.get('class') or []):
                item[1]['className'] = 'is-thai'
        inner = [
            self.kicker(s.select_one('.k')),
            ['core/heading', {'content': '%s<br><em>%s</em>' % (self.text(title.select_one('.fr')), self.text(title.select_one('.it'))), 'level': 1}, []],
            self.make(self.text(s.select_one('.sub')), 'lt-nm-hero__lead'),
            ['hri/word-rotator', {'words': ', '.join(words)}, []],
            ['core/buttons', {}, [self.button(a, 'is-style-arrow' if n == 0 else 'is-line') for n, a in enumerate(s.select('.cta a'))]],
            strip,
        ]
        return ['core/cover', {'url': HERO, 'id': self.image_id(HERO), 'dimRatio': 0, 'isDark': True, 'focalPoint': {'x': 0.75, 'y': 0.4}, 'tagName': 'section',
                               'className': 'lt-nm-hero', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, inner]

    def shift(self, s):
        view = s.select_one('#nmtm')
        labels = [self.text(lab) for lab in view.select('.lab')]
        inner = self.head(s) + [
            self.make(self.words(s.select_one('p'))),
            self.items([self.text(b) for b in s.select('.tg button')], 'lt-nm-shift__modes'),
            self.group('lt-nm-shift__view', [self.drawing(view.select_one('svg'), 'lt-nm-shift__grid'), self.items(labels), self.make(self.text(view.select_one('.cap')))]),
        ]
        return self.group('lt-nm-shift', inner, 'section', templateLock='contentOnly')

    def pain(self, s):
        top = s.select_one('.top')
        cards = []
        for card in s.select('.pc'):
            front, back = card.select_one('.f'), card.select_one('.bk')
            go = back.select_one('a.go')
            day = self.text(go.select_one('span')).replace(self.text(go.select_one('i')), '').strip()
            link = '<strong>%s</strong><a href="%s">%s<em>%s</em></a>' % (self.text(go.select_one('b')), go['href'], day, self.text(go.select_one('i')))
            cards.append(['hri/step', {'className': 'lt-nm-card'}, [
                self.picture(front.select_one('img')),
                self.make(self.text(front.select_one('.n')), 'lt-nm-card__no'),
                self.heading(front.select_one('h3'), 3),
                self.make(self.words(front.select_one('p'))),
                self.make(self.text(front.select_one('.fl')), 'lt-nm-card__turn'),
                self.group('lt-nm-card__back', [self.make(self.text(back.select_one('.lb')), 'lt-nm-card__label'),
                                                self.make(self.text(back.select_one('h3')), 'lt-nm-card__title'),
                                                self.make(self.words(back.select_one('p'))), self.make(link, 'lt-nm-card__go')]),
            ]])
        return self.group('lt-nm-pain', self.head(top) + [self.make(self.words(top.select_one('p')))] + cards + [self.make(self.text(s.select_one('.hint')), 'lt-nm-pain__hint')],
                          'section', anchor='nm-pain', templateLock='contentOnly')

    def out(self, s):
        picks = ['<strong>%s</strong>%s' % (self.text(q.select_one('.n')), self.text(q.select_one('h4'))) for q in s.select('.qd .q')]
        cards = [['hri/step', {'className': 'lt-nm-outcome'}, [self.make(self.text(p.select_one('.n')), 'lt-nm-outcome__no'), self.heading(p.select_one('h3'), 3),
                                                               self.heading(p.select_one('h4'), 4), self.make(self.words(p.select_one('p')))]]
                 for p in s.select('.od .pnl')]
        lead = [p for p in s.select('p') if not p.find_parent(class_='od')][0]
        inner = [self.items(picks, 'lt-nm-out__picks'), self.make(self.rich(s.select_one('.hub')).replace('<br/>', '<br>'), 'lt-nm-out__hub')] + self.head(s) + [
            self.make(self.words(lead))] + cards
        return self.group('lt-nm-out', inner, 'section', anchor='nm-out', templateLock='contentOnly')

    def quote(self, s):
        said = s.select_one('blockquote')
        line = '<s>%s</s><br><em>%s</em>' % (self.text(said.select_one('s')), self.text(said.select_one('.it')))
        return self.group('lt-nm-quote', [['core/quote', {}, [self.make(line)]], self.make(self.text(s.select_one('p')))], 'section', templateLock='contentOnly')

    def leader(self, s):
        top = s.select_one('.top')
        days = []
        for box in s.select('.dp.lss'):
            words = box.select_one('.dw')
            days.append(['hri/step', {'className': 'lt-nm-day'}, [
                self.drawing(box.select_one('.il svg'), 'lt-nm-day__sign'), self.make(self.text(words.select_one('.dn')), 'lt-nm-day__no'),
                self.heading(words.select_one('h3'), 3), self.make(self.text(words.select_one('.ds')), 'lt-nm-day__aim'), self.make(self.words(words.select_one('p')))]])
        return self.group('lt-nm-leader', self.head(top) + [self.make(self.words(top.select_one('p')))] + days, 'section', anchor='nm-leader', templateLock='contentOnly')

    def speakers(self, s):
        bios = s.select('#nmbio .pnl')
        cards = []
        for n, card in enumerate(s.select('.sc')):
            name = self.text(card.select_one('h4'))
            cards.append(['hri/step', {'className': 'lt-nm-speaker'}, [self.picture(card.select_one('img'), name), self.heading(card.select_one('h4'), 3),
                                                                      self.make(self.text(card.select_one('.r')), 'lt-nm-speaker__role'), self.make(self.words(bios[n].select_one('p')))]])
        return self.group('lt-nm-speakers', self.head(s) + cards, 'section', anchor='nm-spk', templateLock='contentOnly')

    def voices(self, s):
        top = s.select_one('.top')
        name = 'เสียงจากผู้เรียน The New Manager %d'
        clips = [['hri/video-card', {'url': a['href'], 'label': name % (n + 1), 'mediaId': self.image_id(a.select_one('img')['src']), 'mediaUrl': a.select_one('img')['src']}, []]
                 for n, a in enumerate(s.select('.vg a'))]
        return self.group('lt-nm-voices', self.head(top) + [self.make(self.words(top.select_one('p')))] + clips, 'section', templateLock='contentOnly')

    def price(self, s):
        card = s.select_one('.card')
        amount = card.select_one('.pz')
        unit = self.text(amount.select_one('small'))
        amount.select_one('small').decompose()
        when = card.select_one('.sc2')
        cal = when.select_one('.cal')
        day = '<em>%s</em><strong>%s</strong>' % (self.text(cal.select_one('i')), self.text(cal.select_one('b')))
        place = when.select_one('span')
        where = '<br>'.join(t.strip() for t in place.strings if t.strip())
        place.decompose()
        cal.decompose()
        box = [
            self.make(self.text(card.select_one('.lb')), 'lt-nm-price__label'),
            self.make('<strong>%s</strong>%s' % (self.text(amount), unit), 'lt-nm-price__amount'),
            self.make(self.text(card.select_one('.eb')), 'lt-nm-price__early'),
            self.make(day, 'lt-nm-price__day'),
            self.make('<strong>%s</strong><br>%s' % (self.text(when), where), 'lt-nm-price__when'),
            ['core/buttons', {}, [self.button(a) for a in card.select('.bt a')]],
        ]
        runs = re.search(r'<!-- wp:hri/course-runs (\{.*?\}) /-->', self.source)
        inner = self.head(s) + [self.make(self.words(s.select_one('p'))), self.group('lt-nm-price__card', box)]
        if runs:
            inner.append(['hri/course-runs', json.loads(runs.group(1)), []])
        return self.group('lt-nm-price', inner, 'section', anchor='nm-price', templateLock='contentOnly')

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
        ask = s.select_one('.ask')
        card = self.group('lt-nm-ask', [['core/image', {'url': ASK, 'alt': '', 'id': self.image_id(ASK), 'sizeSlug': 'full', 'linkDestination': 'none'}, []],
                                       self.heading(ask.select_one('h3'), 3), ['hri/lead-form', FORM, []]])
        return self.group('lt-nm-faq', self.head(s) + parts + [card], 'section', anchor='nm-faq')

    def closing(self, s):
        inner = self.head(s) + [self.make(self.words(s.select_one('p'))), ['core/buttons', {}, [self.button(a) for a in s.select('.bt a')]]]
        return self.group('lt-nm-closing', inner, 'section', templateLock='contentOnly')

    def tree(self):
        self.source = open(os.path.join(light.ROOT, 'content', 'pages', SLUG + '.html'), encoding='utf-8').read()
        root = self.soup.select_one('#nmx')
        fab = self.soup.select_one('#nmfab')
        return [self.hero(root.select_one('section.hero')), self.menu(root.select_one('nav.sn')), self.shift(root.select_one('section.shift')), self.pain(root.select_one('#nm-pain')),
                self.out(root.select_one('#nm-out')), self.quote(root.select_one('section.qt')), self.leader(root.select_one('#nm-leader')),
                self.speakers(root.select_one('#nm-spk')), self.voices(root.select_one('section.vc')), self.price(root.select_one('#nm-price')),
                self.faq(root.select_one('#nm-faq')), self.closing(root.select_one('section.cl')),
                ['core/buttons', {'className': 'lt-nm-fab'}, [self.button(fab, 'is-style-arrow')]]]


if __name__ == '__main__':
    light.main([SLUG], Manager)
