#!/usr/bin/env python3
"""stripscan.py --tag NAME [--areas 0,1] [--rooms A:S:R,...] [--jobs 10] [--env "-E X=1"] [--entry 150]: the room scan's
walk with the wide picture hashed on EVERY frame, not just at the 3,709 shots (Dec 9, for the side_copy port from
Order of Ecclesia Dual 0.8).

The scan (scan.py) shoots a few frames a room; an effect that lasts a few frames (the translucent quad strips the
game draws as a room fades in, a hit flash) is seldom in one. This runs the same driver script (mkscan.py, the same
width by SCAN_WIDE) with every `run N` taken a frame at a time and the driver's `whash` (FNV-1a of the newest wide
picture) after each, and ENTRY frames hashed after each warp before `settle`. No pictures. Two runs of one width, one
with a desktop switch (e.g. `-E POR_WIDE_OLDSTRIPS=1`), compared by stripcmp.py: the game is deterministic, so any
frame whose hash differs is the switch's doing. `-E POR_WIDE_STRIPS=1` also logs each continued strip started anew.

Output ~/por-work/stripscan/NAME/: logs/, frames.json (label "a_s_r:i" -> [hash, shift]), strips.json (label ->
strip runs started anew since the frame before). Uses the room scan's roots (~/por-work/scan/rootN): don't run it
beside scan.py. About 10 minutes for every room with 10 jobs."""
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.expanduser('~')
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]


def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default


tag = opt('--tag')
if not tag:
    sys.exit(__doc__)
jobs = int(opt('--jobs', '10'))
env = opt('--env', '')
ENTRY = int(opt('--entry', '150'))
CHUNK = int(opt('--chunk', '2600'))
WORK = os.path.join(HOME, 'por-work/stripscan', tag)
rooms = json.load(open(os.path.join(HOME, 'por-work/scan/rooms.json')))
rooms = [r for r in rooms if r['layers']]
if opt('--areas'):
    want = {int(a) for a in opt('--areas').split(',')}
    rooms = [r for r in rooms if r['area'] in want]
if opt('--rooms'):
    want = {tuple(int(v) for v in k.split(':')) for k in opt('--rooms').split(',')}
    rooms = [r for r in rooms if (r['area'], r['sector'], r['room']) in want]
for d in ('logs', 'scripts'):
    os.makedirs(os.path.join(WORK, d), exist_ok=True)


def frames(r):
    xs = 1 if r['w'] <= 1 else len(range(16, r['w'] * 256 - 16, 128)) + 1
    return ENTRY + 80 + r['h'] * (44 + 26 + 16 * max(0, xs - 2) + 4 * xs)


def per_frame(src, dst):
    """mkscan.py's script with every frame hashed: run N -> N x (run 1, whash); ENTRY hashed frames before each
    settle; the pictures and prints dropped (reads only: they don't change the run)."""
    out, room, i = [], None, 0
    for ln in open(src).read().splitlines():
        w = ln.split()
        if not w:
            continue
        if w[0] == 'echo' and len(w) > 1 and w[1] == 'ROOM':
            room, i = '%s_%s_%s' % (w[2], w[3], w[4]), 0
            out.append(ln)
        elif room and w[0] == 'run':
            for _ in range(int(w[1])):
                out += ['run 1' + (' ' + w[2] if len(w) > 2 else ''), 'whash %s:%d' % (room, i)]
                i += 1
        elif room and w[0] == 'settle':
            for _ in range(ENTRY):
                out += ['run 1', 'whash %s:%d' % (room, i)]
                i += 1
            out.append(ln)
        elif w[0] in ('oam', 'room', 'wshot', 'shot', 'where'):
            continue
        else:
            out.append(ln)
    open(dst, 'w').write('\n'.join(out) + '\n')


chunks, cur, budget = [], [], 0
for r in rooms:
    if cur and (budget + frames(r) > CHUNK or r['area'] != cur[-1]['area']):
        chunks.append(cur)
        cur, budget = [], 0
    cur.append(r)
    budget += frames(r)
if cur:
    chunks.append(cur)
print('rooms %d, chunks %d, about %d frames' % (len(rooms), len(chunks), sum(frames(r) for r in rooms)), flush=True)

roots = [os.path.join(HOME, 'por-work/scan/root%d' % j) for j in range(jobs)]
for d in roots:
    if not os.path.exists(d):
        sys.exit('no %s: run scan.py once with --jobs %d' % (d, jobs))
free = list(range(jobs))
lock = threading.Lock()
HASH = re.compile(r'whash (\S+) ([0-9a-f]{16}) \d+x\d+ shift (-?\d+)')


def run_chunk(name, rs):
    with lock:
        slot = free.pop()
    try:
        keys = ['%d:%d:%d' % (r['area'], r['sector'], r['room']) for r in rs]
        base = os.path.join(WORK, 'scripts', name + '.base.txt')
        script = os.path.join(WORK, 'scripts', name + '.txt')
        subprocess.run(['python3', os.path.join(HERE, 'mkscan.py'), os.path.join(HOME, 'por-work/scan/rooms.json'),
                        '/tmp', base] + keys, check=True)
        per_frame(base, script)
        logp = os.path.join(WORK, 'logs', name + '.log')
        t0 = time.time()
        for attempt in (1, 2):
            with open(logp, 'w') as lf:
                try:
                    p = subprocess.run(['bash', os.path.join(HERE, 'run.sh'), script] + env.split(), stdout=lf,
                                       stderr=subprocess.STDOUT, env=dict(os.environ, ROOT=roots[slot]),
                                       timeout=300 + sum(frames(r) for r in rs) / 4)
                    rc = p.returncode
                except subprocess.TimeoutExpired:
                    rc = 'timeout'
            txt = open(logp, errors='replace').read()
            if 'END' in txt.split():
                break
        print('%-10s %3d rooms %5.0f s rc %s %s, frames hashed %d' % (name, len(rs), time.time() - t0, rc,
              'done' if 'END' in txt.split() else 'STOPPED', len(HASH.findall(txt))), flush=True)
    finally:
        with lock:
            free.append(slot)


t0 = time.time()
with ThreadPoolExecutor(jobs) as ex:
    list(ex.map(lambda it: run_chunk(*it), [('a%02d_%03d' % (c[0]['area'], i), c) for i, c in enumerate(chunks)]))
fr, st = {}, {}
for f in sorted(os.listdir(os.path.join(WORK, 'logs'))):
    pend = 0
    for ln in open(os.path.join(WORK, 'logs', f), errors='replace'):
        if 'strips frame' in ln:
            pend += 1
        m = HASH.search(ln)
        if m:
            fr[m.group(1)] = [m.group(2), int(m.group(3))]
            if pend:
                st[m.group(1)] = pend
                pend = 0
json.dump(fr, open(os.path.join(WORK, 'frames.json'), 'w'))
json.dump(st, open(os.path.join(WORK, 'strips.json'), 'w'))
print('all done in %.0f s: %d frames hashed, %d with strips started anew' % (time.time() - t0, len(fr), len(st)),
      flush=True)
