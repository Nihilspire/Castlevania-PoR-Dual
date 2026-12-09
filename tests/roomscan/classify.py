#!/usr/bin/env python3
"""classify.py WORK [--all] [--truth]: for each flagged shot of a scan, which room layer runs out in
which side (--truth: only the sides sidetruth.py flagged).

From the `room` lines of the logs (each layer's x, scroll rate, width) and the shot's shift, with the
model of gpu3d/wide3d.c: the left side shows layer x from u0 - e - move to u0 - move, the right side
from u0 + 256 - move to u0 + 256 + e - move (u0 = -x, the layer x at the DS screen's column 0; move =
the layer's move at a room end, shift * rate). A side asking for layer x below 0 or past the layer's
width shows nothing of that layer there (DrawTiles has no tiles there): `L2<17` = layer 2 is 17
columns short on that side. Rate-0 layers one screen wide are `fixed` (a screen-fixed backdrop drawn
as a room layer). Prints per flagged shot: key, k, shift, flags, and the layers short per side."""
import glob
import json
import os
import re
import sys
from collections import Counter

work = sys.argv[1]
show_all = '--all' in sys.argv
only_truth = '--truth' in sys.argv
E = int(os.environ.get('SCAN_WIDE', '43'))   # the scan's width each side (0.36: SCAN_WIDE=16 for 3:2)
lay = {}
for f in glob.glob(os.path.join(work, 'logs', '*.log')):
    for ln in open(f, errors='replace'):
        m = re.match(r'room (\d+)_(\d+)_(\d+)_(\d+) state (\w+):(.*)', ln)
        if m:
            key = '%s:%s:%s' % m.group(1, 2, 3)
            L = re.findall(r'L(\d) x (-?[\d.]+) rate ([\d.]+) w (\d+) id (\d+) h (\d+) y (-?[\d.]+)', m.group(6))
            lay[(key, int(m.group(4)))] = [(int(a), float(b), float(c), int(d)) for a, b, c, d, _, _, _ in L]
shots = []
for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
    shots += json.load(open(f))
truth = {}
tp = os.path.join(work, 'truth.json')
if os.path.exists(tp):
    for t in json.load(open(tp)):
        truth[(t['key'], t['k'])] = t['flags']


def short(layers, shift):
    out = {'left': [], 'right': []}
    for i, x, rate, w in layers:
        u0 = -x
        move = shift * rate
        fixed = rate == 0 and w <= 256
        lo, hi = u0 - E + move, u0 + move
        if lo < -0.5:
            out['left'].append('L%d%s<%d' % (i, 'fixed' if fixed else '', round(min(E, -lo))))
        lo, hi = u0 + 256 + move, u0 + 256 + E + move
        if hi > w + 0.5:
            out['right'].append('L%d%s>%d' % (i, 'fixed' if fixed else '', round(min(E, hi - w))))
    return out


c = Counter()
for s in shots:
    fl = sorted(set(s.get('flags', []) + truth.get((s['key'], s['k']), [])))
    if not fl and not show_all:
        continue
    L = lay.get((s['key'], s['k']))
    if not L:
        continue
    sh = short(L, s['shift'])
    kinds = ('truth',) if only_truth else ('black', 'truth', 'seam')
    sides = [x for x in ('left', 'right') if any(f.endswith(x) for f in fl if f.startswith(kinds))]
    if not sides and not show_all:
        continue
    why = []
    for side in sides:
        if sh[side]:
            why.append(side + ': ' + ' '.join(sh[side]))
            c['explained-' + ('fixed' if any('fixed' in t for t in sh[side]) else 'parallax')] += 1
        else:
            c['unexplained-' + side] += 1
            why.append(side + ': -')
    print('%-9s k%-3d sh %4d cam %7s  %-60s %s' % (s['key'], s['k'], s['shift'], s.get('camx'), ' '.join(fl)[:60], ' | '.join(why)))
print(dict(c))
