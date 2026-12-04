#!/usr/bin/env python3
"""kscan.py WORK: K per room from a room scan run with --env "-E POR_WIDE_PERSPK=1" (0.20). K is the
perspective scenery's clip x per pixel of camera (wide3d.c persp_learn). For each room that learns one:
its K (the median of what was learnt there, and the range) and how it started in the room (its own from
before, its sector's, none). Per sector: how many rooms learn K and how far apart their values are, which
is what the sector fallback (k_recall) rests on: a sector whose values differ by more than 2% lends none.
Rooms with no perspective scenery never learn one."""
import sys, os, re, glob, collections

work = sys.argv[1]
rooms = collections.OrderedDict()
for lp in sorted(glob.glob(os.path.join(work, 'logs', '*.log'))):
    cur = None
    for line in open(lp, errors='replace'):
        m = re.match(r'ROOM (\d+) (\d+) (\d+)', line)
        if m:
            cur = '%s:%s:%s' % m.groups()
            rooms.setdefault(cur, {'start': None, 'learnt': []})
            continue
        m = re.match(r'persp K (-?[\d.]+) (\w+) room (\w+) area (\d+)', line)
        if m and cur:
            k, how, area = float(m.group(1)), m.group(2), int(m.group(4))
            if area != int(cur.split(':')[0]): continue      # the save room each room's run loads first
            r = rooms[cur]
            if how == 'learnt': r['learnt'].append(k)
            elif r['start'] is None: r['start'] = (how, k)
by_sec = collections.defaultdict(list)
for key, r in rooms.items():
    if not r['learnt']: continue
    ks = sorted(r['learnt'])
    by_sec[tuple(int(v) for v in key.split(':')[:2])].append((key, ks[len(ks) // 2], ks[0], ks[-1], r['start']))
for s in sorted(by_sec):
    v = by_sec[s]
    lo = min(x[2] for x in v); hi = max(x[3] for x in v)
    print('sector %d:%d: %d rooms learn K, %.2f..%.2f (%.1f%% apart)%s' % (
        s[0], s[1], len(v), lo, hi, 100.0 * (hi - lo) / lo, '' if (hi - lo) * 50 <= lo else ': lends none'))
    for key, med, lo, hi, st in v:
        print('   %-8s K %8.2f (%.2f..%.2f) came in with %s' % (key, med, lo, hi, '%s %.2f' % st if st else '-'))
print('rooms with no K learnt: %d of %d' % (sum(1 for r in rooms.values() if not r['learnt']), len(rooms)))
