#!/usr/bin/env python3
"""report.py BEFORE AFTER ROOMS.json OUT.md: the per-area tables of docs/roomscan.md from two scans
(before and after a fix): every room visited, per area the shots and flags before and after, and per
area the rooms still flagged after with what classify.py makes of each flagged side."""
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

before, after, roomsf, out = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
rooms = {}
for r in json.load(open(roomsf)):
    rooms['%d:%d:%d' % (r['area'], r['sector'], r['room'])] = r


def load(work):
    shots = []
    for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
        shots += json.load(open(f))
    extra = defaultdict(list)
    for name in ('truth.json', 'hud.json'):
        p = os.path.join(work, name)
        if os.path.exists(p):
            for t in json.load(open(p)):
                extra[(t['key'], t['k'])] += t['flags']
    by = defaultdict(list)
    for s in shots:
        s['flags'] = sorted(set(s.get('flags', []) + extra[(s['key'], s['k'])]))
        by[s['key']].append(s)
    return by


def keyf(k):
    return tuple(int(v) for v in k.split(':'))


B, A = load(before), load(after)
# classify.py's explanation per flagged side (after)
expl = {}
cl = subprocess.run(['python3', os.path.join(HERE, 'classify.py'), after], capture_output=True, text=True).stdout
for ln in cl.splitlines():
    m = re.match(r'(\d+:\d+:\d+) +k(\d+) .*?((?:left|right): .*)$', ln)
    if m:
        expl[(m.group(1), int(m.group(2)))] = m.group(3).strip()

KINDS = ('black', 'truth', 'blackcols', 'seam', 'wrap', 'stop', 'border', 'sprite', 'middle', 'hud', 'wrong-room', 'NOSHOT')


def kind(f):
    for k in KINDS:
        if f == k or f.startswith(k + '-'):
            return k
    return f


L = []
L.append('| Area | Rooms | Shots | Rooms flagged before | after | Flags after (shots) |')
L.append('|---|---|---|---|---|---|')
areas = defaultdict(list)
for key in set(B) | set(A):
    areas[keyf(key)[0]].append(key)
tot = Counter()
for a in sorted(areas):
    keys = sorted(areas[a], key=keyf)
    name = rooms.get(keys[0], {}).get('area_name', '')
    nb = sum(1 for k in keys if any(s['flags'] for s in B.get(k, [])))
    na = sum(1 for k in keys if any(s['flags'] for s in A.get(k, [])))
    shots = sum(len(A.get(k, [])) for k in keys)
    c = Counter(kind(f) for k in keys for s in A.get(k, []) for f in s['flags'])
    tot.update({'rooms': len(keys), 'shots': shots, 'before': nb, 'after': na})
    L.append('| %d %s | %d | %d | %d | %d | %s |' % (a, name, len(keys), shots, nb, na, ', '.join('%s %d' % kv for kv in sorted(c.items())) or '-'))
L.append('| all | %d | %d | %d | %d | |' % (tot['rooms'], tot['shots'], tot['before'], tot['after']))
L.append('')
L.append('### Every room visited, by area and sector')
L.append('')
for a in sorted(areas):
    keys = sorted(areas[a], key=keyf)
    secs = defaultdict(list)
    for k in keys:
        secs[keyf(k)[1]].append(keyf(k)[2])
    parts = []
    for s in sorted(secs):
        rs = sorted(secs[s])
        runs, st = [], rs[0]
        for i in range(1, len(rs) + 1):
            if i == len(rs) or rs[i] != rs[i - 1] + 1:
                runs.append('%d' % st if st == rs[i - 1] else '%d-%d' % (st, rs[i - 1]))
                if i < len(rs):
                    st = rs[i]
        sname = rooms.get('%d:%d:%d' % (a, s, rs[0]), {}).get('sector_name', '')
        parts.append('sector %d (%s): %s' % (s, sname, ', '.join(runs)))
    L.append('- **%d %s** (%d rooms): %s' % (a, rooms.get(keys[0], {}).get('area_name', ''), len(keys), '; '.join(parts)))
L.append('')
L.append('### Rooms with a flag after the fix')
L.append('')
L.append('Each flagged shot: its number on the pan, the shift, the flags, and which layer runs out there by')
L.append('the model (`-`: none does; then it is the room itself: dark places, repeats, things moving, the')
L.append('message box, or a far layer where no other screen can confirm it). Each was looked at on the sheets.')
L.append('')
for a in sorted(areas):
    keys = [k for k in sorted(areas[a], key=keyf) if any(s['flags'] for s in A.get(k, []))]
    if not keys:
        continue
    L.append('- **%d %s**' % (a, rooms.get(keys[0], {}).get('area_name', '')))
    for k in keys:
        ss = [s for s in sorted(A[k], key=lambda s: s['k']) if s['flags']]
        info = rooms.get(k, {})
        bits = []
        for s in ss[:6]:
            e = expl.get((k, s['k']))
            bits.append('k%d sh %d %s%s' % (s['k'], s['shift'], '/'.join(s['flags']), (' [' + e + ']') if e else ''))
        more = ' (+%d more)' % (len(ss) - 6) if len(ss) > 6 else ''
        L.append('  - %s %s %dx%d: %s%s' % (k, info.get('sector_name', ''), info.get('w', 0), info.get('h', 0), '; '.join(bits), more))
open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('written', out, '; rooms', tot['rooms'], 'flagged before', tot['before'], 'after', tot['after'])
