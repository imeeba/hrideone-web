#!/usr/bin/env python3
"""Builds the clean-block pages of the light design from live. The In-House page is the first.

    python3 scripts/clean/light.py in-house      writes content/pages/<slug>.html

Same rules as the other generators: the *content* of the live page (words, links, pictures) is written again
as core blocks, and no class, wrapper or style of the live markup is copied. The look comes from
assets/css/src/light.css (one component per section); what reacts (the course filter, the list of clients,
the questions, the buttons that stay on screen) is in assets/js/light.js; the markup is written by the
WordPress editor of the local test site.

The live page is read from /tmp/ts-cache/<slug>.json (kept by an earlier run), or from the frozen copy named
by STRATEGY_DOM; without either it is loaded from hrideone.com.
"""
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

import course
from catalog import Catalog
from course import count
from dowakei import rename
from strategy import CACHE, FROZEN, GRAB, ROOT, UPLOADS

LIVE = 'https://hrideone.com/%s/'
# Live sets the opening picture in its style sheet, not in the markup.
PICTURES = {'in-house': {'hero': '2026/09/9237.webp'}, 'contact-us': {'hero': '2026/09/9237.webp', 'look': 'is-dark'},
            'blog': {'hero': '2026/09/abstract-colorful-gradient-texture.webp', 'look': 'is-dark is-tall'}}
# The kinds of course, in the three sets of live's filter (class prefix of a card → name of the set).
SETS = [('topic_self', 'Leadership · Self'), ('topic_team', 'Leadership · Team'), ('topic_business', 'Business')]


class Light(Catalog):
    def button(self, a, cls=None, text=None):
        block = self.link(a, text if text is not None else self.text(a), cls)
        return block

    def hero(self, s):
        inner = [self.h(s.select_one('h1'), 1), self.p(s.select_one('.lead p'), 'lt-lead')]
        if s.select_one('.batch p'):                    # a small label over the heading
            inner.insert(0, self.p(s.select_one('.batch p'), 'lt-hero__label'))
        if s.select_one('.btnw a'):
            inner.append(['core/buttons', {}, [self.button(s.select_one('.btnw a'), 'is-style-arrow')]])
        return self.cover(UPLOADS + PICTURES[self.slug]['hero'], ('lt-hero ' + PICTURES[self.slug].get('look', '')).strip(), inner, tagName='section', templateLock='contentOnly', isRepeated=False)

    def statement(self, s):
        return self.group('lt-statement', [self.p(s.select_one('.state p'))], 'section', templateLock='contentOnly')

    def head(self, s):
        """Small line, heading and (where live has one) a sentence under it."""
        head = s.select_one('.shead')
        out = [self.p(head.select_one('.eyebrow p, .eyebrow .elementor-heading-title'), 'lt-kicker'), self.h(head.select_one('h2'), 2, 'lt-serif' if 'hri-fr' in head.select_one('h2').get('class', []) else None)]
        if head.select_one('.lead p'):
            out.append(self.p(head.select_one('.lead p'), 'lt-lead'))
        return out

    @staticmethod
    def tagline(card, title):
        """The line written on a course's picture: live keeps it, cut short and then whole, in hidden search words."""
        words = re.sub(r'\s+', ' ', card.select_one('.fx-kw').get_text(' ', strip=True))
        between = words.split(title)[1].strip() if words.count(title) > 1 else ''
        for start in range(8, len(between)):
            if between[start:].startswith(between[:8]):
                return between[start:].strip()
        return ''

    def courses(self, s):
        """Every course as a picture with its kind and name; the list of kinds is what the filter is made from."""
        kinds, cards = {}, []
        for card in s.select('.cgridw .e-loop-item'):
            link = card.select_one('h3 a')
            title = self.text(link)
            kind = self.text(card.select_one('.elementor-post-info__terms-list'))
            topic = next(c for c in card['class'] if c.startswith('topic_'))
            kinds.setdefault(topic.split('-')[0], {}).setdefault(kind, 0)
            kinds[topic.split('-')[0]][kind] += 1
            href = re.sub(r'^https?://hrideone\.com', '', link['href'])
            img = card.select_one('img')
            line = self.tagline(card, title)
            img['alt'] = f'{title}: {line}' if line else title
            cards.append(self.picture(img, 'lt-card', href, f'<em>{kind}</em><a href="{href}">{title}</a>'))
        sets = []
        for prefix, name in SETS:
            names = sorted(kinds.get(prefix, {}).items(), key=lambda kv: (-kv[1], kv[0]))
            if names:
                sets.append(['core/list-item', {'content': name}, [['core/list', {}, [['core/list-item', {'content': kind}, []] for kind, _ in names]]]])
        return self.group('lt-courses', self.head(s) + [
            ['core/list', {'className': 'lt-courses__kinds'}, sets],
            self.group('lt-courses__grid', cards),
        ], 'section', templateLock='contentOnly', anchor=s['id'])

    def nudge(self, s):
        return self.group('lt-nudge', [
            self.h(s.select_one('h3'), 3),
            ['core/buttons', {}, [self.button(s.select_one('.btnw a'), 'is-style-arrow')]],
        ], 'section', templateLock='contentOnly')

    def reasons(self, s):
        cards = [['hri/step', {'className': 'lt-reason'}, [self.h(why.select_one('h3'), 3), self.p(why.select_one('p'))]] for why in s.select('.why')]
        return self.group('lt-reasons', self.head(s) + cards, 'section', templateLock='contentOnly')

    def clients(self, s):
        logos = []
        for img in s.select('.hlg .gallery-item img'):
            url = img['src']
            logos.append(['core/image', {'url': url, 'alt': img.get('alt', ''), 'id': self.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'none'}, []])
        return self.group('lt-clients', self.head(s) + [
            ['core/gallery', {'linkTo': 'none', 'className': 'lt-logos'}, logos],
            ['core/buttons', {}, [['core/button', {'text': self.text(s.select_one('.hlg-more .elementor-button-text')), 'tagName': 'button'}, []]]],
        ], 'section', templateLock='contentOnly')

    def faq(self, s):
        items = []
        for item in s.select('.elementor-accordion-item'):
            attrs = {'summary': self.text(item.select_one('.elementor-accordion-title'))}
            if 'elementor-active' in item.select_one('.elementor-tab-title').get('class', []):
                attrs['showContent'] = True
            items.append(['core/details', attrs, [self.p(p) for p in item.select('.elementor-tab-content p')]])
        return self.group('lt-faq', self.head(s) + items, 'section', templateLock='contentOnly')

    def consult(self, s):
        side = s.select_one('.form-side')
        img = side.select_one('.fimg img')
        url = img['src']
        floats = s.select('.hd-float a')
        return self.group('lt-consult', [
            self.group('lt-consult__side', [
                self.h(side.select_one('h2'), 2),
                ['core/image', {'url': url, 'alt': img.get('alt', ''), 'id': self.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'none'}, []],
                ['core/buttons', {}, [self.button(side.select_one('.btnline a'), 'lt-line is-style-arrow')]],
                self.p(side.select_one('.orcall')),
            ]),
            ['hri/lead-form', dict(self.form, plain=True), []],
            ['core/buttons', {'className': 'lt-float'}, [self.button(floats[0]), self.button(floats[1], 'lt-line')]],
        ], 'section', templateLock='contentOnly', anchor=s['id'])

    def tagband(self, s):
        return self.group('lt-tagline', [self.svg(rename(s.select_one('svg.wave'), {}), 'lt-tagline__wave'), self.p(s.select_one('.tagline p'))],
                          'section', templateLock='contentOnly')

    PARTS = {'phero': 'hero', 'statement': 'statement', 'catalog': 'courses', 'midcta': 'nudge', 'whysec': 'reasons', 'logos': 'clients',
             'faq': 'faq', 'formsec': 'consult', 'tagband': 'tagband'}

    def tree(self):
        out = []
        for section in self.soup.find_all('section', class_='hri-a'):
            kind = next((v for k, v in self.PARTS.items() if k in section.get('class', [])), None)
            if kind is None:
                print('  no builder for', section.get('class'))
                continue
            out.append(getattr(self, kind)(section))
        return out

    def header(self):
        head = dict(self.old)
        head.update({'slug': self.slug, 'seoTitle': self.data['title'], 'template': 'page-light', 'images': self.images})
        return head


def load(slug, live):
    name = f'{slug}.json'
    for folder in (CACHE, FROZEN):
        if os.path.exists(os.path.join(folder, name)):
            return json.load(open(os.path.join(folder, name), encoding='utf-8'))
    live.goto(LIVE % slug if slug != 'home' else LIVE[:-3], wait_until='load', timeout=180000)
    live.wait_for_timeout(2500)
    data = live.evaluate(GRAB)
    os.makedirs(CACHE, exist_ok=True)
    json.dump(data, open(os.path.join(CACHE, name), 'w', encoding='utf-8'), ensure_ascii=False)
    return data


# Words the client changed on live after the frozen copies were taken: a rebuilt page keeps them.
LIVE_EDITS = [
    # 29 Dec 2026, the office moved.
    ('118 อาคารบล็อก 28X ห้องเลขที่ X406 ชั้นที่ 4 ซอย จุฬา 5 แขวงวังใหม่ เขตปทุมวัน กรุงเทพมหานคร 10330',
     '952 อาคารรามาแลนด์ ชั้น 13 ถนนพระราม 4 แขวงสุริยวงศ์ เขตบางรัก กรุงเทพมหานคร 10500'),
    ('เลขทะเบียนนิติบุคคล : 0105548058192', 'เลขประจำตัวผู้เสียภาษี 0105548058192'),
]


def main(slugs, builder=None):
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
        editor.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/step')&&wp.blocks.getBlockType('core/gallery')", timeout=90000)
        for slug in slugs:
            path = os.path.join(ROOT, 'content', 'pages', f'{slug}.html')
            page = (builder or Light)(slug, load(slug, live))
            old = open(path, encoding='utf-8').read()
            page.old = json.loads(re.match(r'<!-- hri-page (\{.*?\}) -->', old).group(1))
            # The form keeps the fields it was given when the page was first brought over.
            form = re.search(r'<!-- wp:hri/lead-form (\{.*?\}) /-->', old)
            page.form = json.loads(form.group(1)) if form else None
            tree = page.tree()
            markup, bad = editor.evaluate(course.SERIALIZE, tree)
            for before, after in LIVE_EDITS:
                markup = markup.replace(before, after)
            for line in bad:
                print('  INVALID', line)
            leftovers = sorted(set(re.findall(r'\b(?:elementor|e-con|el-|hri-a|fx-)[\w-]*', markup)))
            if leftovers:
                print('  LIVE CLASSES', leftovers[:8])
            with open(path, 'w', encoding='utf-8') as out:
                out.write('<!-- hri-page ' + json.dumps(page.header(), ensure_ascii=False) + ' -->\n' + markup + '\n')
            blocks = count(tree)
            total = sum(blocks.values())
            print(f'{slug}: {total} blocks, {blocks.get("core/group", 0)} groups ({100 * blocks.get("core/group", 0) / total:.0f}%), {len(bad)} invalid, {len(markup)} bytes')
        browser.close()


if __name__ == '__main__':
    main(sys.argv[1:])
