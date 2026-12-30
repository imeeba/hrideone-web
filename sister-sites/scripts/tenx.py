#!/usr/bin/env python3
"""TEN X as clean blocks:  python3 sister-sites/scripts/tenx.py [page ...]  (local site: scripts/local.sh tenx 8902)

Pages come from the frozen markup (kit.DOM). Activities come from TENX_GALLERY, a folder with gal*.json saved
from /wp-json/wp/v2/gallery; they are written only when "gallery-items" is asked for."""
import base64
import glob
import json
import os
import re
import sys
import urllib.parse

from bs4 import BeautifulSoup
from kit import button, buttons, columns, group, h, image, load, p, phrases, pictures, rich, section, svg, words, write

SITE = 'tenx.utcc.ac.th'
GALLERY = os.environ.get('TENX_GALLERY', '/mnt/project-files/parity-baseline/sister-dom-2026-12-30/tenx-rest')


def text(el):
    return rich(el, SITE)


def link(el, outline=False, cls=None):
    url = re.sub(r'^https?://' + re.escape(SITE), '', el['href'])
    return button(words(el), url, outline, cls, blank=el.get('target') == '_blank')


def row(s, scope='.cta'):
    """The buttons of a section in live's order; a dark one gets the class dk-dark."""
    out = []
    for a in s.select(scope + ' a'):
        kind = next((c for x in a.parents for c in x.get('class', []) if c in ('ye', 'ol', 'dk')), 'ye')
        out.append(link(a, kind == 'ol', 'dk-dark' if kind == 'dk' else None))
    return buttons(out)


def kicker(s):
    return p(words(s.select_one('.kk')), 'dk-kicker')


def title(s, cls=''):
    el = s.select_one('h2')
    if el.select('span.n'):
        return h(phrases(el), 2, ('dk-h2 dk-phrases ' + cls).strip())
    return h(words(el), 2, ('dk-h2 ' + cls).strip())


def switch(labels, cls=None, kind=''):
    return ['hri/switch', dict({'labels': labels}, **({'className': cls} if cls else {}), **({'kind': kind} if kind else {})), []]


# ---- Home ----

def hero(s):
    return section('tx-hero', [image(s.select_one('.bgi img')), h(text(s.select_one('h1')), 1, 'dk-title'), p(text(s.select_one('.sub p')), 'dk-sub'), row(s)])


def partners(s):
    return section('tx-partners', [p(words(s.select_one('p'))), image(s.select_one('img'))])


def network(s):
    numbers = [('', [p(words(n.select_one('.nn')), 'tx-number'), p(words(n.select_one('.nl')))]) for n in s.select('.nm')]
    row_ = columns(numbers)
    row_[1]['className'] = 'tx-numbers'
    kick = s.select('.kk')
    return section('tx-network', [
        columns([('dk-rise', [p(words(kick[0]), 'dk-kicker'), title(s), p(text(s.select_one('.net1 p')), 'tx-lead')]),
                 ('', [['hri/canvas', {'scene': 'network', 'label': s.select_one('canvas')['aria-label']}, []]])]),
        p(words(kick[1]), 'dk-kicker tx-highlight'), row_])


def pillars(s):
    options = [['hri/option', {}, [h(words(o.select_one('h3')), 3), p(text(o.select_one('.tx p')))]] for o in s.select('.tb')]
    ring = s.select_one('svg')
    return section('dk-raised tx-pillars', [kicker(s), title(s), columns([('', [svg(ring, 'tx-ring', ring['aria-label'])]), ('', options)])], anchor='pillars')


def person(el):
    lines = ['<strong>' + words(el.select_one('.pn')) + '</strong>']
    if el.select_one('.po'):
        lines.append('<em>' + words(el.select_one('.po')) + '</em>')
    return el.select_one('img'), '<br>'.join(lines + [text(el.select_one('.pd p')).replace(' <br>', '<br>')])


def committee(s):
    teams = s.select('.ppl')
    return section('tx-committee', [
        group('dk-head', [group('tx-words', [kicker(s), title(s)]), switch([words(b) for b in s.select('#seg button')])]),
        pictures([person(x) for x in teams[0].select('.pp')], 'dk-pictures tx-people dk-phrases'),
        pictures([person(x) for x in teams[1].select('.pp')], 'dk-pictures tx-people is-seven dk-phrases'),
    ], anchor='committee')


def visit(s):
    rows = [['hri/option', {'fold': False}, [h(words(r.select_one('h3')), 3), p(words(r.select_one('.vc')))]] for r in s.select('.vt')]
    chart = s.select_one('svg')
    return section('dk-raised tx-visit', [kicker(s), title(s), columns([('', [svg(chart, 'tx-map', chart['aria-label'])]), ('', rows)])], anchor='visit')


def experience(s):
    strip = [(g.select_one('img'), '<strong>' + words(g.select_one('.gd')) + '</strong><br>' + words(g.select_one('.gc'))) for g in s.select('.gi')]
    videos = [['hri/video', {'url': 'https://www.youtube.com/watch?v=' + v, 'label': 'TEN X ' + str(i)}, []] for i, v in enumerate(re.findall(r'ytimg\.com/vi/([\w-]{11})', str(s)), 1)]
    films = columns([('', [v]) for v in videos])
    films[1]['className'] = 'tx-videos'
    return section('tx-experience', [
        group('dk-head', [group('tx-words', [kicker(s), title(s)]), switch(['ก่อนหน้า', 'ถัดไป'], kind='arrows')]),
        pictures(strip, 'dk-pictures tx-strip', 'large'), row(s, '.more'), films])


def course(s):
    facts = [p(text(x)) for x in s.select('.dl .dt p, .dl .dd p, .dl .pc .elementor-heading-title')]
    points = s.select('.perk li')
    dates = s.select_one('.cal')
    listed = ['core/list', {'className': 'tx-perks'}, [['core/list-item', {'content': text(x)}, []] for x in points]]
    return section('dk-raised tx-course', [kicker(s), title(s), columns([('tx-facts', facts), ('', [listed])], 'is-top'),
                   ['hri/calendar', {'from': dates['data-from'], 'to': dates['data-to'], 'day': int(dates['data-day'])}, []]], anchor='course')


FIELDS = [
    {'key': 'name', 'label': 'ชื่อ - นามสกุล', 'type': 'text', 'required': True, 'wide': True},
    {'key': 'company', 'label': 'บริษัท', 'type': 'text', 'required': True},
    {'key': 'position', 'label': 'ตำแหน่ง', 'type': 'text', 'required': True},
    {'key': 'phone', 'label': 'เบอร์โทรศัพท์', 'type': 'tel', 'required': True},
    {'key': 'email', 'label': 'อีเมล', 'type': 'email', 'required': True},
]


def contact(s, page):
    return section('tx-contact', [
        columns([('', [h(phrases(s.select_one('h2')), 2, 'dk-closing-title dk-phrases'), p(text(s.select_one('.et p'))), row(s)]),
                 ('', [['hri/form', {'name': 'TEN X ขอรับ Brochure', 'fields': FIELDS, 'button': words(s.select_one('form button')), 'next': '/thankyou-ten-x/'}, []]])], 'is-top'),
        buttons([link(page.select_one('.fl a'))], 'dk-float')], anchor='contact')


def home():
    page = load('t_home').select_one('#hx')
    parts = page.select('.e-con.hero, .e-con.pt, .e-con.sec')
    makers = (hero, partners, network, pillars, committee, visit, experience, course, lambda s: contact(s, page))
    return [make(s) for make, s in zip(makers, parts, strict=True)]


# ---- Other pages ----

def opening(s, more=(), cls=''):
    """Kicker, title and one line; with "more" a second column."""
    head = s.select_one('h1')
    inner = [kicker(s)] if s.select_one('.kk') else []
    inner.append(h(text(head) if not head.select('span.n') else text(head).replace('</em>', '</em>'), 1, 'dk-title'))
    if s.select_one('.sub p'):
        sub = s.select_one('.sub p')
        inner.append(p(phrases(sub) if sub.select('span.n') else text(sub), 'dk-sub'))
    if s.select_one('.cta a'):
        inner.append(row(s))
    return section(('tx-opening ' + cls).strip(), [columns([('', inner), ('', list(more))])] if more else inner)


def closing(s):
    return section('tx-closing', [h(phrases(s.select_one('h2')), 2, 'dk-closing-title dk-phrases'), row(s, '.dk')])


def alumni():
    page = load('t_alumni').select_one('#hx')
    top, people, end = page.select('.e-con.sec')
    classes = [group('tx-class', [h(words(g.select_one('h2')), 2, 'dk-h2'), pictures([person_long(x) for x in g.select('.pp')], 'dk-pictures tx-people dk-phrases')]) for g in people.select('.grp')]
    canvas = top.select_one('canvas')
    find = ['core/search', {'label': 'ค้นหาชื่อหรือองค์กร', 'showLabel': False, 'placeholder': 'ค้นหาชื่อหรือองค์กร', 'buttonPosition': 'no-button', 'className': 'tx-find'}, []]
    return [opening(top, [['hri/canvas', {'scene': 'alumni', 'label': canvas['aria-label'], 'className': 'tx-dots'}, []]], 'tx-total'),
            section('dk-raised tx-body tx-alumni', [group('tx-filter', [switch([words(g.select_one('h2')) for g in people.select('.grp')]), find])] + classes + [p(words(people.select_one('.none')), 'tx-none')]),
            closing(end)]


def person_long(el):
    """An alumnus: the line break live puts inside a long name is kept."""
    name = text(el.select_one('.pn h3, .pn .elementor-heading-title')).replace(' <br>', '<br>').strip()
    img = el.select_one('img')
    img['alt'] = img.get('alt') or words(el.select_one('.pn')) + ' ศิษย์เก่า TEN X'
    return img, '<strong>' + name + '</strong><br>' + text(el.select_one('.pd p')).replace(' <br>', '<br>')


def cards(kind, cls, excerpt=False, level=2):
    inner = [['core/post-featured-image', {'isLink': True, 'sizeSlug': 'large'}, []], ['core/post-title', {'isLink': True, 'level': level}, []], ['core/post-date', {'format': 'j F Y'}, []]]
    if kind == 'gallery':
        inner.append(['core/post-terms', {'term': 'gallery_type', 'className': 'dk-plain'}, []])
    if excerpt:
        inner.append(['core/post-excerpt', {'excerptLength': 100, 'showMoreOnNewLine': False}, []])
    query = {'perPage': 100, 'pages': 0, 'offset': 0, 'postType': kind, 'order': 'desc', 'orderBy': 'date', 'author': '', 'search': '', 'exclude': [], 'sticky': '', 'inherit': False}
    return ['core/query', {'queryId': 1, 'query': query, 'className': ('tx-cards ' + cls).strip()}, [['core/post-template', {}, inner]]]


def gallery():
    page = load('t_gallery').select_one('#hx')
    top, listed, end = page.select('.e-con.sec')
    return [opening(top, [switch([words(b) for b in top.select('.lg button')], 'tx-kinds'), ['hri/years', {}, []]], 'tx-total tx-years'),
            section('dk-raised tx-body tx-activities', [h(words(listed.select_one('h2')), 2, 'dk-h2'), cards('gallery', '', level=3)]),
            closing(end)]


def news():
    top = load('t_news').select_one('.e-con.ph')
    return [opening(top), section('dk-raised tx-body', [cards('post', 'is-two', True)])]


def tri():
    page = load('t_tri')
    top = page.select_one('.e-con.ph')
    chart = top.select_one('svg')
    frame = page.select_one('.svy iframe')
    return [opening(top, [svg(chart, 'tx-radar', chart['aria-label'])], 'is-second'),
            section('dk-raised tx-body tx-survey', [['hri/frame', {'url': frame['src'], 'label': frame['title']}, []]], anchor='survey')]


def message(page):
    s = page.select_one('.e-con.mid')
    inner = [svg(s.select_one('svg.ck'))] if s.select_one('svg.ck') else [p(words(s.select_one('.nn')), 'tx-number')]
    return section('tx-body tx-message', inner + [h(words(s.select_one('h1')), 1, 'dk-title'), p(text(s.select_one('.sub p')), 'dk-sub'), row(s)])


def yearbook():
    page = load('t_yearbook')
    book = page.select_one('.yb')
    return [opening(page.select_one('.e-con.ph')),
            section('dk-raised tx-body tx-yearbook', [group('tx-book', [image(book.select_one('img'), size='large'), h(words(book.select_one('h2')), 2, 'dk-closing-title'), row(book)])])]


# ---- Articles and activities: only their own content, the frame is a template of the theme ----

WIDTHS = [('48.57%', '51.387%'), ('48.661%', '51.338%'), ('50%', '50%')]


def article(name):
    def blocks(column):
        out = []
        for w in column.select('.elementor-widget-text-editor, .elementor-widget-image'):
            img = w.select_one('img')
            if img:
                made = image(img, size='large')
                if name == 'interest-survey':
                    made[1].update({'width': '800px', 'align': 'center'})
                out.append(made)
                continue
            for x in w.select('p'):
                if words(x).replace('\u00a0', ''):
                    x_ = BeautifulSoup(re.sub(r'<span style="color: #ff0000;?">(.*?)</span>', r'\1', str(x), flags=re.S), 'html.parser')
                    out.append(p(text(x_.p), 'tx-warning' if 'ff0000' in str(x) else None))
                else:
                    out.append(['core/spacer', {'height': '53px'}, []])
        return out
    art = load('t_' + name).select_one('.art')
    out = []
    for part in art.select('.elementor-inner-section') or art.select('.elementor-top-section'):
        cols = part.select('.elementor-column')
        if len(cols) == 1:
            out += blocks(cols[0])
        else:
            made = columns([('', blocks(c)) for c in cols])
            made[1] = {'className': 'tx-beside', 'isStackedOnMobile': False}
            for column, width in zip(made[2], WIDTHS[len([x for x in out if x[0] == 'core/columns'])]):
                column[1]['width'] = width
            out.append(made)
    return out


def activities():
    plain = lambda t: re.sub(r'^กิจกรรม', '', re.sub(r'["“”\s]', '', t))
    out = {}
    for file in sorted(glob.glob(os.path.join(GALLERY, 'gal*.json'))):
        for item in json.load(open(file, encoding='utf-8')):
            name = words(BeautifulSoup(item['title']['rendered'], 'lxml'))
            body = BeautifulSoup(item['content']['rendered'], 'lxml')
            tree = [p(text(x)) for w in body.select('.elementor-widget-text-editor') if plain(words(w)) != plain(name) for x in w.select('p') if words(x)]
            shots = body.select('.e-gallery-item')
            items = []
            for i, a in enumerate(shots, 1):
                hidden = urllib.parse.unquote(a['data-e-action-hash'])
                about = json.loads(base64.b64decode(re.search(r'settings=([\w+/=]+)', hidden).group(1)))
                thumb = a.select_one('.e-gallery-image')
                img = {'src': thumb['data-thumbnail'], 'alt': f'{name} ภาพที่ {i} จาก {len(shots)}', 'class': [f'wp-image-{about["id"]}']}
                items.append((img, ''))
            tree.append(pictures(items, 'dk-pictures tx-photos', 'medium_large', lightbox={'enabled': True}))
            out['gallery/' + item['slug']] = ({'store': True, 'for': item['id'], 'title': name}, tree)
    return out


def page(slug, name, live, make):
    return {slug: ({'slug': slug + '-blocks', 'title': name + ' (บล็อกล้วน)', 'template': 'page-sections', 'for': live}, make())}


PAGES = {
    'home': lambda: page('home', 'หน้าแรก', 7, home),
    'alumni': lambda: page('alumni', 'Alumni', 2692, alumni),
    'gallery': lambda: page('gallery', 'Gallery', 418, gallery),
    'news': lambda: page('news', 'News', 685, news),
    'tri': lambda: page('tri', 'TRI', 7610, tri),
    'thankyou-ten-x': lambda: page('thankyou-ten-x', 'ขอบคุณ', 6605, lambda: [message(load('t_thankyou-ten-x'))]),
    'yearbook': lambda: page('yearbook', 'Yearbook', 1094, yearbook),
    'interest-survey': lambda: {'interest-survey': ({'store': True, 'for': 2633, 'title': 'interest-survey'}, article('interest-survey'))},
    'opening': lambda: {'ten-x-program-opening-and-orientation': ({'store': True, 'for': 713, 'title': 'opening'}, article('ten-x-program-opening-and-orientation'))},
    '404': lambda: {'404': ({'store': True, 'for': 0, 'title': '404'}, [message(load('t_zz-not-found'))])},
}

if __name__ == '__main__':
    asked = sys.argv[1:] or list(PAGES)
    made = {}
    for one in asked:
        made.update(activities() if one == 'gallery-items' else PAGES[one]())
    write('tenx', 8902, made)
