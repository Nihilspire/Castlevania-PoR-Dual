"""palcheck.py VDUMP IMG BOX LABEL (0.32): a box's drawn pixels against the play engine's palette (the driver's
`vdump`: 128 bytes of header, then palette RAM, BG 0x000-0x1ff and OBJ 0x200-0x3ff, RGB555 with red in the low
bits) as is and with red and blue swapped. Prints how many pixels each explains (every channel within 4 of the
5-bit value widened), and the most common colours with their best match either way.

0.31 (the HP bar, x 36-100 y 2-18 in the forest): as is 66 of 1024, swapped 191; 0.32: 191 / 66."""
import struct
import sys
from collections import Counter

from PIL import Image

vd, img, box, label = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
x0, y0, x1, y1 = map(int, box.split(','))
data = open(vd, 'rb').read()
pal = struct.unpack('<512H', data[128:128 + 0x400])


def widen(v):
    return (v << 3) | (v >> 2)


as_is = {}
swapped = {}
for i, h in enumerate(pal):
    r, g, b = widen(h & 31), widen((h >> 5) & 31), widen((h >> 10) & 31)
    as_is.setdefault((r, g, b), i)
    swapped.setdefault((b, g, r), i)


def near(c, table):
    best = None
    for k, i in table.items():
        d = max(abs(k[0] - c[0]), abs(k[1] - c[1]), abs(k[2] - c[2]))
        if best is None or d < best[0]:
            best = (d, i)
    return best


im = Image.open(img).convert('RGB')
cnt = Counter(im.getpixel((x, y)) for y in range(y0, y1) for x in range(x0, x1))
a = b = tot = 0
for c, n in cnt.items():
    tot += n
    if near(c, as_is)[0] <= 4:
        a += n
    if near(c, swapped)[0] <= 4:
        b += n
print('%s: %d px, %d colours: explained as is %d, swapped %d' % (label, tot, len(cnt), a, b))
for c, n in cnt.most_common(8):
    da, ds = near(c, as_is), near(c, swapped)
    print('  %-16s x%-5d as is: entry %3x off %3d   swapped: entry %3x off %3d' % (c, n, da[1], da[0], ds[1], ds[0]))
