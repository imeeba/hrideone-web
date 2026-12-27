"""Merges the page CSS of pages that share one design into one file, so visitors download it once.

Usage: python3 scripts/convert/merge_css.py <group>      e.g. courses  →  assets/css/pages/courses.css
Reads assets/css/pages/<group>__*.css, writes the union (each rule once, in its original order) and
removes the per-page files. The theme loads <group>.css for a page that has no file of its own.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, '..', '..', 'wp-content', 'themes', 'hri-theme', 'assets', 'css', 'pages')


def blocks(text):
    out, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                out.append(text[start:i + 1].strip())
                start = i + 1
    return [b for b in out if b]


def main(group):
    files = sorted(glob.glob(os.path.join(PAGES, group + '__*.css')))
    merged = []
    seen = set()
    for path in files:
        at = 0                                   # where the next new rule of this file goes
        for block in blocks(open(path).read()):
            if block in seen:
                at = merged.index(block) + 1
            else:
                merged.insert(at, block)
                seen.add(block)
                at += 1
    open(os.path.join(PAGES, group + '.css'), 'w').write('\n'.join(merged) + '\n')
    for path in files:
        os.remove(path)
    print(group, len(files), 'files →', len(merged), 'rules,', os.path.getsize(os.path.join(PAGES, group + '.css')), 'bytes')


if __name__ == '__main__':
    main(sys.argv[1])
