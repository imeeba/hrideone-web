"""Turns the live site's CSS (written for Elementor's markup) into CSS for the same content as blocks.

The converter (dom.py) keeps the live class names and the nesting of the visible elements, so most rules apply
as they are. This module only rewrites what differs:
  * a heading/button widget becomes ONE element, so "widget descendant title" also has to match "widget.title";
  * Elementor's inner wrappers (.elementor-widget-container, button wrappers) do not exist any more;
  * rules for the old header/footer, for scripts we do not ship, and for Elementor's editor are dropped;
  * everything is limited to pages that carry the body class `hri-v2`.
`purge()` then keeps only rules whose classes, ids and tags exist in the converted page.
"""
import re

DROP = re.compile(
    r'elementor-location-|data-elementor-type=|elementor-nav-menu|wpml|cookieadmin|elementor-editor|'
    r'e--ua-|elementor-screen-only|\.dialog-|elementor-lightbox|\.eicon|\.fa[srb]?\b|#wpadminbar|\.admin-bar|\.site-header|\.site-footer|'
    r'\.page-header|\.comments?-|\.elementor-social|\.e-n-|\.elementor-sticky|:-moz-|::-moz|@-moz|\.swiper-(?!slide|wrapper|pagination|button)|\.e-lazyloaded|\.e-no-lazyload'
)
KEEP_AT = ('@media', '@supports', '@container', '@layer')


def blocks(css):
    """Splits CSS text into (prelude, body|None) pairs at one nesting level; body is None for statements like @import."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out, i, n = [], 0, len(css)
    while i < n:
        j = i
        depth_paren = 0
        quote = ''
        while j < n:
            c = css[j]
            if quote:
                if c == '\\':
                    j += 1
                elif c == quote:
                    quote = ''
            elif c in '"\'':
                quote = c
            elif c == '(':
                depth_paren += 1
            elif c == ')':
                depth_paren -= 1
            elif c in '{;' and depth_paren <= 0:
                break
            elif c == '}':
                break
            j += 1
        if j >= n:
            break
        prelude = css[i:j].strip()
        if css[j] == ';':
            if prelude:
                out.append((prelude, None))
            i = j + 1
            continue
        if css[j] == '}':
            i = j + 1
            continue
        depth, k, quote = 1, j + 1, ''
        while k < n and depth:
            c = css[k]
            if quote:
                if c == '\\':
                    k += 1
                elif c == quote:
                    quote = ''
            elif c in '"\'':
                quote = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
            k += 1
        out.append((prelude, css[j + 1:k - 1]))
        i = k
    return out


def split_top(text, sep=','):
    parts, depth, cur, quote = [], 0, '', ''
    for c in text:
        if quote:
            cur += c
            if c == quote:
                quote = ''
            continue
        if c in '"\'':
            quote = c
        elif c in '([':
            depth += 1
        elif c in ')]':
            depth -= 1
        if c == sep and depth == 0:
            parts.append(cur)
            cur = ''
        else:
            cur += c
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def rename(text):
    return text.replace('elementor-', 'el-')


WRAPPER = re.compile(r'\.elementor-widget-container(?![\w-])')


def data_class(m):
    """`[data-x="v"]` also matches the class that stands for it in block markup (`d-x--v`), see dom.Converter.classes."""
    whole, name, op, value = m.group(0), m.group(1), m.group(2), m.group(3)
    if op is None:
        return f':is({whole},.d-{name})'
    value = value.strip('"\' ')
    if op == '=' and re.fullmatch(r'[\w-]{1,40}', value):
        return f':is({whole},.d-{name}--{value})'
    return whole


# Whether the live page has an element with the class hri-style (rules written for body:has(.hri-style)
# only apply there). build.py sets it per page.
HRI_STYLE = True
# Does the page draw its own sign on the title bar of accordions (then the widget's icon rules are dropped)?
OWN_AFTER = False


def selector(sel, page_id=''):
    """One selector rewritten for block markup: a list of selectors (possibly empty)."""
    sel = re.sub(r':not\(\.elementor-editor-(?:active|preview)\)', '', sel)
    if re.fullmatch(r'\s*(?:html|body|html\s+body)\s*', sel):
        # The element rule loses to any class rule on the live site (the kit's body class sets size and weight):
        # keep it weaker than every class here too.
        return [':where(.hri-v2)']
    if DROP.search(sel) or (not HRI_STYLE and 'body:has(.hri-style)' in sel):
        return []
    if WRAPPER.search(sel) and '\0' not in sel:
        # A widget and its inner wrapper are one element in block markup, except where the page's design
        # needs both (dom.Converter.wrap_ids): there the wrapper is a group with the class el-widget-container.
        kept = selector(WRAPPER.sub('.el-widget-container', sel), page_id)
        subject = re.search(r'\.elementor-widget-container\s*(::?[\w-]+(\([^)]*\))?\s*)*$', sel)
        if subject and not re.search(r'\.elementor-element-\w+\s*>?\s*\.elementor-widget-container', sel):
            return kept                      # a hand-written rule for the wrapper says nothing about the widget
        merged = selector(re.sub(r'\s*>?\s*\.elementor-widget-container(?![\w-])', '\0' if subject else '', sel), page_id)
        return kept + [m.replace('\0', ':not(:has(> .el-widget-container))') for m in merged]
    s = ' ' + sel + ' '
    s = re.sub(r'\.hri-i(?![\w-])', '.hri-li', s)   # the live site's icon class; ours (v2.css) is another thing
    s = re.sub(r'\[data-([\w-]+)(?:([~|^$*]?=)([^\]]*))?\]', data_class, s)
    s = re.sub(r'\.elementor-(\d+)(?![\w-])', '.hri-v2', s)               # .elementor-7 (the page wrapper)
    s = re.sub(r'\.elementor-kit-\d+', '.hri-v2', s)
    s = re.sub(r'\.elementor-element\.elementor-element-(\w+)', r'.e-\1', s)
    s = re.sub(r'\.elementor-element-(\w+)', r'.e-\1', s)
    s = re.sub(r'\.elementor-repeater-item-(\w+)', r'.ri-\1', s)
    s = re.sub(r'body:has\(\.hri-style\)|html\s+body(?![\w.#:\[-])|(?<![\w-])html(?![\w.#:\[-])|:root|(?<![\w.#-])body(?![\w.#:\[-])', '.hri-v2', s)
    s = re.sub(r'(?<![\w-])body(?=[.:#\[])', '.hri-v2', s)
    s = re.sub(r'\.elementor(?![\w-])', '.hri-v2', s)                      # the page wrapper
    # All of these were ancestors of the content and are one element now: same weight, one compound.
    s = re.sub(r'(?:\.hri-v2)+(?:\s*>?\s*(?:\.hri-v2)+)+', lambda m: '.hri-v2' * m.group(0).count('.hri-v2'), s)
    # Accordion and toggle widgets are core/details blocks: item → details, title bar → summary, icon → summary::after.
    if 'elementor-accordion' in s or 'elementor-toggle' in s or 'elementor-tab-' in s:
        if OWN_AFTER and re.search(r'\.elementor-(?:accordion|toggle)-icon(?![\w-])', s):
            return []
        s = re.sub(r'\.elementor-tab-title\.elementor-active', 'details[open] > summary', s)
        s = re.sub(r'\.elementor-active\s+\.elementor-(?:accordion|toggle)-icon(?![\w-])', 'details[open] > summary::after', s)
        s = re.sub(r'\.elementor-tab-title(?![\w-])', 'summary', s)
        s = re.sub(r'summary(\S*)\s*>?\s*\.elementor-(?:accordion|toggle)-icon(?![\w-])', r'summary\1::after', s)
        s = re.sub(r'\.elementor-(?:accordion|toggle)-icon(?![\w-])', 'summary::after', s)
        if re.search(r'::after\s*[\w.#\[>+~*:]', s):
            return []                    # something inside the icon: there is nothing inside a pseudo-element
        s = re.sub(r'\.elementor-(?:accordion|toggle)-item(?![\w-])', 'details', s)
        s = re.sub(r'\.elementor-(?:accordion|toggle)(?![\w-])', '.hri-faq', s)
    # Wrappers that no longer exist.
    if re.search(r'\.elementor-button-wrapper\s*$', s):
        return []                        # a rule for the wrapper itself must not land on its parent
    s = re.sub(r'\s*>?\s*\.elementor-button-wrapper(?![\w-])', '', s)
    # The button's inner wrappers: part of the link when the selector names the button, else the link itself
    # (never the element before them: ".x .elementor-button-text" must not become a rule for ".x").
    s = re.sub(r'(\.elementor-button(?![\w-])[^\s>+~,]*)(?:\s*>?\s*\.elementor-button-(?:content-wrapper|text)(?![\w-]))+', r'\1', s)
    s = re.sub(r'\.elementor-button-content-wrapper(?![\w-])\s*>?\s*\.elementor-button-text(?![\w-])', '.wp-block-button__link', s)
    s = re.sub(r'\.elementor-button-(?:content-wrapper|text)(?![\w-])', '.wp-block-button__link', s)
    s = re.sub(r'\.elementor-button(?![\w-])', '.wp-block-button__link', s)
    s = re.sub(r'\.elementor-counter(?![\w-])\s*>?\s*', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    if not s or DROP.search(s):
        return []
    # A widget's title is now the widget element itself: match both "ancestor title" and "widget.title".
    outs = ['']
    for part in re.split(r'(\s*[>+~]\s*|\s+)(?=\.elementor-(?:heading-title|image|icon-box-title)(?![\w-]))', s):
        if re.fullmatch(r'\s*[>+~]?\s*', part) and outs[0]:
            outs = [o + part for o in outs] + ([o for o in outs] if part.strip() in ('', '>') else [])
        else:
            outs = [o + part for o in outs]
    res = []
    for o in dict.fromkeys(outs):
        o = rename(o)
        o = re.sub(r'\s+', ' ', o).strip()
        if not o or o in ('.hri-v2 .hri-v2',):
            continue
        if o.startswith(('>', '+', '~')):
            continue
        js = ''
        if o.startswith('.js '):
            js, o = '.js ', o[4:]
        if '.hri-v2' not in o:
            o = '.hri-v2 ' + o
        o = js + o
        res.append(o)
    return res


def declarations(body):
    body = re.sub(r'(["\']?)Kanit\1', '"IBM Plex Sans Thai"', body)
    body = re.sub(r'(["\']?)Montserrat\1', '"IBM Plex Sans Thai"', body)
    body = rename_vars(body)
    return body.strip()


def rename_vars(body):
    return body


def transform(css, page_id=''):
    """CSS text → list of rules: ('rule', [selectors], body) | ('at', prelude, [rules]) | ('raw', text)."""
    out = []
    for prelude, body in blocks(css):
        if body is None:
            continue
        if prelude.startswith('@'):
            name = prelude.split()[0].split('(')[0]
            if name in KEEP_AT:
                if re.search(r':\s*-1\b', prelude):
                    continue   # Elementor breakpoints that are switched off
                inner = transform(body, page_id)
                if inner:
                    out.append(('at', prelude, inner))
            elif name in ('@keyframes', '@-webkit-keyframes'):
                if name == '@keyframes':
                    out.append(('raw', prelude + '{' + body.strip() + '}'))
            continue
        sels = []
        for sel in split_top(prelude):
            sels += selector(sel, page_id)
        body = declarations(body)
        if sels and body:
            out.append(('rule', sels, body))
    return out


TOKEN = re.compile(r'([.#])(-?[_a-zA-Z][\w-]*)')


def needs(sel):
    """Classes and ids a selector requires (ignoring what is inside :not())."""
    s = sel
    while True:
        t = re.sub(r':not\((?:[^()]|\([^()]*\))*\)', '', s)
        if t == s:
            break
        s = t
    s = re.sub(r'\[[^\]]*\]', '', s)
    alts = re.findall(r':(?:is|where)\(([^()]*)\)', s)
    s2 = re.sub(r':(?:is|where)\([^()]*\)', '', s)
    s2 = re.sub(r':[\w-]+\([^()]*\)', '', s2)          # :nth-child(2n+1), :has(...), :lang(th)
    req = set(TOKEN.findall(s2))
    tags = set(re.findall(r'(?:^|[\s>+~(,])([a-z][a-z0-9]*)(?=[\s>+~.#:\[,)]|$)', s2))
    return req, alts, tags


def purge(rules, have, tags):
    """Keeps the rules that can match: `have` is the set of ('.'|'#', name) present, `tags` the element names."""
    tags = tags | {n[2:] for k, n in have if k == '.' and n.startswith('t-')}
    out = []
    for r in rules:
        if r[0] == 'raw':
            out.append(r)
        elif r[0] == 'at':
            inner = purge(r[2], have, tags)
            if inner:
                out.append(('at', r[1], inner))
        else:
            keep = []
            for sel in r[1]:
                req, alts, t = needs(sel)
                if not req <= have:
                    continue
                if not t <= tags:
                    continue
                ok = True
                for alt in alts:
                    options = split_top(alt)
                    if options and not any(set(TOKEN.findall(o)) <= have and set(re.findall(r'^([a-z][a-z0-9]*)', o)) <= tags for o in options):
                        ok = False
                if ok:
                    keep.append(sel)
            if keep:
                out.append(('rule', keep, r[2]))
    return out


RETAG = 'svg span a nav li ul ol button label strong em small b i time dl dt dd p div figure figcaption h1 h2 h3 h4 h5 h6'.split()
TAG_AT = r'(?:(?<=^)|(?<=[\s>+~(,]))(%s)(?![\w-])'


def retag(rules, have):
    """Block markup changes some element names (a lone <span> becomes a paragraph, a linked box a <div>).

    Such elements carry `t-<old name>`, and `hri-x` when their new name is p, div or figure. Selectors by element
    name are rewritten to follow them, without changing how strongly they apply.
    """
    marks = {n[2:] for k, n in have if k == '.' and n.startswith('t-')}
    tx = ('.', 'hri-x') in have
    names = [t for t in RETAG if t in marks or (tx and t in ('p', 'div', 'figure'))]
    if not names:
        return rules
    pattern = re.compile(TAG_AT % '|'.join(names))

    def swap(m):
        t = m.group(1)
        if t == 'a' and m.string[m.end():].startswith(':not([href])'):
            return t        # "a link without an address": what was a link on the old page had one (a linked box)
        own = t + ':where(:not(.hri-x))' if tx and t in ('p', 'div', 'figure') else t
        return f':is({own},:where(.t-{t}))' if t in marks else own

    def walk(rs):
        out = []
        for r in rs:
            if r[0] == 'rule':
                out.append(('rule', [pattern.sub(swap, x) for x in r[1]], r[2]))
            elif r[0] == 'at':
                out.append(('at', r[1], walk(r[2])))
            else:
                out.append(r)
        return out
    return walk(rules)


def figure_classes(rules):
    """A class on a picture sits on the figure of its image block: "img.on" also has to find ".on > img"."""
    pattern = re.compile(r'(?:(?<=^)|(?<=[\s>+~(,]))img((?:\.[A-Za-z_][\w-]*)+)(?![\w-])')

    def walk(rs):
        out = []
        for r in rs:
            if r[0] == 'rule':
                out.append(('rule', [pattern.sub(lambda m: f':is(img{m.group(1)},{m.group(1)}>img)', x) for x in r[1]], r[2]))
            elif r[0] == 'at':
                out.append(('at', r[1], walk(r[2])))
            else:
                out.append(r)
        return out
    return walk(rules)


def button_link_classes(rules, names):
    """A class that sat on the link of a button (".hri-btn") is on the button block's wrapper now: its rules, and their
    hover and pseudo-element forms, have to reach the link inside, and must not style the wrapper itself."""
    if not names:
        return rules
    name = re.compile(r'\.(?:' + '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r')(?![\w-])')
    tail = re.compile(r'((?:::?(?:before|after)|:(?:hover|active|focus-visible|focus-within|focus|visited))+)$')

    def variants(sel):
        if not name.search(sel) or re.search(r'\([^)]*\s[^)]*\)', sel):
            return [sel]
        parts = re.split(r'(\s*[>+~]\s*|\s+)', sel)
        for i in range(len(parts) - 1, -1, -2):
            compound = parts[i]
            if not name.search(compound) or '.wp-block-button' in compound.replace('.wp-block-button__link', ''):
                continue
            follows = ''.join(parts[i + 1:])
            if '.wp-block-button__link' in follows:
                return [sel]                      # the rule already names the link inside
            m = tail.search(compound)
            pseudo = m.group(1) if m else ''
            base = compound[:len(compound) - len(pseudo)]
            inner = re.sub(r'^a(?![\w-])', '', base.replace('.wp-block-button__link', ''))
            if not name.search(inner):
                continue
            plain = parts[:i] + [base + ':not(.wp-block-button)' + pseudo] + parts[i + 1:]
            link = parts[:i] + [inner + ' > .wp-block-button__link' + pseudo] + parts[i + 1:]
            return [''.join(plain), ''.join(link)]
        return [sel]

    def walk(rs):
        out = []
        for r in rs:
            if r[0] == 'rule':
                out.append(('rule', [v for x in r[1] for v in variants(x)], r[2]))
            elif r[0] == 'at':
                out.append(('at', r[1], walk(r[2])))
            else:
                out.append(r)
        return out
    return walk(rules)


def rewrap(rules, wrappers):
    """A lone link sits in a paragraph, a button in a button row: `parent > link` also has to reach through that wrapper.

    `wrappers` maps a wrapper class to the classes (or element names) of what it wraps.
    """
    def variants(sel):
        parts = re.split(r'(\s*>\s*)', sel)
        changed = False
        for i in range(2, len(parts), 2):
            compound = re.split(r'[\s+~]', parts[i].strip(), maxsplit=1)[0]
            for wrap, inner in wrappers.items():
                names = set(re.findall(r'\.(-?[_a-zA-Z][\w-]*)', compound))
                tag = re.match(r'[a-z][a-z0-9]*', compound)
                if names & inner or (tag and tag.group(0) in inner):
                    parts[i - 1] = ' > .' + wrap + ' > '
                    changed = True
                    break
        return [sel, ''.join(parts)] if changed else [sel]

    def walk(rs):
        out = []
        for r in rs:
            if r[0] == 'rule':
                out.append(('rule', [v for x in r[1] for v in variants(x)], r[2]))
            elif r[0] == 'at':
                out.append(('at', r[1], walk(r[2])))
            else:
                out.append(r)
        return out
    return walk(rules)


def tag_names(rules, acc=None):
    """Element names that selectors mention."""
    acc = set() if acc is None else acc
    pattern = re.compile(TAG_AT % '|'.join(RETAG))
    for r in rules:
        if r[0] == 'rule':
            for x in r[1]:
                acc |= set(pattern.findall(x))
        elif r[0] == 'at':
            tag_names(r[2], acc)
    return acc


def selectors(rules):
    """Every selector, at any depth."""
    for r in rules:
        if r[0] == 'rule':
            yield from r[1]
        elif r[0] == 'at':
            yield from selectors(r[2])


def used_keyframes(rules):
    names = set()
    for r in rules:
        if r[0] == 'rule':
            names |= set(re.findall(r'animation(?:-name)?\s*:[^;]*?([_a-zA-Z][\w-]*)', r[2]))
            names |= set(re.findall(r'[\s,:]([_a-zA-Z][\w-]*)\s+[\d.]+m?s', ' ' + r[2]))
            for m in re.finditer(r'animation[^:]*:([^;]+)', r[2]):
                names |= set(re.findall(r'[_a-zA-Z][\w-]*', m.group(1)))
        elif r[0] == 'at':
            names |= used_keyframes(r[2])
    return names


def dump(rules, names=None):
    if names is None:
        names = used_keyframes(rules)
    out = []
    for r in rules:
        if r[0] == 'raw':
            m = re.match(r'@keyframes\s+([\w-]+)', r[1])
            if not m or m.group(1) in names:
                out.append(r[1])
        elif r[0] == 'at':
            out.append(r[1] + '{\n' + dump(r[2], names) + '\n}')
        else:
            out.append(',\n'.join(r[1]) + '{' + r[2] + '}')
    return '\n'.join(out)
