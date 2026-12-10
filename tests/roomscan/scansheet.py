#!/usr/bin/env python3
"""scansheet.py OLD NEW OUTDIR [KEY/K ...]: a picture per shot scancmp.py found changed (NEW/changed.json; or the
shots named, e.g. 0:7:1/4), at 2x: the OLD wide picture, the NEW one, the NEW one greyed with the changed pixels in
red, and the game's own screen at its place in the picture (column e - shift). Lines mark the side / middle seams.
Game art: OUTDIR goes under the project's Renders folder only.

  python3 tests/roomscan/scansheet.py ~/por-work/scan/w16 ~/por-work/scan/f16 "<Renders>/strips/w16"
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw


def load(d):
    m = {}
    for f in glob.glob(os.path.join(d, 'res', '*.json')):
        for s in json.load(open(f)):
            m[(s['key'], s['k'])] = s
    return m


def img(d, s, game=False):
    p = os.path.join(d, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.uint8)


def main():
    do, dn, out = sys.argv[1], sys.argv[2], sys.argv[3]
    O, N = load(do), load(dn)
    if len(sys.argv) > 4:
        want = [(a.split('/')[0], int(a.split('/')[1])) for a in sys.argv[4:]]
    else:
        want = [(c['key'], c['k']) for c in json.load(open(os.path.join(dn, 'changed.json')))]
    os.makedirs(out, exist_ok=True)
    for key in want:
        so, sn = O[key], N[key]
        wo, wn, g = img(do, so), img(dn, sn), img(dn, sn, True)
        H, W = wn.shape[:2]
        e = (W - 256) // 2
        d = np.abs(wo.astype(int) - wn.astype(int)).sum(-1) > 0
        grey = (wn.astype(int).mean(-1, keepdims=True) * 0.45).astype(np.uint8).repeat(3, -1)
        grey[d] = (255, 0, 0)
        gp = np.zeros_like(wn)
        gx = min(max(e - sn['shift'], 0), 2 * e)
        gp[:, gx:gx + 256] = g
        gap = 6
        sheet = np.full((4 * H + 3 * gap, W, 3), 40, np.uint8)
        for i, a in enumerate((wo, wn, grey, gp)):
            sheet[i * (H + gap):i * (H + gap) + H] = a
        im = Image.fromarray(sheet).resize((2 * W, 2 * sheet.shape[0]), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        for i in range(4):
            y0, y1 = 2 * i * (H + gap), 2 * (i * (H + gap) + H) - 1
            for x in (e, e + 256):
                dr.line([(2 * x, y0), (2 * x, y0 + 6)], fill=(255, 255, 0))
                dr.line([(2 * x, y1 - 6), (2 * x, y1)], fill=(255, 255, 0))
        name = '%s_%d.png' % (key[0].replace(':', '_'), key[1])
        im.save(os.path.join(out, name))
        print('%s: %d px changed, shift %d' % (name, int(d.sum()), sn['shift']))


if __name__ == '__main__':
    main()
