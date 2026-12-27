#!/usr/bin/env python3
"""shake.py [WIDTH | eu | ric] [take ...]: 0.65's four faults in WIDE at a room's end, measured in the driver.

  walls   the walls of Dark Academy and Forest of Doom must stand still while the wide view does (pixels that change a step)
  moon    Forgotten City's moon and sky must not move in a screen shake (the moon's left column in every frame)
  hud     the portrait's frame must stay whole in a shake down (runs hud_run refused)
  edge    the Treant's thump must leave no strip at the picture's edge (rows whose first column is unlike the second)

WIDTH 16, 26, 32 or 43 (43 if none); eu: the Europe release; ric: Richter's save (the sub-weapon box). About a minute.
POR_BUILD=~/por-work/b64 runs another driver (b64: 0.64's, which fails all four). Needs tests/roomscan's setup and
~/por-work/roomend/root. Frames in ~/por-work/shake (game art, local only), deleted at the end unless KEEP=1.
"""
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

H = os.path.expanduser('~/')
HERE = os.path.dirname(os.path.abspath(__file__))
C = sys.argv[1] if len(sys.argv) > 1 else '43'
X = int(C) if C.isdigit() else 43
W = H + 'por-work/shake/' + C + '_'
ROOT, LOAD, OFF = H + 'por-work/roomend/root', 1, 0
ENV = dict(os.environ)
if C == 'eu':
    ROOT, LOAD, OFF = H + 'por-work/eu/root', 6, 0x3520
    ENV['POR_ROM'] = H + 'por-work/eu/eu.nds'
if C == 'ric':
    ROOT = H + 'por-work/scan/rootric'


def shake(dx, dy):
    """the game's own shake (RAM-MAP.md): masks across and down, then 12 frames of it"""
    return ['poke 0x%08X %d\npoke 0x%08X %d\npoke 0x%08X 12\nrun 1' % (0x02111A56 + OFF, dx, 0x02111A57 + OFF, dy, 0x02111A55 + OFF)] + ['run 1'] * 15


WING = (['run 8 X', 'run 30'], ['run 1 UQ'] * 4 + ['run 1 U'] * 36)   # Charlotte swapped for Jonathan, then the Griffon Wing into the ceiling
TAKES = {   # name: kind, room and place, before, frames
    'academy': ('walls', '8 0 3 24 110', [], ['run 1 R'] * 125),
    'moon_l': ('moon', '4 0 26 24 110', [], shake(1, 0) + shake(3, 7)),
    'moon_r': ('moon', '4 0 2 744 110', [], shake(1, 0) + shake(3, 7)),
    'griffon': ('hud', '8 0 8 60 110', *WING),
    'down': ('hud', '8 0 8 60 110', [], shake(0, 7)),
    'treant3': ('edge', '7 1 3 24 110', [], ['run 1'] * 120),
    'treant14': ('edge', '7 1 14 24 160', [], ['run 1'] * 120),
}


def film(name):
    kind, room, pre, frames = TAKES[name]
    d = W + name
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(ROOT, d + '/root', symlinks=True)
    s = ['wide %d' % X, 'edges 1', 'border 3', 'load %d' % LOAD, 'run 4', 'god 1', 'phase 1', 'warp ' + room, 'settle 600 40'] + pre
    for i, a in enumerate(frames):
        s += [a, 'wshot %s/w%d.ppm' % (d, i)]
    open(d + '/s.txt', 'w').write('\n'.join(s) + '\n')
    r = subprocess.run(['bash', 'tests/roomscan/run.sh', d + '/s.txt', '-E', 'POR_WIDE_EDGELOG=1', '-E', 'POR_WIDE_HUDLOG=1'],
                       cwd=os.path.join(HERE, '../..'), env=dict(ENV, ROOT=d + '/root'), capture_output=True, text=True, errors='replace')
    n = len(frames)
    pics = [np.asarray(Image.open('%s/w%d.ppm' % (d, i)).convert('RGB')).astype(int) for i in range(n)]
    shift = [int(v) for v in re.findall(r'^wshot \S.* shift (-?\d+)', r.stdout, re.M)][-n:]
    if not os.environ.get('KEEP'):
        shutil.rmtree(d)
    return kind, pics, shift, r.stderr


def one(name):
    kind, p, shift, err = film(name)
    if kind == 'walls':     # rows clear of the player
        v = [int((np.abs(p[i][36:100] - p[i - 1][36:100]).sum(2) > 24).sum()) for i in range(2, len(p))
             if shift[i] and shift[i - 1] and shift[i] != shift[i - 1]]
        ok = bool(v) and np.median(v) < 60 and max(v) < 300
        say = 'pixels changed a step: median %d, most %d, %d steps' % (np.median(v), max(v), len(v)) if v else 'no steps'
    elif kind == 'moon':
        c = [np.nonzero(((q[34:44, :, 0] > 120) & (q[34:44, :, 1] < 90)).sum(0) >= 5)[0] for q in p]
        x = sorted({int(a.max()) for a in c if len(a)})   # its right side: a red enemy may stand at the left
        black = max(int((q[50:90].sum(2).max(0) < 12).sum()) for q in p)
        ok, say = bool(x) and x[-1] - x[0] <= 1 and black == 0, 'right side at %s, black columns %d' % (x, black)
    elif kind == 'hud':
        r = len(re.findall(r'hudrun .* no\n', err))
        ok, say = r == 0, 'runs refused %d' % r
    else:
        g = max(int((np.abs(q[60:150, 0] - q[60:150, 1]).sum(1) > 60).sum()) for q in p)
        ok, say = g <= 12, 'rows with a strip at the edge %d of 90' % g
    return ok, '%s %-9s %s: %s' % ('ok  ' if ok else 'FAIL', name, kind, say)


if __name__ == '__main__':
    names = sys.argv[2:] or [n for n in TAKES if C != 'eu' or n != 'griffon']   # Europe's test save has no Griffon Wing
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, names))
    print('\n'.join(s for _, s in res))
    sys.exit(0 if all(ok for ok, _ in res) else 1)
