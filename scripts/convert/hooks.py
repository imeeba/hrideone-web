"""Site-specific handling for parts of hrideone.com that are not plain text, pictures and boxes."""
import re

# Classes that only appear after the page's script or a server-rendered block has run.
RUNTIME_CLASSES = '''swiper-pagination swiper-pagination-bullet swiper-pagination-bullet-active lbl swiper-slide-active hold
el-swiper-button el-swiper-button-prev el-swiper-button-next hri-hero-pause all opened show stuck scrolled drag
el-posts-container el-posts el-posts--skin-cards el-grid el-has-item-ratio el-post el-grid-item el-post__card
el-post__thumbnail__link el-post__thumbnail el-post__badge el-post__text el-post__title el-post__read-more
el-accordion-title el-tab-content hri-w hri-bx t-button t-label hri-e hri-i hri-l hri-b hri-bw hri-f fx-hide fx-o fx-g fx-gt bx fx-tag hri-search e-loop-item e-filter-item fchips hri-x in is-linked is-on is-open hri-faq el-pagination page-numbers current prev next dots
el-post__meta-data bq-date el-post-date bq-bar bq-ch bq-f hri-btn on'''.split()


# Page scripts that end with the live page's own form box (ours is the dialog with hri/lead-form): the script is
# kept up to this marker, so the rest of the page behaves as on the live site.
JS_CUT = {'public-training__negotiation-mastery': "var fab=$('#nmFab')"}


def slides(conv, el):
    """The opening slider: each slide is a group with its picture, title, text and button label."""
    body = conv.body(el)
    out = []
    for s in body.select('.swiper-slide:not(.swiper-slide-duplicate)'):
        rid = next((c for c in s.get('class', []) if c.startswith('elementor-repeater-item-')), '')
        url = ''
        if rid:
            m = re.search(re.escape(rid) + r'\s+\.swiper-slide-bg\s*\{[^}]*?background-image\s*:\s*url\(\s*["\']?([^)"\']+)', conv.raw_css)
            url = m.group(1) if m else ''
        link = s.find('a', class_='swiper-slide-inner')
        inner_el = link or s.find(class_='swiper-slide-inner')
        contents = s.find(class_='swiper-slide-contents')
        parts = []
        for c in contents.find_all(True, recursive=False):
            cls = conv.classes(c)
            html = conv.inline(c).strip()
            if not html:
                continue
            if re.match(r'h[1-6]$', c.name):
                if link is not None:
                    blank = ' target="_blank" rel="noreferrer noopener"' if link.get('target') == '_blank' else ''
                    html = f'<a href="{D.esc(conv.link(link.get("href", "")))}"{blank}>{html}</a>'
                parts.append(['core/heading', {'className': cls, 'content': html, 'level': int(c.name[1])}, []])
            else:
                parts.append(['core/paragraph', {'className': cls, 'content': html}, []])
        blocks = []
        if url:
            url = conv.absolute(url)
            blocks.append(['core/image', {'className': 'swiper-slide-bg', 'url': url, 'alt': '', 'id': conv.image_id(url), 'sizeSlug': 'full', 'linkDestination': 'none'}, []])
        blocks.append(['core/group', {'className': conv.classes(inner_el, extra=('is-linked',)), 'layout': {'type': 'default'}},
                       [['core/group', {'className': conv.classes(contents), 'layout': {'type': 'default'}}, parts]]])
        out.append(['core/group', {'className': conv.classes(s, extra=('swiper-slide',)), 'layout': {'type': 'default'}}, blocks])
    wrapper = body.find(class_='elementor-slides-wrapper')
    settings = el.get('data-settings') or '{}'
    speed = re.search(r'"autoplay_speed":(\d+)', settings)
    return [['core/group', {'className': conv.classes(el, extra=('hri-slider', 'hri-ms-' + (speed.group(1) if speed else '5000'))), 'layout': {'type': 'default'}},
             [['core/group', {'className': conv.classes(wrapper, extra=('el-slides-wrapper', 'el-slides')), 'layout': {'type': 'default'}}, out]]]]


def posts(conv, el):
    if el.select_one('article.type-courses') is not None:
        # A row of course posters: courses are pages now, so the cards are the page's own content.
        return conv.group(el, conv.classes(el), conv.children(conv.body(el)))
    n = len(el.select('article'))
    more = el.select_one('.elementor-post__read-more')
    a = {'className': conv.classes(el), 'count': n or 3, 'more': more.get_text(strip=True) if more else 'อ่านต่อ'}
    if el.select_one('.elementor-pagination') is not None:
        a['paged'] = True
    if el.select_one('.elementor-post-date') is not None:
        a['showDate'] = True
    return [['hri/posts', a, []]]


def blog_bar(conv, el):
    button = el.select_one('.bq-f button')
    field = el.select_one('.bq-f input[type=search]')
    first = el.select_one('.bq-ch a')
    return [['hri/blog-bar', {'all': first.get_text(strip=True) if first else 'ทั้งหมด', 'placeholder': field.get('placeholder', 'ค้นหาบทความ') if field else 'ค้นหาบทความ',
                              'button': button.get_text(strip=True) if button else 'ค้นหา'}, []]]


FORM_CLASSES = ('el-form el-form-fields-wrapper el-labels-above el-field-group el-column el-field-label el-field el-size-sm el-field-textual '
                'el-field-required el-mark-required el-field-type-text el-field-type-tel el-field-type-email el-field-type-textarea '
                'el-field-type-acceptance el-field-subgroup el-field-option el-acceptance-field el-field-type-html el-field-type-submit '
                'e-form__buttons el-button el-button-content-wrapper el-button-text hri-rc hri-lead hri-lead--laid has-error '
                'el-field-group-name el-field-group-company el-field-group-position el-field-group-phone el-field-group-email el-field-group-message '
                + ' '.join('el-col-%d' % n for n in (20, 25, 33, 40, 50, 60, 66, 75, 80, 100))).split()


def form(conv, el):
    """Elementor forms become the site's own enquiry form (leads are saved in wp-admin and e-mailed),
    laid out with the fields, widths and words the page's form had."""
    fields, seen, note = [], set(), ''
    for g in el.select('.elementor-field-group'):
        kinds = [c[len('elementor-field-type-'):] for c in g.get('class', []) if c.startswith('elementor-field-type-')]
        kind = kinds[0] if kinds else ''
        label = g.find('label')
        text = label.get_text(' ', strip=True) if label else ''
        control = g.find(['input', 'textarea'])
        key = {'email': 'email', 'tel': 'phone', 'textarea': 'message', 'acceptance': 'pdpa'}.get(kind)
        if kind == 'text':
            key = 'name' if 'ชื่อ' in text else 'company' if ('บริษัท' in text or 'องค์กร' in text) else 'position' if 'ตำแหน่ง' in text else None
            line = key is None and 'message' not in seen     # a one-line box for what the visitor wants
            key = 'message' if line else key
        if kind == 'html':
            words = g.get_text(' ', strip=True)
            if words and 'reCAPTCHA' not in words:
                holder = g.find('div') or g
                note = re.sub(r'<(?!/?a\b)[^>]+>', '', holder.decode_contents()).strip()
            continue
        if not key or key in seen:
            if kind not in ('submit', 'recaptcha_v3', 'recaptcha', 'hidden', ''):
                conv.todo.append('form field left out: %s %s' % (kind, text[:40]))
            continue
        seen.add(key)
        width = next((int(c.rsplit('-', 1)[1]) for c in g.get('class', []) if re.fullmatch(r'elementor-col-\d+', c)), 100)
        f = {'k': key, 'l': text, 'w': width}
        if key == 'pdpa':
            f['l'] = re.sub(r'<(?!/?a\b)[^>]+>', '', label.decode_contents()).strip() if label else ''
        if 'elementor-field-required' in g.get('class', []) or key == 'pdpa':
            f['r'] = True
        if control is not None and control.get('placeholder'):
            f['p'] = control['placeholder']
        if key == 'message' and kind == 'text':
            f['t'] = 'text'
        if key == 'message' and control is not None and control.get('rows'):
            f['rows'] = int(control['rows'])
        fields.append(f)
    a = {}
    button = el.select_one('button[type=submit]')
    if {'name', 'phone', 'email'} <= seen:
        a['fields'] = fields
        if button is not None and button.get_text(strip=True):
            a['submitLabel'] = button.get_text(' ', strip=True)
        if note:
            a['note'] = note
    return [['core/group', {'className': conv.classes(el), 'layout': {'type': 'default'}}, [['hri/lead-form', a, []]]]]


def counter(conv, el):
    """Number that counts up: prefix, number and suffix stay one editable line."""
    body = conv.body(el)
    num = body.find(class_='elementor-counter-number-wrapper')
    title = body.find(class_='elementor-counter-title')
    inner = []
    if num is not None:
        html = ''.join(f'<span class="{conv.classes(s)}">{D.esc(s.get_text())}</span>' for s in num.find_all('span', recursive=False) if s.get_text())
        inner.append(['core/paragraph', {'className': conv.classes(num, extra=('js-count',)), 'content': html}, []])
    if title is not None:
        t = conv.text_block(title, conv.classes(title), tag='p')
        inner = t + inner if num is not None and title.sourceline is not None and num.sourceline is not None and (title.sourceline, title.sourcepos) < (num.sourceline, num.sourcepos) else inner + t
    return [['core/group', {'className': conv.classes(el, body.find(class_='elementor-counter')), 'layout': {'type': 'default'}}, inner]]


def filter_names(conv, el):
    """Elementor's filter chips are hidden on the live page and only name the course topics: keep them as a list of names."""
    out = []
    for chip in el.select('.e-filter-item'):
        slug = chip.get('data-filter', '')
        if slug and slug != '__all':
            out.append(['core/paragraph', {'className': f'e-filter-item d-filter d-filter--{slug}', 'content': D.esc(chip.get_text(strip=True))}, []])
    return [['core/group', {'className': conv.classes(el, extra=('fchips',)), 'layout': {'type': 'default'}}, out]]


def loop_grid(conv, el):
    """Course cards: one group per course, carrying its topic classes for the filter (assets/js/site.js)."""
    cards = []
    for item in el.select('.e-loop-item'):
        for extra in item.select('.fx-kw'):
            extra.decompose()
        topics = [c for c in item.get('class', []) if re.match(r'(topic_[a-z]+|course_category)-', c)]
        cards.append(['core/group', {'className': ' '.join(['e-loop-item'] + topics), 'layout': {'type': 'default'}}, conv.children(item)])
    holder = el.select_one('.elementor-loop-container')
    return [['core/group', {'className': conv.classes(el), 'layout': {'type': 'default'}},
             [['core/group', {'className': conv.classes(holder, extra=('el-loop-container', 'el-grid')), 'layout': {'type': 'default'}}, cards]]]]


def search_field(conv, el):
    """A search box cannot be a block: a line of text holds its hint, the page script turns it into the field."""
    field = el.find('input')
    icon = el.find('svg')
    hint = (field.get('placeholder') or field.get('aria-label') or '') if field else ''
    line = (conv.icon(icon) if icon else '') + D.esc(hint)
    return [['core/paragraph', {'className': conv.classes(el, extra=('fx-s', 'hri-search')), 'content': line}, []]]


def filter_list(conv, el):
    """The topic buttons are drawn by the page script from the course cards: the list starts empty."""
    return [['core/group', {'className': conv.classes(el, extra=('fx-list',)), 'layout': {'type': 'default'}}, []]]


HOOKS = {'.fx-list': filter_list, 'taxonomy-filter': filter_names, 'loop-grid': loop_grid, '.fx-s': search_field, 'slides': slides, 'posts': posts, 'counter': counter, 'form': form, '.bq-bar': blog_bar}
PAGE_HOOKS = {}

# Pages whose live header is not sticky (a page rule there: body:has(#o2) .elementor-location-header{position:relative}).
# Measured with scripts/parity/stk.py; the page's own menu sticks to the top of the window instead.
HEADER_STATIC = {'public-training__oxygen-leadership', 'public-training__ahead', 'public-training__negotiation-mastery',
                 'public-training__the-next-director'}

import dom as D  # noqa: E402


# ---- Public Training -------------------------------------------------------------------------------------
import json  # noqa: E402
import os  # noqa: E402

RUNS_FILE = os.path.join(os.path.dirname(__file__), 'data', 'public-runs.json')


# Courses that have no page on this site: their dates are kept in the schedule block of Public Training.
EXTRA_LINKS = {
    'Driving Growth with AI × Skooldio': 'https://at.skooldio.com/4AN1VwP',
    'TEN X': 'https://tenx.utcc.ac.th/',
    'Winning Negotiation 7 Weeks': 'https://page.line.me/hrideone',
    'KEI Japan 100-Year Company': 'https://page.line.me/hrideone',
}


def schedule(conv, el):
    """The year chart was drawn by a script from a hidden list: now a block that reads the course pages."""
    runs = json.load(open(RUNS_FILE))
    extra = [{'title': key[1:], 'link': EXTRA_LINKS.get(key[1:], ''), 'runs': value} for key, value in runs.items() if key.startswith('@')]
    return [['hri/public-schedule', {'extra': extra}, []]]


def nothing(conv, el):
    return []


PAGE_HOOKS['public-training'] = {'.gwrap': schedule, '.gkey': nothing, '.ptdata': nothing}


def finish(conv, name, tree, soup):
    """Last changes to a page's blocks."""
    slug = name.split('__')[-1]
    runs = json.load(open(RUNS_FILE)).get(slug) if name.startswith('public-training__') else None
    if runs:
        # The class dates of this course, edited here; the page shows nothing of it (dataOnly),
        # the Public Training page lists them.
        tree = tree + [['hri/course-runs', {'runs': runs, 'dataOnly': True}, []]]
    if name in ASK:
        tree = tree + [ask_dialog(TITLES.get(name, ''))]
    return tree

# Page names, where the live <title> is a long line written for search engines (it stays as the SEO title).
TITLES = {
    'public-training__lean-transformation-in-7-weeks': 'Lean Transformation in 7 Weeks',
    'public-training__negotiation-mastery': 'Negotiation Mastery',
    'public-training__oxygen-leadership': 'Oxygen Leadership',
    'public-training__the-round-table': 'The Round Table',
    'public-training__the-next-director': 'The Next Director',
    'public-training__ahead': 'AHEAD: Cambridge',
}


# ---- Pages that drew themselves with a script of their own (Lean, The Round Table) -----------------------
import copy  # noqa: E402
import re  # noqa: E402

# Pages that get the site's enquiry form in a dialog (their own form was part of the page script).
ASK = {'public-training__lean-transformation-in-7-weeks', 'public-training__the-round-table'}


def lean(soup, root):
    script = next((s.string for s in soup.find_all('script') if s.string and 'const D=[' in s.string), '')
    m = re.search(r'const D=(\[.*?\]);\s*const cur', script, re.S)
    data = json.loads(m.group(1)) if m else []
    names = {'h18': 'cprev', 'h19': 'cnext', 'h20': 'gprev', 'h21': 'gnext', 'h22': 'less', 'h23': 'more'}
    for el in root.select('[data-dc-click]'):
        key = el['data-dc-click']
        del el['data-dc-click']
        number = int(key[1:])
        if number <= 4:
            el['data-lean'] = 'tab'
        elif number == 5:
            el.decompose()                       # "pause": the step animation is not carried over
        elif key in names:
            el['data-lean'] = names[key]
        elif number >= 24:
            el['class'] = el.get('class', []) + ['hri-ask']
    # Sliders: the live script repeated the slides three times; the page script does that again.
    for sel, keep in (('.gtrack', 10), ('.ctrack', 4)):
        track = root.select_one(sel)
        if track is None:
            continue
        slides = [c for c in track.find_all(['figure', 'a']) if c.find_parent(['figure', 'a']) is None]
        for extra in slides[keep:]:
            extra.decompose()
        if sel == '.ctrack':
            for a in slides[:keep]:
                img = a.find('img')
                label = re.sub(r'^(เลื่อนไป|เล่น)คลิปจาก\s*', '', a.get('aria-label', ''))
                if img is not None and label:
                    img['alt'] = label           # the name shown under the slider is read from here
    # The name of the clip in the middle sits between the two arrow buttons.
    prev = root.select_one('[data-lean="cprev"]')
    if prev is not None and prev.find_next_sibling('div') is not None:
        first = prev.find_next_sibling('div').find('div')
        if first is not None:
            first['class'] = first.get('class', []) + ['lean-cname']
    # Seat counter.
    less = root.select_one('[data-lean="less"]')
    if less is not None:
        count = less.find_next_sibling('b')
        if count is not None:
            count['class'] = count.get('class', []) + ['lean-seats']
            count.name = 'div'                   # buttons cannot sit inside a line of text in block markup
        if less.parent.name == 'span':
            less.parent.name = 'div'
        card = less.find_parent(class_='rv')
        if card is not None:
            total = card.find('span', attrs={'aria-live': True})
            if total is not None:
                total['class'] = total.get('class', []) + ['lean-total']
            avg = next((b for b in card.find_all('b') if 'เฉลี่ย' in b.get_text()), None)
            if avg is not None:
                avg['class'] = avg.get('class', []) + ['lean-avg']
    # Industry tabs: one panel per industry, with the steps that stay after the cut.
    two = root.select_one('#pain .two')
    if two is None or len(data) < 2:
        return
    for row in two.select('div.prow'):
        spans = row.find_all('span', recursive=False)
        if spans and spans[-1].get_text(strip=True):
            row.decompose()                      # a step that is cut: not shown in the end state
    two['class'] = two.get('class', []) + ['lean-pn']
    last = two
    for item in data[1:]:
        panel = copy.copy(two)
        panel['class'] = two.get('class', []) + ['hri-off']
        for el in panel.find_all(string=data[0]['p']):
            el.replace_with(item['p'])
        kept = [r[0] for r in item['r'] if not r[1]]
        for row, title in zip(panel.select('div.prow'), kept):
            spans = row.find_all('span', recursive=False)
            spans[2].string = title
        for p, text in zip(panel.select('.wst p'), item['w']):
            p.string = text
        last.insert_after(panel)
        last = panel


def round_table(soup, root):
    pop = root.select_one('[data-rt="pop"]')
    if pop is not None:
        pop.decompose()                          # the enquiry dialog: the site's own form takes its place
    track = root.select_one('[data-rt="track"]')
    if track is not None:
        for fig in track.find_all('figure', recursive=False):
            if fig.get('aria-hidden') == 'true':
                fig.decompose()                  # copies made by the live script
    for el in root.select('[data-rt="open"]'):
        el['class'] = el.get('class', []) + ['hri-ask']
        del el['data-rt']


def prepare(name, soup, root):
    """Changes to the live DOM before it is converted."""
    if name == 'public-training__lean-transformation-in-7-weeks':
        lean(soup, root)
    if name == 'public-training__the-round-table':
        round_table(soup, root)
    if name == 'public-training':
        for el in root.select('.ptc-data'):
            el.decompose()                       # hidden helper values of the old course list
    if name == 'public-training__negotiation-mastery':
        # An empty leftover form, and the hidden holder of the Early Bird end date (that offer has ended;
        # the page script hides the Early Bird strip when the date is past or missing).
        for el in root.select('#nmForm, .nmcdw'):
            el.decompose()


def ask_dialog(title):
    return ['core/group', {'className': 'hri-dlg', 'anchor': 'hri-ask', 'templateLock': 'contentOnly', 'layout': {'type': 'default'}}, [
        ['core/group', {'className': 'hri-dlg__box', 'layout': {'type': 'default'}}, [
            ['core/paragraph', {'className': 'hri-dlg__x hri-b', 'content': 'ปิด'}, []],
            ['core/heading', {'level': 2, 'content': 'ขอข้อมูลหลักสูตร'}, []],
            ['core/paragraph', {'content': f'{title} · กรอกข้อมูลไว้ ทีมงานจะติดต่อกลับโดยเร็ว'}, []],
            ['hri/lead-form', {'interest': 'public', 'compact': True}, []],
        ]],
    ]]
