#!/usr/bin/env python3
"""glyphs.py rom.nds out.png: every LD_font_u8 record in file order, 16 a row, with its id under it."""
import sys
from PIL import Image, ImageDraw
rom = open(sys.argv[1], 'rb').read()
off, size = 0x029a3a00, 2256
recs = [(rom[off + k * 10] << 8 | rom[off + k * 10 + 1], rom[off + k * 10 + 2: off + k * 10 + 10]) for k in range(size // 10)]
cols = 16
im = Image.new('RGB', (cols * 24, ((len(recs) + cols - 1) // cols) * 22), (20, 14, 34))
px = im.load()
d = ImageDraw.Draw(im)
for i, (cid, rows) in enumerate(recs):
    x0, y0 = (i % cols) * 24 + 2, (i // cols) * 22 + 2
    for r in range(8):
        for c in range(8):
            if (rows[r] >> (7 - c)) & 1:
                px[x0 + c, y0 + r] = (255, 255, 255)
    d.text((x0, y0 + 10), '%02x' % cid, fill=(150, 150, 90))
im.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST).save(sys.argv[2])
print(len(recs), 'records; ids not in order:', [ (i, hex(c)) for i, (c, _) in enumerate(recs) if c != i][:12])
