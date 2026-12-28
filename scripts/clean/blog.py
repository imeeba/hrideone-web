#!/usr/bin/env python3
"""Builds the clean-block Blog page from live.

    python3 scripts/clean/blog.py      writes content/pages/blog.html

Blog is a page of the light design (see light.py and home.py): an opening, then every article, twelve to a page,
under a bar with the kinds of article and a search field (`hri/blog-bar`). The articles are a query, as on Home,
here with the date on each card and the numbers of the pages under them.

The live page is read from /tmp/ts-cache/blog.json, or from the frozen copy named by STRATEGY_DOM.
"""
import light
from home import Home


class Blog(Home):
    def articles(self, s):
        query = {'perPage': len(s.select('article')), 'pages': 0, 'offset': 0, 'postType': 'post', 'order': 'desc', 'orderBy': 'date', 'author': '', 'search': '', 'exclude': [], 'sticky': 'exclude', 'inherit': False}
        card = [
            ['core/post-featured-image', {'isLink': True, 'sizeSlug': 'medium'}, []],
            ['core/post-terms', {'term': 'category', 'className': 'lt-badge'}, []],
            ['core/post-date', {'format': 'j F Y'}, []],
            ['core/post-title', {'level': 3, 'isLink': True}, []],
            ['core/read-more', {'content': self.text(s.select_one('.elementor-post__read-more'))}, []],
        ]
        pages = ['core/query-pagination', {'paginationArrow': 'none', 'layout': {'type': 'flex', 'justifyContent': 'center'}}, [
            ['core/query-pagination-previous', {'label': 'ก่อนหน้า'}, []],
            ['core/query-pagination-numbers', {'midSize': 10}, []],
            ['core/query-pagination-next', {'label': self.text(s.select_one('a.page-numbers.next'))}, []],
        ]]
        return self.group('lt-posts lt-blog', self.head(s) + [
            ['hri/blog-bar', {'first': ','.join(a['href'].rstrip('/').rsplit('/', 1)[-1] for a in s.select('.bq-ch a')[1:])}, []],
            ['core/query', {'queryId': 1, 'query': query}, [['core/post-template', {}, card], pages]],
        ], 'section', templateLock='contentOnly')

    PARTS = dict({'blog': 'articles'}, **Home.PARTS)

    def tree(self):
        return light.Light.tree(self)


if __name__ == '__main__':
    light.main(['blog'], Blog)
