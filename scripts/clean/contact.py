#!/usr/bin/env python3
"""Builds the clean-block Contact page from live.

    python3 scripts/clean/contact.py      writes content/pages/contact-us.html

Contact is a page of the light design (see light.py). Its own parts are the ways to reach the company (phone,
address, a map) beside the form, and the companies of the group.

The live page is read from /tmp/ts-cache/contact-us.json, or from the frozen copy named by STRATEGY_DOM.
"""
import light
from light import Light


class Contact(Light):
    def card(self, el, cls):
        return ['hri/step', {'className': cls}, [self.p(p) for p in el.select('p')]]

    def contact(self, s):
        """Phone, address and map, then the form on its card."""
        cards = [self.card(card, 'lt-contact__way is-phone' if 'ct-tel' in card['class'] else 'lt-contact__way') for card in s.select('.ct-card')]
        frame = s.select_one('.ct-map iframe')
        form = s.select_one('.ct-form')
        return self.group('lt-contact is-soft', cards + [
            ['hri/embed', {'src': frame['src'], 'title': frame.get('title', ''), 'height': 300}, []],
            self.group('lt-contact__form', [
                self.h(form.select_one('h2'), 2),
                ['hri/lead-form', dict(self.form, plain=True), []],
                self.p(form.select_one('.hri-form-note p')),
            ]),
        ], 'section', templateLock='contentOnly', anchor=s['id'])

    def companies(self, s):
        heading = s.select_one('h2')
        return self.group('lt-companies', [self.h(heading, 2, 'lt-serif' if 'hri-fr' in heading.get('class', []) else None)]
                          + [self.card(card, 'lt-company') for card in s.select('.gcard')], 'section', templateLock='contentOnly')

    PARTS = dict({'ct': 'contact'}, **Light.PARTS)

    def tree(self):
        # The companies' section has no name of its own on live.
        for section in self.soup.find_all('section', class_='hri-a'):
            if section.select_one('.group-grid'):
                section['class'].append('companies')
        self.PARTS = dict(self.PARTS, companies='companies')
        return super().tree()


if __name__ == '__main__':
    light.main(['contact-us'], Contact)
