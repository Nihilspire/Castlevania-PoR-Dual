#!/usr/bin/env python3
"""summary.py WORK [ROOMS.json] [--md]: per room, the shots and flags of a scan (checkshots.py results in
WORK/res, sidetruth.py's WORK/truth.json and hudcheck.py's WORK/hud.json if there); --md writes the
table as markdown lines.
Flags counted per room: a room is listed when any shot of it is flagged."""
import glob
import json
import os
import sys
from collections import Counter, defaultdict

work = sys.argv[1]
md = '--md' in sys.argv
rooms = {}
for a in sys.argv[2:]:
    if a.endswith('.json') and os.path.exists(a):
        for r in json.load(open(a)):
            rooms['%d:%d:%d' % (r['area'], r['sector'], r['room'])] = r
shots = []
for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
    shots += json.load(open(f))
truth = defaultdict(list)
for extra in ('truth.json', 'hud.json'):   # sidetruth.py, hudcheck.py
    tp = os.path.join(work, extra)
    if os.path.exists(tp):
        for t in json.load(open(tp)):
            truth[(t['key'], t['k'])] += t['flags']
by = defaultdict(list)
for s in shots:
    s['flags'] = sorted(set(s.get('flags', []) + truth.get((s['key'], s['k']), [])))
    by[s['key']].append(s)


def keyf(k):
    return tuple(int(v) for v in k.split(':'))


tot = Counter()
nflag = 0
lines = []
for key in sorted(by, key=keyf):
    rs = by[key]
    c = Counter(f for r in rs for f in r['flags'])
    tot.update(c)
    if not c:
        continue
    nflag += 1
    info = rooms.get(key, {})
    name = info.get('area_name', '')
    ks = ' '.join(str(r['k']) for r in rs if r['flags'])
    txt = ', '.join('%s %d' % kv for kv in sorted(c.items()))
    if md:
        lines.append('| %s | %s | %dx%d | %d | %s | %s |' % (key, name, rs[0]['W'] // 256, rs[0]['H'] // 192, len(rs), txt, ks))
    else:
        lines.append('%-9s %-22s %2dx%-2d shots %3d  %s  [k %s]' % (key, name[:22], rs[0]['W'] // 256, rs[0]['H'] // 192, len(rs), txt, ks))
print('\n'.join(lines))
print('rooms %d, shots %d, rooms with a flag %d; %s' % (len(by), len(shots), nflag, ', '.join('%s %d' % kv for kv in tot.most_common())))
