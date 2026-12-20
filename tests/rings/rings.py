#!/usr/bin/env python3
"""rings.py [usa|eu] [walls|place|gauge]: the Eye for Decay's rings at the breakable walls (Dec 20, for 0.62). README.md here.

walls: the Eye worn (head slot 1) by both players, every room with a breakable wall (special object 0x3B, 36 of them)
       entered with the walls' broken marks cleared; the core must draw rings in each (POR_LINES=1 logs every line).
place: the three walls at a room's end and one in the middle, in WIDE, filmed with the rings and without
       (POR_NO_LINES=1; the game is deterministic, so what differs is the rings): their centre must be the wall.
gauge: Charlotte charging a spell at both ends of a room, in the middle and high in the picture, in WIDE: the gauge
       must stand over her, and its outline flash white and red once full.
WSL python3; a minute or two each. Pictures (game art) and logs stay in ~/por-work/rings."""
import os
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
POR = os.path.normpath(os.path.join(HERE, '..', '..'))
W = os.environ.get('POR_WORK', os.path.expanduser('~/por-work'))
EYE = [0x02112182, 0x021121EE]                      # head slots: Jonathan, Charlotte (u16, 1 = Eye for Decay)
BROKEN = range(0x02111BA0, 0x02111BAC)              # the misc flags with the walls' broken marks
# area, sector, room, the wall's x and y, the room's width in screens
WALLS = [tuple(int(v) for v in w.split(':')) for w in """
0:0:10:16:288:1 0:1:4:24:344:2 0:1:19:16:672:2 0:2:9:384:184:4 0:2:20:1000:136:4 0:2:23:128:184:2 0:4:7:248:96:1
0:4:13:696:232:3 0:6:4:128:16:2 0:7:1:240:2016:1 0:7:11:16:288:1 0:7:22:240:288:1 0:8:2:8:864:1 0:8:12:1152:8:8
0:9:2:128:8:1 0:9:3:496:40:2 0:10:7:16:288:1 1:0:12:128:760:2 1:0:13:240:288:1 1:1:4:1664:16:12 1:2:8:384:760:2
1:2:18:128:8:2 2:0:1:640:16:12 2:1:3:384:184:4 2:1:5:240:288:1 2:2:7:128:760:2 2:2:18:496:144:2 5:0:9:248:96:1
5:1:2:344:280:3 6:0:8:40:40:1 7:0:11:24:136:1 7:1:12:40:136:2 7:2:10:640:8:3 8:0:1:168:232:1 8:2:9:152:216:2
8:2:11:248:336:1""".split()]
PLACE = [((0, 1, 4, 24, 344, 2), 94), ((0, 4, 13, 696, 232, 3), 700), ((0, 2, 20, 1000, 136, 4), 980),
         ((2, 1, 3, 384, 184, 4), 454)]             # the wall, the player's x
WIDE, EXTRA = 342, 43
GAUGE = [('the left end', 60, 344), ('the right end', 452, 344), ('the middle', 256, 344), ('the left end, high up', 60, 100)]
FRAME = (252, 220, 172)                             # the gauge's frame, its long sides


def run(name, lines, region, env):
    out = os.path.join(W, 'rings', region, name)
    shutil.rmtree(out, ignore_errors=True)
    src = os.path.join(W, 'eu/root') if region == 'eu' else os.path.join(W, 'scan/root')
    shutil.copytree(src, out + '/root')
    script = os.path.join(out, 's.txt')
    with open(script, 'w') as f:
        f.write('\n'.join(lines).replace('OUT/', out + '/') + '\nquit\n')
    e = dict(os.environ, POR_QEMU_ENV=env)
    if region == 'eu':
        e['POR_ROM'] = os.path.join(W, 'eu/eu.nds')
    p = subprocess.run(['bash', 'tools/drive.sh', script, out + '/root'], cwd=POR, env=e, capture_output=True,
                       text=True, errors='replace')
    shutil.rmtree(out + '/root')
    txt = p.stdout + p.stderr
    return out, txt, p


def start(shift):
    return ['load 1', 'run 30', 'god 1', 'phase 1'] + ['poke 0x%08x 1 2' % (a + shift) for a in EYE] + ['wide 43', 'edges 1']


def enter(w, px, shift):
    y = w[4] if w[4] > 30 else 120                  # a wall in the ceiling: stand below it
    return ['poke 0x%08x 0' % (a + shift) for a in BROKEN] + ['warp %d %d %d %d %d' % (w[0], w[1], w[2], px, y), 'settle 600 0']


def walls(region, shift):
    bad = 0
    for w in WALLS:
        width = w[5] * 256
        px = max(24, min(width - 24, w[3] + (70 if w[3] < width // 2 else -70)))
        _, txt, _ = run('walls', start(shift) + enter(w, px, shift) + ['run 130'], region, '-E POR_LINES=1')
        n = len(re.findall(r'^line .* tex 20000000 attr 00..80c0', txt, re.M))
        if not n:
            bad += 1
        print('%-4s %d:%d:%d wall at %d,%d: %d pieces of ring drawn%s' % (region, *w[:5], n, '' if n else '  FAIL'), flush=True)
    return bad


def centre(d):
    """the centre of the concentric circles in a mask: where the distances to it pile up the most"""
    ys, xs = np.nonzero(d)
    best = (-1, 0, 0)
    for cy in range(-40, 232, 2):
        for cx in range(-40, WIDE + 40, 2):
            h = np.bincount(np.round(np.hypot(xs - cx, ys - cy)).astype(int), minlength=600)
            s = float((h[6:].astype(float) ** 2).sum())
            if s > best[0]:
                best = (s, cx, cy)
    for cy in range(best[2] - 2, best[2] + 3):
        for cx in range(best[1] - 2, best[1] + 3):
            h = np.bincount(np.round(np.hypot(xs - cx, ys - cy)).astype(int), minlength=600)
            s = float((h[6:].astype(float) ** 2).sum())
            if s > best[0]:
                best = (s, cx, cy)
    return best[1], best[2]


def place(region, shift):
    bad = 0
    for w, px in PLACE:
        shots = ['run 6\nwshot OUT/w%02d.ppm' % i for i in range(22)]
        lines = start(shift) + enter(w, px, shift) + shots
        a, _, _ = run('on', lines, region, '')
        b, _, _ = run('off', lines, region, '-E POR_NO_LINES=1')
        left = min(max(px - WIDE // 2, 0), w[5] * 256 - WIDE)      # the wide picture's left edge in the room
        want, got = w[3] - left, []
        for i in range(22):
            p, q = (np.asarray(Image.open('%s/w%02d.ppm' % (d, i))).astype(int) for d in (a, b))
            m = np.abs(p - q).max(2) > 0
            if m.sum() > 150:
                got.append(centre(m)[0])
        mid = float(np.median(got)) if got else None
        ok = mid is not None and abs(mid - want) <= 3
        bad += not ok
        print('%-4s %d:%d:%d the wall at x %d of the wide picture, the rings round x %s (%d pictures)%s' % (
            region, *w[:3], want, mid, len(got), '' if ok else '  FAIL'), flush=True)
    return bad


def gauge_at(im):
    """the gauge's frame in a picture: its two long sides, the same colour over 30 px or more, 3 rows apart"""
    m = (np.abs(im.astype(int) - FRAME).max(2) <= 4)
    for y in range(m.shape[0] - 3):
        x = 0
        while x < m.shape[1]:
            if not m[y, x]:
                x += 1
                continue
            e = x
            while e < m.shape[1] and m[y, e]:
                e += 1
            if 30 <= e - x <= 40 and m[y + 3, x:e].all():
                return x, e, y
            x = e
    return None


def gauge(region, shift):
    """0:1:4, two screens wide. Her second weapon slot gets spell 46, MP to spare, then Up and the button held."""
    bad = 0
    for name, px, py in GAUGE:
        lines = ['load 1', 'run 30', 'god 1', 'phase 1', 'wide 43', 'edges 1', 'warp 0 1 4 %d %d' % (px, py), 'settle 600 0',
                 'poke 0x%08x 46 2' % (0x021121EA + shift), 'poke 0x%08x 999 2' % (0x02112170 + shift), 'run 60', 'where',
                 'run 2 U', 'run 20 UY', 'wshot OUT/a.ppm']
        lines += ['run 1 UY\nwshot OUT/f%02d.ppm' % i for i in range(70)]
        out, txt, _ = run('gauge', lines, region, '')
        her = re.findall(r'^where .*', txt, re.M)
        at = gauge_at(np.asarray(Image.open(out + '/a.ppm')))
        left = min(max(px - WIDE // 2, 0), 512 - WIDE)
        seen = set()
        for i in range(70):
            if at:
                c = tuple(int(v) for v in np.asarray(Image.open('%s/f%02d.ppm' % (out, i)))[at[2], at[0] + 10])
                seen |= {'white'} if c == (252, 252, 252) else {'red'} if c == (252, 0, 0) else set()
        off = None if at is None else (at[0] + at[1]) / 2 - (px - left)
        ok = off is not None and abs(off) <= 4 and seen == {'white', 'red'}
        bad += not ok
        print('%-4s %s (%d,%d): her at x %d of the wide picture, the gauge %s off her, row %s, its flash %s%s  %s' % (
            region, name, px, py, px - left, off, at and at[2], '+'.join(sorted(seen)) or 'never', '' if ok else '  FAIL',
            her[-1] if her else ''), flush=True)
    return bad


if __name__ == '__main__':
    todo = sys.argv[1:] or ['usa', 'eu', 'walls', 'place', 'gauge']
    regions = [r for r in ('usa', 'eu') if r in todo] or ['usa', 'eu']
    parts = [p for p in ('walls', 'place', 'gauge') if p in todo] or ['walls', 'place', 'gauge']
    bad = 0
    for r in regions:
        for p in parts:
            bad += globals()[p](r, 0x3520 if r == 'eu' else 0)
    print('FAIL: %d' % bad if bad else 'all passed')
    sys.exit(bad != 0)