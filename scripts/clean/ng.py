"""Negotiation Mastery as clean blocks on the light family.

    python3 scripts/clean/ng.py      writes content/pages/public-training__negotiation-mastery.html

Live is an Elementor page (root #nm4) whose boxes carry generated class names only, so each part is read by
its place: the pieces of text of a section in the order they appear. Component "ng" (classes lt-ng-*),
behaviour in assets/js/light/ng.js:

- menu, hero with the deal sheet (a list of rows, two bars, a stamp and two speech bubbles), problems
  (four cards, each with a "read more" details block), the quiz (three answers as a list, one result card per
  answer; the script turns the answers into buttons), the line about the pie, the two ways of negotiating
  (four cases, each with both answers; the script shows one way at a time), the three parts of the method,
  nine skills, three results, who it is for, the coach, one learner video, price with the early-bird clock,
  questions, closing band, the floating buttons and the enquiry form in a dialog.

The live page is read from /tmp/ts-cache/public-training__negotiation-mastery.json, or from the frozen copy
named by STRATEGY_DOM. The hidden gallery section of live is left out.
"""
import json
import os
import re

import light
from nd import Director
from rt import FORM

SLUG = 'public-training__negotiation-mastery'
ASK = '#ng-ask'
SKIP = ('svg', 'style', 'script')


def kids(el):
    return el.find_all(recursive=False)


class Negotiation(Director):
    # ---- reading a page without names ----
    def leaves(self, el):
        """Every box that holds words of its own, in the order of the page (drawings left out)."""
        out = []
        for node in el.find_all(True):
            if node.name in SKIP or node.find_parent('svg'):
                continue
            if any(t.strip() for t in node.find_all(string=True, recursive=False)):
                if not any(p in out for p in node.parents):
                    out.append(node)
        return out

    def said(self, el):
        """Words with the marks an editor can make; a coloured span becomes emphasis, a bold one strong."""
        html = el.decode_contents() if hasattr(el, 'decode_contents') else str(el)
        html = re.sub(r'<svg.*?</svg>', '', html, flags=re.S)
        html = re.sub(r'<span[^>]*class="[^"]*nm-gt[^"]*"[^>]*>(.*?)</span>', r'<em>\1</em>', html, flags=re.S)
        html = re.sub(r'<b(?:\s[^>]*)?>', '<strong>', html).replace('</b>', '</strong>')
        html = re.sub(r'<br\s*/?>', '<br>', html)
        html = re.sub(r'</?(?:span|div|p)[^>]*>', '', html)
        return re.sub(r'\s+', ' ', html).strip()

    def kicker(self, el):
        return self.make(self.said(el), 'lt-ng-kicker')

    def title(self, el, level=2):
        html = el.decode_contents()
        html = re.sub(r'<span[^>]*class="[^"]*nm-gt[^"]*"[^>]*>(.*?)</span>', r'<em>\1</em>', html, flags=re.S)
        html = re.sub(r'<span[^>]*>(.*?)</span>', r'<em>\1</em>', html, flags=re.S) if '<em>' not in html else html
        html = re.sub(r'<br\s*/?>', '<br>', re.sub(r'</?(?:div|span)[^>]*>', '', html))
        return ['core/heading', {'content': re.sub(r'\s+', ' ', html).strip(), 'level': level}, []]

    def head(self, box):
        """The small line, the heading and any sentence under it, from the first box of a section."""
        out = []
        for leaf in self.leaves(box):
            if leaf.name == 'h2' or leaf.find_parent('h2'):
                if leaf.name == 'h2':
                    out.append(self.title(leaf))
            elif not out:
                out.append(self.kicker(leaf))
            else:
                out.append(self.make(self.said(leaf)))
        if box.find('h2') and not any(b[0] == 'core/heading' for b in out):
            out.append(self.title(box.find('h2')))
        return out

    def icon(self, el, cls='lt-ng-icon'):
        for part in el.select('[class*="nm-ja-"]'):
            part['class'] = [c.replace('nm-ja-', 'lt-ng-a-') for c in part.get('class', [])]
        return self.drawing(el, cls)

    def link(self, a, cls='', url=None):
        attrs = {'text': self.text(a), 'url': url or a.get('href') or ASK}
        if attrs['url'].startswith('http'):
            attrs.update({'linkTarget': '_blank', 'rel': 'noopener'})
        if cls:
            attrs['className'] = cls
        return ['core/button', attrs, []]

    def section(self, name, inner, anchor=None, lock=True):
        more = {'templateLock': 'contentOnly'} if lock else {}
        if anchor:
            more['anchor'] = anchor
        return self.group('lt-ng-' + name, inner, 'section', **more)

    # ---- parts ----
    def menu(self, bar):
        name = bar.find('div')
        words = self.leaves(bar)[0]
        links = ['<a href="%s">%s</a>' % (a['href'], self.text(a)) for a in bar.select('nav a')]
        return self.group('lt-ng-menu', [self.make(self.said(words).replace('<span>', '').strip() and re.sub(r'(\S+)\s+(\S+)$', r'\1 <em>\2</em>', self.text(words)), 'lt-ng-menu__name'),
                                         self.items(links), ['core/buttons', {}, [self.link(bar.select_one('.nm-btn a'))]]],
                          'nav', templateLock='contentOnly', ariaLabel='ส่วนต่าง ๆ ของหน้านี้')

    def hero(self, s):
        h1 = s.find('h1')
        big, sub = kids(h1)[0], kids(h1)[1]
        sheet = s.select_one('.nm-hv')
        boxes = [k for k in kids(s) if k.name == 'div'] or kids(s)
        lv = self.leaves(s)
        badge = lv[0]
        lead = [x for x in lv if x.find_parent(class_='nm-d2') and not x.find_parent('h1') and not x.find_parent(class_='nm-hv')][0]
        buttons = [a for a in s.select('a') if not a.find_parent(class_='nm-hv') and not a.find_parent(class_='nm-istrip')]
        t = [self.text(x) for x in self.leaves(sheet)]
        # t: ลูกค้า, ask, DEAL SHEET, ตัวอย่าง, row1 l, row1 v, strike l, strike v, ไม่ลด, r3 l, r3 v, r4 l, r4 v, total l, total v,
        #    bar1 l, bar1 v, bar2 l, bar2 v, DEAL, CLOSED, คุณ, reply
        rows = ['%s<strong>%s</strong>' % (t[4], t[5]), '<s>%s</s><strong><s>%s</s> <em>%s</em></strong>' % (t[6], t[7], t[8]),
                '%s<strong>%s</strong>' % (t[9], t[10]), '%s<strong>%s</strong>' % (t[11], t[12]), '%s<strong>%s</strong>' % (t[13], t[14])]
        bars = ['%s<strong>%s</strong>' % (t[15], t[16]), '%s<strong>%s</strong>' % (t[17], t[18])]
        deal = self.group('lt-ng-deal', [
            self.make('<strong>%s</strong>%s' % (t[0], t[1]), 'lt-ng-deal__ask'),
            self.make('%s <em>%s</em>' % (t[2], t[3]), 'lt-ng-deal__name'),
            self.items(rows, 'lt-ng-deal__rows'), self.items(bars, 'lt-ng-deal__bars'),
            self.make('%s<br>%s' % (t[19], t[20]), 'lt-ng-deal__stamp'),
            self.make('<strong>%s</strong>%s' % (t[21], t[22]), 'lt-ng-deal__reply')])
        strip = s.select_one('.nm-istrip')
        st = [self.text(x) for x in self.leaves(strip)]
        facts = ['<em>%s</em>%s' % (st[n], st[n + 1]) for n in range(0, len(st) - 1, 2)]
        inner = [
            self.make(self.said(badge.parent if badge.name == 'b' else badge), 'lt-ng-hero__badge'),
            ['core/heading', {'content': re.sub(r'(?:<br>)*<em>', '<br><em>', self.title(big, 1)[1]['content'], 1), 'level': 1}, []],
            self.make(self.title(sub)[1]['content'], 'lt-ng-hero__sub'),
            self.make(self.said(lead), 'lt-ng-hero__lead'),
            ['core/buttons', {}, [self.link(buttons[0]), self.link(buttons[1], 'is-line')]],
            deal, self.items(facts, 'lt-ng-hero__facts'),
        ]
        return self.section('hero', inner)

    def more(self, card):
        box = card.select_one('.hmore')
        return ['core/details', {'summary': self.text(box.find('a'))}, [self.make(self.said(p)) for p in box.find_all('p')]]

    def pain(self, s):
        boxes = s.select('.nm-rv')
        photo = next(b for b in boxes if b.find('img'))
        cards = []
        for card in s.select('.nm-card'):
            lv = [x for x in self.leaves(card) if not x.find_parent(class_='hmore')]
            cards.append(['hri/step', {'className': 'lt-ng-card'}, [self.make(self.text(lv[0]), 'lt-ng-card__tag'), self.make(self.text(lv[1]), 'lt-ng-card__say'),
                                                                     self.title(card.find('h3'), 3), self.make(self.said(lv[3])), self.more(card)]])
        img = photo.find('img')
        figure = ['core/image', {'url': img['src'], 'alt': img.get('alt', ''), 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none',
                                 'caption': self.text(self.leaves(photo)[0])}, []]
        return self.section('pain', self.head(boxes[0]) + [figure] + cards, 'pain')

    def quiz(self, s):
        lv = self.leaves(s.select_one('.nm-rv'))
        first = [x for x in lv if not x.find_parent(class_='nm-res') and not x.find_parent(class_='nm-optsrc')]
        options = [self.text(b.find_all('span')[-1]) for b in s.select('.nm-opt')]
        results = []
        for res in s.select('.nm-res'):
            rl = self.leaves(res)
            meters = []
            for m in res.select('.nm-m'):
                bar = m.select_one('.nm-mb')
                style = bar.get('style', '')
                width = re.search(r'(\d+)%', bar.get('data-w', '') or style)
                tone = 'is-bad' if re.search(r'E5484D|229,\s*72,\s*77', style, re.I) else 'is-best' if re.search(r'F2A93B|242,\s*169,\s*59', style, re.I) else 'is-good'
                item = ['core/list-item', {'content': '%s<strong>%s</strong>' % (self.text(m.select_one('.nm-ml')), self.text(m.select_one('.nm-mv'))),
                                           'className': '%s is-w%s' % (tone, width.group(1) if width else '50')}, []]
                meters.append(item)
            inner = [self.make(self.text(rl[0]), 'lt-ng-result__tag'), self.make(self.text(rl[1]), 'lt-ng-result__title'),
                     ['core/list', {'className': 'lt-ng-result__meters'}, meters],
                     self.make(self.said([x for x in rl if not x.find_parent(class_='nm-m') and not x.find_parent('a')][2]))]
            if res.find('a'):
                inner.append(self.make('<a href="%s">%s</a>' % (res.find('a')['href'], self.text(res.find('a'))), 'lt-ng-result__next'))
            results.append(['hri/step', {'className': 'lt-ng-result'}, inner])
        inner = [self.kicker(first[0]), self.title(s.find('h2')), self.make(self.text(first[2]), 'lt-ng-quiz__who'), self.make(self.text(first[3]), 'lt-ng-quiz__ask'),
                 self.make(self.text(first[4]), 'lt-ng-quiz__prompt'), self.items(options, 'lt-ng-quiz__options'), self.make(self.said(first[5]), 'lt-ng-quiz__empty')] + results
        return self.section('quiz', inner, 'calc')

    def stop(self, s):
        line = s.select_one('.hri-fr')
        inner = line.find('span')
        tail = self.text(inner)
        inner.decompose()
        return self.section('stop', [self.make('%s <em>%s</em>' % (self.text(line), tail), 'lt-ng-stop__line'), self.title(s.find('h2'))])

    def cake(self, s):
        modes = [self.text(m) for m in s.select('.nm-mode')]
        grow, split = s.select('.nm-gr'), s.select('.nm-sp')
        cases = []
        for g, sp in zip(grow[:-1], split[:-1]):
            gl, sl = self.leaves(g), self.leaves(sp)
            cases.append(['hri/step', {'className': 'lt-ng-case'}, [self.make(self.text(gl[0]), 'lt-ng-case__when'), self.make(self.text(gl[1]), 'is-grow'),
                                                                     self.make(self.text(sl[1]), 'is-split')]])
        ends = []
        for box, way in ((grow[-1], 'is-grow'), (split[-1], 'is-split')):
            items = []
            for n, leaf in enumerate(self.leaves(box)):
                attrs = {'content': self.text(leaf)}
                if n and not leaf.find('svg'):
                    attrs['className'] = 'is-plain'
                elif n and len(leaf.find('svg').find_all(True)) > 1:
                    attrs['className'] = 'is-lost'
                items.append(['core/list-item', attrs, []])
            ends.append(['core/list', {'className': 'lt-ng-cake__end ' + way}, items])
        first = s.select_one('.nm-rv')
        return self.section('cake', [self.kicker(self.leaves(first)[0]), self.title(s.find('h2')), self.items(modes, 'lt-ng-cake__modes')] + cases + ends, 'nmSplit')

    def flow(self, el):
        """Words with small arrows between them: each arrow drawing becomes the word "to" in emphasis."""
        for svg in el.find_all('svg'):
            svg.replace_with(' [to] ')
        return re.sub(r'\s+', ' ', self.text(el)).replace('[to]', '<em>to</em>')

    def method(self, s):
        cards = []
        for card in s.select('.nm-card'):
            lv = self.leaves(card)
            cards.append(['hri/step', {'className': 'lt-ng-card'}, [self.make(self.text(lv[0]), 'lt-ng-card__letter'), self.icon(card.find('svg')), self.title(card.find('h3'), 3),
                                                                     self.make(self.flow(lv[2]), 'lt-ng-card__sub'), self.make(self.said(lv[3]))]])
        return self.section('method', self.head(s.select_one('.nm-rv')) + cards, 'framework')

    def skills(self, s):
        phases = ['<strong>%s</strong>%s' % tuple(self.text(x) for x in self.leaves(p)[:2]) for p in s.select('.nm-jphase')]
        steps = []
        for node in s.select('.nm-jnode'):
            lv = self.leaves(node)
            sign = [self.icon(node.find('svg'))] if node.find('svg') else []
            steps.append(['hri/step', {'className': 'lt-ng-skill' + ('' if sign else ' is-all')}, sign + [self.make(self.text(lv[1]), 'lt-ng-skill__name'), self.make(self.said(lv[2]))]])
        return self.section('skills', self.head(s.select_one('.nm-rv')) + [self.items(phases, 'lt-ng-skills__phases')] + steps, 'journey')

    def after(self, s):
        cards = []
        for card in s.select('.nm-card'):
            lv = self.leaves(card)
            cards.append(['hri/step', {'className': 'lt-ng-card'}, [self.make(self.text(lv[0]), 'lt-ng-card__tag'), self.make(self.text(lv[1]), 'lt-ng-card__from'),
                                                                     self.make(self.text(lv[2]), 'lt-ng-card__to'), self.title(card.find('h3'), 3), self.make(self.said(lv[4]))]])
        return self.section('after', self.head(s.select_one('.nm-rv')) + cards)

    def who(self, s):
        cards = []
        for card in s.select('.nm-card'):
            lv = self.leaves(card)
            cards.append(['hri/step', {'className': 'lt-ng-card'}, [self.icon(card.find('svg')), self.make(self.text(lv[0]), 'lt-ng-card__tag'), self.title(card.find('h3'), 3),
                                                                     self.make(self.said(lv[2]))]])
        return self.section('who', self.head(s.select_one('.nm-rv')) + cards)

    def coach(self, s):
        left, right = s.select('.nm-rv')[:2]
        img = left.find('img')
        ll, rl = self.leaves(left), self.leaves(right)
        points = ['<strong>%s</strong>%s' % (self.text(rl[n]), self.said(rl[n + 1])) for n in range(4, len(rl) - 1, 2)]
        inner = [['core/image', {'url': img['src'], 'alt': img.get('alt') or self.text(right.find('h2')), 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []],
                 self.make('<strong>%s</strong>%s' % (self.text(ll[0]), self.text(ll[1])), 'lt-ng-coach__badge'),
                 self.kicker(rl[0]), self.title(right.find('h2')), self.make(self.text(rl[2]), 'lt-ng-coach__role'), self.make(self.said(rl[3])), self.items(points, 'lt-ng-coach__points')]
        return self.section('coach', inner, 'coach')

    def voices(self, s):
        clip = s.select_one('.nm-yt')
        cover = 'https://i.ytimg.com/vi/%s/oar2.jpg' % clip['data-id']
        video = ['hri/video-card', {'url': 'https://youtube.com/shorts/' + clip['data-id'], 'label': 'รีวิวผู้เรียน Negotiation Mastery', 'mediaId': self.image_id(cover), 'mediaUrl': cover}, []]
        return self.section('voices', self.head(s.select_one('.nm-rv')) + [video], 'result')

    def price(self, s, clock):
        boxes = s.select('.nm-rv')
        gl = self.leaves(boxes[1])
        gets = [self.text(x) for x in gl if x.find('svg')]
        rest = [x for x in gl if not x.find('svg')]
        facts = ['<em>%s</em>%s' % (self.text(rest[n]), self.text(rest[n + 1])) for n in range(1, len(rest) - 1, 2)]
        card = boxes[2]
        cl = self.leaves(card)
        buttons = card.select('a')
        end = clock.select_one('[data-date]')['data-date'] if clock and clock.select_one('[data-date]') else ''
        box = self.group('lt-ng-price__card', [
            self.make(self.text(cl[0]), 'lt-ng-price__tag'), self.make(self.text(cl[1]), 'lt-ng-price__until'),
            self.make('<strong>%s</strong>%s' % (self.text(cl[2]), self.text(cl[3])), 'lt-ng-price__amount'), self.make(self.said(cl[4]), 'lt-ng-price__save'),
            ['hri/countdown', {'date': end, 'label': self.text(cl[5])}, []] if False else self.make('%s <strong>—</strong>' % self.text(cl[5]), 'lt-ng-price__left'),
            ['core/buttons', {}, [self.link(buttons[0], 'is-style-arrow'), self.link(buttons[1], 'is-line', ASK)]]])
        inner = self.head(boxes[0]) + [self.group('lt-ng-price__gets', [self.make(self.text(rest[0]), 'lt-ng-price__label'), self.items(gets), self.items(facts, 'lt-ng-price__facts')]), box]
        runs = re.search(r'<!-- wp:hri/course-runs (\{.*?\}) /-->', self.source)
        if runs:
            inner.append(['hri/course-runs', json.loads(runs.group(1)), []])
        block = self.section('price', inner, 'price')
        block[1]['metadata'] = {'name': 'ราคา (Early Bird ถึง %s)' % end} if end else block[1].get('metadata', {})
        self.end = end
        return block

    def faq(self, s):
        parts = []
        for tab in s.select('.elementor-tab-title'):
            body = tab.find_next_sibling(class_='elementor-tab-content') or tab.parent.select_one('.elementor-tab-content')
            texts = [self.make(self.said(p)) for p in body.find_all('p')] or [self.make(self.said(body))]
            parts.append(['core/details', {'summary': self.text(tab)}, texts])
        return self.section('faq', self.head(s.select_one('.nm-rv')) + parts, 'faq', lock=False)

    def closing(self, s):
        lv = self.leaves(s.select_one('.nm-rv'))
        ways = ['is-style-arrow', 'is-chat', 'is-call']
        buttons = [self.link(a, ways[n] if n < 3 else '') for n, a in enumerate(s.select('.nm-cbtns a'))]
        return self.section('closing', [self.make(self.text(lv[0]), 'lt-ng-closing__title'), self.make(self.said(lv[1])), ['core/buttons', {}, buttons]])

    def fabs(self, root):
        bar = root.select_one('#nmBar').select('a')
        return ['core/buttons', {'className': 'lt-ng-fabs'}, [self.link(bar[0], 'lt-ng-fabs__apply'), self.link(bar[1], 'is-ask is-short', ASK),
                                                               self.link(root.select_one('#nmFab a'), 'is-ask', ASK)]]

    def ask(self, modal):
        lv = self.leaves(modal)
        head = self.group('lt-ng-form__head', [self.make(self.text(lv[0]), 'lt-ng-form__tag'), ['core/heading', {'content': self.text(lv[1]), 'level': 2}, []], self.make(self.said(lv[2]))])
        return self.group('lt-ng-form', [self.group('lt-ng-form__box', [head, ['hri/lead-form', dict(FORM), []]])], anchor=ASK[1:])

    def tree(self):
        self.source = open(os.path.join(light.ROOT, 'content', 'pages', SLUG + '.html'), encoding='utf-8').read()
        root = self.soup.select_one('#nm4')
        parts = [k for k in kids(root) if k.name == 'section']
        bar = kids(root)[0]
        named = {p.get('id'): p for p in parts if p.get('id')}
        plain = [p for p in parts if not p.get('id')]          # the pie line, results, who it is for, closing band
        return [self.menu(bar), self.hero(named['nmHero']), self.pain(named['pain']), self.quiz(named['calc']), self.stop(plain[0]), self.cake(named['nmSplit']),
                self.method(named['framework']), self.skills(named['journey']), self.after(plain[1]), self.who(plain[2]), self.coach(named['coach']),
                self.voices(named['result']), self.price(named['price'], root.select_one('.nmcdw')), self.faq(named['faq']), self.closing(plain[3]),
                self.fabs(root), self.ask(root.select_one('#nmModal'))]

    def header(self):
        head = super().header()
        head['slug'] = self.old['slug']
        return head


if __name__ == '__main__':
    light.main([SLUG], Negotiation)
