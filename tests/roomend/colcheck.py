#!/usr/bin/env python3
"""colcheck.py OUT [NAME] [Y0 Y1]: per column, the game's own screen at the stop point (sref_bot.ppm, its
camera exactly where the wide camera stops) against the wide picture at the room's end (wNAME.ppm, default
wend43: shift +-43), rows Y0-Y1 (default 30-180). Every DS column c must be at wide column c + 43 there:
the game's frame as the wide camera sees it. Prints how many columns match in every row and the share of
each column's rows that match, as runs. Things that move (the player, held at the screen's middle, and
enemies) differ anyway: pick rows above them (8:0:3: 20-79, the walls and pillars) to see the scenery
alone."""
import sys, re, os

def ppm(p):
    d = open(p, 'rb').read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', d)
    return int(m.group(1)), int(m.group(2)), d[m.end():]

def px(I, x, y):
    o = (y * I[0] + x) * 3
    return I[2][o:o + 3]

E = int(os.environ.get('WIDE_E', '43'))   # 0.36: the width each side (16 for 3:2)
d = sys.argv[1]
name = sys.argv[2] if len(sys.argv) > 2 else 'end%d' % E
y0, y1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (30, 180)
G = ppm(os.path.join(d, 'sref_bot.ppm'))
W = ppm(os.path.join(d, 'w%s.ppm' % name))
rows = range(y0, y1 + 1)
res = []
for c in range(256):
    m = sum(1 for y in rows if px(G, c, y) == px(W, c + E, y))
    res.append(100.0 * m / len(rows))
full = sum(1 for v in res if v == 100)
print('w%s rows %d-%d: %d of 256 columns match the game frame at the stop point in every row' % (name, y0, y1, full))
out, cur = [], None
for c, v in enumerate(res):
    k = 'all' if v == 100 else ('>=90%' if v >= 90 else ('>=50%' if v >= 50 else '<50%'))
    if cur and cur[2] == k: cur[1] = c
    else:
        cur = [c, c, k]; out.append(cur)
print('   ' + '  '.join('%d-%d:%s' % tuple(r) for r in out))
