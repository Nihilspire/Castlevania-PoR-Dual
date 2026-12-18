#!/usr/bin/env python3
"""hudcmp.py OLD NEW (0.48): two scans of one width (scan.py WORK dirs), the HUD moved in NEW only: every pixel that
differs, shot by shot, must lie in the HUD's rows (0-33) left of the HUD's old right end (picture column e + 192).

As scancmp.py: a shot whose game screen differs between the scans is another frame and only counted. Prints how many
shots changed, how many pixels lie outside the HUD's box (must be 0), and the shots with any, worst first; with no
outside pixel, the HUD's box differs only where the HUD moved, so the rest of each picture is as before."""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

ROWS, COLS = 34, 192   # gpu2d/wide.h POR_HUD_ROWS / POR_HUD_COLS


def load(d):
    m = {}
    for f in glob.glob(os.path.join(d, 'res', '*.json')):
        for s in json.load(open(f)):
            m[(s['key'], s['k'])] = s
    return m


def img(d, s, game=False):
    p = os.path.join(d, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16) if os.path.exists(p) else None


old, new = sys.argv[1], sys.argv[2]
A, B = load(old), load(new)
same = other = changed = missing = 0
bad = []
for key in sorted(set(A) & set(B)):
    a, b = A[key], B[key]
    ga, gb = img(old, a, True), img(new, b, True)
    wa, wb = img(old, a), img(new, b)
    if ga is None or gb is None or wa is None or wb is None:
        missing += 1
        continue
    if ga.shape != gb.shape or (ga != gb).any():
        other += 1
        continue
    if wa.shape != wb.shape:
        bad.append((10 ** 9, key, 'size'))
        continue
    d = (wa != wb).any(axis=-1)
    if not d.any():
        same += 1
        continue
    changed += 1
    e = (wa.shape[1] - 256) // 2
    box = np.zeros_like(d)
    box[:ROWS, :e + COLS] = True
    out = int((d & ~box).sum())
    if out:
        ys, xs = np.nonzero(d & ~box)
        bad.append((out, key, 'rows %d-%d cols %d-%d' % (ys.min(), ys.max(), xs.min(), xs.max())))
print('%s -> %s: %d shots compared; %d the same, %d changed (all inside the HUD box: %s); %d another frame, %d missing'
      % (os.path.basename(old.rstrip('/')), os.path.basename(new.rstrip('/')), same + changed + len([b for b in bad if b[2] == 'size']),
         same, changed, 'yes' if not bad else 'NO, %d shots' % len(bad), other, missing))
for n, key, where in sorted(bad, reverse=True)[:30]:
    print('  %-9s k%-3d %6d px outside: %s' % (key[0], key[1], n, where))
