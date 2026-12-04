#!/usr/bin/env python3
"""pixmap.py OUT i [SHIFT] [step_x step_y]: walk.sh's frame i, pixel by pixel. Each pixel of the game's
screen (s<i+1>_bot.ppm) against the wide picture (w<i>.ppm) at two offsets: 43 (where the game's own
frame sits, the scenery left put) and 43 - SHIFT (moved with the room; default the frame's shift from
the log). A coarse map: '=' both match, 'a' only 43, 'b' only moved, '.' neither; then the wide
picture's near-black pixels ('#'). How the 0.19 fault was found: at 8:0:3's right end (shift -43) the
floor and end wall were 'b', the walls and pillars 'a', and wide columns 297-325 black."""
import sys, re, os

def ppm(p):
    d = open(p, 'rb').read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', d)
    return int(m.group(1)), int(m.group(2)), d[m.end():]

def px(I, x, y):
    o = (y * I[0] + x) * 3
    return I[2][o:o + 3]

d, i = sys.argv[1], int(sys.argv[2])
shift = None
if len(sys.argv) > 3: shift = int(sys.argv[3])
else:
    for line in open(os.path.join(d, 'log')):
        m = re.match(r'wshot \S*/w(\d+)\.ppm shift (-?\d+)', line)
        if m and int(m.group(1)) == i: shift = int(m.group(2))
sx = int(sys.argv[4]) if len(sys.argv) > 4 else 3
sy = int(sys.argv[5]) if len(sys.argv) > 5 else 6
W = ppm(os.path.join(d, 'w%d.ppm' % i)); S = ppm(os.path.join(d, 's%d_bot.ppm' % (i + 1)))
mo = 43 - shift
print('frame %d shift %d: game screen against wide at offsets 43 (a) and %d (b)' % (i, shift, mo))
cnt = {'=': 0, 'a': 0, 'b': 0, '.': 0}
for y in range(192):
    row = ''
    for c in range(256):
        g = px(S, c, y)
        a = px(W, c + 43, y) == g
        b = 0 <= c + mo < W[0] and px(W, c + mo, y) == g
        ch = '=' if a and b else 'a' if a else 'b' if b else '.'
        cnt[ch] += 1
        if c % sx == 0: row += ch
    if y % sy == 0: print('%3d %s' % (y, row))
print(cnt)
print('wide near-black (max < 12):')
for y in range(0, 192, sy):
    print('%3d %s' % (y, ''.join('#' if max(px(W, x, y)) < 12 else '-' for x in range(0, W[0], sx))))
