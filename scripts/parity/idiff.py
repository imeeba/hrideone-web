"""idiff.py <baseline-dir> <candidate-dir> [name...] [--out=dir] : pixel diff of two shot.py captures.

A shot passes only when both pictures have the same size and no pixel differs. For every shot that fails,
a picture with baseline, candidate and the differing pixels in red is written to --out (default /tmp/idiff).
Exit code 1 when anything fails.

The last line also counts the failures that are no larger than what two captures of the same live page
differ by (same size, at most NOISE of the pixels; measured live against live on 28 Dec 2026, see
docs/CLEAN-BLOCKS.md lesson 15). That count is information, not a pass.
"""
import os
import sys

import numpy as np
from PIL import Image


NOISE = 0.003


def load(path):
    return np.asarray(Image.open(path).convert('RGB'), dtype=np.int16)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--out=')), '/tmp/idiff')
    quiet = '--fails' in sys.argv
    base, cand = args[0], args[1]
    names = args[2:] or sorted(os.listdir(base))
    total = bad = small = 0
    for name in names:
        for w in sorted(os.listdir(os.path.join(base, name)), key=lambda x: -int(x) if x.isdigit() else 0):
            d = os.path.join(base, name, w)
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                total += 1
                pb, pc = os.path.join(d, f), os.path.join(cand, name, w, f)
                if not os.path.exists(pc):
                    bad += 1
                    print(f'MISSING  {name} {w} {f}')
                    continue
                a, b = load(pb), load(pc)
                if a.shape != b.shape:
                    bad += 1
                    print(f'SIZE     {name} {w} {f}  baseline {a.shape[1]}x{a.shape[0]}  candidate {b.shape[1]}x{b.shape[0]}')
                    h, wd = max(a.shape[0], b.shape[0]), a.shape[1] + b.shape[1] + 10
                    canvas = np.full((h, wd, 3), 255, dtype=np.uint8)
                    canvas[:a.shape[0], :a.shape[1]] = a
                    canvas[:b.shape[0], a.shape[1] + 10:] = b
                else:
                    delta = np.abs(a - b).max(axis=2)
                    n = int((delta > 0).sum())
                    if n == 0:
                        if not quiet:
                            print(f'ok       {name} {w} {f}')
                        continue
                    bad += 1
                    small += n <= NOISE * delta.size
                    big = int((delta > 24).sum())
                    ys, xs = np.nonzero(delta)
                    print(f'DIFF     {name} {w} {f}  {n} px ({100 * n / delta.size:.2f}%), {big} px strong, max {int(delta.max())}, box x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
                    mark = b.astype(np.uint8).copy()
                    mark[delta > 0] = (255, 0, 0)
                    canvas = np.concatenate([a.astype(np.uint8), np.full((a.shape[0], 10, 3), 255, np.uint8), b.astype(np.uint8), np.full((a.shape[0], 10, 3), 255, np.uint8), mark], axis=1)
                os.makedirs(os.path.join(out, name, w), exist_ok=True)
                Image.fromarray(canvas).save(os.path.join(out, name, w, f))
    print(f'\n{total - bad} of {total} shots identical, {bad} differ ({small} of them within live\'s own repeat noise)')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
