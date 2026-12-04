#!/usr/bin/env python3
"""showres.py RESULTS.json... [--flagged] [--room A:S:R]: the checker's numbers, one line per shot."""
import json
import sys

flagged = '--flagged' in sys.argv
room = None
files = []
for i, a in enumerate(sys.argv[1:], 1):
    if a == '--room':
        room = sys.argv[i + 1]
    elif a.startswith('--') or (i > 1 and sys.argv[i - 1] == '--room'):
        continue
    else:
        files.append(a)
for f in files:
    for r in json.load(open(f)):
        if flagged and not r.get('flags'):
            continue
        if room and r['key'] != room:
            continue
        print('%-9s k%-3d x%5d y%5d sh%4s cam %-7s st %s blk %-28s bcol %-8s wrap %-14s seam %-8s mid %-5s spr %d/%d lum %5.1f %s' % (
            r['key'], r['k'], r['x'], r['y'], r['shift'], r.get('cam'), r.get('state'), r.get('black'),
            r.get('blackcols'), r.get('wrap'), r.get('seam'), r.get('middle_diff'),
            sum(1 for s in r.get('sprites', []) if s[-1]), len(r.get('sprites', [])), r.get('lum', 0),
            ' '.join(r.get('flags', []))))
