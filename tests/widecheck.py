#!/usr/bin/env python3
"""Wide frames from the desktop driver against the game's own screen.
  widecheck.py dir [--sheet out.png]
For each <name>_wide.ppm with its <name>_bot.ppm: the wide frame's middle 256 columns must
equal the DS lower screen exactly; reports how much of each side band is drawn (not black)
and, with --sheet, stacks the wide frames into one picture (game art: keep it local)."""
import glob
import os
import sys

from PIL import Image

d = sys.argv[1]
sheet = None
for a in sys.argv[2:]:
    if a.startswith('--sheet='):
        sheet = a.split('=', 1)[1]
names = sorted(glob.glob(os.path.join(d, '*_wide.ppm')), key=lambda p: (len(p), p))
bad = 0
frames = []
for wp in names:
    base = wp[:-len('_wide.ppm')]
    w = Image.open(wp).convert('RGB')
    b = Image.open(base + '_bot.ppm').convert('RGB')
    e = (w.width - 256) // 2
    mid = w.crop((e, 0, e + 256, 192))
    diff = sum(1 for p, q in zip(mid.getdata(), b.getdata()) if p != q)
    px = w.load()
    def drawn(x0, x1):
        n = tot = 0
        for y in range(192):
            for x in range(x0, x1):
                tot += 1
                if px[x, y] != (0, 0, 0):
                    n += 1
        return 100.0 * n / max(1, tot)
    l, r = drawn(0, e), drawn(256 + e, w.width)
    status = 'ok' if diff == 0 else 'MIDDLE DIFFERS (%d px)' % diff
    if diff:
        bad += 1
    print('%-12s %dx192  middle %s  left %.0f%% drawn  right %.0f%% drawn' % (os.path.basename(base), w.width, status, l, r))
    frames.append(w)
if sheet and frames:
    cols = 3
    rows = (len(frames) + cols - 1) // cols
    fw = frames[0].width
    out = Image.new('RGB', (cols * (fw + 4), rows * 196), (64, 64, 64))
    for k, f in enumerate(frames):
        out.paste(f, ((k % cols) * (fw + 4), (k // cols) * 196))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(sheet)
sys.exit(1 if bad else 0)
