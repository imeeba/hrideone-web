#!/usr/bin/env python3
"""ONE7AI home as clean blocks:  python3 sister-sites/scripts/one7.py  (local site: scripts/local.sh one7ai 8901)"""
from kit import buttons, button, columns, group, h, load, p, phrases, rich, section, svg, words, write

page = load('o_home').select_one('#hx')


def one(selector, root=page):
    return root.select_one(selector)


def hero(s):
    return section('o7-hero', [
        ['hri/canvas', {'scene': 'lines', 'label': one('canvas', s)['aria-label']}, []],
        h(rich(one('h1', s)), 1, 'dk-title'),
        p(rich(one('.sub p', s)), 'dk-sub'),
        buttons([button(words(one('.rd a', s)), '#contact'), button(words(one('.ol a', s)), '#solutions', True)]),
    ])


def intro(s):
    return section('o7-intro', [columns([
        ('dk-rise', [p(words(one('.kk', s)), 'dk-kicker'), h(phrases(one('h2', s)), 2, 'dk-h2 dk-phrases')]),
        ('dk-rise', [p(rich(one('.lead p', s))), p(rich(one('.lead2 p', s)), 'o7-point')]),
    ], 'is-top')])


def problems(s):
    cards = []
    for card in s.select('.cd'):
        faces = []
        for face in card.select('.fc'):
            faces += [svg(one('svg', face)), h(words(one('h3', face)), 3), p(rich(one('.cx p', face)))]
        cards.append(['hri/flip', {}, faces])
    return section('o7-problems', [
        group('dk-head', [h(phrases(one('h2', s)), 2, 'dk-h2 dk-phrases'), ['hri/switch', {'labels': [words(b) for b in s.select('#seg button')]}, []]]),
        group('o7-cards', cards),
    ], anchor='problems')


def solutions(s):
    options = [['hri/option', {}, [h(words(one('h3', o)), 3), p(rich(one('.ts p', o))), p(rich(one('.tx p', o)))]] for o in s.select('.tb')]
    return section('dk-raised o7-solutions', [columns([
        ('', [svg(one('svg.pr', s), 'o7-triangle')]),
        ('', [p(words(one('.kk', s)), 'dk-kicker'), h(phrases(one('h2', s)), 2, 'dk-h2 dk-phrases'), p(rich(one('.tl p', s)), 'o7-lead')] + options),
    ])], anchor='solutions')


def statement(s):
    return section('o7-statement', [p(rich(one('.bg p', s)))])


FIELDS = [
    {'key': 'topics', 'label': 'เรื่องที่สนใจ', 'type': 'choices', 'options': ['Operation Excellence', 'Business Growth', 'Customer Mastery', 'ยังไม่แน่ใจ']},
    {'key': 'name', 'label': 'ชื่อผู้ติดต่อ', 'type': 'text'},
    {'key': 'company', 'label': 'บริษัท', 'type': 'text'},
    {'key': 'position', 'label': 'ตำแหน่ง', 'type': 'text'},
    {'key': 'phone', 'label': 'โทรศัพท์ (จำเป็น)', 'type': 'tel', 'required': True},
    {'key': 'email', 'label': 'อีเมล (จำเป็น)', 'type': 'email', 'required': True, 'wide': True},
]


def contact(s):
    return section('o7-contact', [
        columns([
            ('', [h(words(one('h2', s)), 2, 'dk-closing-title')] + [p(rich(t)) for t in s.select('.et p')]),
            ('', [['hri/form', {'name': 'ฟอร์มปรึกษาผู้เชี่ยวชาญ', 'fields': FIELDS, 'button': words(one('form button', s))}, []]]),
        ], 'is-top'),
        buttons([button(words(one('.fl a')), '#contact')], 'dk-float'),
    ], anchor='contact')


sections = page.find_all('section', recursive=False)
tree = [make(s) for make, s in zip((hero, intro, problems, solutions, statement, contact), sections, strict=True)]
write('one7ai', 8901, {'home': ({'slug': 'home-blocks', 'title': 'หน้าแรก (บล็อกล้วน)', 'template': 'page-sections', 'for': 7}, tree)})
