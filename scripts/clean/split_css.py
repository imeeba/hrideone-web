#!/usr/bin/env python3
"""Splits a clean template's stylesheet into the shared part and one file per component.

    python3 scripts/clean/split_css.py

A family of clean templates has one readable source stylesheet (assets/css/src/<family>.css: strategy for
the dark pages, light for the light ones) in which the rules of a component sit next to the shared ones they
build on, at every screen width. A page should only be sent the components it shows, so this script writes

    assets/css/<family>.css                 everything that is not owned by one component
    assets/css/<family>/<component>.css     the rules of one component (base, then its media rules)

A rule belongs to a component when its selector names that component's class (see COMPONENTS). A rule whose
selector list names several owners is written once to each. Order is kept inside every file. The component
files load after the shared one, so a component rule must not rely on a shared rule further down the source
to override it (give the component its own rule at that width instead); the image diff shows such a slip.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSS = os.path.join(ROOT, 'wp-content', 'themes', 'hri-theme', 'assets', 'css')
# component → the class prefixes it owns (most specific first)
COMPONENTS = {
    'cycle': ['ts-cycle'],
    'steps': ['ts-steps'],
    'path': ['ts-path'],
    'solution': ['ts-solution'],
    'flow': ['ts-flow'],
    'chapter': ['ts-chapter'],
    'problems': ['ts-problems', 'ts-intro__statement'],
    'converge': ['ts-converge'],
    'index': ['ts-index'],
    'powered': ['ts-powered'],
    'stats': ['ts-stats', 'ts-stat'],
    'quote': ['ts-quote', 'ts-chip'],
    'diagram': ['ts-diagram'],
    'pillars': ['ts-pillar'],
    'partners': ['ts-partners', 'ts-logos'],
    'thesis': ['ts-thesis'],
    'ways': ['ts-ways', 'ts-way'],
    'programs': ['ts-programs', 'ts-program'],
    'gate': ['ts-gate'],
    'facts': ['ts-facts', 'ts-fact'],
    'ask': ['ts-ask', 'ts-turn'],
    'check': ['ts-check'],
    'bowl': ['ts-bowl', 'ts-dim'],
    'motto': ['ts-motto'],
    'journey': ['ts-journey', 'ts-leg'],
    'apply': ['ts-apply'],
    'dock': ['ts-dock'],
    'preface': ['ts-preface'],
    'catalog': ['ts-catalog', 'ts-area', 'ts-tabs', 'ts-shelf', 'ts-course'],
}
# The light pages (In-House and, later, Home, About, Contact, Blog).
LIGHT = {
    'hero': ['lt-hero'],
    'statement': ['lt-statement'],
    'courses': ['lt-courses', 'lt-filter', 'lt-card'],
    'nudge': ['lt-nudge'],
    'reasons': ['lt-reasons', 'lt-reason'],
    'clients': ['lt-clients', 'lt-logos'],
    'faq': ['lt-faq'],
    'consult': ['lt-consult', 'lt-float'],
    'tagline': ['lt-tagline'],
    'plain': ['lt-plain'],
    'slider': ['lt-slider', 'lt-slide'],
    'intro': ['lt-intro'],
    'highlights': ['lt-highlights', 'lt-highlight'],
    'services': ['lt-services', 'lt-service', 'lt-bulb'],
    'stats': ['lt-stats', 'lt-stat'],
    'messages': ['lt-messages', 'lt-message'],
    'gallery': ['lt-gallery', 'lt-rail'],
    'posts': ['lt-posts'],
    'about': ['lt-about'],
    'social': ['lt-social'],
    'contact': ['lt-contact'],
    'companies': ['lt-companies', 'lt-company'],
    'blog': ['lt-blog'],
    'legal': ['lt-legal', 'lt-legal-head'],
    'pub': ['lt-pubhero', 'lt-pubwhy', 'lt-pubcourses', 'lt-pubrow', 'lt-pubyear', 'lt-pubband', 'lt-pubkicker', 'lt-gantt'],
    'ah': ['lt-ah'],
    'nd': ['lt-nd'],
    'rt': ['lt-rt'],
    'ln': ['lt-ln'],
    'nm': ['lt-nm'],
    'ng': ['lt-ng'],
    'ox': ['lt-ox'],
}
FAMILIES = {'strategy': COMPONENTS, 'light': LIGHT}
TITLES = {'strategy': 'Strategy pages', 'light': 'Light pages'}


def blocks(text):
    """Top-level pieces of a stylesheet: (leading comment and space, prelude, body or None)."""
    out, i, n = [], 0, len(text)
    while i < n:
        start = i
        while True:                                     # comments and space before the rule
            m = re.compile(r'\s+|/\*.*?\*/', re.S).match(text, i)
            if not m:
                break
            i = m.end()
        lead = text[start:i]
        if i >= n:
            out.append((lead, '', None))
            break
        j = text.index('{', i)
        prelude = text[i:j].strip()
        depth, k = 1, j + 1
        while depth:
            if text[k] == '{':
                depth += 1
            elif text[k] == '}':
                depth -= 1
            k += 1
        out.append((lead, prelude, text[j + 1:k - 1]))
        i = k
    return out


def owners(selector):
    found = [name for name, prefixes in COMPONENTS.items() if any(re.search(r'\.' + re.escape(p) + r'(?![\w])|\.' + re.escape(p) + r'[_-]|\*="' + re.escape(p) + r'-"', selector) for p in prefixes)]
    return found or ['']


def owner_of_keyframes(name):
    return next((c for c, prefixes in COMPONENTS.items() if any(name.startswith(p) for p in prefixes)), '')


def split_rule(prelude):
    """{owner: selector list} for one style rule."""
    parts, depth, cur = [], 0, ''
    for ch in prelude:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(cur.strip())
            cur = ''
        else:
            cur += ch
    parts.append(cur.strip())
    by = {}
    for selector in parts:
        for owner in owners(selector):
            by.setdefault(owner, []).append(selector)
    return by


def split(family):
    global COMPONENTS
    COMPONENTS = FAMILIES[family]
    text = open(os.path.join(CSS, 'src', family + '.css'), encoding='utf-8').read()
    files = {name: [] for name in [''] + list(COMPONENTS)}
    for lead, prelude, body in blocks(text):
        if body is None:
            continue
        lead = '\n\n' + lead.strip() + '\n' if lead.strip() else '\n\n'
        if prelude.startswith('@media'):
            inner = {}
            for lead2, prelude2, body2 in blocks(body):
                if body2 is None:
                    continue
                note = '\n\n\t' + lead2.strip() + '\n' if lead2.strip() else '\n\n'
                for owner, selectors in split_rule(prelude2).items():
                    inner.setdefault(owner, []).append(note + '\t' + ',\n\t'.join(selectors) + ' {' + body2.rstrip() + '\n\t}')
            for owner, rules in inner.items():
                files[owner].append(lead + prelude + ' {' + ''.join(rules).lstrip('\n').join(['\n', '\n']) + '}')
        elif prelude.startswith('@keyframes'):
            files[owner_of_keyframes(prelude.split()[1])].append(lead + prelude + ' {' + body + '}')
        elif prelude.startswith('@'):
            files[''].append(lead + prelude + ' {' + body + '}')
        else:
            for owner, selectors in split_rule(prelude).items():
                files[owner].append(lead + ',\n'.join(selectors) + ' {' + body + '}')
    os.makedirs(os.path.join(CSS, family), exist_ok=True)
    for name, rules in files.items():
        path = os.path.join(CSS, family + '.css' if not name else os.path.join(family, name + '.css'))
        head = '' if not name else f'/* {TITLES[family]}: component "{name}". Written by scripts/clean/split_css.py from assets/css/src/{family}.css; edit the source. */'
        out = (head + ''.join(rules)).strip() + '\n'
        if not name:
            out = out.replace(f' * Behaviour: assets/js/{family}.js', f' * Behaviour: assets/js/{family}.js\n * Written by scripts/clean/split_css.py from assets/css/src/{family}.css (edit the source); the components\n * of a page are in assets/css/{family}/<component>.css.', 1)
        open(path, 'w', encoding='utf-8').write(out)
        print(f'{len(out):7d}  {os.path.relpath(path, ROOT)}')


def main():
    for family in FAMILIES:
        split(family)


if __name__ == '__main__':
    main()
