#!/usr/bin/env python3
"""endcmp.py OLD NEW [N]: at a room's end, two scans of the same width against the game's own screen (after Order of
Ecclesia Dual 0.8's tests/roomscan/endcmp.py; Portrait of Ruin's HUD rows left out).

`checkshots.py` compares the wide picture with the game's screen only at shift 0. At a room's end (shift not 0) the
game's screen sits at column e - shift of the picture, and far layers are off there by design ((1 - rate) x shift),
so the two can't be required to match; but a change to WIDE should bring them closer, never further apart. Per shot
with a shift: the pixels where the picture's columns over the game's screen differ from it, rows 40 down (the HUD,
rows 0-39, stays at its DS place in the picture, so it sits the shift away from the game's), in OLD and in NEW; then
the shots that got closer and the ones that got further, most changed first.

  python3 tests/roomscan/endcmp.py ~/por-work/scan/w16 ~/por-work/scan/f16 20
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

HUD_ROWS = 40


def load(d):
    m = {}
    for f in glob.glob(os.path.join(d, 'res', '*.json')):
        for s in json.load(open(f)):
            m[(s['key'], s['k'])] = s
    return m


def pics(d, s):
    p = os.path.join(d, 'png', s['key'].split(':')[0], s['base'])
    if not (os.path.exists(p + '.png') and os.path.exists(p + '_game.png')):
        return None, None
    return (np.asarray(Image.open(p + '.png').convert('RGB')).astype(int),
            np.asarray(Image.open(p + '_game.png').convert('RGB')).astype(int))


def off(w, g, shift):
    e = (w.shape[1] - 256) // 2
    gx = min(max(e - shift, 0), 2 * e)
    return int((np.abs(w[HUD_ROWS:, gx:gx + 256] - g[HUD_ROWS:]).sum(-1) > 0).sum())


def main():
    do, dn = sys.argv[1], sys.argv[2]
    top = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    O, N = load(do), load(dn)
    rows = []
    other = 0
    for key in sorted(O, key=lambda k: (tuple(int(v) for v in k[0].split(':')), k[1])):
        so, sn = O[key], N.get(key)
        if sn is None or so['shift'] == 0 or so['shift'] != sn['shift']:
            continue
        wo, go = pics(do, so)
        wn, gn = pics(dn, sn)
        if wo is None or wn is None:
            continue
        if not np.array_equal(go, gn):
            other += 1
            continue
        a, b = off(wo, go, so['shift']), off(wn, gn, sn['shift'])
        rows.append((b - a, a, b, '%s/%d' % key, so['shift']))
    closer = [r for r in rows if r[0] < 0]
    further = [r for r in rows if r[0] > 0]
    print("room-end shots %d: closer to the game's screen %d, further %d, the same %d (another frame: %d)"
          % (len(rows), len(closer), len(further), len(rows) - len(closer) - len(further), other))
    for name, part in (('closer', sorted(closer)), ('further', sorted(further, reverse=True))):
        if part:
            print(name + ':')
        for dlt, a, b, k, sh in part[:top]:
            print('  %-10s shift %4d  %6d -> %6d' % (k, sh, a, b))


if __name__ == '__main__':
    main()
