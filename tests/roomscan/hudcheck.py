#!/usr/bin/env python3
"""hudcheck.py WORK [--out hud.json] [--still]: the HUD (HP/MP bars, the partner's portrait) where it belongs in
every wide shot, whatever the shift.

The HUD's own pixels are found from the scan itself: over the game screens of up to 600 shots in play,
the pixels of rows 0-39 that keep one colour in at least 90% of them (the frames and portrait; the bars'
contents and the room behind change). In each wide shot those pixels (DS column x at picture column x + hx)
must equal the game's screen of the same frame; more than 2% of them different flags `hud`. Since 0.48 hx is
the picture's left edge, or beside a narrow room's border its left end: the shot's `out` columns (checkshots.py,
the driver's `oam: shift S out L/R`) up to e. Through 0.47 the HUD stayed at its DS place, hx = e: --still (a scan
of an older build, or POR_WIDE_HUDSTILL=1). Writes WORK/hud.json (key, k, hx, the share differing, flags) and
prints the flagged shots.

0.48's 16:9 scan: 2 of 3,709 flagged (0:10:6 k4, 2:1:16 k0), both false: the game draws the partner's portrait a few
rows lower than usual in those frames (its box from y 2 or 4, not 0), so rows 0-3 of the mask show the room, which
in the wide picture is the room at its own place; the portrait itself is the game's to the pixel. Against the HUD's
power to tell: 0.43's scan checked for the edge flags 3,669 (with --still 0), 0.48's checked with --still 3,033."""
import glob
import json
import os
import random
import sys

import numpy as np
from PIL import Image

work = sys.argv[1]
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(work, 'hud.json')
still = '--still' in sys.argv
shots = []
for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
    shots += [s for s in json.load(open(f)) if s.get('state') == '02' and not s.get('flags', []).count('NOSHOT')]


def path(s, game):
    return os.path.join(work, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))


ROWS = 40
random.seed(1)
sample = random.sample(shots, min(600, len(shots)))
stack = []
for s in sample:
    p = path(s, True)
    if os.path.exists(p):
        stack.append(np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)[:ROWS])
stack = np.stack(stack)
med = np.median(stack, axis=0).astype(np.int16)
same = (np.abs(stack - med[None]).sum(axis=-1) == 0).mean(axis=0)
mask = same >= 0.9
print('HUD pixels: %d of %d in rows 0-%d (from %d screens)' % (mask.sum(), mask.size, ROWS - 1, len(stack)))
res = []
bad = 0
for s in shots:
    pw, pg = path(s, False), path(s, True)
    if not (os.path.exists(pw) and os.path.exists(pg)):
        continue
    wide = np.asarray(Image.open(pw).convert('RGB'), dtype=np.int16)[:ROWS]
    game = np.asarray(Image.open(pg).convert('RGB'), dtype=np.int16)[:ROWS]
    e = (wide.shape[1] - 256) // 2
    hx = e if still else min(max((s.get('out') or [0])[0], 0), e)
    mid = wide[:, hx:hx + 256]
    diff = float((np.abs(mid - game).sum(axis=-1)[mask] != 0).mean())
    # the HUD where it should be, and also: is the game's HUD there at all (a cut-scene hides it)
    shown = float((np.abs(game - med).sum(axis=-1)[mask] == 0).mean())
    fl = ['hud'] if diff > 0.02 and shown > 0.5 else []
    bad += bool(fl)
    res.append({'key': s['key'], 'k': s['k'], 'shift': s['shift'], 'hx': hx, 'hud_diff': round(diff, 4), 'hud_shown': round(shown, 3), 'flags': fl})
json.dump(res, open(out, 'w'))
print('shots %d, HUD out of place in %d' % (len(res), bad))
for r in res:
    if r['flags']:
        print('%-9s k%-3d shift %4d hx %2d  HUD pixels differing %.1f%% (shown %.0f%%)' % (r['key'], r['k'], r['shift'], r['hx'], 100 * r['hud_diff'], 100 * r['hud_shown']))
