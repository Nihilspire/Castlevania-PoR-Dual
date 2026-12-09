#!/usr/bin/env python3
"""widthnear.py BIG SMALL (0.36): for the shift-0 shots whose narrow picture differs from the wide one's middle columns
(SMALL/cropdiff.json from widthcrop.py), the share of differing pixels that equal the wide picture one pixel away (left,
right, up or down): a rasterizer's rounding at a clipped edge, against anything else (missing or wrong things)."""
import glob, json, os, sys
import numpy as np
from PIL import Image

big, small = sys.argv[1], sys.argv[2]
def shots(w):
    d = {}
    for f in glob.glob(os.path.join(w, 'res', '*.json')):
        for s in json.load(open(f)):
            d[(s['key'], s['k'])] = s
    return d
B, S = shots(big), shots(small)
def png(w, s):
    return np.asarray(Image.open(os.path.join(w, 'png', s['key'].split(':')[0], s['base'] + '.png')).convert('RGB'), dtype=np.int16)
L = json.load(open(os.path.join(small, 'cropdiff.json'))).get('shift 0', [])
tot = near = 0
worst = []
for key, k, n, d in L:
    s, b = S[(key, k)], B[(key, k)]
    a, w = png(small, s), png(big, b)
    W = a.shape[1]
    c = w[:, d:d + W]
    m = np.abs(a - c).sum(axis=-1) > 0
    ok = np.zeros_like(m)
    for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        sh = np.roll(np.roll(w, dy, axis=0), dx, axis=1)[:, d:d + W]
        ok |= (np.abs(a - sh).sum(axis=-1) == 0)
    far = m & ~ok
    tot += int(m.sum()); near += int((m & ok).sum())
    worst.append((int(far.sum()), int(m.sum()), key, k))
worst.sort(reverse=True)
print('shift-0 shots that differ: %d; differing pixels %d, of which equal to the 16:9 picture one pixel away: %d (%.1f%%)'
      % (len(L), tot, near, 100.0 * near / max(1, tot)))
print('most pixels with no match one pixel away:')
for f, m, key, k in worst[:15]:
    print('  %-9s k%-3d %4d of %4d' % (key, k, f, m))
