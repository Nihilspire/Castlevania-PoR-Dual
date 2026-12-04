#!/usr/bin/env python3
"""kclip2.py ERR: from a run with -E POR_WIDE_POLY=FROM/EVERY, per printed frame the camera and every
perspective batch's first vertex (w not 4096), and K between printed frames (clip x per pixel of camera;
the same for every batch when the scenery is a camera translation). Then the frame's runs grouped by
polygon ID, attribute and tag (what draws in 3D there: tag 0 HUD or perspective scenery, 1 the world,
2 room layers). 8:0:3: two perspective batches a frame (tag 0, w 32768-45738), K about 245."""
import sys, re, collections

lines = open(sys.argv[1], 'rb').read().decode('latin1').splitlines()
fr = []
for l in lines:
    m = re.match(r'poly frame (\d+) shift (-?\d+) cam (-?\d+)', l)
    if m:
        fr.append({'f': int(m.group(1)), 'shift': int(m.group(2)), 'cam': int(m.group(3)), 'b': [], 'runs': []})
        continue
    if not fr: continue
    m = re.match(r'poly batch v0 x (-?\d+) y (-?\d+) z (-?\d+) w (-?\d+)', l)
    if m: fr[-1]['b'].append(tuple(map(int, m.groups()))); continue
    m = re.match(r'poly id\s+(\d+) attr (\w+) type (\d) n\s+(\d+) .* w (-?\d+)\.\.(-?\d+)', l)
    if m: fr[-1]['runs'].append(m.groups())
for f in fr:
    p = [b for b in f['b'] if b[3] != 4096]
    print('frame %4d shift %4d cam %4d perspective batches %d: %s' % (f['f'], f['shift'], f['cam'], len(p), p[:4]))
for a, b in zip(fr, fr[1:]):
    pa = [v for v in a['b'] if v[3] != 4096]; pb = [v for v in b['b'] if v[3] != 4096]
    dc = b['cam'] - a['cam']
    if dc and pa and len(pa) == len(pb):
        print('  %d->%d camera %+d: K %s' % (a['f'], b['f'], dc, ' '.join('%.1f' % (-(y[0] - x[0]) / dc) for x, y in zip(pa, pb))))
if fr:
    g = collections.OrderedDict()
    for idn, attr, typ, n, w0, w1 in fr[-1]['runs']:
        k = (idn, attr, int(attr, 16) & 3, w0 == '4096' and w1 == '4096')
        e = g.setdefault(k, [0, 0]); e[0] += 1; e[1] += int(n)
    print('frame %d runs:' % fr[-1]['f'])
    for (idn, attr, tag, flat), (nr, nv) in g.items():
        print('   id %2s attr %s tag %d %s: %d runs, %d vertices' % (idn, attr, tag, 'w 4096' if flat else 'perspective', nr, nv))
