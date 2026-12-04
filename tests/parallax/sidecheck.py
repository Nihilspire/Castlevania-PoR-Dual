#!/usr/bin/env python3
"""sidecheck.py DIR: for each wide shot wN.ppm, the share of pure black pixels in each 43-px side and in
the middle (rows 16-175): a side much blacker than the middle is a background that stops short."""
import glob, os, re, sys
from PIL import Image
rows = []
for p in sorted(glob.glob(os.path.join(sys.argv[1], 'w*.ppm')), key=lambda s: int(re.findall(r'\d+', os.path.basename(s))[0])):
    im = Image.open(p).convert('RGB'); px = im.load(); W, H = im.size; e = (W - 256) // 2
    def black(x0, x1):
        n = t = 0
        for y in range(16, 176):
            for x in range(x0, x1):
                t += 1; n += px[x, y] == (0, 0, 0)
        return 100.0 * n / t
    l, m, r = black(0, e), black(e, W - e), black(W - e, W)
    flag = ' <-- side' if max(l, r) > m + 20 else ''
    print('%-6s left %5.1f%%  middle %5.1f%%  right %5.1f%%%s' % (os.path.basename(p), l, m, r, flag))
