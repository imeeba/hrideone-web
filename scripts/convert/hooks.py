"""Site-specific handling for parts of hrideone.com that are not plain text, pictures and boxes."""
import re

# Classes that only appear after the page's script or a server-rendered block has run.
RUNTIME_CLASSES = '''swiper-pagination swiper-pagination-bullet swiper-pagination-bullet-active lbl swiper-slide-active hold
el-swiper-button el-swiper-button-prev el-swiper-button-next hri-hero-pause all opened show stuck scrolled drag
el-posts-container el-posts el-posts--skin-cards el-grid el-has-item-ratio el-post el-grid-item el-post__card
el-post__thumbnail__link el-post__thumbnail el-post__badge el-post__text el-post__title el-post__read-more
el-accordion-title el-tab-content hri-w hri-bx t-button t-label hri-e hri-i hri-l hri-b hri-bw hri-f fx-hide fx-o fx-g fx-gt bx fx-tag hri-search e-loop-item e-filter-item fchips hri-x in is-linked is-on is-open hri-faq el-pagination page-numbers current prev next dots
el-post__meta-data bq-date el-post-date bq-bar bq-ch bq-f hri-btn on'''.split()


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


def form(conv, el):
    """Elementor forms become the site's own enquiry form (leads are saved in wp-admin and e-mailed)."""
    return [['core/group', {'className': conv.classes(el), 'layout': {'type': 'default'}}, [['hri/lead-form', {}, []]]]]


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

import dom as D  # noqa: E402
