#!/usr/bin/env python3
"""scan.py [--areas 0,1,...] [--rooms A:S:R,...] [--jobs 8] [--tag NAME] [--env "-E X=1"]: the room scan.

Splits the rooms (rooms.json from roomlist.py; the castle's 9 unused rooms with no layers are left out)
into chunks of about CHUNK frames, runs them in parallel (one driver under qemu each, each on its own
copy of the scan root), checks every chunk's shots as it finishes (checkshots.py: every shot's wide
picture and game screen as PNG into WORK/png/AREA, numbers into WORK/res/CHUNK.json), and deletes the
PPMs. A chunk that dies or hangs before `END` is run again from the room after the last one it started,
which is written to WORK/crashes.txt. WORK is ~/por-work/scan/<tag> (default run1). About 5 minutes
for all 806 rooms with 10 jobs on a 16-thread PC. Then: sidetruth.py, hudcheck.py, summary.py,
classify.py, sheets.py (README.md)."""
import json
import os
import shutil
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


tag = opt('--tag', 'run1')
jobs = int(opt('--jobs', '8'))
env = opt('--env', '')
CHUNK = int(opt('--chunk', '2600'))
WORK = os.path.join(HOME, 'por-work/scan', tag)
rooms = json.load(open(os.path.join(HOME, 'por-work/scan/rooms.json')))
rooms = [r for r in rooms if r['layers']]
if opt('--areas'):
    want = {int(a) for a in opt('--areas').split(',')}
    rooms = [r for r in rooms if r['area'] in want]
if opt('--rooms'):
    want = {tuple(int(v) for v in k.split(':')) for k in opt('--rooms').split(',')}
    rooms = [r for r in rooms if (r['area'], r['sector'], r['room']) in want]
os.makedirs(WORK, exist_ok=True)
for d in ('logs', 'res', 'png', 'ppm', 'scripts'):
    os.makedirs(os.path.join(WORK, d), exist_ok=True)


def frames(r):
    xs = 1 if r['w'] <= 1 else len(range(16, r['w'] * 256 - 16, 128)) + 1
    return 80 + r['h'] * (44 + 26 + 16 * max(0, xs - 2) + 4 * xs)


chunks, cur, budget = [], [], 0
for r in rooms:
    if cur and (budget + frames(r) > CHUNK or r['area'] != cur[-1]['area']):
        chunks.append(cur)
        cur, budget = [], 0
    cur.append(r)
    budget += frames(r)
if cur:
    chunks.append(cur)
total = sum(frames(r) for r in rooms)
print('rooms %d, chunks %d, about %d frames' % (len(rooms), len(chunks), total), flush=True)

roots = []
ROOT = opt('--root', 'root')   # 0.55: the folder under ~/por-work/scan to start from, e.g. rootric (Richter mode)
for j in range(jobs):
    d = os.path.join(HOME, 'por-work/scan/%s%d' % (ROOT, j))
    if not os.path.exists(d):
        shutil.copytree(os.path.join(HOME, 'por-work/scan', ROOT), d)
    roots.append(d)
free = list(range(jobs))
lock = threading.Lock()
crashes = open(os.path.join(WORK, 'crashes.txt'), 'a')


def run_chunk(name, rs):
    with lock:
        slot = free.pop()
    try:
        keys = ['%d:%d:%d' % (r['area'], r['sector'], r['room']) for r in rs]
        ppm = os.path.join(WORK, 'ppm', name)
        os.makedirs(ppm, exist_ok=True)
        script = os.path.join(WORK, 'scripts', name + '.txt')
        subprocess.run(['python3', os.path.join(HERE, 'mkscan.py'), os.path.join(HOME, 'por-work/scan/rooms.json'),
                        ppm, script] + keys, check=True)
        logp = os.path.join(WORK, 'logs', name + '.log')
        t0 = time.time()
        limit = 120 + sum(frames(r) for r in rs) / 15
        with open(logp, 'w') as lf:
            e = dict(os.environ, ROOT=roots[slot])
            try:
                p = subprocess.run(['bash', os.path.join(HERE, 'run.sh'), script] + env.split(), stdout=lf,
                                   stderr=subprocess.STDOUT, env=e, timeout=limit)
                rc = p.returncode
            except subprocess.TimeoutExpired:
                rc = 'timeout'
        txt = open(logp, errors='replace').read()
        done = '\nEND' in txt or txt.startswith('END')
        a = rs[0]['area']
        out = subprocess.run(['python3', os.path.join(HERE, 'checkshots.py'), logp,
                              os.path.join(WORK, 'res', name + '.json'), '--png', os.path.join(WORK, 'png', str(a))],
                             capture_output=True, text=True)
        shutil.rmtree(ppm, ignore_errors=True)
        print('%-14s %3d rooms %5.0f s rc %s %s | %s' % (name, len(rs), time.time() - t0, rc,
              'done' if done else 'STOPPED', out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr[-300:]),
              flush=True)
        if not done:
            started = [ln.split()[1:4] for ln in txt.splitlines() if ln.startswith('ROOM ')]
            last = ':'.join(started[-1]) if started else keys[0]
            with lock:
                crashes.write('%s %s rc %s\n' % (last, name, rc))
                crashes.flush()
            i = keys.index(last) if last in keys else 0
            return rs[i + 1:]
        return []
    finally:
        with lock:
            free.append(slot)


def worker(item):
    name, rs = item
    k = 0
    while rs:
        rs = run_chunk(name if k == 0 else '%s_r%d' % (name, k), rs)
        k += 1


t0 = time.time()
items = [('a%02d_%03d' % (c[0]['area'], i), c) for i, c in enumerate(chunks)]
with ThreadPoolExecutor(jobs) as ex:
    list(ex.map(worker, items))
print('all done in %.0f s' % (time.time() - t0), flush=True)
