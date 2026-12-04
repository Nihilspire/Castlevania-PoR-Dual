#!/usr/bin/env python3
"""sidetruth.py WORK [--out truth.json] [--room A:S:R]: each wide side against what the room really has there.

In a wide shot with camera c and shift s, picture column X shows room x = c + s + X - e (e = 43): what
a DS screen with its camera at c + s would show at column X - e. Another shot of the same room and row
(same vertical camera) whose own screen covered that x shows the real thing: for every layer moving
with the camera exactly, for parallax layers off by (1 - rate) times the two cameras' distance. So per
side: the share of pixels (rows 32-191, under the HUD) equal to the nearest other shot's screen, and
the same share for the middle's 43 columns next to that side measured the same way (the baseline: how
much parallax and moving things disturb it in this room). A side far below its baseline is drawn wrong.
Reads WORK/res/*.json (checkshots.py, with camx/camy) and the PNGs in WORK/png/AREA."""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

work = sys.argv[1]
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(work, 'truth.json')
only = sys.argv[sys.argv.index('--room') + 1] if '--room' in sys.argv else None
shots = []
for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
    shots += json.load(open(f))
byroom = {}
for r in shots:
    if only and r['key'] != only:
        continue
    byroom.setdefault(r['key'], []).append(r)

cache = {}


def img(r, game):
    a = r['key'].split(':')[0]
    p = os.path.join(work, 'png', a, r['base'] + ('_game.png' if game else '.png'))
    if p not in cache:
        cache.clear() if len(cache) > 400 else None
        cache[p] = np.asarray(Image.open(p).convert('RGB'), dtype=np.int16) if os.path.exists(p) else None
    return cache[p]


ROWS = slice(32, 192)
results = []
for key, rs in sorted(byroom.items()):
    rs = [r for r in rs if r.get('state') == '02' and 'camx' in r and r['W'] > 256]
    for r in rs:
        wide = img(r, False)
        if wide is None:
            continue
        e = (wide.shape[1] - 256) // 2
        view = r['camx'] + r['shift']
        # every shot of the room on the same row, itself too: at a room's end its own game screen
        # covers its sides (the wide view stopped, the game's camera went on)
        others = [o for o in rs if abs(o['camy'] - r['camy']) < 0.5]

        rates = sorted(set(r.get('rate') or [1.0])) or [1.0]

        def ref(lo, hi):
            """The shot whose game screen covers room x [lo, hi) (a side and the middle's columns
            next to it), the one nearest by camera; else the one covering most of [lo, hi)."""
            best = None
            for o in others:
                a, b = max(lo, o['camx']), min(hi, o['camx'] + 256)
                cov = max(0, b - a)
                d = abs(o['camx'] - lo)
                if cov > 0 and (best is None or (cov, -d) > best[0]):
                    best = ((cov, -d), o)
            return best[1] if best else None

        def measure(cols, o):
            """Share of pixels equal to the reference screen where a layer of this room would put
            them: picture column X shows layer i's x at the reference's column
            X - e + rate_i * (view - its camera) (each layer scrolls at its own rate); a pixel
            counts when it equals the reference at any layer's column. Far layers past anything the
            game's screen ever shows (beside a room's end) can't be confirmed so: read the sheets."""
            eq = tot = ncol = 0
            g = img(o, True) if o else None
            if g is None:
                return None, 0
            for X in cols:
                a = wide[ROWS, X]
                hit = np.zeros(a.shape[0], dtype=bool)
                seen = False
                for rate in rates:
                    col = int(round(X - e + rate * (view - o['camx'])))
                    if not 0 <= col < 256:
                        continue
                    seen = True
                    hit |= np.abs(a - g[ROWS, col]).sum(axis=-1) == 0
                if not seen:
                    continue
                eq += int(hit.sum())
                tot += a.shape[0]
                ncol += 1
            return (eq / tot if tot else None), ncol

        # the side and its baseline (the middle's 43 columns next to it) against the same screen
        ol = ref(view - e, view + e)
        orr = ref(view + 256 - e, view + 256 + e)
        lm, lc = measure(range(0, e), ol)
        rm, rc = measure(range(e + 256, wide.shape[1]), orr)
        lb, _ = measure(range(e, 2 * e), ol)
        rb, _ = measure(range(e + 256 - e, e + 256), orr)
        res = {'key': key, 'k': r['k'], 'base': r['base'], 'camx': r['camx'], 'camy': r['camy'], 'shift': r['shift'],
               'left': lm, 'left_cols': lc, 'left_base': lb, 'right': rm, 'right_cols': rc, 'right_base': rb,
               'rate': r.get('rate')}
        flags = []
        for side, m, c, b in (('left', lm, lc, lb), ('right', rm, rc, rb)):
            if m is None or b is None or c < e // 2:
                continue
            if m < b - 0.25 and m < 0.6:
                flags.append('truth-' + side)
        res['flags'] = flags
        results.append(res)
json.dump(results, open(out, 'w'))
n = len(results)
f = [x for x in results if x['flags']]
print('shots compared %d, sides below their room: %d in %d rooms' % (n, len(f), len({x['key'] for x in f})))
for x in f[:400]:
    print('%-9s k%-3d cam %7.1f,%6.1f sh %4d  left %s/%s (%d cols)  right %s/%s (%d cols)  rates %s  %s' % (
        x['key'], x['k'], x['camx'], x['camy'], x['shift'],
        None if x['left'] is None else round(x['left'], 2), None if x['left_base'] is None else round(x['left_base'], 2), x['left_cols'],
        None if x['right'] is None else round(x['right'], 2), None if x['right_base'] is None else round(x['right_base'], 2), x['right_cols'],
        x['rate'], ' '.join(x['flags'])))
