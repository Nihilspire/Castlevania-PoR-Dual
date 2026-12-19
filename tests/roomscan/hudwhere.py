#!/usr/bin/env python3
"""hudwhere.py WORK: where the HUD's own pixels differ from the game's screen, in DS columns: the moved part (x < 192, rows 0-43) and the rest."""
import glob, json, os, random, sys
import numpy as np
from PIL import Image
w = sys.argv[1]; S = []
for f in sorted(glob.glob(w + '/res/*.json')): S += [s for s in json.load(open(f)) if s.get('state') == '02']
P = lambda s, g: os.path.join(w, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if g else '.png'))
S = [s for s in S if os.path.exists(P(s, 0)) and os.path.exists(P(s, 1))]
L = lambda p: np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)[:44]
random.seed(1); st = np.stack([L(P(s, 1)) for s in random.sample(S, min(500, len(S)))]); med = np.median(st, axis=0).astype(np.int16)
mask = (np.abs(st - med[None]).sum(-1) == 0).mean(0) >= 0.9
ys, xs = np.nonzero(mask); print('HUD pixels', mask.sum(), 'left part', mask[:, :192].sum(), 'right part', mask[:, 192:].sum(), 'columns', xs.min(), xs[xs >= 192].min() if (xs >= 192).any() else '-', xs.max(), '| box pixels (rows 18-43, x<40)', mask[18:, :40].sum())
bl = br = brs = n = 0; worst = []
for s in S:
    a, g = L(P(s, 0)), L(P(s, 1)); e = (a.shape[1] - 256) // 2; hx = min(max((s.get('out') or [0])[0], 0), e)
    if (np.abs(g - med).sum(-1)[mask] == 0).mean() < 0.5: continue
    n += 1; d = (np.abs(a[:, hx:hx + 256] - g).sum(-1) != 0) & mask
    if d[:, :192].sum() > 0.02 * mask[:, :192].sum(): bl += 1; worst.append((int(d[:, :192].sum()), s['key'], s['k']))
    if (d[18:, :40]).sum(): br += 1
    if ((np.abs(a[:, e:e + 256] - g).sum(-1) != 0) & mask)[:, 192:].any(): brs += 1
print('shots', n, '| left part out of place in', bl, sorted(worst, reverse=True)[:8], '| box pixels wrong in', br, '| right part not at the DS place in', brs)
