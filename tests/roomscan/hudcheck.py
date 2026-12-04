#!/usr/bin/env python3
"""hudcheck.py WORK [--out hud.json]: the HUD (HP/MP bars, the partner's portrait) at its DS place in
every wide shot, whatever the shift.

The HUD's own pixels are found from the scan itself: over the game screens of up to 600 shots in play,
the pixels of rows 0-39 that keep one colour in at least 90% of them (the frames and portrait; the bars'
contents and the room behind change). In each wide shot the middle's pixels there (DS column x at
picture column x + e: the HUD stays put while the room moves at a room's end) must equal the game's
screen of the same frame; more than 2% of them different flags `hud`. Writes WORK/hud.json
(key, k, the share differing, flags) and prints the flagged shots."""
import glob
import json
import os
import random
import sys

import numpy as np
from PIL import Image

work = sys.argv[1]
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(work, 'hud.json')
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
    mid = wide[:, e:e + 256]
    diff = float((np.abs(mid - game).sum(axis=-1)[mask] != 0).mean())
    # the HUD where it should be, and also: is the game's HUD there at all (a cut-scene hides it)
    shown = float((np.abs(game - med).sum(axis=-1)[mask] == 0).mean())
    fl = ['hud'] if diff > 0.02 and shown > 0.5 else []
    bad += bool(fl)
    res.append({'key': s['key'], 'k': s['k'], 'shift': s['shift'], 'hud_diff': round(diff, 4), 'hud_shown': round(shown, 3), 'flags': fl})
json.dump(res, open(out, 'w'))
print('shots %d, HUD out of place in %d' % (len(res), bad))
for r in res:
    if r['flags']:
        print('%-9s k%-3d shift %4d  HUD pixels differing %.1f%% (shown %.0f%%)' % (r['key'], r['k'], r['shift'], 100 * r['hud_diff'], 100 * r['hud_shown']))
