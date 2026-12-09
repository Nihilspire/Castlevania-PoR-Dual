#!/usr/bin/env python3
"""endall.py [--jobs 8] [--pre] A:S:R[:ROW] ...: endref.sh at both ends of each room (on screen row ROW,
default every row), in parallel, each job on its own copy of the scan root, then endcmp.py and endcol.py on each.
--pre enters each room at its end with only its sector's K known (endref.sh PRE, the room before it in the
list of its sector warped to first). Output ~/por-work/roomend/<A>_<S>_<R>[r|l][_row<n>][_pre]/, a summary
on stdout. Room sizes from ~/por-work/scan/rooms.json."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.expanduser('~')
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
jobs = 8
if '--jobs' in args:
    i = args.index('--jobs'); jobs = int(args[i + 1]); del args[i:i + 2]
pre = '--pre' in args
args = [a for a in args if a != '--pre']
rooms = {(r['area'], r['sector'], r['room']): r for r in json.load(open(os.path.join(HOME, 'por-work/scan/rooms.json')))}
todo = []
for a in args:
    p = [int(v) for v in a.split(':')]
    r = rooms[tuple(p[:3])]
    rows = [p[3]] if len(p) > 3 else list(range(r['h']))
    for row in rows:
        for side in ('l', 'r'):
            todo.append((p[0], p[1], p[2], r['w'] * 256, side, row, r['h']))
roots = []
for j in range(jobs):
    d = os.path.join(HOME, 'por-work/roomend/root%d' % j)
    if not os.path.exists(d):
        shutil.copytree(os.path.join(HOME, 'por-work/scan/root'), d)
    roots.append(d)
free = list(range(jobs))
import threading
lock = threading.Lock()


def one(t):
    a, s, r, w, side, row, h = t
    with lock:
        slot = free.pop()
    try:
        E = int(os.environ.get('WIDE_E', '43'))   # 0.36: WIDE_E=16 for 3:2, its own folders
        name = '%d_%d_%d%s%s%s%s' % (a, s, r, side, '_row%d' % row if h > 1 else '', '_pre' if pre else '',
                                     '' if E == 43 else '_w%d' % E)
        out = os.path.join(HOME, 'por-work/roomend', name)
        env = dict(os.environ, ROOT=roots[slot])
        if pre:
            prev = (a, s, r - 1) if (a, s, r - 1) in rooms else (a, s, r + 1)
            env['PRE'] = '%d %d %d' % prev
        y = 192 * row + 175
        subprocess.run(['bash', os.path.join(HERE, 'endref.sh'), str(a), str(s), str(r), str(w), side, str(y), out],
                       env=env, capture_output=True, text=True, timeout=600)
        cmp_ = subprocess.run(['python3', os.path.join(HERE, 'endcmp.py'), out], capture_output=True, text=True)
        col = subprocess.run(['python3', os.path.join(HERE, 'endcol.py'), out], capture_output=True, text=True)
        return name, cmp_.stdout + cmp_.stderr[-400:] + col.stdout + col.stderr[-400:]
    finally:
        with lock:
            free.append(slot)


with ThreadPoolExecutor(jobs) as ex:
    for name, txt in ex.map(one, todo):
        print('== %s' % name)
        print(txt.rstrip())
