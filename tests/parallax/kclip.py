#!/usr/bin/env python3
"""kclip.py LOG: per logged frame (POR_WIDE_POLY), the camera and the first vertex of each batch; between
consecutive frames, for batches matched by order whose w barely changed, K = -dx / dcam (clip x per pixel
of camera) and K/P00."""
import re, sys
frames = []
for ln in open(sys.argv[1], errors='replace'):
    m = re.match(r'poly frame (\d+) shift (-?\d+) cam (-?\d+) proj (-?\d+) (-?\d+) (-?\d+) (-?\d+)', ln)
    if m:
        frames.append({'f': int(m.group(1)), 'cam': int(m.group(3)), 'p00': int(m.group(4)), 'b': []}); continue
    m = re.match(r'poly batch v0 x (-?\d+) y (-?\d+) z (-?\d+) w (-?\d+)', ln)
    if m and frames:
        frames[-1]['b'].append(tuple(int(g) for g in m.groups()))
for i in range(1, len(frames)):
    a, b = frames[i - 1], frames[i]
    dc = b['cam'] - a['cam']
    print('frames %d -> %d: cam %d -> %d, P00 %d' % (a['f'], b['f'], a['cam'], b['cam'], b['p00']))
    if not dc: continue
    for j, (va, vb) in enumerate(zip(a['b'], b['b'])):
        if va[3] == 4096 or abs(va[3] - vb[3]) > 64: continue
        K = -(vb[0] - va[0]) / dc
        print('  batch %2d: x %7d -> %7d  w %6d  K %.2f  K/P00*4096 %.2f' % (j, va[0], vb[0], va[3], K, K / b['p00'] * 4096))
