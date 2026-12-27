"""Builds content/pages/<name>.html and the theme's assets/css/pages/<name>.css from rendered live pages.

Usage: python3 scripts/convert/build.py <render-dir> <name> [<name> ...]     name = home, about, in-house__business-development …
Needs the local site (scripts/local-setup.sh) for the real block serializer.
"""
import hashlib
import importlib
import json
import os
import re
import sys
import urllib.request
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(__file__))
import css as C   # noqa: E402
import dom as D   # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'
THEME = REPO + 'wp-content/themes/hri-theme/'
LOCAL = os.environ.get('HRI_LOCAL', 'http://127.0.0.1:8899/wp/')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36'
SKIP_STYLE = re.compile(r'^(global-styles|wp-|classic-theme|hri-404|hri-g-ck|hri-g-i18n|widget-nav-menu|widget-social|e-apple|hri-g-shrink|hri-g-hdruni|eael)')
SERIALIZE = """(tree)=>{const mk=([n,a,i])=>wp.blocks.createBlock(n,a,i.map(mk));const s=wp.blocks.serialize(tree.map(mk));
 const bad=[];const walk=l=>l.forEach(x=>{if(!x.isValid||x.name==='core/missing')bad.push(x.name+' '+(x.originalContent||'').slice(0,160));walk(x.innerBlocks)});walk(wp.blocks.parse(s));return [s,bad]}"""


def page_css(data):
    """The page's style sources, in document order, as transformed rules."""
    chrome = set(data.get('chrome') or [])
    rules = []
    for st in data['styles']:
        sid = st.get('id') or ''
        if SKIP_STYLE.match(sid):
            continue
        m = re.match(r'elementor-post-(\d+)', sid)
        if m and m.group(1) in chrome:
            continue
        rules += C.transform(st['css'])
    return rules


def class_refs(rules, acc=None):
    acc = set() if acc is None else acc
    for r in rules:
        if r[0] == 'rule':
            for s in r[1]:
                acc |= {n for _, n in C.TOKEN.findall(s)}
        elif r[0] == 'at':
            class_refs(r[2], acc)
    return acc


def used(tree, have=None, tags=None):
    have = set() if have is None else have
    tags = set() if tags is None else tags
    return have, tags


PSEUDO = re.compile(r'::?(?:before|after|hover|focus(?:-visible|-within)?|active|visited|link|placeholder|marker|selection|first-line|first-letter|target|checked|disabled|enabled)(?![\w-])')


def wrapped_widgets(soup, raw_css):
    """Ids of the widgets whose inner wrapper has to stay a separate element.

    That is the case when the page's own CSS styles the wrapper by hand, or lays the widget out as a
    flex or grid box (its one child is then the wrapper, not the widget's content).
    """
    ids = set()

    def walk(css):
        for prelude, body in C.blocks(css):
            if body is None:
                continue
            if prelude.startswith('@'):
                if prelude.split()[0].split('(')[0] in C.KEEP_AT:
                    walk(body)
                continue
            flex = re.search(r'(?:^|;)\s*display\s*:\s*(?:inline-)?(?:flex|grid)', body) is not None
            for sel in C.split_top(prelude):
                clean = PSEUDO.sub('', sel).strip()
                inner = re.search(r'\.elementor-widget-container\s*$', clean) is not None
                if inner and re.search(r'\.elementor-element-\w+\s*>?\s*\.elementor-widget-container\s*$', clean):
                    continue
                if not inner and not flex:
                    continue
                if inner and not re.search(r'[.#](?!elementor-|e-con|e-flex|e-grid)[\w-]+', re.sub(r':not\([^)]*\)', '', clean)):
                    continue                # Elementor's own rule for every wrapper
                if inner and re.fullmatch(r'\s*display\s*:\s*contents\s*(!important)?\s*;?\s*', body):
                    continue
                try:
                    found = soup.select(clean)
                except Exception:   # noqa: BLE001 - a selector this parser does not know
                    continue
                for el in found:
                    widget = el.parent if inner else el
                    if widget is not None and widget.get('data-widget_type') and widget.get('data-id'):
                        ids.add(widget['data-id'])
    walk(raw_css)
    return ids


def collect(html):
    """Classes, ids and tags in rendered block HTML."""
    # Drawings are stored inside a block attribute: read them as markup too.
    for code in re.findall(r'<!-- wp:hri/svg (\{.*?\}) /-->', html):
        try:
            html += json.loads(code).get('code', '')
        except ValueError:
            pass
    soup = BeautifulSoup(html, 'lxml')
    have, tags = set(), set()
    for el in soup.find_all(True):
        tags.add(el.name.lower())
        for c in el.get('class', []):
            have.add(('.', c))
        if el.get('id'):
            have.add(('#', el['id']))
    # A server-rendered block has no markup here: its classes are in the block comment.
    for names in re.findall(r'<!-- wp:[a-z0-9/-]+ \{[^\n]*?"className":"([^"]*)"[^\n]*? /-->', html):
        for c in names.replace('\\u002d', '-').split():
            have.add(('.', c))
    return have, tags


def assets(text, name):
    """Copies pictures that the CSS points to on the live site into the theme, and points the CSS at the copies."""
    os.makedirs(THEME + 'assets/images/v2', exist_ok=True)

    def swap(m):
        url = m.group(2)
        if url.startswith('data:') or url.startswith('#'):
            return m.group(0)
        full = url if url.startswith('http') else ('https://hrideone.com' + url if url.startswith('/') else None)
        if not full or 'hrideone.com' not in full:
            return m.group(0)
        base = re.sub(r'[^\w.-]+', '-', full.split('/')[-1].split('?')[0])[-60:]
        fname = hashlib.md5(full.encode()).hexdigest()[:6] + '-' + base
        path = THEME + 'assets/images/v2/' + fname
        if not os.path.exists(path):
            try:
                req = urllib.request.Request(full, headers={'User-Agent': UA})
                open(path, 'wb').write(urllib.request.urlopen(req, timeout=40).read())
            except Exception as e:   # noqa: BLE001
                print('  asset failed', full, str(e)[:80])
                return m.group(0)
        return f'url({m.group(1)}../../images/v2/{fname}{m.group(1)})'
    return re.sub(r'url\(\s*(["\']?)([^)"\']+)\1\s*\)', swap, text)


# Scripts that are already part of assets/js/site.js (ported by hand), by a word only they contain.
PORTED_JS = ('fx-list', 'crsx')


def page_script(root, name, hooks_mod=None):
    """The page's own inline scripts → assets/js/pages/<name>.js, with class names changed the way the markup's are."""
    parts = []
    for sc in root.find_all('script'):
        code = sc.string or ''
        if sc.get('src') or (sc.get('type') or 'text/javascript') not in ('text/javascript', 'module') or len(code.strip()) < 40:
            continue
        # Left out: what site.js already does, tag loaders, the live forms' own senders (the page has our form),
        # and anything that needs jQuery. A page script that only reports an event to the tag manager stays.
        if any(word in code for word in PORTED_JS) or re.search(r'gtag\(|googletagmanager|fbq\(|grecaptcha|jQuery|swiper-pagination|wp/v2/courses', code):
            continue
        if 'theme-site-logo' in code or 'hri-fbottom' in code:
            continue                     # the site-wide script that redraws the logo and the footer's last row (the theme does both)
        # The site's header, footer and page area have other names here.
        code = re.sub(r'\[data-elementor-type=["\']?header["\']?\]', 'header.wp-block-template-part', code)
        code = re.sub(r'\[data-elementor-type=["\']?footer["\']?\]', 'footer.wp-block-template-part', code)
        code = re.sub(r'\[data-elementor-type=["\']?wp-page["\']?\]', '.entry-content', code)
        # A short script that only measures the header to place the page's own sticky menu under it stays.
        measures = 'setProperty' in code and len(code) < 1500
        if 'elementor-location-header' in code[:200] and not measures:
            continue                     # a script about the site header itself (header.js does that here)
        code = re.sub(r'(?:header)?\.elementor-location-header', 'header.wp-block-template-part', code)
        # Moving a box to the end of body would take it out of the page area that the page's CSS is written for.
        code = code.replace('document.body.appendChild(', "(document.querySelector('main.hri-v2')||document.body).appendChild(")
        cut = getattr(hooks_mod, 'JS_CUT', {}).get(name) if hooks_mod else None
        if cut and cut in code:
            code = code[:code.index(cut)] + '\n})();'
        code = re.sub(r'elementor-element-(\w+)', r'e-\1', code)
        code = re.sub(r'elementor-repeater-item-(\w+)', r'ri-\1', code)
        # Asking a widget for its inner wrapper: most blocks have none, so the widget itself answers.
        code = re.sub(r"([\w$.]+)\.querySelector\((['\"])\.elementor-widget-container\2\)", r"(\1.querySelector(':scope>.el-widget-container')||\1)", code)
        code = re.sub(r'\.elementor-widget-container\s*>?\s*', '', code)
        code = re.sub(r'(?<![\w-])elementor-(?=[a-z])', 'el-', code)
        # Elements that have another name in block markup.
        code = re.sub(r"(?<=['\"\s,>(])article(?=[\s'\":.,>\[)])", '.el-post', code)
        code = re.sub(r"(?<=['\"\s,>(])label(?=[\s'\":.,>\[)])", '.t-label', code)
        # Lists whose items hold more than a line of text are groups in block markup (classes t-ol, t-ul, t-li):
        # a selector like ".pl li" has to find those too.
        def listed(m):
            q, text = m.group(1), m.group(2)
            if not re.search(r'[.#][\w-]+[^\'"]*[\s>](?:li|ol|ul)(?![\w-])', text):
                return m.group(0)
            return q + re.sub(r'(?<=[\s>])(li|ol|ul)(?![\w-])', lambda t: ':is(%s,.t-%s)' % (t.group(1), t.group(1)), text) + q
        code = re.sub(r'([\'"])((?:(?!\1)[^\\\n]){2,160})\1', listed, code)
        parts.append(code.strip())
    # Behaviour written by hand for this page (where the live page drew itself with a script of its own).
    own = os.path.join(os.path.dirname(__file__), 'js', f'{name}.js')
    if os.path.exists(own):
        parts.append(open(own).read().strip())
    path = f'{THEME}/assets/js/pages/{name}.js'
    if not parts:
        if os.path.exists(path):
            os.remove(path)
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    head = f'/* Behaviour written for this page on the live site ({name}), with class names as in the block markup. */\n'
    open(path, 'w').write(head + '\n'.join('( function () {\n' + p + '\n}() );' for p in parts) + '\n')
    return True


def build(render_dir, name, hooks_mod=None, pw_page=None):
    data = json.load(open(f'{render_dir}/{name}.json'))
    soup = BeautifulSoup(data['html'], 'lxml')
    root = soup.select_one('[data-elementor-type="wp-page"]') or soup.select_one('main')
    if root is None:
        # A hand-written page (its own HTML straight under body): the biggest box that is not site chrome.
        own = [c for c in soup.body.find_all(['div', 'section', 'article'], recursive=False)
               if not re.search(r'elementor|cookieadmin|wpml', ' '.join(c.get('class', [])))]
        root = max(own, key=lambda c: len(str(c))) if own else soup.body
        if root is not soup.body:
            holder = soup.new_tag('div')
            root.wrap(holder)
            root = holder
    if soup.select_one('#crsx'):
        # In-House course pages: live builds the page with a script into #crsx (+ the form dialog and
        # the floating button); the original Elementor sections stay hidden. Only the built part is the page.
        # Related courses: the posts widget becomes the page's own row of linked posters (same look, editable).
        for holder in soup.select('#crsx .rlp'):
            row = soup.new_tag('div', attrs={'class': 'rlx'})
            for art in holder.select('article'):
                link, pic = art.find('a', href=True), art.find('img')
                if link and pic:
                    a = soup.new_tag('a', attrs={'class': 'rlc rv', 'href': link['href']})
                    a.append(soup.new_tag('img', attrs={'src': pic.get('data-src') or pic['src'], 'alt': pic.get('alt', '')}))
                    row.append(a)
            holder.replace_with(row)
        root = soup.new_tag('div')
        for sel in ('#crsx', '#crsm', '#crsf'):
            part = soup.select_one(sel)
            if part:
                root.append(part.extract())
    # What a page script moved out to the end of body (a floating button, a bottom bar): it is part of the page.
    if soup.body is not None and root is not soup.body:
        for el in list(soup.body.find_all(['a', 'div', 'button', 'nav', 'aside'], recursive=False)):
            mark = (el.get('id') or '') + ' ' + ' '.join(el.get('class', []))
            if not el.get('id') or el is root or root in el.descendants or el in root.parents:
                continue
            if re.search(r'cookie|wpadminbar|elementor|lightbox|wpml|grecaptcha|crs[xmf]', mark):
                continue
            root.append(el.extract())
    if hooks_mod and hasattr(hooks_mod, 'prepare'):
        hooks_mod.prepare(name, soup, root)
    # A custom property that a page script sets while the page runs (the height of the header above a sticky menu)
    # was captured as an inline style: it is the script's to set, a frozen copy would pin the menu in the wrong place.
    live_vars = set(re.findall(r"setProperty\(\s*['\"](--[\w-]+)", ' '.join(sc.string or '' for sc in soup.find_all('script'))))
    # Only the measured offsets (--o2top, --ahtop, --lnTop, --hh ...): other properties a script sets (an item's index,
    # an icon's size) are part of the look and stay.
    live_vars = {v for v in live_vars if re.search(r'top$', v, re.I) or v == '--hh'}
    if live_vars:
        for el in root.find_all(style=True):
            kept_style = ';'.join(d for d in el['style'].split(';') if d.strip() and d.split(':')[0].strip() not in live_vars)
            if kept_style.strip():
                el['style'] = kept_style
            else:
                del el['style']
    C.HRI_STYLE = bool(soup.select_one('.hri-style'))
    C.OWN_AFTER = any(re.search(r'\.elementor-tab-title\s*::?after', st['css']) for st in data['styles'])
    scripted = page_script(root, name, hooks_mod)
    # States the page's own scripts set (revealed, active…): a class they add that the server's HTML never has
    # is taken out of the markup, so the script starts from the same page it starts from on the live site.
    raw_path = f'{render_dir}/{name}.raw.html'
    states = set()
    js_path = f'{THEME}/assets/js/pages/{name}.js'
    if scripted and os.path.exists(raw_path) and os.path.exists(js_path):
        added = set(re.findall(r"classList\.add\(\s*['\"]([\w-]+)['\"]", open(js_path).read()))
        served = set(' '.join(re.findall(r'class="([^"]*)"', open(raw_path).read())).split())
        # Only what reveals on scroll ("in", "nm-in", "anim"): other classes a script adds can be part of the layout.
        states = {c for c in added - served if re.search(r'(?:^|-)(?:in|anim)$', c)}
        # What the page's own script builds when it starts (a tab bar, a counter row) is not page content either:
        # baked in, the script would find its work "already done" and never wire it up.
        raw_html = open(raw_path).read()
        js_text = open(js_path).read()
        made = {m.split()[0] for m in re.findall(r"\.className\s*=\s*['\"]([\w -]+)['\"]", js_text) if m.strip()}
        gone = 0
        raw_soup = None
        for c in sorted(made):
            if re.search(r'(?<![\w-])' + re.escape(c) + r'(?![\w-])', ' '.join(re.findall(r'class="([^"]*)"', raw_html))):
                continue
            for el in root.select('.' + c):
                host = el.find_parent(attrs={'data-id': True})
                el.decompose()
                gone += 1
                # The script may have used up the words it built from (three answers turned into three buttons):
                # the element then gets the words it had when the server sent it.
                if host is not None and not host.get_text(strip=True) and not host.find(['img', 'svg']):
                    raw_soup = raw_soup or BeautifulSoup(raw_html, 'lxml')
                    src = raw_soup.find(attrs={'data-id': host['data-id']})
                    if src is not None and src.get_text(strip=True):
                        host.clear()
                        for child in list(src.children):
                            host.append(child.extract())
        flags = {'data-' + re.sub(r'([A-Z])', lambda m: '-' + m.group(1).lower(), f) for f in re.findall(r'dataset\.(\w+)\s*=[^=]', js_text)}
        flags |= set(re.findall(r'setAttribute\(\s*[\'"](data-[\w-]+)[\'"]', js_text))
        for el in root.find_all(True):
            for key in flags:
                if el.has_attr(key) and (key + '=') not in raw_html:
                    del el[key]
                    gone += 1
        if gone:
            print(f'  left to the page script: {gone} elements or marks it builds itself')
    rules = page_css(data)
    refs = class_refs(rules)
    if scripted and os.path.exists(js_path):
        # A class only the page's script asks for (".nm-optsrc": where it builds its buttons) stays in the markup too.
        refs |= set(re.findall(r'''(?<=['"\s,>+~(])\.([A-Za-z_][\w-]*)''', open(js_path).read()))
    hooks = {}
    if hooks_mod:
        hooks = getattr(hooks_mod, 'HOOKS', {})
        hooks = {**hooks, **getattr(hooks_mod, 'PAGE_HOOKS', {}).get(name, {})}
    conv = D.Converter(refs, hooks)
    conv.tags = C.tag_names(rules)
    if any(re.search(r'(?:^|[\s>+~])i(?=$|[\s,:.\[>+~])', x) for x in C.selectors(rules)):
        conv.tags.add('i')
    conv.wrap_ids = wrapped_widgets(soup, '\n'.join(st['css'] for st in data['styles'] if not SKIP_STYLE.match(st.get('id') or '')))
    conv.page_name = name
    conv.scripted = scripted
    conv.states = states
    conv.raw_css = '\n'.join(st['css'] for st in data['styles'])
    tree = conv.page(root)
    if hooks_mod and hasattr(hooks_mod, 'finish'):
        tree = hooks_mod.finish(conv, name, tree, soup)
    if conv.labels:
        # Names for screen readers (aria-label) of buttons that show only an icon: set by the page's script.
        code = ("( function () {\nvar L=%s;function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){"
                "var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}"
                "go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);\n}() );\n") % json.dumps(conv.labels, ensure_ascii=False, sort_keys=True)
        if not os.path.exists(js_path):
            os.makedirs(os.path.dirname(js_path), exist_ok=True)
            open(js_path, 'w').write(f'/* Behaviour written for this page on the live site ({name}), with class names as in the block markup. */\n')
        open(js_path, 'a').write(code)
    # A top container that held only styles or scripts on the old page has nothing left to show: leave it out.
    tree = [b for b in tree if not (b[0] == 'core/group' and not b[2] and not b[1].get('anchor')
                                    and 'e-con' in b[1].get('className', '').split() and not re.search(r'(?:^|\s)s-\w', b[1].get('className', '')))]
    # Sections are locked to their content: text, pictures and links can be edited, the layout cannot.
    for block in tree:
        if block[0] == 'core/group':
            block[1]['templateLock'] = 'contentOnly'
    markup, bad = pw_page.evaluate(SERIALIZE, tree)
    if bad:
        print('  INVALID', bad[:5])
    for t in conv.todo:
        print('  TODO', t[:150])
    # Render once through WordPress to learn which classes exist, then keep only the CSS that can apply.
    have, tags = collect(markup)
    have |= {('.', c) for c in ('hri-v2', 'js', 'in', 'on', 'open', 'active', 'is-open', 'is-on', 'is-layout-flow', 'wp-block-group', 'wp-block-image', 'wp-block-button', 'wp-block-button__link', 'wp-block-buttons', 'wp-block-heading', 'wp-block-list', 'wp-block-details', 'wp-element-button')}
    have |= {('.', c) for c in getattr(hooks_mod, 'RUNTIME_CLASSES', ())} if hooks_mod else set()
    if 'wp:hri/lead-form {' in markup and '"fields"' in markup:
        have |= {('.', c) for c in getattr(hooks_mod, 'FORM_CLASSES', ())}      # drawn by the form block when the page is shown
    # Classes the live page's scripts switch on and off (tabs, open rows, flipped cards) count as present.
    for code in re.findall(r'<script\b[^>]*>(.*?)</script>', data['html'], flags=re.S):
        for names in re.findall(r'classList\.(?:add|toggle|remove)\(\s*([^)]{1,80})\)', code):
            have |= {('.', c) for c in re.findall(r'[\'"]([A-Za-z_][\w-]*)[\'"]', names)}
        for names in re.findall(r'\.className\s*=\s*[\'"]([\w -]+)[\'"]', code):
            have |= {('.', c) for c in names.split()}        # elements the script builds
    tags |= {'html', 'body', 'img', 'a', 'figure', 'svg', 'path', 'summary', 'details', 'iframe', 'form', 'input', 'button', 'select', 'textarea', 'label', 'nav', 'article', 'span', 'time'}
    if scripted:
        tags |= {'i', 'b', 'em', 'strong', 'small', 'u', 'p', 'ul', 'ol', 'li', 'div', 'h3', 'h4'}     # a page script draws rows of its own with these
    kept = C.purge(rules, have, tags)
    kept = C.rewrap(kept, {'hri-l': conv.link_classes - {'is-linked'}, 'hri-bw': conv.button_classes | {'el-widget-button'}, 'hri-f': {'img'}, 'hri-w': {'i', 'b', 'small', 'span', 'em', 'strong', 'a', 'u', 'sup', 'sub'}})
    kept = C.retag(kept, have)
    kept = C.figure_classes(kept)
    kept = C.button_link_classes(kept, conv.button_link_classes)
    icons = '\n'.join(
        '.hri-v2 .hri-i--%s{--hri-icon:url("data:image/svg+xml,%s");%s}' % (k, v[0].replace('%', '%25').replace('#', '%23').replace('<', '%3C').replace('>', '%3E').replace('"', "'"), v[1])
        for k, v in sorted(conv.icons.items()))
    # A page written by hand styles itself with rules under its own id, and its inline styles win over those:
    # the classes that carry the inline styles need the same strength here.
    # An inline style beats every rule of its own kind (plain or !important), whatever the rule's selector:
    # the class that carries it gets more weight than any selector the live pages use.
    strong = ':not(#_#_#_#_#_#_#_#_)'
    # An inline style of a picture sits on the figure of its image block: the picture itself needs it too.
    figures = set(re.findall(r'\bs-[0-9a-f]{6}\b', ' '.join(re.findall(r'<figure class="([^"]*)"', markup))))

    def pic(c):
        return f', .hri-v2 .{c}.{c}{strong} > img' if c in figures else ''

    inline = icons + '\n' + '\n'.join(f'.hri-v2 .{c}.{c}{strong}{pic(c)}{{{s}}}' for c, s in sorted(conv.inline_css.items()) if ('.', c) in have)
    inline += '\n' + '\n'.join(f'.hri-v2 .{c}.{c}.{c}{strong}>summary{{{s}}}' for c, s in sorted(conv.summary_css.items()))
    if C.OWN_AFTER:
        # The page draws the mark of a question row itself, after the question (the theme's own mark sits before it).
        inline += '\n.hri-v2 .hri-faq.hri-faq summary::after{order:0}'
    text = assets(C.dump(kept) + '\n' + inline + '\n', name)
    hand = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'css', name + '.css')
    if os.path.exists(hand):
        text += open(hand).read()        # styles for parts a hand-written page script draws
    if hooks_mod and name in getattr(hooks_mod, 'HEADER_STATIC', ()):
        # On the live page the site header scrolls away and the page's own menu sticks to the top of the window.
        text += '\nheader.wp-block-template-part{position:relative!important;inset-block-start:auto!important}\n'
    os.makedirs(THEME + 'assets/css/pages', exist_ok=True)
    open(THEME + f'assets/css/pages/{name}.css', 'w').write(text)
    parts = name.split('__')
    full = (data.get('title') or '').strip()
    title = re.sub(r'\s*[|\-–]\s*HRI DeOne.*$', '', full).strip()
    title = re.sub(r'^HRI DeOne\s*[|\-–]\s*', '', title).strip() or parts[-1]
    names = getattr(hooks_mod, 'TITLES', {}) if hooks_mod else {}
    title = names.get(name, title)      # a page whose <title> is a sentence for search engines
    meta = {'title': 'หน้าหลัก' if name == 'home' else title, 'slug': parts[-1]}
    if name == 'home':
        meta['front'] = True
    if full and full != meta['title']:
        meta['seoTitle'] = full
    if len(parts) > 1:
        meta['parent'] = parts[0]
    if data.get('desc'):
        meta['excerpt'] = data['desc']
    if data.get('og'):
        meta['featured'] = data['og']
    meta['template'] = 'page-v2'
    meta['images'] = conv.images
    if hooks_mod and hasattr(hooks_mod, 'meta'):
        hooks_mod.meta(name, meta)
    os.makedirs(REPO + 'content/pages', exist_ok=True)
    open(REPO + f'content/pages/{name}.html', 'w').write('<!-- hri-page ' + json.dumps(meta, ensure_ascii=False).replace('-->', '--&gt;') + ' -->\n' + markup + '\n')
    print(f'{name}: {len(markup)} bytes markup, {len(text)} bytes css, {len(conv.images)} images, {len(conv.todo)} todo')


def main(render_dir, names):
    try:
        hooks_mod = importlib.import_module('hooks')
    except ModuleNotFoundError:
        hooks_mod = None
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page()
        pg.on('pageerror', lambda e: print('ERR', str(e)[:300]))
        pg.goto(LOCAL + 'wp-login.php')
        pg.fill('#user_login', 'admin')
        pg.fill('#user_pass', 'admin')
        pg.click('#wp-submit')
        pg.wait_for_load_state()
        pg.goto(LOCAL + 'wp-admin/post-new.php?post_type=page', wait_until='domcontentloaded')
        pg.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('hri/svg')&&wp.blocks.getBlockType('core/group')", timeout=90000)
        for name in names:
            build(render_dir, name, hooks_mod, pg)
        b.close()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
