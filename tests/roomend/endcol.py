#!/usr/bin/env python3
"""endcol.py OUT [Y0 Y1] [--wide NAME --games NAME,...]: endref.sh's picture at a room's very end (wend43.ppm, the game's camera at the
room's end, shift +-43) column by column against the game's own screens that show the same room columns:
  sref_bot.ppm   the game's screen at the stop point (the middle of the wide picture);
  send43_bot.ppm the game's screen at the room's end (the 43 columns past the middle on the end's side).
Each picture is placed by the camera the log's `room` line before it reports (the first rate-1 layer's x
and y), not the one asked for: a hold can stop short of it (a wall, a two-row room's floor). Shots whose
camera moved between the wide picture and the game's screen a frame later are left out.
Per wide column, the best share of rows Y0-Y1 (default 40-180, under the HUD) that match either screen;
things that move (the player, enemies) lower it, scenery left behind lowers it everywhere. 3D scenery in
perspective can't match on the end's side (the game's screen there is from a camera 43 px further on, so
the walls show at another angle): Dark Academy's walls leave columns 299-325 under 50% even when right.
A fault is a column black in the wide picture where the game's screen isn't: `black where the game isn't`
(8:0:3's right end in 0.19: 297-325). --wide / --games: any wide picture against any game screens of the
run (spotcol.sh: --wide mid --games mid,left,right)."""
import sys, re, os

def ppm(p):
    d = open(p, 'rb').read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', d)
    return int(m.group(1)), int(m.group(2)), d[m.end():]

def px(I, x, y):
    o = (y * I[0] + x) * 3
    return I[2][o:o + 3]

def runs(xs):
    out = []
    for x in xs:
        if out and out[-1][1] == x - 1: out[-1][1] = x
        else: out.append([x, x])
    return ' '.join('%d-%d' % tuple(r) for r in out) or '-'

args = sys.argv[1:]
E = int(os.environ.get('WIDE_E', '43'))   # 0.36: the width each side (16 for 3:2); the full-shift picture is end<E>
FULL = 'end%d' % E
wide, games = FULL, ['ref', FULL]
if '--wide' in args:      # any wide picture, e.g. spotcol.sh's: --wide mid --games mid,left,right
    i = args.index('--wide'); wide = args[i + 1]; del args[i:i + 2]
if '--games' in args:
    i = args.index('--games'); games = args[i + 1].split(','); del args[i:i + 2]
d = args[0]
y0, y1 = (int(args[1]), int(args[2])) if len(args) > 2 else (40, 180)
cam, shots, last = {}, {}, None
for line in open(os.path.join(d, 'log'), errors='replace'):
    m = re.match(r'room c\S+ state \S+: (.*)', line)
    if m:
        last = None
        for part in m.group(1).split('|'):
            q = re.search(r'x (-?[\d.]+) rate 1\.000 .* y (-?[\d.]+)', part)
            if q:
                last = (round(-float(q.group(1))), round(-float(q.group(2)))); break
        continue
    m = re.match(r'wshot \S*/w(\w+)\.ppm shift (-?\d+)', line)
    if m and last:
        cam[m.group(1)] = last; shots[m.group(1)] = int(m.group(2))
shift = shots.get(wide)
if any(g not in cam for g in games + [wide]) or (wide == FULL and shift not in (E, -E)):
    print('%s shift %s: not at a room end (narrow room, or the hold stopped short)' % (wide, shift))
    sys.exit(0)
W = ppm(os.path.join(d, 'w%s.ppm' % wide))
wx, wy = cam[wide][0] + shift, cam[wide][1]       # the wide camera: wide column w is room x wx - E + w
best = {}
for name in games:
    G = ppm(os.path.join(d, 's%s_bot.ppm' % name))
    gx, gy = cam[name]
    dx, dy = gx - wx + E, gy - wy
    for c in range(256):
        w = c + dx
        if not 0 <= w < W[0]: continue
        rows = [y for y in range(y0, y1 + 1) if 0 <= y + dy < W[1]]
        if len(rows) < (y1 - y0) // 2: continue
        share = sum(1 for y in rows if px(G, c, y) == px(W, w, y + dy)) / len(rows)
        gdark = sum(1 for y in rows if max(px(G, c, y)) < 12) / len(rows)
        wdark = sum(1 for y in rows if max(px(W, w, y + dy)) < 12) / len(rows)
        b = best.get(w)
        if b is None or share > b[0]: best[w] = (share, gdark, wdark)
        elif gdark < b[1]: best[w] = (b[0], gdark, b[2])
wrong = [w for w in sorted(best) if best[w][2] > 0.9 and best[w][1] < 0.5]
lo, hi = min(best), max(best)
n90 = sum(1 for v in best.values() if v[0] >= 0.9)
low = [w for w in sorted(best) if best[w][0] < 0.5]
if wide == FULL:
    what = '%s end' % ('right' if shift < 0 else 'left')
    off = '' if cam['ref'][0] == wx else ' (cameras: ref %d,%d, end %d,%d)' % (cam['ref'] + cam[FULL])
else:
    what = 'w%s shift %d' % (wide, shift)
    off = ' (cameras: %s)' % ', '.join('%s %d,%d' % ((g,) + cam[g]) for g in games)
print('%s, wide %d-%d: %d of %d columns match a game screen in 90%%+ of rows %d-%d; under 50%%: %s; '
      'black where the game isn\'t: %s%s' % (what, lo, hi, n90, len(best), y0, y1, runs(low), runs(wrong), off))
