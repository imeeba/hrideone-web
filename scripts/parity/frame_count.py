"""Count frame differences outside the language links (live has them, the block site does not yet)."""
import sys, glob, os
from PIL import Image
import numpy as np
base, cand = sys.argv[1], sys.argv[2]
tot = same = weak = strong = 0
for f in sorted(glob.glob(base + '/**/*.png', recursive=True)):
    g = f.replace(base, cand)
    if not os.path.exists(g): continue
    a = np.asarray(Image.open(f).convert('RGB')).astype(int); b = np.asarray(Image.open(g).convert('RGB')).astype(int)
    if a.shape != b.shape: print('SIZE', f); continue
    d = np.abs(a - b).max(axis=2); w = a.shape[1]
    if f.endswith('footer.png'): d[330:, w - 310:] = 0 if w > 400 else d[330:, w - 310:]; d[500:, 200:] = 0 if w < 400 else d[500:, 200:]
    if f.endswith('header.png') and w == 1440 and 'courses' not in f: d[:, 1071:1160] = 0
    tot += 1
    if d.max() == 0: same += 1
    elif (d > 40).sum() == 0: weak += 1; print('weak  ', f.replace(base, ''), (d > 0).sum(), 'px max', d.max())
    else: strong += 1; print('STRONG', f.replace(base, ''), (d > 0).sum(), 'px,', (d > 40).sum(), 'strong, max', d.max())
print(tot, 'pictures:', same, 'identical,', weak, 'weak,', strong, 'with strong pixels')
