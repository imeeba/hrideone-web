"""Site-specific handling for parts of hrideone.com that are not plain text, pictures and boxes."""
import re

# Classes that only appear after the page's script or a server-rendered block has run.
RUNTIME_CLASSES = '''swiper-pagination swiper-pagination-bullet swiper-pagination-bullet-active lbl swiper-slide-active hold
el-swiper-button el-swiper-button-prev el-swiper-button-next hri-hero-pause all opened show stuck scrolled drag
el-posts-container el-posts el-posts--skin-cards el-grid el-has-item-ratio el-post el-grid-item el-post__card
el-post__thumbnail__link el-post__thumbnail el-post__badge el-post__text el-post__title el-post__read-more
hri-i hri-l hri-b hri-bw is-linked is-on is-open hri-faq el-pagination page-numbers current prev next dots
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


HOOKS = {'slides': slides, 'posts': posts, 'counter': counter, 'form': form, '.bq-bar': blog_bar}
PAGE_HOOKS = {}

import dom as D  # noqa: E402
