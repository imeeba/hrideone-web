#!/usr/bin/env python3
"""Builds the clean-block Home page from live.

    python3 scripts/clean/home.py      writes content/pages/home.html

Home is a page of the light design (see light.py): the same rules, the same style sheet (assets/css/src/light.css)
and the same script (assets/js/light.js). Its own parts are the slides at the top, three courses to look at, the
three services around a drawing, four figures, the words of the two leaders, a row of pictures and the three
newest articles (a query, so a new article shows up by itself).

The live page is read from /tmp/ts-cache/home.json, or from the frozen copy named by STRATEGY_DOM.
"""
import re
import sys

import light
from dowakei import rename
from light import Light
from strategy import UPLOADS

# Live sets the picture of a slide in its style sheet, not in the markup: the pictures of the slides, in order.
SLIDES = ['2026/09/Layer-80.webp', '2026/09/Asset-340.jpg', '2026/03/Asset-300.webp', '2026/09/Banner-Template-02.webp', '2026/05/Layer-6-40.webp', '2026/09/9237.webp',
          '2026/04/yellow-black-grainy-poster-background-noise-texture-abstract-vibrant-glowing-yellow-color-gradient-dark-backdrop-header-wallpaper-banner-design-scaled.webp']
SITE = re.compile(r'https?://hrideone\.com(?=/)')
# The parts of the drawing that slide in, by the service they stand for.
BANDS = {'bm-b1': 'lt-bulb__band', 'bm-b2': 'lt-bulb__band', 'bm-b3': 'lt-bulb__band'}


class Home(Light):
    def local(self, block):
        """Links inside a text point at this site, not at the live address."""
        for key in ('content', 'text', 'citation', 'caption'):
            if key in block[1]:
                block[1][key] = SITE.sub('', block[1][key])
        return block

    def slider(self, s):
        """Every slide is a cover: its picture, a heading, a sentence and where it leads. The script makes the row of slides."""
        slides = []
        for slide in s.select('.swiper-slide:not(.swiper-slide-duplicate)'):
            heading = slide.select_one('.elementor-slide-heading')
            slides.append(self.cover(UPLOADS + SLIDES[len(slides)], 'lt-slide', [
                self.h(heading, 2, 'lt-serif' if 'hri-fr' in heading.get('class', []) else None),
                self.p(slide.select_one('.elementor-slide-description')),
                ['core/buttons', {}, [['core/button', {'text': self.text(slide.select_one('.elementor-slide-button')), 'url': SITE.sub('', slide.select_one('a.swiper-slide-inner')['href']), 'className': 'is-style-arrow'}, []]]],
            ], isRepeated=False))
        return self.group('lt-slider', [self.h(s.select_one('h1'), 1, 'screen-reader-text')] + slides, 'section', templateLock='contentOnly')

    def wave(self, s, cls):
        return self.svg(rename(s.select_one('svg.wave'), {}), cls)

    def intro(self, s):
        return self.group('lt-intro', [self.wave(s, 'lt-intro__wave'), self.p(s.select_one('.intro-t p'))], 'section', templateLock='contentOnly')

    def highlights(self, s):
        cards = []
        for card in s.select('a.poster'):
            img, words = card.select_one('img'), self.text(card.select_one('.pcta .t'))
            if not img.get('alt'):
                img['alt'] = words                 # on live these words are inside the link and name it
            cards.append(self.picture(img, 'lt-highlight', card['href'], words))
        return self.group('lt-highlights', self.head(s) + cards, 'section', templateLock='contentOnly')

    def services(self, s):
        """The three services in the order of their numbers, then the drawing they stand around."""
        items = sorted(s.select('.bm-item'), key=lambda item: self.text(item.select_one('.bm-num')))
        cards = []
        for item in items:
            more = item.select_one('.bm-more a')
            for cls in ('hri-ia', 's'):
                if cls in more.get('class', []):
                    more['class'].remove(cls)
            cards.append(['hri/step', {'className': 'lt-service'}, [
                self.make(self.text(item.select_one('.bm-num'))),
                self.local(self.h(item.select_one('h3'), 3)),
                self.p(item.select_one('.txt p')),
                self.local(self.make(f'<a href="{more["href"]}">{self.text(more)}</a>')),
            ]])
        drawing = rename(s.select_one('svg.bm-svg'), BANDS)
        return self.group('lt-services', self.head(s) + cards + [self.svg(drawing, 'lt-services__bulb')], 'section', templateLock='contentOnly')

    def stats(self, s):
        figures = []
        for stat in s.select('.stat'):
            number = self.text(stat.select_one('.elementor-counter-number')) + self.text(stat.select_one('.elementor-counter-number-suffix'))
            figures.append(self.make(f'<strong>{number}</strong>{self.text(stat.select_one(".elementor-counter-title"))}', 'lt-stat'))
        return self.group('lt-stats', figures, 'section', templateLock='contentOnly')

    def messages(self, s):
        """A leader's picture beside their words; the second one has the picture at the other side."""
        rows = []
        for leader in s.select('.leader'):
            img = leader.select_one('.lphoto img')
            who = leader.select_one('.who')
            role = who.select_one('span').decode_contents().replace('<br/>', '<br>')
            attrs = {'mediaId': self.image_id(img['src']), 'mediaUrl': img['src'], 'mediaType': 'image', 'mediaAlt': img.get('alt', ''), 'mediaSizeSlug': 'full', 'className': 'lt-message'}
            if 'flip' in leader.get('class', []):
                attrs['mediaPosition'] = 'right'
            rows.append(['core/media-text', attrs, [['core/quote', {'citation': f'<strong>{who.select_one("b").decode_contents()}</strong>{role}'}, [self.p(leader.select_one('blockquote p'))]]]])
        return self.group('lt-messages', self.head(s) + rows, 'section', templateLock='contentOnly')

    def gallery(self, s):
        pictures = []
        for img in s.select('.gallery-item img'):
            pictures.append(['core/image', {'url': img['src'], 'alt': img.get('alt', ''), 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []])
        return self.group('lt-gallery', self.head(s) + [['core/gallery', {'linkTo': 'none', 'className': 'lt-rail'}, pictures]], 'section', templateLock='contentOnly')

    def posts(self, s):
        """The three newest articles, asked from the site each time the page is shown."""
        more = s.select_one('.btnw a')
        query = {'perPage': len(s.select('article')), 'pages': 0, 'offset': 0, 'postType': 'post', 'order': 'desc', 'orderBy': 'date', 'author': '', 'search': '', 'exclude': [], 'sticky': 'exclude', 'inherit': False}
        card = [
            ['core/post-featured-image', {'isLink': True, 'sizeSlug': 'medium'}, []],
            ['core/post-terms', {'term': 'category', 'className': 'lt-badge'}, []],
            ['core/post-title', {'level': 3, 'isLink': True}, []],
            ['core/read-more', {'content': self.text(s.select_one('article > a:last-child, .elementor-post__read-more'))}, []],
        ]
        return self.group('lt-posts', self.head(s) + [
            ['core/buttons', {}, [self.button(more, 'is-style-arrow', self.text(more))]],
            ['core/query', {'queryId': 1, 'query': query}, [['core/post-template', {}, card]]],
        ], 'section', templateLock='contentOnly')

    PARTS = dict(Light.PARTS, intro='intro', hl='highlights', services='services', msg='messages', gallery='gallery', posts='posts')
    PARTS['stats-sec'] = 'stats'

    def tree(self):
        return [self.slider(self.soup.select_one('section.hri-hero'))] + super().tree()

    def header(self):
        head = super().header()
        head['seoTitle'] = self.old.get('seoTitle', head['seoTitle'])
        return head


if __name__ == '__main__':
    light.main(['home'], Home)
