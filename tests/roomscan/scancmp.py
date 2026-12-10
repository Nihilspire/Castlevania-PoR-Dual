#!/usr/bin/env python3
"""scancmp.py OLD NEW [N] (Dec 9, the side_copy port from Order of Ecclesia Dual 0.8): two scans of ONE width (WORK
dirs of scan.py, e.g. ~/por-work/scan/w16 and ~/por-work/scan/f16) from two builds, shot by shot, pixel for pixel.

The scan is deterministic: the same script on the same states gives the same game frames, so each shot's game screen
must be identical in both (a shot whose game screen differs is another frame and only counted). Where the game screens
agree, any pixel of the wide picture that differs is the change's doing. Prints those shots, most pixels first, with
where they lie (left side, middle, right side; the rows and columns they span), and writes NEW/changed.json (for
scansheet.py). N (default 40) limits the list.

  python3 tests/roomscan/scancmp.py ~/por-work/scan/w16 ~/por-work/scan/f16
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image


def load(d):
    m = {}
    for f in glob.glob(os.path.join(d, 'res', '*.json')):
        for s in json.load(open(f)):
            m[(s['key'], s['k'])] = s
    return m


def img(d, s, game=False):
    p = os.path.join(d, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16) if os.path.exists(p) else None


def order(k):
    return tuple(int(v) for v in k[0].split(':')), k[1]


def main():
    do, dn = sys.argv[1], sys.argv[2]
    top = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    O, N = load(do), load(dn)
    only_old = sorted(set(O) - set(N), key=order)
    only_new = sorted(set(N) - set(O), key=order)
    same = other = nopic = 0
    rows = []
    for key in sorted(set(O) & set(N), key=order):
        so, sn = O[key], N[key]
        wo, wn = img(do, so), img(dn, sn)
        go, gn = img(do, so, True), img(dn, sn, True)
        if wo is None or wn is None or go is None or gn is None:
            nopic += 1
            continue
        if go.shape != gn.shape or not np.array_equal(go, gn) or so['shift'] != sn['shift']:
            other += 1
            continue
        if wo.shape == wn.shape and np.array_equal(wo, wn):
            same += 1
            continue
        if wo.shape != wn.shape:
            rows.append((10 ** 9, key, so['shift'], 'sizes differ', 0, 0, 0, None))
            continue
        e = (wo.shape[1] - 256) // 2
        d = np.abs(wo - wn).sum(-1) > 0
        ys, xs = np.where(d)
        rows.append((int(d.sum()), key, so['shift'], 'changed', int(d[:, :e].sum()), int(d[:, e:e + 256].sum()),
                     int(d[:, e + 256:].sum()), (int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max()))))
    rows.sort(key=lambda r: (-r[0], order(r[1])))
    print('shots in both %d: wide picture identical %d, changed %d; game screen differs (another frame) %d; '
          'no picture %d; only in OLD %d, only in NEW %d'
          % (len(set(O) & set(N)), same, len(rows), other, nopic, len(only_old), len(only_new)))
    for n, k, sh, what, l, m, r, box in rows[:top]:
        if box is None:
            print('  %-10s k%-3d shift %4d  %s' % (k[0], k[1], sh, what))
        else:
            print('  %-10s k%-3d shift %4d  %6d px (left %d, middle %d, right %d)  rows %d-%d cols %d-%d'
                  % (k[0], k[1], sh, n, l, m, r, box[0], box[1], box[2], box[3]))
    json.dump([{'key': k[0], 'k': k[1], 'shift': sh, 'px': n, 'left': l, 'middle': m, 'right': r, 'box': box}
               for n, k, sh, what, l, m, r, box in rows], open(os.path.join(dn, 'changed.json'), 'w'))


if __name__ == '__main__':
    main()
