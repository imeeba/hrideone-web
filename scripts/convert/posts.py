"""posts.py fetch <dir>            → <dir>/all.json, cats.json, media.json (the Thai posts of the live site, over REST)
posts.py build <dir> [slug…]   → content/posts/<slug>.html (plain core blocks: text, headings, lists, pictures, quotes)

An article is prose: the old layout wrappers (sections, columns) are dropped and what is left is a
flat run of core blocks, so the article template of the theme decides how it looks.
Needs the local site (scripts/local-setup.sh) for the real block serializer.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from bs4 import BeautifulSoup, Comment, NavigableString, Tag
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(__file__))
import dom as D        # noqa: E402
import build as B      # noqa: E402

LIVE = 'https://hrideone.com'
OUT = B.REPO + 'content/posts/'
SIZED = re.compile(r'-\d+x\d+(?=\.(?:jpe?g|png|webp|gif)$)', re.I)


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': B.UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r), r.headers


def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    posts, page = [], 1
    while True:
        part, head = get(f'{LIVE}/wp-json/wp/v2/posts?per_page=50&page={page}&lang=th'
                         '&_fields=id,slug,link,date,title,excerpt,content,categories,featured_media')
        posts += part
        if page >= int(head.get('X-WP-TotalPages', 1)):
            break
        page += 1
        time.sleep(2)          # one request at a time: the host is slow
    json.dump(posts, open(f'{folder}/all.json', 'w'))
    cats, _ = get(f'{LIVE}/wp-json/wp/v2/categories?per_page=100&lang=th&_fields=id,slug,name')
    json.dump(cats, open(f'{folder}/cats.json', 'w'))
    ids, media = sorted({p['featured_media'] for p in posts if p['featured_media']}), {}
    for i in range(0, len(ids), 50):
        time.sleep(2)
        part, _ = get(f'{LIVE}/wp-json/wp/v2/media?per_page=50&include={",".join(map(str, ids[i:i + 50]))}&_fields=id,source_url,alt_text')
        media.update({str(m['id']): m for m in part})
    json.dump(media, open(f'{folder}/media.json', 'w'))
    print(len(posts), 'posts,', len(cats), 'categories,', len(media), 'cover pictures')


class Article:
    def __init__(self):
        self.conv = D.Converter(set(), {})
        self.todo = []

    def text(self, el):
        return self.conv.inline(el).strip()

    def picture(self, img, caption=''):
        url = img.get('data-src') or img.get('src') or ''
        if not url or url.startswith('data:'):
            return []
        url = self.conv.absolute(url)
        if urllib.parse.urlparse(url).netloc != 'hrideone.com':
            self.todo.append('picture on another site: ' + url)
            return []
        url = SIZED.sub('', url)            # the original file; WordPress makes the sizes again
        url = urllib.parse.quote(urllib.parse.unquote(url), safe=':/')
        key = self.conv.image_id(url)
        if '%' in url:                      # a Thai file name: the copy gets a plain one
            self.conv.images[str(key)]['name'] = f'{self.slug}-{key - 990000}'
        a = {'url': url, 'alt': img.get('alt', ''), 'id': key, 'sizeSlug': 'large', 'linkDestination': 'none'}
        if caption:
            a['caption'] = caption
        return [['core/image', a, []]]

    def plain(self, blocks):
        """Blocks from the page converter without the classes of the old layout; wrappers opened up."""
        out = []
        for name, attrs, inner in blocks:
            inner = self.plain(inner)
            if name == 'core/group':
                out += inner
                continue
            attrs = {k: v for k, v in attrs.items() if k not in ('className', 'anchor')}
            if name == 'core/paragraph' and not re.sub(r'<br>|&nbsp;|\s|\u00a0', '', attrs.get('content', '')):
                continue
            out.append([name, attrs, inner])
        return out

    def paragraph(self, el):
        out = []
        imgs = el.find_all('img')
        html = self.text(el)
        if re.sub(r'<br>|&nbsp;|\s|\u00a0', '', html):
            out.append(['core/paragraph', {'content': html}, []])
        for img in imgs:
            out += self.picture(img)
        return out

    def widget(self, el, kind):
        body = el.find(class_='elementor-widget-container') or el
        if kind == 'text-editor':
            return self.walk(body)
        if kind == 'heading':
            title = body.find(class_='elementor-heading-title')
            html = self.text(title) if title is not None else ''
            level = int(title.name[1]) if title is not None and re.match(r'h[1-6]$', title.name) else 2
            return [['core/heading', {'content': html, 'level': max(2, level)}, []]] if html else []
        if kind == 'image':
            img = body.find('img')
            cap = body.find('figcaption')
            return self.picture(img, self.text(cap) if cap else '') if img is not None else []
        if kind == 'blockquote':
            words = body.find(class_='elementor-blockquote__content')
            who = body.find(class_='elementor-blockquote__author')
            html = self.text(words) if words is not None else ''
            if not html:
                return []
            return [['core/quote', {'citation': self.text(who)} if who is not None and self.text(who) else {}, [['core/paragraph', {'content': html}, []]]]]
        if kind == 'divider':
            return [['core/separator', {}, []]]
        if kind == 'button':
            a = body.find('a')
            if a is None or not a.get('href'):
                return []
            return [['core/buttons', {}, [['core/button', {'text': ' '.join(a.get_text(' ', strip=True).split()), 'url': self.conv.link(a['href'])}, []]]]]
        if kind in ('accordion', 'toggle'):
            out = []
            for item in body.select('.elementor-accordion-item, .elementor-toggle-item'):
                title = item.find(class_=re.compile(r'elementor-(accordion|toggle)-title'))
                content = item.find(class_='elementor-tab-content')
                inner = self.walk(content) if content is not None else []
                if title is not None and inner:
                    out.append(['core/details', {'summary': self.text(title)}, inner])
            return out
        if kind in ('spacer', 'html', 'shortcode', 'share-buttons', 'post-navigation', 'social-icons'):
            return []
        self.todo.append('widget ' + kind)
        return self.walk(body)

    def walk(self, el):
        out, run = [], []

        def flush():
            if run:
                holder = Tag(name='p')
                for r in run:
                    holder.append(r.__copy__() if isinstance(r, Tag) else NavigableString(str(r)))
                out.extend(self.paragraph(holder))
                run.clear()

        for c in list(el.children):
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                if str(c).strip():
                    run.append(c)
                continue
            name = c.name
            if name in D.SKIP or 'wp-block-spacer' in c.get('class', []):
                continue
            if name in D.INLINE and name != 'br' and not c.find(['p', 'div', 'ul', 'ol', 'table', 'h2', 'h3', 'h4', 'figure', 'blockquote']):
                run.append(c)
                continue
            if name == 'br':
                if run:
                    run.append(c)
                continue
            flush()
            kind = c.get('data-widget_type')
            if kind:
                out += self.widget(c, kind.split('.')[0])
            elif re.match(r'h[1-6]$', name):
                html = self.text(c)
                if html:
                    out.append(['core/heading', {'content': html, 'level': max(2, int(name[1]))}, []])
                for img in c.find_all('img'):
                    out += self.picture(img)
            elif name == 'p':
                out += self.paragraph(c)
            elif name == 'figure' and c.find('table') is None:
                img, cap = c.find('img'), c.find('figcaption')
                if img is not None:
                    out += self.picture(img, self.text(cap) if cap else '')
                else:
                    out += self.walk(c)
            elif name == 'img':
                out += self.picture(c)
            elif name == 'blockquote':
                cite = c.find('cite')
                who = self.text(cite) if cite is not None else ''
                if cite is not None:
                    cite.extract()
                inner = self.walk(c)
                if inner:
                    out.append(['core/quote', {'citation': who} if who else {}, inner])
            elif name in ('ul', 'ol', 'table', 'hr', 'details', 'iframe'):
                if name in ('ul', 'ol'):
                    for img in c.find_all('img'):
                        out += self.picture(img)
                out += self.plain(self.conv.node(c))
            elif name in ('video', 'audio', 'form', 'svg', 'canvas', 'input', 'button', 'select', 'textarea'):
                self.todo.append(name)
            elif self.conv.is_inline(c) and not c.find('img'):
                out += self.paragraph(c)
            else:
                out += self.walk(c)
        flush()
        return out


def plain_text(html):
    return ' '.join(BeautifulSoup(html, 'lxml').get_text(' ', strip=True).split())


def build(folder, only):
    posts = json.load(open(f'{folder}/all.json'))
    cats = {c['id']: c for c in json.load(open(f'{folder}/cats.json'))}
    media = json.load(open(f'{folder}/media.json'))
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page()
        pg.goto(B.LOCAL + 'wp-login.php')
        pg.fill('#user_login', 'admin')
        pg.fill('#user_pass', 'admin')
        pg.click('#wp-submit')
        pg.wait_for_load_state()
        pg.goto(B.LOCAL + 'wp-admin/post-new.php', wait_until='domcontentloaded')
        pg.wait_for_function("window.wp&&wp.blocks&&wp.blocks.getBlockType('core/details')&&wp.blocks.getBlockType('core/group')", timeout=90000)
        total = {'posts': 0, 'blocks': 0, 'images': 0, 'bad': 0}
        for p in posts:
            slug = urllib.parse.unquote(p['slug'])
            if only and slug not in only:
                continue
            art = Article()
            art.slug = slug
            soup = BeautifulSoup(p['content']['rendered'], 'lxml')
            for el in soup.find_all(True):
                for k in [k for k in el.attrs if k == 'style' or (k.startswith('data-') and k not in ('data-widget_type', 'data-src'))]:
                    del el[k]               # colours and sizes typed by hand: the template sets them
            tree = art.walk(soup.body or soup)
            markup, bad = pg.evaluate(B.SERIALIZE, tree)
            names = [cats[c] for c in p['categories'] if c in cats and cats[c]['id'] != 1]
            cover = media.get(str(p['featured_media']))
            excerpt = plain_text(p['excerpt']['rendered'])
            excerpt = re.sub(r'\s*(\[…\]|\[&hellip;\]|…)\s*$', '', excerpt)
            head = {
                'type': 'post',
                'title': plain_text(p['title']['rendered']),
                'slug': slug,
                'date': p['date'],
                'excerpt': excerpt[:300],
                'categories': [{'slug': c['slug'], 'name': c['name']} for c in names],
                'featured': urllib.parse.quote(urllib.parse.unquote(cover['source_url']), safe=':/') if cover else '',
                'images': art.conv.images,
            }
            open(f'{OUT}{slug}.html', 'w').write('<!-- hri-page ' + json.dumps(head, ensure_ascii=False) + ' -->\n' + markup + '\n')
            total['posts'] += 1
            total['blocks'] += markup.count('<!-- wp:')
            total['images'] += len(art.conv.images)
            total['bad'] += len(bad)
            if bad or art.todo:
                print(slug, '| invalid:', bad[:3], '| todo:', sorted(set(art.todo))[:6])
        b.close()
    print(total)


if __name__ == '__main__':
    if sys.argv[1] == 'fetch':
        fetch(sys.argv[2])
    else:
        build(sys.argv[2], set(sys.argv[3:]))
