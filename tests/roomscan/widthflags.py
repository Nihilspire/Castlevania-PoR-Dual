#!/usr/bin/env python3
"""widthflags.py BASE OTHER... (0.36): per room shot (key, k), the flags of each scan (checkshots res + truth.json + hud.json);
prints the totals and the shots flagged in OTHER but not in BASE (new) and the other way (gone)."""
import glob, json, os, sys
from collections import Counter, defaultdict

def load(work):
    shots = {}
    for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
        for s in json.load(open(f)):
            shots[(s['key'], s['k'])] = set(s.get('flags', []))
    for extra in ('truth.json', 'hud.json'):
        p = os.path.join(work, extra)
        if os.path.exists(p):
            for t in json.load(open(p)):
                shots.setdefault((t['key'], t['k']), set()).update(t['flags'])
    return shots

base = sys.argv[1]
B = load(base)
print('%s: %d shots, %s' % (os.path.basename(base), len(B), dict(Counter(f for v in B.values() for f in v))))
for other in sys.argv[2:]:
    O = load(other)
    print('\n%s: %d shots, %s' % (os.path.basename(other), len(O), dict(Counter(f for v in O.values() for f in v))))
    missing = [k for k in B if k not in O]
    if missing: print('  shots missing: %d, e.g. %s' % (len(missing), missing[:8]))
    new, gone = defaultdict(list), defaultdict(list)
    for k in sorted(set(B) | set(O), key=lambda k: (tuple(int(v) for v in k[0].split(':')), k[1])):
        b, o = B.get(k, set()), O.get(k, set())
        for f in o - b: new[f].append(k)
        for f in b - o: gone[f].append(k)
    for f in sorted(new):
        rooms = sorted(set(k[0] for k in new[f]), key=lambda r: tuple(int(v) for v in r.split(':')))
        print('  NEW %-10s %3d shots in %3d rooms: %s' % (f, len(new[f]), len(rooms), ' '.join(rooms[:40])))
    for f in sorted(gone):
        rooms = sorted(set(k[0] for k in gone[f]), key=lambda r: tuple(int(v) for v in r.split(':')))
        print('  gone %-9s %3d shots in %3d rooms: %s' % (f, len(gone[f]), len(rooms), ' '.join(rooms[:40])))
