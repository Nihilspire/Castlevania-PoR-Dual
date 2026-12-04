#!/usr/bin/env python3
"""oamall.py LOG...: every distinct OAM sprite kind (tile, shape, size, palette, priority) seen on screen
in the POR_WIDE_OAM dumps of driver logs, with how often, a sample position and the shot before it."""
import sys, re
kinds = {}
for path in sys.argv[1:]:
    last = ''
    for line in open(path, errors='replace'):
        if line.startswith('wshot '):
            last = line.split()[1].rsplit('/', 1)[-1] + ' sh' + line.split()[-1]
        m = re.match(r'oam +(\d+) y +(\d+) x +(-?\d+) sh (\d) sz (\d) rs (\d) mode (\d) tile +(\d+) prio (\d) pal +(\d+)', line)
        if not m:
            continue
        i, y, x, sh, sz, rs, mode, tile, prio, pal = (int(g) for g in m.groups())
        if y >= 192 and y < 224:
            continue
        k = (prio, tile, sh, sz, pal, rs, mode)
        if k not in kinds:
            kinds[k] = [0, '#%d y%d x%d' % (i, y, x), path.rsplit('/', 1)[-1] + ' ' + last]
        kinds[k][0] += 1
for k in sorted(kinds):
    prio, tile, sh, sz, pal, rs, mode = k
    n, pos, where = kinds[k]
    print('prio %d tile %4d sh %d sz %d pal %2d rs %d mode %d  x%-4d %-16s %s' % (prio, tile, sh, sz, pal, rs, mode, n, pos, where))
