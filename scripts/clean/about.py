#!/usr/bin/env python3
"""Builds the clean-block About page from live.

    python3 scripts/clean/about.py      writes content/pages/about.html

About is a page of the light design (see light.py and home.py). Its own parts are three rows of a picture beside
a few words (mission, vision, core value: the third has a drawing where the others have a photo), the longer words
of the two leaders and a centred text about the company's work for society. Clients, the newest articles and the
closing line are the parts Home and In-House have too.

The live page is read from /tmp/ts-cache/about.json, or from the frozen copy named by STRATEGY_DOM.
"""
import light
from dowakei import rename
from home import Home


class About(Home):
    def row(self, s):
        """A picture or a drawing, then small line, heading, sentence and text. The first row holds the page's h1."""
        img = s.select_one('.ab-fig img')
        if img:
            figure = ['core/image', {'url': img['src'], 'alt': img.get('alt', ''), 'id': self.image_id(img['src']), 'sizeSlug': 'full', 'linkDestination': 'none'}, []]
        else:
            figure = self.svg(rename(s.select_one('svg.wave'), {}), 'lt-about__wave')
        heading = s.select_one('h1, h2')
        classes = ['lt-about'] + [mark for mark, live in (('is-first', 'ab-hero'), ('is-flipped', 'rev'), ('is-soft', 'soft')) if live in s.get('class', [])]
        return self.group(' '.join(classes), [
            figure,
            self.p(s.select_one('.eb p'), 'lt-kicker'),
            self.h(heading, int(heading.name[1]), 'lt-serif'),
            self.p(s.select_one('.sub p'), 'lt-lead'),
            self.p(s.select_one('.body p')),
        ], 'section', templateLock='contentOnly')

    def messages(self, s):
        """Here a leader says more: an opening sentence, the text, then name and position."""
        if not s.select_one('.leaders.long'):
            return super().messages(s)
        rows = []
        for leader in s.select('.leader'):
            img = leader.select_one('.lphoto img')
            attrs = {'mediaId': self.image_id(img['src']), 'mediaUrl': img['src'], 'mediaType': 'image', 'mediaAlt': img.get('alt', ''), 'mediaSizeSlug': 'full', 'className': 'lt-message is-long'}
            if 'flip' in leader.get('class', []):
                attrs['mediaPosition'] = 'right'
            words = [self.p(leader.select_one('.quote p'))] + [self.p(p) for p in leader.select('.ltext p')]
            rows.append(['core/media-text', attrs, words + [self.make(leader.select_one('.who-n p').decode_contents()), self.p(leader.select_one('.who-r p'))]])
        return self.group('lt-messages is-soft', self.head(s) + rows, 'section', templateLock='contentOnly')

    def social(self, s):
        return self.group('lt-social', self.head(s) + [self.p(p) for p in s.select('.si-text p')], 'section', templateLock='contentOnly')

    PARTS = dict(Home.PARTS, social='social')
    PARTS['ab-hero'] = 'row'
    PARTS['ab-row'] = 'row'

    def tree(self):
        return light.Light.tree(self)


if __name__ == '__main__':
    light.main(['about'], About)
