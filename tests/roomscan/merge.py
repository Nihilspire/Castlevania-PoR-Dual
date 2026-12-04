#!/usr/bin/env python3
"""merge.py INTO FROM: a rescan of some rooms (scan.py --rooms ... --tag FROM) put into scan INTO: those
rooms' entries in INTO/res/*.json replaced by FROM's, FROM's PNGs and logs copied over (the same names
per room and shot). Then run sidetruth.py and hudcheck.py on INTO again."""
import glob
import json
import os
import shutil
import sys

into, frm = sys.argv[1], sys.argv[2]
new = []
for f in sorted(glob.glob(os.path.join(frm, 'res', '*.json'))):
    new += json.load(open(f))
keys = {s['key'] for s in new}
for f in sorted(glob.glob(os.path.join(into, 'res', '*.json'))):
    old = json.load(open(f))
    kept = [s for s in old if s['key'] not in keys]
    if len(kept) != len(old):
        json.dump(kept, open(f, 'w'))
json.dump(new, open(os.path.join(into, 'res', 'merged_%s.json' % os.path.basename(frm.rstrip('/'))), 'w'))
n = 0
for p in glob.glob(os.path.join(frm, 'png', '*', '*.png')):
    d = os.path.join(into, 'png', os.path.basename(os.path.dirname(p)))
    os.makedirs(d, exist_ok=True)
    shutil.copy(p, d)
    n += 1
for p in glob.glob(os.path.join(frm, 'logs', '*.log')):
    shutil.copy(p, os.path.join(into, 'logs', 'merged_%s_%s' % (os.path.basename(frm.rstrip('/')), os.path.basename(p))))
print('merged %d rooms (%d shots, %d pictures) from %s into %s' % (len(keys), len(new), n, frm, into))
