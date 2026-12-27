"""Rendered live DOM → a tree of WordPress blocks ([name, attributes, inner blocks]).

Visible elements keep their class names and nesting, so the ported CSS (css.py) applies. Text becomes
paragraphs and headings that are edited on the page; containers become Group blocks.
"""
import hashlib
import os
import re
from bs4 import NavigableString, Tag, Comment

KEEP_IDS = bool(os.environ.get('HRI_KEEP_IDS'))   # debugging: every Elementor id stays as a class, for scripts that compare positions
C_RETAG = set('svg span a nav li ul ol button label strong em small b i time dl dt dd p div figure figcaption h1 h2 h3 h4 h5 h6'.split())

INLINE = {'a', 'strong', 'b', 'em', 'i', 'br', 'span', 'small', 'sup', 'sub', 'mark', 'u', 's', 'code', 'abbr', 'time', 'wbr', 'del', 'ins', 'cite', 'q', 'bdi'}
SKIP = {'script', 'style', 'link', 'noscript', 'template', 'meta', 'title', 'head'}
GROUP_TAGS = {'div', 'section', 'article', 'header', 'footer', 'aside', 'main', 'nav'}
# Classes no stylesheet mentions but the page script looks for.
JS_CLASSES = {'crs-o', 'rn', 'sg', 'dr', 'fx-list', 'fx-n', 'fx-empty', 'fx-clr', 'fx-d', 'cgridw', 'lean-pn', 'lean-seats', 'lean-total', 'lean-avg', 'lean-cname', 'hri-ask', 'hri-off'}
SKIP_DATA = {'data-done', 'data-hlg', 'data-custom-edit-handle', 'data-dc-click', 'data-id', 'data-element_type', 'data-e-type', 'data-widget_type', 'data-settings', 'data-hf', 'data-elementor-type',
             'data-elementor-id', 'data-elementor-post-type', 'data-elementor-lightbox', 'data-e-action-hash'}
STATE = {'in', 'bm-on', 'e-lazyloaded', 'elementor-invisible', 'animated'}
# What the site script reveals on scroll by adding "in" (site.js): the class is a state there, never a name.
REVEALED = ({'data-r', 'data-clip', 'data-line'}, {'tagband', 'wave', 'phase', 'bulbmap'})
THAI = re.compile(r'[\u0E00-\u0E7F]')
# Line icons that the live scripts draw in place of typed glyphs: first path → the glyph to keep as text.
ICONS = {'M5 12h14': '→', 'M19 12H5': '←', 'M12 5v14': '↓', 'M20 6 9 17l-5-5': '✓', 'm9 18 6-6-6-6': '›', 'M7 7h10v10': '↗', 'M12 19V5': '↑'}


SVG_NAMES = '''viewBox preserveAspectRatio clipPath linearGradient radialGradient gradientUnits gradientTransform patternUnits
patternTransform patternContentUnits stdDeviation textPath startOffset markerWidth markerHeight markerUnits refX refY textLength
lengthAdjust clipPathUnits maskUnits maskContentUnits foreignObject feGaussianBlur feOffset feMerge feMergeNode feBlend feColorMatrix
feComposite feFlood feDropShadow feTurbulence feDisplacementMap feMorphology spreadMethod pathLength attributeName repeatCount
animateTransform animateMotion keyTimes keySplines calcMode baseFrequency numOctaves xChannelSelector yChannelSelector
tableValues filterUnits primitiveUnits glyphRef surfaceScale specularConstant specularExponent limitingConeAngle'''.split()
SVG_CASE = {n.lower(): n for n in SVG_NAMES}


def ws(text):
    return re.sub(r'\s+', ' ', text)


def esc(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Converter:
    def __init__(self, refs, hooks=None, base='https://hrideone.com'):
        self.refs = refs            # class names the CSS mentions
        self.hooks = hooks or {}    # widget name or CSS selector → function(conv, el) → blocks
        self.tags = set()           # element names the CSS selects by (css.tag_names)
        self.link_classes = set()   # classes of lone links, wrapped in a paragraph
        self.button_classes = set() # classes of button widgets, wrapped in a button row
        self.button_link_classes = set()   # classes that sat on the link of a button widget (now on the button block's wrapper)
        self.wrap_ids = set()       # widgets that keep their inner wrapper (build.wrapped_widgets)
        self.icons = {}
        self.images = {}
        self.inline_css = {}
        self.summary_css = {}
        self.labels = {}
        self.todo = []
        self.base = base

    # ---- names ---------------------------------------------------------------------------------------------
    @staticmethod
    def cname(c):
        m = re.fullmatch(r'elementor-element-(\w+)', c)
        if m:
            return 'e-' + m.group(1)
        m = re.fullmatch(r'elementor-repeater-item-(\w+)', c)
        if m:
            return 'ri-' + m.group(1)
        return c.replace('elementor-', 'el-') if c.startswith('elementor-') else c

    def state_in(self, el):
        """Is the class "in" on this element a reveal state (some rule reads ".other.in"), not a name?"""
        if REVEALED[0] & set(el.attrs) or REVEALED[1] & set(el.get('class', [])):
            return True
        others = [c for c in el.get('class', []) if c != 'in' and not re.match(r'(elementor-|e-con|e-flex|e-grid|e-child|e-parent)', c)]
        if not others:
            return False
        css = getattr(self, 'raw_css', '')
        return any(re.search(r'\.' + re.escape(c) + r'\.in(?![\w-])|\.in\.' + re.escape(c) + r'(?![\w-])', css) for c in others)

    def classes(self, *els, extra=()):
        out = []
        for el in els:
            if el is None:
                continue
            for c in el.get('class', []):
                c = self.cname(c)
                if c in getattr(self, 'states', ()) or (c in STATE and not (c == 'in' and not self.state_in(el))):
                    continue                      # a state the script sets; "in" can also be a name (inner wrapper)
                if (c in self.refs or c in JS_CLASSES or c.startswith('is-') or (KEEP_IDS and re.match(r'e-[0-9a-f]{6,8}$', c))) and c not in out:
                    out.append(c)
            if el.has_attr('hidden') and 'hri-off' not in out:
                out.append('hri-off')             # hidden until a script shows it (v2.css)
            for k, v in el.attrs.items():
                # Custom data attributes are what the page's scripts and styles hook on: kept as classes
                # (d-name, d-name--value), and the site script puts the attributes back.
                if not k.startswith('data-') or k in SKIP_DATA or k.startswith(('data-elementor', 'data-swiper', 'data-e-')):
                    continue
                name = k[5:]
                if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
                    continue
                cands = ['d-' + name]
                if isinstance(v, str) and re.fullmatch(r'[\w.:-]{1,40}', v):   # "lead:1", "cd.d": state names of page scripts
                    cands.append('d-' + name + '--' + v)
                for c in cands:
                    if c not in out:
                        out.append(c)
            style = el.get('style')
            if style and el.name == 'table':
                # A table's height is its least height; on the figure of a table block it would cut the rows off.
                style = re.sub(r'(?<![-\w])height\s*:', 'min-height:', style)
            if style and el.name != 'svg':
                style = '; '.join(d.strip() for d in style.split(';') if d.strip() and not re.match(r'\s*(opacity|transform|transition|visibility)\s*:', d))
                if style:
                    c = 's-' + hashlib.md5(style.encode()).hexdigest()[:6]
                    self.inline_css[c] = style
                    out.append(c)
        for el in els:
            if el is None or not el.get('aria-label') or el.name not in ('button', 'a', 'div', 'span', 'summary', 'li', 'p'):
                continue
            # Block markup has no place for the name a screen reader says: a class carries it, the page script sets it.
            key = 'al-' + hashlib.md5(el['aria-label'].encode()).hexdigest()[:6]
            self.labels[key] = el['aria-label']
            out.append(key)
        for c in extra:
            if c and c not in out:
                out.append(c)
        return ' '.join(out)

    def renamed(self, old, new):
        """Marker classes for an element whose name changes from `old` to `new` (see css.retag)."""
        if old == new:
            return ()
        out = []
        if old in self.tags and old in C_RETAG:
            out.append('t-' + old)
        if new in ('p', 'div', 'figure') and new in self.tags:
            out.append('hri-x')
        return tuple(out)

    def attrs(self, cls='', el=None, **more):
        a = {}
        if cls:
            a['className'] = cls
        if el is not None and el.get('id') and not re.match(r'^(gallery-|elementor-)', el['id']):
            a['anchor'] = el['id']
        a.update({k: v for k, v in more.items() if v not in (None, '')})
        return a

    def image_id(self, url):
        url = self.absolute(url)
        for k, v in self.images.items():
            if v['url'] == url:
                return int(k)
        k = 990001 + len(self.images)
        self.images[str(k)] = {'url': url}
        return k

    def absolute(self, url):
        if url.startswith('//'):
            return 'https:' + url
        if url.startswith('/'):
            return self.base + url
        return url

    # ---- inline text ---------------------------------------------------------------------------------------
    def icon(self, svg):
        """A small drawing inside a line of text: a span that shows it as a mask in the text colour (build.py writes the CSS)."""
        inner = ''.join(str(c) for c in svg.children if isinstance(c, Tag))
        inner = re.sub(r'\s(?:data-hf|class)="[^"]*"', '', inner)
        inner = re.sub(r'></(?:path|circle|rect|line|polyline|polygon|ellipse)>', '/>', inner)
        if not inner:
            return ''
        style = svg.get('style') or ''
        width = re.search(r'--hs:\s*([\d.]+)', style)
        line = 'hri-ln' in svg.get('class', []) or 'hri-i' in svg.get('class', []) or svg.get('fill') == 'none' or svg.get('stroke') or 'stroke-linecap' in inner
        paint = (f"fill='none' stroke='black' stroke-width='{(width.group(1) if width else '') or svg.get('stroke-width') or '1.5'}' stroke-linecap='round' stroke-linejoin='round'"
                 if line else "fill='black'")
        box = svg.get('viewbox') or svg.get('viewBox') or '0 0 24 24'
        # The live icon set draws its own icons (class hri-i) with a 1.5px line at any size.
        if 'hri-i' in svg.get('class', []) and not width:
            paint = "fill='none' stroke='black' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'"
            inner = "<style>*{vector-effect:non-scaling-stroke}</style>" + inner
        data = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{box}' {paint}>{inner}</svg>".replace('"', "'")
        size = ''
        if svg.get('width') and svg.get('height') and re.fullmatch(r'[\d.]+', svg['width'] + svg['height']):
            size = f"width:{svg['width']}px;height:{svg['height']}px;"
        # The live icon script sizes line icons with custom properties on the element (--hw, --hs): keep them.
        size += ''.join(f'{k}:{v.strip()};' for k, v in re.findall(r'(--[\w-]+)\s*:\s*([^;]+)', style))
        key = hashlib.md5((data + size).encode()).hexdigest()[:6]
        self.icons[key] = (data, size)
        path = svg.find('path')
        d = (path.get('d') or '').strip() if path else ''
        glyph = next((g for start, g in ICONS.items() if d.startswith(start)), '•')
        cls = ' '.join(dict.fromkeys(['hri-i', 'hri-i--' + key] + (['hri-li'] if 'hri-i' in svg.get('class', []) and 'hri-li' in self.refs else []) + [c for c in self.classes(svg).split() if c != 'hri-i'] + (['t-svg'] if 'svg' in self.tags else [])))
        return f'<span class="{cls}" aria-hidden="true">{glyph}</span>'

    def inline(self, el):
        out = ''
        for c in el.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                out += esc(ws(str(c)))
                continue
            if c.name == 'svg':
                out += self.icon(c)
                continue
            if c.name in SKIP or c.name == 'img':
                continue
            if c.name == 'br':
                out += '<br>'
                continue
            inner = self.inline(c)
            if c.name not in INLINE:
                out += inner
                continue
            if c.name == 'i' and not inner.strip() and not ('i' in self.tags and not re.search(r'\b(fa[bsrl]?|eicon)\b', self.classes(c))):
                continue
            if c.name in ('span', 'i') and not inner.strip() and not c.find(True) and (c.name in self.tags or self.classes(c)):
                # A drawn line or dot: the editor drops empty elements, so it holds a no-break space.
                marks = ' '.join(['hri-e'] + self.classes(c).split())
                out += f'<{c.name} class="{marks}" aria-hidden="true">\u00a0</{c.name}>'
                continue
            a = ''
            if c.name == 'a':
                href = c.get('href', '')
                a += f' href="{esc(self.link(href))}"'
                if c.get('target') == '_blank':
                    a += ' target="_blank" rel="noreferrer noopener"'
            cls = self.classes(c)
            if cls:
                a += f' class="{cls}"'
            if c.name == 'span' and not a and not c.get('id') and 'span' not in self.tags:
                out += inner
                continue
            if c.get('id'):
                a += f' id="{esc(c["id"])}"'
            out += f'<{c.name}{a}>{inner}</{c.name}>'
        return out

    def link(self, href):
        """Site links become relative, so they follow the site the page is on."""
        return re.sub(r'^https?://(www\.)?hrideone\.com(?=/|$)', '', href) or '/'

    def is_inline(self, el):
        for d in el.descendants:
            if isinstance(d, Tag) and d.name not in INLINE and d.name != 'svg' and not d.find_parent('svg'):
                return False
        return True

    # ---- blocks --------------------------------------------------------------------------------------------
    def text_block(self, el, cls, tag=None, src=None):
        html = self.inline(src if src is not None else el).strip()
        tag = tag or el.name
        cls = ' '.join(dict.fromkeys(cls.split() + list(self.renamed((src if src is not None else el).name, tag))))
        source = (src if src is not None else el).name
        if not html and not (getattr(self, 'scripted', False) and re.match(r'(p|h[1-6])$', source) and not cls):
            # Empty: a drawn box when it has a class; nothing otherwise. On a page with its own script an
            # empty heading or paragraph stays (below): the script writes into it.
            return [['core/group', self.attrs(cls, el, layout={'type': 'default'}), []]] if cls else []
        if re.match(r'h[1-6]$', tag):
            return [['core/heading', self.attrs(cls, el, content=html, level=int(tag[1])), []]]
        return [['core/paragraph', self.attrs(cls, el, content=html), []]]

    def image(self, img, cls='', el=None, href=None):
        url = img.get('data-src') or img.get('src') or ''
        if not url or url.startswith('data:'):
            return []
        url = self.absolute(url)
        if not cls.strip() and (el is None or el.name == 'img'):
            cls = 'hri-f'                 # a bare picture: its figure is no box of its own (v2.css)
        cls = ' '.join(dict.fromkeys(cls.split() + list(self.renamed(el.name if el is not None and el.name != 'img' else 'img', 'figure'))))
        a = self.attrs(cls, el, url=url, alt=img.get('alt', ''), id=self.image_id(url), sizeSlug='full', linkDestination='custom' if href else 'none')
        if 'alt' not in a:
            a['alt'] = ''
        if href:
            a['href'] = self.link(href)
        return [['core/image', a, []]]

    def group(self, el, cls, inner, tag=None):
        tag = tag or (el.name if el is not None and el.name in GROUP_TAGS else 'div')
        if el is not None:
            cls = ' '.join(dict.fromkeys(cls.split() + list(self.renamed(el.name, tag))))
        return [['core/group', self.attrs(cls, el, tagName=None if tag == 'div' else tag, layout={'type': 'default'}), inner]]

    def svg(self, el, cls=''):
        code = str(el)
        code = re.sub(r'\sdata-hf="[^"]*"', '', code)
        code = re.sub(r'(?<=[\s</])(' + '|'.join(SVG_CASE) + r')(?=[\s=>/])', lambda m: SVG_CASE[m.group(1)], code)
        code = re.sub(r'(<svg\b[^>]*?\sclass="[^"]*?)\s+in(?=[\s"])', r'\1', code)
        a = self.attrs(cls, None, code=code)
        if el.get('aria-label'):
            a['label'] = el['aria-label']
        return [['hri/svg', a, []]]

    def children(self, el):
        out, run = [], []

        def flush():
            if run:
                holder = Tag(name='p')
                for r in run:
                    holder.append(r.__copy__() if isinstance(r, Tag) else NavigableString(str(r)))
                html = self.inline(holder).strip()
                if html:
                    # Loose text and inline elements between blocks: a paragraph that is no box of its own (v2.css).
                    out.append(['core/paragraph', {'content': html, 'className': 'hri-w hri-x'}, []])
                run.clear()

        for c in list(el.children):
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                if str(c).strip():
                    run.append(c)
                continue
            if c.name in SKIP:
                continue
            if c.name in INLINE and c.name != 'a' and self.is_inline(c) and run:
                run.append(c)
                continue
            flush()
            out += self.node(c)
        flush()
        return out

    def node(self, el):
        name = el.name
        if name in SKIP:
            return []
        for key, fn in self.hooks.items():
            if key.startswith(('.', '#')) and self.matches(el, key):
                res = fn(self, el)
                if res is not None:
                    return res
        widget = el.get('data-widget_type')
        if widget:
            return self.widget(el, widget.split('.')[0])
        if '-' in name:
            return self.children(el)          # a script's own element (no box): what it holds
        if name == 'svg':
            return self.svg(el)
        cls = self.classes(el)
        if re.match(r'h[1-6]$', name):
            if self.is_inline(el):
                return self.text_block(el, cls)
            return self.group(el, cls, self.children(el))
        if name == 'p':
            img = el.find('img')
            if img and not el.get_text(strip=True):
                a = img.find_parent('a')
                return self.image(img, cls, el, a.get('href') if a else None)
            if self.is_inline(el):
                return self.text_block(el, cls)
            return self.group(el, cls, self.children(el))
        if name == 'img':
            return self.image(el, cls, el)
        if name == 'picture':
            img = el.find('img')
            return self.image(img, cls, el) if img else []
        if name == 'figure':
            imgs = el.find_all('img')
            if len(imgs) == 1 and not el.get_text(strip=True):
                a = imgs[0].find_parent('a')
                return self.image(imgs[0], cls, el, a.get('href') if a else None)
            return self.group(el, cls, self.children(el))
        if name == 'a':
            return self.anchor(el, cls)
        if name in ('ul', 'ol'):
            items = el.find_all('li', recursive=False)
            if items and all(self.is_inline(li) for li in items):
                inner = [['core/list-item', self.attrs(self.classes(li), None, content=self.inline(li).strip()), []] for li in items]
                return [['core/list', self.attrs(cls, el, ordered=True if name == 'ol' else None), inner]]
            return self.group(el, cls, [b for li in items for b in self.group(li, self.classes(li), self.children(li))])
        if name == 'details':
            summary = el.find('summary')
            inner = []
            for c in el.children:
                if isinstance(c, Tag) and c.name != 'summary':
                    inner += self.node(c)
            if summary is not None and summary.get('style'):
                # The details block has no place for a style on its summary line: a class on the block carries it.
                style = '; '.join(d.strip() for d in summary['style'].split(';') if d.strip())
                key = 'sm-' + hashlib.md5(style.encode()).hexdigest()[:6]
                self.summary_css[key] = style
                cls = (cls + ' ' + key).strip()
            return [['core/details', self.attrs(cls, el, summary=self.inline(summary).strip() if summary else '', showContent=True if el.has_attr('open') else None), inner]]
        if name == 'blockquote':
            inner = self.children(el)
            return [['core/quote', self.attrs(cls, el), inner]] if inner else []
        if name == 'br':
            return []
        if name == 'hr':
            return [['core/separator', self.attrs(cls, el), []]]
        if name == 'button' and not self.is_inline(el):
            # A button that holds paragraphs: a group the page script makes clickable (site.js).
            return self.group(el, ' '.join(dict.fromkeys(cls.split() + ['hri-bx', 't-button'])), self.children(el))
        if name == 'button':
            return self.text_block(el, self.classes(el, extra=('hri-b',) + (('hri-b--off',) if el.has_attr('disabled') else ())), tag='p')
        if name == 'iframe':
            src = el.get('src') or el.get('data-src') or ''
            if re.match(r'https://(www\.google\.com/maps/embed|www\.youtube(-nocookie)?\.com/embed/|player\.vimeo\.com/video/)', src):
                height = el.get('height', '')
                return [['hri/embed', self.attrs(cls, None, src=src, title=el.get('title', ''), height=int(height) if height.isdigit() else None), []]]
        if name == 'table':
            def rows(part):
                def cell(c):
                    parts = [x for x in c.find_all(['p', 'div', 'li', 'h2', 'h3', 'h4', 'h5'], recursive=True) if not x.find(['p', 'div', 'li'])]
                    if parts:
                        # Paragraphs of a cell stay apart: each is a line box that follows the page's paragraph rules.
                        mark = ' '.join(('hri-p',) + (('t-p',) if 'p' in self.tags else ()))
                        return ''.join(f'<span class="{mark}">{t}</span>' if x.name == 'p' else t + '<br>'
                                       for x, t in ((x, self.inline(x).strip()) for x in parts) if t)
                    return self.inline(c).strip()

                def side(c):
                    m = re.search(r'text-align:\s*(left|center|right)', c.get('style') or '')
                    return {'align': m.group(1)} if m else {}
                return [{'cells': [dict({'content': cell(c), 'tag': c.name}, **side(c)) for c in tr.find_all(['td', 'th'], recursive=False)]}
                        for tr in part.find_all('tr') if tr.find_parent('table') is el]
            head = el.find('thead')
            body_rows = [r for r in rows(el) if r['cells']]
            head_rows = rows(head) if head else []
            body_rows = body_rows[len(head_rows):] if head else body_rows
            return [['core/table', self.attrs(cls, None, hasFixedLayout=False, head=head_rows or None, body=body_rows), []]]
        if name == 'label' and not el.find(['input', 'select', 'textarea']):
            # A clickable line the page script handles: a paragraph that keeps the name as a class.
            return self.text_block(el, ' '.join(dict.fromkeys(cls.split() + ['t-label'])), tag='p')
        if name in ('iframe', 'form', 'video', 'audio', 'canvas', 'input', 'select', 'textarea', 'label', 'object', 'embed'):
            self.todo.append(f'{name}: {str(el)[:160]}')
            return []
        if name in INLINE or self.is_inline(el):
            words = ''.join(t for t in el.find_all(string=True) if not isinstance(t, Comment) and not t.find_parent('svg')).strip()
            if words or el.find('svg') is None:
                if words or (el.find(['i', 'span']) and self.inline(el).strip()):
                    return self.text_block(el, cls, tag='p')      # words, or drawn lines the page script moves
                return self.group(el, cls, []) if (cls or el.get('id')) else []
            # Only drawings inside.
            svgs = el.find_all('svg')
            if len(svgs) == 1 and name in INLINE:
                # Keep the holder when the page styles it (a badge with its own size around a smaller drawing):
                # its box must not land on the drawing itself.
                own = [c for c in el.get('class', []) if re.search(r'\.' + re.escape(c) + r'(?![\w-])', getattr(self, 'raw_css', ''))]
                if not own and not el.get('style'):
                    return self.svg(svgs[0], cls)
            if name not in INLINE and any(isinstance(c, Tag) and c.name != 'svg' and c.get('class') for c in el.children):
                return self.group(el, cls, self.children(el))       # holders inside may carry the look
            return self.group(el, cls, [b for s in svgs for b in self.svg(s)])
        inner = self.children(el)
        if not inner and not cls and not el.get('id'):
            return []
        return self.group(el, cls, inner)

    def matches(self, el, key):
        if key.startswith('#'):
            return el.get('id') == key[1:]
        return key[1:] in el.get('class', [])

    def anchor(self, el, cls):
        href = el.get('href', '')
        if self.is_inline(el):
            html = self.inline(el).strip()
            if not html:
                return self.group(el, cls, []) if cls else []
            target = ' target="_blank" rel="noreferrer noopener"' if el.get('target') == '_blank' else ''
            c = f' class="{cls}"' if cls else ''
            i = f' id="{esc(el["id"])}"' if el.get('id') else ''
            self.link_classes |= set(cls.split()) | {'a'}
            return [['core/paragraph', {'className': ' '.join(('hri-l',) + self.renamed('', 'p')), 'content': f'<a href="{esc(self.link(href))}"{c}{i}{target}>{html}</a>'}, []]]
        # A linked box: the link moves onto its title (or text, or picture) and CSS stretches it over the box.
        inner = self.children(el)
        self.put_link(inner, self.link(href), el.get('target') == '_blank')
        cls = ' '.join(dict.fromkeys(cls.split() + ['is-linked'] + list(self.renamed('a', 'div'))))
        return [['core/group', self.attrs(cls, el, layout={'type': 'default'}), inner]]

    def put_link(self, blocks, href, blank=False):
        flat = []

        def walk(bs):
            for b in bs:
                flat.append(b)
                walk(b[2])
        walk(blocks)
        target = ' target="_blank" rel="noreferrer noopener"' if blank else ''
        for want in ('core/heading', 'core/paragraph'):
            for b in flat:
                if b[0] == want and b[1].get('content') and '<a ' not in b[1]['content']:
                    b[1]['content'] = f'<a href="{esc(href)}"{target}>{b[1]["content"]}</a>'
                    return
        for b in flat:
            if b[0] == 'core/image':
                b[1]['href'] = href
                b[1]['linkDestination'] = 'custom'
                return
        blocks.append(['core/paragraph', {'className': 'hri-l', 'content': f'<a href="{esc(href)}"{target}><span class="screen-reader-text">เปิดลิงก์</span></a>'}, []])

    # ---- Elementor widgets ---------------------------------------------------------------------------------
    def body(self, el):
        return el.find(class_='elementor-widget-container', recursive=False) or el

    def widget(self, el, kind):
        if kind in self.hooks:
            res = self.hooks[kind](self, el)
            if res is not None:
                return res
        body = self.body(el)
        if el.get('data-id') in self.wrap_ids and body is not el:
            bare = self.bare(body, kind)
            if bare is not None:
                return self.group(el, self.classes(el), [['core/group', {'className': 'el-widget-container', 'layout': {'type': 'default'}}, bare]])
        if kind == 'heading':
            title = body.find(class_='elementor-heading-title')
            if title is None:
                return []
            if not self.is_inline(title):
                # The title holds its own headings and paragraphs (pages built from hand-written HTML).
                return self.group(el, self.classes(el, title), self.children(title))
            tag = title.name if re.match(r'h[1-6]$', title.name) else 'p'
            own = [c for c in self.classes(el).split() if not re.match(r'(el-element|el-widget|el-widget-heading|e-\w+|d-[\w-]+|s-\w+)$', c)]
            if own:
                # The page's design styles the widget and its title separately (".h2 .title"): keep both.
                return self.group(el, self.classes(el), self.text_block(title, self.classes(title), tag=tag))
            return self.text_block(el, self.classes(el, title), tag=tag, src=title)
        if kind == 'text-editor':
            inner = self.children(body)
            return self.group(el, self.classes(el), inner) if inner else []
        if kind in ('image', 'theme-post-featured-image'):
            img = body.find('img')
            if img is None:
                return []
            a = img.find_parent('a')
            return self.image(img, self.classes(el, extra=('el-image',) if 'el-image' in self.refs else ()), el, a.get('href') if a and a in body.descendants else None)
        if kind == 'button':
            a = body.find('a')
            if a is None:
                return []
            label = a.find(class_='elementor-button-text')
            text = self.inline(label or a).strip()
            mark = a.find(class_='elementor-button-icon')
            drawing = mark.find('svg') if mark is not None and label is not None else None
            if drawing is not None:
                # The widget's own icon sits before or after the label.
                before = list(a.descendants).index(mark) < list(a.descendants).index(label)
                text = (self.icon(drawing) + text) if before else (text + self.icon(drawing))
                self.button_icon = True
            b = self.attrs(self.classes(el, a), None, text=text, url=self.link(a['href']) if a.get('href') else None)   # no address: a button a script listens to
            if a.get('target') == '_blank':
                b.update(linkTarget='_blank', rel='noreferrer noopener')
            self.button_link_classes |= {c for c in self.classes(a).split() if not re.match(r'(el-button|el-size|el-animation|d-|is-)', c)}
            self.button_classes |= {c for c in self.classes(el).split() if not re.match(r'(el-element|el-widget|e-\w+|d-[\w-]+|s-\w+)$', c)}
            return [['core/buttons', {'className': ' '.join(('hri-bw',) + self.renamed('', 'div'))}, [['core/button', b, []]]]]
        if kind == 'html':
            inner = self.children(body)
            cls = self.classes(el)
            if not inner:
                return []
            return self.group(el, cls, inner)
        if kind == 'counter':
            title = body.find(class_='elementor-counter-title')
            num = body.find(class_='elementor-counter-number-wrapper')
            inner = []
            if num is not None:
                inner += [['core/paragraph', {'className': self.classes(num), 'content': self.inline(num).strip()}, []]]
            if title is not None:
                inner += self.text_block(title, self.classes(title), tag='p')
            first_title = title is not None and num is not None and list(body.descendants).index(title) < list(body.descendants).index(num)
            return self.group(el, self.classes(el), inner[::-1] if first_title else inner)
        if kind == 'image-gallery':
            return self.group(el, self.classes(el), self.gallery(body))
        if kind in ('template', 'icon-box', 'icon-list', 'post-info', 'shortcode'):
            return self.group(el, self.classes(el), self.children(body))
        if kind in ('accordion', 'toggle'):
            inner = []
            for item in body.select('.elementor-accordion-item, .elementor-toggle-item'):
                title = item.select_one('.elementor-accordion-title, .elementor-toggle-title') or item.select_one('.elementor-tab-title')
                bar = item.select_one('.elementor-tab-title')
                content = item.select_one('.elementor-tab-content')
                words = self.inline(title).strip() if title else ''
                if title is not None:
                    marks = ' '.join([f'el-{kind}-title'] + list(self.renamed('a', 'span')))
                    words = f'<span class="{marks}">{words}</span>'
                body_blocks = self.children(content) if content else []
                opened = {'showContent': True} if bar is not None and 'elementor-active' in bar.get('class', []) else {}
                inner.append(['core/details', {'summary': words, **opened}, [['core/group', {'className': 'el-tab-content', 'layout': {'type': 'default'}}, body_blocks]]])
            return self.group(el, self.classes(el, extra=('hri-faq',)), inner)
        self.todo.append(f'widget {kind}: {el.get("class")}')
        return []

    def gallery(self, body):
        gallery = body.find(class_='gallery') or body
        inner = []
        for fig in gallery.find_all(class_='gallery-item'):
            img = fig.find('img')
            if img is not None:
                inner += self.image(img, self.classes(fig), None)
        return self.group(None, self.classes(gallery), inner) if gallery is not body else inner

    def bare(self, body, kind):
        """What is inside a widget's wrapper, for a widget that keeps the wrapper."""
        if kind == 'heading':
            title = body.find(class_='elementor-heading-title')
            if title is None:
                return []
            if not self.is_inline(title):
                return self.group(title, self.classes(title), self.children(title))
            return self.text_block(title, self.classes(title), tag=title.name if re.match(r'h[1-6]$', title.name) else 'p')
        if kind in ('text-editor', 'html', 'template', 'icon-box', 'icon-list', 'post-info', 'shortcode'):
            return self.children(body)
        if kind == 'image':
            img = body.find('img')
            if img is None:
                return []
            a = img.find_parent('a')
            return self.image(img, 'el-image' if 'el-image' in self.refs else '', None, a.get('href') if a and a in body.descendants else None)
        if kind == 'image-gallery':
            return self.gallery(body)
        return None

    def page(self, root):
        return self.children(root)
