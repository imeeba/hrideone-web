#!/usr/bin/env python3
"""Shrink the self-hosted web fonts: only the characters the site uses, no hinting.

Latin files keep Basic Latin plus the punctuation used on the site; Thai files keep the Thai block.
Fraunces keeps its optical-size axis (large headings need the fine cut) and weights 400 to 600
(headings use 500).
Run once after replacing a font file from Fontsource; it is idempotent.
Needs: pip install fonttools brotli
Usage: python3 scripts/subset-fonts.py
"""
import glob
import os
import subprocess

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wp-content/themes/hri-theme/assets/fonts")
# Must match RANGES in tokens/build.mjs (the @font-face unicode-range).
LATIN = "U+0020-007E,U+00A0-00FF,U+2013-2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+20AC,U+2122,U+2190-2193,U+2212"
THAI = "U+0E01-0E5B,U+200C-200D,U+25CC"
FEATURES = "kern,liga,ccmp,locl,mark,mkmk,calt"

before = after = 0
for path in sorted(glob.glob(f"{ROOT}/*/*.woff2")):
    tmp = path + ".tmp"
    size = os.path.getsize(path)
    source = path
    if "fraunces" in path:
        font = TTFont(path)
        weight = next((axis for axis in font["fvar"].axes if axis.axisTag == "wght"), None)
        if weight and (weight.minValue < 400 or weight.maxValue > 600):
            font = instancer.instantiateVariableFont(font, {"wght": (400, 600)})
            source = path + ".ttf"
            font.flavor = None
            font.save(source)
    chars = THAI if "-thai-" in os.path.basename(path) else LATIN
    subprocess.run(
        ["pyftsubset", source, f"--unicodes={chars}", "--flavor=woff2", f"--output-file={tmp}",
         f"--layout-features={FEATURES}", "--no-hinting", "--desubroutinize"],
        check=True,
    )
    if source != path:
        os.remove(source)
    new = os.path.getsize(tmp)
    if new < size:
        os.replace(tmp, path)
    else:
        os.remove(tmp)
        new = size
    before += size
    after += new
    print(f"{os.path.basename(path):28} {size:>7} -> {new:>7}")
print(f"total {before} -> {after}")
