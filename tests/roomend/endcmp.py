#!/usr/bin/env python3
"""endcmp.py OUT: endref.sh's pictures at a room's end (wend<d>.ppm, d px of camera from the stop point)
against wref.ppm (the game's camera exactly at the stop point, shift 0). Prints, per picture, the
differing pixels in 16-column bands and the columns that are black down most of the play area (rows
20-174). The scenery must match: only things that move may differ (the player, enemies, a HUD readout),
so the same bands should differ as between two pictures a pixel apart (end0 against end1)."""
import sys, re, os

def ppm(p):
    d = open(p, 'rb').read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', d)
    return int(m.group(1)), int(m.group(2)), d[m.end():]

def black(I):
    w = I[0]
    return [x for x in range(w)
            if sum(1 for y in range(20, 175) if max(I[2][(y * w + x) * 3:(y * w + x) * 3 + 3]) < 12) > 140]

def bands(A, B):
    w, h = A[0], A[1]
    b = [0] * ((w + 15) // 16)
    for y in range(h):
        for x in range(w):
            o = (y * w + x) * 3
            if A[2][o:o + 3] != B[2][o:o + 3]: b[x // 16] += 1
    return b

def runs(xs):
    out = []
    for x in xs:
        if out and out[-1][1] == x - 1: out[-1][1] = x
        else: out.append([x, x])
    return ' '.join('%d-%d' % tuple(r) for r in out) or '-'

d = sys.argv[1]
shifts = {}
for line in open(os.path.join(d, 'log')):
    m = re.match(r'wshot \S*/w(\w+)\.ppm shift (-?\d+)', line)
    if m: shifts[m.group(1)] = int(m.group(2))
R = ppm(os.path.join(d, 'wref.ppm'))
print('ref shift %s, black cols %s' % (shifts.get('ref'), runs(black(R))))
print('band starts  ' + ' '.join('%4d' % (i * 16) for i in range((R[0] + 15) // 16)))
# the distances endref.sh took (43 42 30 20 9 1 0 at 16:9; 0.36: scaled for WIDE_E), from the files
ks = sorted((int(m.group(1)) for m in (re.match(r'wend(\d+)\.ppm$', f) for f in os.listdir(d)) if m), reverse=True)
for k in ks:
    p = os.path.join(d, 'wend%d.ppm' % k)
    I = ppm(p)
    b = bands(R, I)
    print('end%-2d sh %3s %s | %6d px, black cols %s' % (k, shifts.get('end%d' % k), ' '.join('%4s' % (v or '.') for v in b), sum(b), runs(black(I))))
A, B = os.path.join(d, 'wend0.ppm'), os.path.join(d, 'wend1.ppm')
if os.path.exists(A) and os.path.exists(B):
    b = bands(ppm(A), ppm(B))
    print('end0 vs end1   %s | %6d px (moving things only)' % (' '.join('%4s' % (v or '.') for v in b), sum(b)))
