"""Oxygen Leadership as clean blocks on the light family.

    python3 scripts/clean/ox.py      writes content/pages/public-training__oxygen-leadership.html

Live is an Elementor page (root #o2) of the same make as Negotiation Mastery: its parts are read by place, with
the reader of ng.py. Component "ox" (classes lt-ox-*), behaviour in assets/js/light/ox.js:

- menu, hero with the breathing ball (a list of five leads around it), problems (four cards, each with a "read
  more" details block), the turning point, two kinds of leader (four cases with both answers and both photos; the
  script shows one kind at a time), the five leads around the drawing with their fifteen behaviours (one list
  per lead, the script shows one), four outcomes, the rings of impact, who it is for, eight weeks, the coach,
  three learner videos and four reviews (two at a time), photos of the class (the script makes the row turn),
  price with the early-bird clock, questions, closing band, the floating buttons and the form in a dialog.

The live page is read from /tmp/ts-cache/public-training__oxygen-leadership.json, or from the frozen copy named
by STRATEGY_DOM.
"""
import json
import os
import re

import light
from ng import Negotiation, kids

SLUG = 'public-training__oxygen-leadership'
ASK = '#ng-ask'          # turned into #ox-ask with the class names, see tree()


class Oxygen(Negotiation):
    def said(self, el):
        html = re.sub(r'<svg.*?</svg>', '', el.decode_contents(), flags=re.S)
        html = re.sub(r'<br\s*/?>', '<br>', html)
        html = re.sub(r'<(span|i)[^>]*>(.*?)</\1>', r'<em>\2</em>', html, flags=re.S)
        html = re.sub(r'<b(?:\s[^>]*)?>', '<strong>', html).replace('</b>', '</strong>')
        html = re.sub(r'</?(?:span|div|p|i)(?:\s[^>]*)?>', '', html)
        return re.sub(r'\s+', ' ', html).strip()

    def title(self, el, level=2):
        return ['core/heading', {'content': self.said(el), 'level': level}, []]

    def head(self, box):
        """The small line, the heading and any sentence under it, in the order they stand."""
        out = []
        for leaf in self.leaves(box):
            out.append(self.title(leaf) if leaf.name == 'h2' else self.kicker(leaf) if not out else self.make(self.said(leaf)))
        return out

    def step(self, name, inner, cls=''):
        return ['hri/step', {'className': ('lt-ng-' + name + ' ' + cls).strip()}, inner]

    def picture(self, img, cls=None, caption=None):
        attrs = {'url': img['src'], 'alt': img.get('alt', ''), 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}
        if cls:
            attrs['className'] = cls
        if caption:
            attrs['caption'] = caption
        return ['core/image', attrs, []]

    # ---- parts ----
    def menu(self, bar):
        links = ['<a href="%s">%s</a>' % (a['href'], self.text(a)) for a in bar.select('nav a')]
        return self.group('lt-ng-menu', [self.make(self.said(self.leaves(bar)[0]), 'lt-ng-menu__name'), self.items(links),
                                         ['core/buttons', {}, [self.link(bar.select_one('.btn a'))]]],
                          'nav', templateLock='contentOnly', ariaLabel='ส่วนต่าง ๆ ของหน้านี้')

    def hero(self, s):
        lv = self.leaves(s)
        words = [self.text(x) for x in lv]
        a = [x for x in s.select('a')]
        orb = self.group('lt-ng-orb', [self.items(words[6:11], 'lt-ng-orb__leads'), self.make('O<sub>2</sub>', 'lt-ng-orb__sign'), self.make(words[12], 'lt-ng-orb__name')])
        facts = ['<em>%s</em>%s' % (words[n], words[n + 1]) for n in (13, 15, 17)]
        return self.section('hero', [
            self.make(self.said(lv[0]), 'lt-ng-hero__badge'), self.title(lv[1], 1), self.make(self.said(lv[2]), 'lt-ng-hero__sub'), self.make(self.said(lv[3]), 'lt-ng-hero__lead'),
            ['core/buttons', {}, [self.link(a[0]), self.link(a[1], 'is-line')]], orb, self.items(facts, 'lt-ng-hero__facts')])

    def pain(self, s):
        first = s.select('.rv')
        cards = []
        for card in s.select('.card'):
            lv = [x for x in self.leaves(card) if not x.find_parent(class_='hmore')]
            cards.append(self.step('card', [self.make('%s <strong>%s</strong>' % (self.text(lv[0]), self.text(lv[1])), 'lt-ng-card__level'), self.make(self.text(lv[2]), 'lt-ng-card__say'),
                                            self.title(lv[3], 3), self.make(self.said(lv[4])), self.more(card)]))
        return self.section('pain', self.head(first[0]) + [self.picture(s.find('img'), None, self.text(self.leaves(first[1])[0]))] + cards, 'pain')

    def turn(self, s):
        lv = self.leaves(s)
        quote = [self.text(t) for t in [lv[8]]][0].replace('“ ', '').replace(' ”', '').strip('“”')
        return self.section('turn', [
            self.make(self.said(lv[0]), 'lt-ng-turn__not'), self.make(self.said(lv[1]), 'lt-ng-turn__but'), self.make(self.said(lv[2]), 'lt-ng-turn__why'),
            self.items([self.said(x) for x in lv[3:8]], 'lt-ng-turn__leads'), self.make(quote, 'lt-ng-turn__quote'), self.title(lv[9])], 'turn')

    def mode(self, s):
        lv = self.leaves(s)
        shots = s.select('img')
        cases = [self.step('case', [self.make(self.text(lv[n]), 'lt-ng-case__when'), self.make(self.text(lv[n + 1]), 'is-oxygen'), self.make(self.text(lv[n + 3]), 'is-toxic')])
                 for n in range(6, 22, 4)]
        return self.section('mode', [self.kicker(lv[0]), self.title(lv[1]), self.items([self.text(lv[2]), self.text(lv[3])], 'lt-ng-mode__ways'),
                                     self.picture(shots[0], 'is-oxygen'), self.picture(shots[1], 'is-toxic')] + cases)

    def leads(self, s):
        lv = self.leaves(s)
        cards = [self.step('card', [self.make(self.text(lv[n]), 'lt-ng-card__tag'), self.title(lv[n + 1], 3), self.make(self.said(lv[n + 2]))]) for n in range(3, 18, 3)]
        names = [self.text(x) for x in lv[19:29:2]]
        acts = ['<strong>%s</strong>%s' % (self.text(lv[n + 1]), self.text(lv[n + 2])) for n in range(29, 74, 3)]
        box = self.group('lt-ng-acts', [self.make(self.text(lv[18]), 'lt-ng-acts__title'), self.items(names, 'lt-ng-acts__tabs')] +
                         [self.items(acts[n:n + 3], 'lt-ng-acts__list') for n in range(0, 15, 3)])
        figure = self.drawing(next(v for v in s.select('svg') if len(v.find_all(True)) > 100), 'lt-ng-leads__body')
        return self.section('leads', self.head(s.select_one('.rv')) + cards[:2] + [figure] + cards[2:] + [box], 'framework')

    def after(self, s):
        cards = []
        for card in s.select('.card'):
            lv = self.leaves(card)
            cards.append(self.step('card', [self.icon(card.find('svg')), self.title(lv[1], 3), self.make(self.text(lv[2]), 'lt-ng-card__from'), self.make(self.text(lv[3]), 'lt-ng-card__to'),
                                            self.make(self.said(lv[4]))]))
        return self.section('after', self.head(s.select_one('.rv')) + cards)

    def impact(self, s):
        lv = self.leaves(s)
        rings = self.items([self.text(lv[0]), self.text(lv[1]), '%s<strong>%s</strong>' % (self.text(lv[2]), self.text(lv[3]))], 'lt-ng-impact__rings')
        levels = [self.step('level', [self.title(lv[n], 3), self.make(self.said(lv[n + 1]))]) for n in (7, 9, 11)]
        return self.section('impact', [self.kicker(lv[4]), self.title(lv[5]), self.make(self.said(lv[6]))] + levels + [rings])

    def who(self, s):
        cards = []
        for card in s.select('.card'):
            lv = self.leaves(card)
            cards.append(self.step('card', [self.icon(card.find('svg')), self.title(lv[0], 3), self.make(self.text(lv[1]), 'lt-ng-card__thai'), self.make(self.text(lv[2]), 'lt-ng-card__jobs'),
                                            self.make(self.said(lv[3]))]))
        return self.section('who', self.head(s.select_one('.rv')) + cards)

    def weeks(self, s):
        boxes = s.select('.rv')
        weeks = []
        for box in boxes[1:]:
            t = [self.text(x) for x in self.leaves(box)]
            weeks.append(self.step('week', [self.make('%s <em>%s</em>' % (t[0], t[1]), 'lt-ng-week__when'), ['core/heading', {'content': t[2], 'level': 3}, []],
                                            self.items(['<strong>%s</strong>%s' % (t[n], t[n + 1]) for n in range(3, len(t) - 1, 2)])]))
        return self.section('weeks', self.head(boxes[0]) + weeks, 'journey')

    def coach(self, s):
        lv = self.leaves(s)
        t = [self.text(x) for x in lv]
        return self.section('coach', [
            self.picture(s.find('img')), self.items(['<strong>%s</strong> %s' % (t[1], t[2]), '<strong>%s</strong> %s' % (t[3], t[4])], 'lt-ng-coach__counts'),
            self.kicker(lv[5]), self.title(lv[6]), self.make(t[7], 'lt-ng-coach__role'), self.make(self.said(lv[8])), self.items(t[9:12], 'lt-ng-coach__studies')], 'coach')

    def result(self, s):
        clips = []
        for n, a in enumerate(s.select('a.up.card')):
            key = a['href'].split('/shorts/')[1]
            cover = 'https://i.ytimg.com/vi/%s/oar2.jpg' % key
            clips.append(['hri/video-card', {'url': 'https://youtube.com/shorts/' + key, 'label': 'ดูคลิปรีวิวผู้เรียน คลิปที่ %d บน YouTube' % (n + 1), 'mediaId': self.image_id(cover), 'mediaUrl': cover}, []])
        lv = [x for x in self.leaves(s)]
        shots = s.select('img')
        voices = []
        for n, img in enumerate(shots[:4]):
            say, name, role = lv[3 + n * 3:6 + n * 3]
            words = re.sub(r'^\s*“\s*', '', self.text(say))
            voices.append(self.step('voice', [self.make(words, 'lt-ng-voice__say'), self.picture(img), self.make('<strong>%s</strong>%s' % (self.text(name), self.text(role)), 'lt-ng-voice__who')]))
        return self.section('result', [self.kicker(lv[0]), self.title(lv[1])] + [self.group('lt-ng-result__clips', clips), self.make(self.text(lv[2]), 'lt-ng-result__label'), self.group('lt-ng-result__voices', voices)], 'result')

    def class_(self, s):
        shots = [self.picture(img) for img in s.select('img')[:8]]
        return self.section('class', self.head(s.select_one('.rv')) + [['core/gallery', {'linkTo': 'none', 'sizeSlug': 'full', 'imageCrop': False, 'className': 'lt-ng-class__row'}, shots]])

    def price(self, s):
        lv = self.leaves(s)
        t = [self.text(x) for x in lv]
        a = s.select('a')
        gets = self.group('lt-ng-price__gets', [self.make(t[2], 'lt-ng-price__label'), self.items(t[3:8]),
                                                self.items(['<em>%s</em>%s' % (t[8], self.said(lv[9])), '<em>%s</em>%s' % (t[10], t[11])], 'lt-ng-price__facts')])
        card = self.group('lt-ng-price__card', [
            self.make(t[12], 'lt-ng-price__tag'), self.make(t[13], 'lt-ng-price__until'), self.make('<strong>%s</strong>%s' % (t[14], t[15]), 'lt-ng-price__amount'),
            self.make(self.said(lv[16]), 'lt-ng-price__save'), self.make('%s <strong>—</strong>' % t[17], 'lt-ng-price__left'),
            ['core/buttons', {}, [self.link(a[0], 'is-style-arrow'), self.link(a[1], 'is-line', ASK)]]])
        # "hri-keep": live keeps the last words together when the line is short.
        title = ['core/heading', {'content': '7 สัปดาห์ ที่จะเปลี่ยน<br><em>ภาวะผู้นำของคุณ<span class="hri-keep">ไปตลอดกาล</span></em>', 'level': 2}, []]
        assert self.text(lv[1]).replace(' ', '') == re.sub(r'<[^>]+>|\s', '', title[1]['content']), self.text(lv[1])
        inner = [self.kicker(lv[0]), title, gets, card]
        runs = re.search(r'<!-- wp:hri/course-runs (\{.*?\}) /-->', self.source)
        if runs:
            inner.append(['hri/course-runs', json.loads(runs.group(1)), []])
        return self.section('price', inner, 'price')

    def faq(self, s):
        parts = []
        for tab in s.select('.elementor-tab-title'):
            body = tab.find_next_sibling(class_='elementor-tab-content') or tab.parent.select_one('.elementor-tab-content')
            parts.append(['core/details', {'summary': self.text(tab)}, [self.make(self.said(p)) for p in body.find_all('p')]])
        return self.section('faq', self.head(s.select_one('.rv')) + parts, 'faq', lock=False)

    def closing(self, s):
        lv = self.leaves(s)
        ways = ['is-style-arrow', 'is-chat', 'is-call']
        return self.section('closing', [self.make(self.text(lv[0]), 'lt-ng-closing__title'), self.make(self.said(lv[1])),
                                        ['core/buttons', {}, [self.link(a, ways[n]) for n, a in enumerate(s.select('.cbtns a'))]]])

    def fabs(self, root):
        bar = root.select_one('.mbar').select('a')
        return ['core/buttons', {'className': 'lt-ng-fabs'}, [self.link(bar[0], 'lt-ng-fabs__apply'), self.link(bar[1], 'is-ask is-short', ASK),
                                                               self.link(root.select_one('.fab a'), 'is-ask', ASK)]]

    def tree(self):
        self.source = open(os.path.join(light.ROOT, 'content', 'pages', SLUG + '.html'), encoding='utf-8').read()
        root = self.soup.select_one('#o2')
        p = root.find_all('section')
        parts = [self.menu(root.select_one('.sub')), self.hero(p[0]), self.pain(p[1]), self.turn(p[2]), self.mode(p[3]), self.leads(p[4]), self.after(p[5]), self.impact(p[6]),
                 self.who(p[7]), self.weeks(p[8]), self.coach(p[9]), self.result(p[10]), self.class_(p[11]), self.price(p[12]), self.faq(p[13]), self.closing(p[14]),
                 self.fabs(root), self.ask(root.select_one('[data-c=formOpen]'))]
        return json.loads(json.dumps(parts).replace('lt-ng-', 'lt-ox-').replace('ng-ask', 'ox-ask'))


if __name__ == '__main__':
    light.main([SLUG], Oxygen)
