#!/usr/bin/env python3
"""Fetches the font files the live sites get from Google Fonts and writes theme.json of both themes.

    python3 sister-sites/scripts/fonts.py

The files are the very ones live uses, so text is drawn the same; served from the theme, no visitor data goes to Google.
"""
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
PLEX = ('IBM Plex Sans Thai', 'IBM+Plex+Sans+Thai:wght@400;500;600;700', {'thai', 'latin', 'latin-ext'})
SITES = {
    'one7ai': {
        'fonts': [PLEX, ('Space Grotesk', 'Space+Grotesk:wght@400;500;600', {'latin', 'latin-ext'}), ('Poppins', 'Poppins:wght@800', {'latin'})],
        'preload': [('IBM Plex Sans Thai', '400', 'thai'), ('Space Grotesk', '400', 'latin')],
        'palette': [('ground', 'พื้นหลัก', '#0C0A0A'), ('raised', 'พื้นยก', '#171313'), ('text', 'ข้อความ', '#F1ECEB'), ('soft', 'ข้อความรอง', '#CFC6C4'), ('accent', 'แดงแบรนด์', '#EE3524'), ('button', 'แดงปุ่ม', '#E02B1B'), ('accent-light', 'แดงอ่อน', '#FF6250'), ('white', 'ขาว', '#FFFFFF')],
    },
    'tenx': {
        'fonts': [PLEX, ('Sora', 'Sora:wght@400;500;600', {'latin', 'latin-ext'})],
        'preload': [('IBM Plex Sans Thai', '400', 'thai'), ('Sora', '400', 'latin')],
        'palette': [('ground', 'พื้นหลัก', '#19191B'), ('raised', 'พื้นยก', '#242427'), ('deep', 'พื้นท้ายเว็บ', '#111112'), ('text', 'ข้อความ', '#EDEDEF'), ('soft', 'ข้อความรอง', '#C6C6CB'), ('accent', 'เหลืองแบรนด์', '#F8BB19'), ('white', 'ขาว', '#FFFFFF')],
    },
}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60) as r:
        return r.read()


for site, conf in SITES.items():
    folder = os.path.join(ROOT, 'themes', site, 'assets', 'fonts')
    os.makedirs(folder, exist_ok=True)
    families = []
    for family, query, keep in conf['fonts']:
        css = get(f'https://fonts.googleapis.com/css2?family={query}&display=swap').decode()
        faces, files = {}, {}
        for subset, body in re.findall(r'/\* ([\w-]+) \*/\s*@font-face \{(.*?)\}', css, re.S):
            if subset not in keep:
                continue
            url = re.search(r'url\((.*?)\)', body).group(1)
            weight = re.search(r'font-weight: (\d+)', body).group(1)
            files.setdefault((subset, url), []).append((weight, re.search(r'unicode-range: (.*?);', body).group(1)))
        for (subset, url), uses in files.items():
            weights = [w for w, _ in uses]
            name = f"{family.lower().replace(' ', '-')}-{subset}-{weights[0]}.woff2"
            if any(family == f and w in weights and subset == s for f, w, s in conf['preload']):
                name = 'preload-' + name
            with open(os.path.join(folder, name), 'wb') as out:
                out.write(get(url))
            # One file that serves several weights is a variable font.
            faces[name] = {'fontFamily': family, 'fontStyle': 'normal', 'fontWeight': weights[0] if len(weights) == 1 else f'{weights[0]} {weights[-1]}',
                           'fontDisplay': 'swap', 'src': [f'file:./assets/fonts/{name}'], 'unicodeRange': uses[0][1]}
        slug = {'IBM Plex Sans Thai': 'body', 'Poppins': 'wordmark'}.get(family, 'title')
        stack = f'"{family}", sans-serif' if slug != 'title' else f'"{family}", "IBM Plex Sans Thai", sans-serif'
        families.append({'slug': slug, 'name': family, 'fontFamily': stack, 'fontFace': list(faces.values())})
    theme = {
        '$schema': 'https://schemas.wp.org/trunk/theme.json',
        'version': 3,
        'settings': {
            'appearanceTools': False,
            'useRootPaddingAwareAlignments': False,
            'color': {'custom': False, 'customDuotone': False, 'customGradient': False, 'defaultDuotone': False, 'defaultGradients': False, 'defaultPalette': False, 'duotone': [], 'gradients': [],
                      'palette': [{'slug': s, 'name': n, 'color': c} for s, n, c in conf['palette']]},
            'typography': {'customFontSize': False, 'defaultFontSizes': False, 'dropCap': False, 'fontStyle': False, 'fontWeight': False, 'letterSpacing': False, 'lineHeight': False, 'textDecoration': False, 'fontSizes': [], 'fontFamilies': families},
            'spacing': {'blockGap': None, 'customSpacingSize': False, 'defaultSpacingSizes': False, 'margin': False, 'padding': False},
            'border': {'color': False, 'radius': False, 'style': False, 'width': False},
            'shadow': {'defaultPresets': False},
            'layout': {'contentSize': '1240px', 'wideSize': '1240px'},
        },
        'customTemplates': [{'name': 'page-sections', 'title': 'หน้าแบบเต็มจอ (ส่วนต่อส่วน)', 'postTypes': ['page']}],
        'templateParts': [{'name': 'header', 'title': 'ส่วนหัว', 'area': 'header'}, {'name': 'footer', 'title': 'ส่วนท้าย', 'area': 'footer'}],
    }
    json.dump(theme, open(os.path.join(ROOT, 'themes', site, 'theme.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent='\t')
    print(site, len(os.listdir(folder)), 'files', sum(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder)) // 1024, 'KB')
