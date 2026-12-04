#!/usr/bin/env python3
"""oamscan.py LOG: the OAM dumps (POR_WIDE_OAM) in a driver log, each dump's entries that are not the
HUD set seen in the first dump (by tile, size, palette), with the wshot names around it."""
import sys, re
base = None
dumps = []
cur = None
last_shot = ''
for line in open(sys.argv[1], errors='replace'):
    if line.startswith('wshot '):
        last_shot = line.split()[1].rsplit('/', 1)[-1] + ' ' + line.split()[-1]
    if line.startswith('oam: shift'):
        cur = {'head': line.strip(), 'after': last_shot, 'e': []}
        dumps.append(cur)
        continue
    m = re.match(r'oam +(\d+) y +(\d+) x +(-?\d+) sh (\d) sz (\d) rs (\d) mode (\d) tile +(\d+) prio (\d) pal +(\d+)', line)
    if m and cur is not None:
        v = tuple(int(g) for g in m.groups())
        cur['e'].append(v)
hud = set()
for d in dumps[:4]:
    for v in d['e']:
        hud.add((v[7], v[3], v[4], v[9]))
for i, d in enumerate(dumps):
    odd = [v for v in d['e'] if (v[7], v[3], v[4], v[9]) not in hud and v[1] < 192]
    if odd:
        print('%d %s (after %s): %s' % (i, d['head'], d['after'],
              '; '.join('#%d y%d x%d sh%d sz%d tile%d prio%d pal%d' % (v[0], v[1], v[2], v[3], v[4], v[7], v[8], v[9]) for v in odd[:8])))
