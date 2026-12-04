#!/usr/bin/env python3
"""tint5.py IMG x0,y0,x1,y1: the colours the core drew in the box (Jonathan) against his ROM palette 0
as it is and with red and blue swapped: how many of the drawn pixels each explains exactly (within 8)."""
import sys
from PIL import Image
sys.path.insert(0, '/home/nihilspire/por-work/sprites')
import render_enemy as R
rom = R.Rom('/home/nihilspire/por-work/rom.nds'); rom.reset_loaded()
p = rom.read(0x0221E7F4, 88); pal = R.u32(p, 8)
cols = [R.u16(rom.read(pal + 4 + 2 * k, 2), 0) for k in range(16)]
def c8(v): return (v << 3) | (v >> 2)
ref = [(c8(c & 31), c8((c >> 5) & 31), c8((c >> 10) & 31)) for c in cols]
sw = [(b, g, r) for r, g, b in ref]
im = Image.open(sys.argv[1]).convert('RGB')
box = tuple(int(v) for v in sys.argv[2].split(','))
seen = {}
for y in range(box[1], box[3]):
    for x in range(box[0], box[2]):
        c = im.getpixel((x, y)); seen[c] = seen.get(c, 0) + 1
def near(c, tab):
    d, k = min((max(abs(a - b) for a, b in zip(c, r)), k) for k, r in enumerate(tab))
    return d, k
tot = sum(seen.values()); a = b = 0
for c, n in sorted(seen.items(), key=lambda kv: -kv[1])[:24]:
    d1, k1 = near(c, ref); d2, k2 = near(c, sw)
    print('%-16s x%-3d  as is: entry %2d off %3d   swapped: entry %2d off %3d' % (c, n, k1, d1, k2, d2))
for c, n in seen.items():
    if near(c, ref)[0] <= 8: a += n
    if near(c, sw)[0] <= 8: b += n
print('pixels %d: explained by the palette as is %d, with red and blue swapped %d' % (tot, a, b))
