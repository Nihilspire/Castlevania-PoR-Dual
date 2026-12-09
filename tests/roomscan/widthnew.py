#!/usr/bin/env python3
"""widthnew.py BASE OTHER (0.36): for each shot flagged in OTHER (black / wrap / seam / blackcols) and not in BASE, the side
against the truth: the room's real content there, from the other shots' game screens (sidetruth.py's measure:
share m of the side's pixels equal to the room, against the baseline b of the middle's columns next to it).
For seams, the jump at the side/middle boundary checked in a game screen that shows those two room columns inside it.
Prints a verdict per shot: 'room' (the side matches the room, the flag is the room's own look), 'NO DATA', 'LOW'."""
import glob, json, os, sys
from collections import Counter, defaultdict
import numpy as np
from PIL import Image

base, work = sys.argv[1], sys.argv[2]

def flags(w):
    out = {}
    for f in sorted(glob.glob(os.path.join(w, 'res', '*.json'))):
        for s in json.load(open(f)):
            out[(s['key'], s['k'])] = s
    return out

B, O = flags(base), flags(work)
truth = {(t['key'], t['k']): t for t in json.load(open(os.path.join(work, 'truth.json')))}
truthB = {(t['key'], t['k']): t for t in json.load(open(os.path.join(base, 'truth.json')))}
byroom = defaultdict(list)
for s in O.values():
    if s.get('state') == '02' and 'camx' in s:
        byroom[s['key']].append(s)
cache = {}
def img(s, game):
    p = os.path.join(work, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))
    if p not in cache:
        if len(cache) > 300: cache.clear()
        cache[p] = np.asarray(Image.open(p).convert('RGB'), dtype=np.int16) if os.path.exists(p) else None
    return cache[p]

def jump(a, b):
    return np.abs(a - b).sum(axis=-1)

ROWS = slice(32, 192)
def seam_truth(s, side):
    """The seam rows at the boundary in the wide picture, and the same rows' jump in a game screen of the same
    room and row that shows room x (boundary - 1, boundary) away from its own edges."""
    w = img(s, False)
    e = (w.shape[1] - 256) // 2
    c = e if side == 'left' else e + 256
    js, jl, jr = jump(w[ROWS, c - 1], w[ROWS, c]), jump(w[ROWS, c - 2], w[ROWS, c - 1]), jump(w[ROWS, c], w[ROWS, c + 1])
    seam = (js > 60) & (jl < 18) & (jr < 18)
    view = s['camx'] + s['shift']
    x = view - e + c                       # room x of wide column c (rate-1 layers)
    for o in sorted(byroom[s['key']], key=lambda o: abs(o['camx'] - x + 128)):
        if abs(o['camy'] - s['camy']) > 0.5: continue
        g = img(o, True)
        if g is None: continue
        gc = int(round(x - o['camx']))
        if not 2 <= gc <= 253: continue
        gj = jump(g[ROWS, gc - 1], g[ROWS, gc])
        same = int((seam & (gj > 60)).sum())
        return int(seam.sum()), same, o['k']
    return int(seam.sum()), None, None

verdict = Counter()
rows = []
for k, s in sorted(O.items(), key=lambda kv: (tuple(int(v) for v in kv[0][0].split(':')), kv[0][1])):
    new = set(s.get('flags', [])) - set(B.get(k, {}).get('flags', []))
    for f in sorted(new):
        kind, side = f.rsplit('-', 1)
        if kind not in ('black', 'blackcols', 'wrap', 'seam'): continue
        t = truth.get(k)
        m = t and t.get(side); b = t and t.get(side + '_base'); n = t and t.get(side + '_cols')
        if kind == 'seam':
            nseam, same, ok = seam_truth(s, side)
            if same is None: v = 'NO DATA'
            elif same >= nseam * 0.8: v = 'room'
            else: v = 'LOW'
            info = 'seam rows %d, the same jump in game shot k%s: %s' % (nseam, ok, same)
        else:
            if m is None or n < 8: v = 'NO DATA'
            elif m >= 0.9 or m >= b - 0.1: v = 'room'
            else: v = 'LOW'
            info = 'truth %s / base %s (%s cols), black %s' % (None if m is None else round(m, 2), None if b is None else round(b, 2), n, s.get('black'))
        verdict[(kind, v)] += 1
        if v != 'room':
            tb = truthB.get(k, {})
            rows.append('%-9s k%-3d sh %4s rates %-22s %-15s %-8s %s | 43: flags %s truth L %s R %s' % (
                k[0], k[1], s['shift'], s.get('rate'), f, v, info, ','.join(B.get(k, {}).get('flags', [])) or '-',
                None if tb.get('left') is None else round(tb['left'], 2), None if tb.get('right') is None else round(tb['right'], 2)))
for r in rows:
    print(r)
print(dict(verdict))
