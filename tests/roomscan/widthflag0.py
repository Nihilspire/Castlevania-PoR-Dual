#!/usr/bin/env python3
"""widthflag0.py BIG SMALL (0.36): the shift-0 shots with a flag new in SMALL: is the narrow picture the wide one's
middle exactly (then the flag is the room's own look, seen through a narrower window), or not (SMALL/cropdiff.json
from widthcrop.py)?"""
import glob, json, os, sys
from collections import Counter
big, small = sys.argv[1], sys.argv[2]
def shots(w):
    d = {}
    for f in glob.glob(os.path.join(w, 'res', '*.json')):
        for s in json.load(open(f)):
            d[(s['key'], s['k'])] = s
    return d
def allflags(w, S):
    F = {k: set(s.get('flags', [])) for k, s in S.items()}
    for x in ('truth.json', 'hud.json'):
        p = os.path.join(w, x)
        if os.path.exists(p):
            for t in json.load(open(p)):
                F.setdefault((t['key'], t['k']), set()).update(t['flags'])
    return F
B, S = shots(big), shots(small)
FB, FS = allflags(big, B), allflags(small, S)
diff = {(a, b) for a, b, n, d in json.load(open(os.path.join(small, 'cropdiff.json'))).get('shift 0', [])}
c = Counter()
odd = []
for k, s in S.items():
    if s['shift'] != 0 or B.get(k, {}).get('shift') != 0 or s.get('state') != '02' or s['W'] <= 256:
        continue
    new = FS.get(k, set()) - FB.get(k, set())
    if not new:
        continue
    same = k not in diff
    for f in new:
        c[(f.rsplit('-', 1)[0], 'identical to 16:9' if same else 'raster rounding')] += 1
    if not same:
        odd.append((k, sorted(new)))
for kv in sorted(c.items()):
    print('%-12s %-20s %d' % (kv[0][0], kv[0][1], kv[1]))
print('new flags on shots that differ from 16:9:', odd[:30])
