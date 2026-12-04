#!/usr/bin/env python3
"""The wide picture against the game's own screen, frame by frame.
Wide column X shows DS screen column X - extra + shift, so every DS column
should appear in the wide picture at X = c + extra - shift, identical, but
for the HUD (it stays put while the room moves: rows above --hud are left
out) and the moving player is fine since the game's screen has it too.
Needs a walk made with mkwalk.py --shots-too (the game's screen one frame
later, as the driver's snapshot lags the finished frame by one).
  middlecheck.py walk.log [--hud 32]"""
import re, sys
from PIL import Image

log = sys.argv[1]
hud = 32
for i, a in enumerate(sys.argv):
    if a == '--hud': hud = int(sys.argv[i + 1])
lines = open(log).read().splitlines()
bad_frames = 0
total = 0
for ln in lines:
    m = re.match(r'wshot (\S+)\.ppm shift (-?\d+)', ln)
    if not m:
        continue
    base, shift = m.group(1), int(m.group(2))
    try:
        wide = Image.open(base + '.ppm').convert('RGB')
        game = Image.open(base + '_bot.ppm').convert('RGB')
    except FileNotFoundError:
        continue
    W, H = wide.size
    extra = (W - 256) // 2
    wp, gp = wide.load(), game.load()
    diff = 0
    cols = set()
    for y in range(hud, H):
        for c in range(256):
            X = c + extra - shift
            if 0 <= X < W and wp[X, y] != gp[c, y]:
                diff += 1
                cols.add(c)
    total += 1
    if diff:
        bad_frames += 1
    print('%-12s shift %4d  differing px %6d  DS columns %s' % (base.split('/')[-1], shift, diff,
          (min(cols), max(cols)) if cols else '-'))
print('frames %d, with differences %d' % (total, bad_frames))
