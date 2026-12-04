#!/usr/bin/env python3
"""tint8.py IMG BOX PALWORDS...: how many pixels in BOX match the given palette (RGB555 words, as read from
texture palette VRAM) as is, and with red and blue swapped (within 8 per channel)."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
box = tuple(int(v) for v in sys.argv[2].split(','))
words = [int(w, 16) for w in sys.argv[3:]]
def c8(v): return (v << 3) | (v >> 2)
ref = [(c8(c & 31), c8((c >> 5) & 31), c8((c >> 10) & 31)) for c in words]
sw = [(b, g, r) for r, g, b in ref]
def ok(c, tab): return min(max(abs(a - b) for a, b in zip(c, r)) for r in tab) <= 8
tot = a = b = 0
for y in range(box[1], box[3]):
    for x in range(box[0], box[2]):
        c = im.getpixel((x, y)); tot += 1
        a += ok(c, ref); b += ok(c, sw)
print('pixels %d: as is %d, red/blue swapped %d' % (tot, a, b))
print('sample', [im.getpixel((x, box[1] + 4)) for x in range(box[0], box[2], max(1, (box[2] - box[0]) // 6))])
