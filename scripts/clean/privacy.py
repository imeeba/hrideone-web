#!/usr/bin/env python3
"""Builds the clean-block Privacy Notice from live.

    python3 scripts/clean/privacy.py      writes content/pages/privacy-notice.html

The notice has a look of its own on live (root #pvx): a dark opening, then the numbered parts of the text beside
a list of them. Here it is the component "legal" of the light template: the numbers are counted by the styles
and the list of parts is drawn by the script from the headings, so an editor only writes headings and text.

The live page is read from /tmp/ts-cache/privacy-notice.json, or from the frozen copy named by STRATEGY_DOM.
"""
import light
from light import Light


class Privacy(Light):
    def make(self, html, cls=None):
        attrs = {'content': html}
        if cls:
            attrs['className'] = cls
        return ['core/paragraph', attrs, []]

    def table(self, el):
        rows = []
        for tr in el.select('tr'):
            cells = []
            for td in tr.select('td, th'):
                cell = {'content': ' '.join(self.rich(p) for p in td.select('p')) or self.rich(td), 'tag': 'td'}
                if 'center' in (td.get('style', '') + ''.join(p.get('style', '') for p in td.select('p'))):
                    cell['align'] = 'center'
                cells.append(cell)
            rows.append({'cells': cells})
        return ['core/table', {'hasFixedLayout': False, 'body': rows}, []]

    def text(self, box):
        out = []
        for el in box.find_all(recursive=False):
            if el.name == 'table':
                out.append(self.table(el))
            elif el.get_text(strip=True):
                out.append(self.p(el))
        return out

    def tree(self):
        root = self.soup.select_one('#pvx')
        count = root.select_one('.pm .elementor-heading-title')
        head = self.group('lt-legal-head', [
            self.make(root.select_one('.pk').get_text(strip=True), 'lt-legal-head__kind'),
            self.h(root.select_one('.ptl h1'), 1),
            self.make(self.rich(count).replace('<b>', '<strong>').replace('</b>', '</strong>'), 'lt-legal-head__count'),
        ], 'section', templateLock='contentOnly')
        parts = []
        for number, sec in enumerate(root.select('.sec')):
            text = self.text(sec.select_one('.tx .elementor-widget-container'))
            last = 'last' in sec.get('class', [])
            parts.append(self.group('lt-legal__part', [self.h(sec.select_one('h2'), 2)] + ([self.group('lt-legal__card', text)] if last else text),
                                    anchor=f'pv{number}'))
        body = self.group('lt-legal', [
            self.group('lt-legal__contents', [self.make(root.select_one('.toc .tt').get_text(strip=True))], 'aside'),
            self.group('lt-legal__lead', [self.p(p) for p in root.select('.lead p')]),
        ] + parts, 'section', templateLock='contentOnly')
        return [head, body]


if __name__ == '__main__':
    light.main(['privacy-notice'], Privacy)
