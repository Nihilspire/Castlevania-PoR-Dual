#!/usr/bin/env python3
"""widthcrop.py BIG SMALL (0.36): every shot of the narrow scan (SMALL, extra e) against the same shot of the wide one (BIG,
extra E, the same driver and script but for `wide`). The game runs the same either way, so where neither view has
stopped at a room's end (shift 0 in both) the narrow picture must be the wide one's middle 256 + 2e columns exactly.
Elsewhere (a room's end) the two wide cameras differ (they stop e and E short of the end): with every layer at rate 1
the room still lines up at offset d = (s_small - e) - (s_big - E); layers at other rates can't be compared so.
Prints per class the shots compared, identical, and the worst; the game screens compared too (must be identical)."""
import glob, json, os, sys
from collections import Counter, defaultdict
import numpy as np
from PIL import Image

big, small = sys.argv[1], sys.argv[2]

def shots(w):
    out = {}
    for f in sorted(glob.glob(os.path.join(w, 'res', '*.json'))):
        for s in json.load(open(f)):
            out[(s['key'], s['k'])] = s
    return out

def img(w, s, game=False):
    p = os.path.join(w, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16) if os.path.exists(p) else None

B, S = shots(big), shots(small)
cnt = Counter()
bad = defaultdict(list)
gdiff = []
for k in sorted(S, key=lambda k: (tuple(int(v) for v in k[0].split(':')), k[1])):
    s, b = S[k], B.get(k)
    if b is None:
        cnt['no big shot'] += 1; continue
    ws, wb = img(small, s), img(big, b)
    gs, gb = img(small, s, True), img(big, b, True)
    if ws is None or wb is None:
        cnt['no picture'] += 1; continue
    if gs is not None and gb is not None and not np.array_equal(gs, gb):
        gdiff.append(k)
        cnt['game screens differ (skipped)'] += 1
        continue
    e, E = (ws.shape[1] - 256) // 2, (wb.shape[1] - 256) // 2
    narrow = s['W'] <= 256
    if s['shift'] == 0 and b['shift'] == 0:
        cls = 'page/narrow room' if narrow or s.get('state') != '02' else 'shift 0'
        d = E - e
    elif all(r == 1.0 for r in (s.get('rate') or [])) and s.get('rate'):
        cls = 'room end, rate 1'
        d = (s['shift'] - e) - (b['shift'] - E)   # narrow column X is room x camx + s - e + X
    else:
        cnt['room end, parallax (not comparable)'] += 1
        continue
    if not (0 <= d and d + ws.shape[1] <= wb.shape[1]):
        cnt[cls + ': out of range'] += 1; continue
    part = wb[:, d:d + ws.shape[1]]
    diff = np.abs(ws - part).sum(axis=-1) > 0
    n = int(diff.sum())
    cnt[cls] += 1
    if n == 0:
        cnt[cls + ' identical'] += 1
    else:
        cols = np.where(diff.any(axis=0))[0]
        bad[cls].append((n, k, s['shift'], b['shift'], d, int(cols.min()), int(cols.max()), int(diff[:, :e].sum()), int(diff[:, e:e + 256].sum()), int(diff[:, e + 256:].sum()), s.get('rate'), s.get('state')))
for c in sorted(cnt):
    print('%-45s %d' % (c, cnt[c]))
json.dump({c: [[x[1][0], x[1][1], x[0], x[4]] for x in L] for c, L in bad.items()}, open(os.path.join(small, 'cropdiff.json'), 'w'))
for cls, L in bad.items():
    L.sort(reverse=True)
    print('\n%s: %d differ' % (cls, len(L)))
    if cls == 'page/narrow room':
        print('  (the border is drawn for its width: compared for the record only)')
        continue
    for x in L[:int(os.environ.get('N', '25'))]:
        print('  %-9s k%-3d sh %3d/%3d d %2d  %6d px, cols %d-%d (left %d, middle %d, right %d)  rates %s state %s' % (x[1][0], x[1][1], x[2], x[3], x[4], x[0], x[5], x[6], x[7], x[8], x[9], x[10], x[11]))
if gdiff:
    print('\ngame screens differ:', gdiff[:20])
