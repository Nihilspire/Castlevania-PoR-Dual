#!/usr/bin/env python3
"""picsum.py: a checksum of each reference sub-weapon picture (~/por-work/sprites/out_subw), over the
opaque pixels: sum((y*w + x + 1) * (r*65536 + g*256 + b)) mod 2^32, as probe3.js computes in the page."""
import glob, os, re
from PIL import Image
d = os.path.expanduser('~/por-work/sprites/out_subw')
files = sorted(glob.glob(d + '/*.png'))
print('files:', ' '.join(os.path.basename(f) for f in files[:6]), '...')
for f in files:
    im = Image.open(f)
    mode = im.mode
    im = im.convert('RGBA')
    w, h = im.size
    px = im.load()
    s = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a: s = (s + (y * w + x + 1) * (r * 65536 + g * 256 + b)) % (1 << 32)
    print('%-28s %s %dx%d %08x' % (os.path.basename(f), mode, w, h, s))
