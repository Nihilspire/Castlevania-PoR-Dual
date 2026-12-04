#!/usr/bin/env python3
"""side.py out.png scale img1 img2 ...: images side by side on grey, scaled (nearest)."""
import sys
from PIL import Image
out, scale = sys.argv[1], int(sys.argv[2])
ims = [Image.open(p).convert('RGB') for p in sys.argv[3:]]
W = sum(i.size[0] for i in ims) + 4 * (len(ims) - 1)
H = max(i.size[1] for i in ims)
s = Image.new('RGB', (W, H), (60, 60, 60))
x = 0
for im in ims:
    s.paste(im, (x, 0)); x += im.size[0] + 4
s.resize((W * scale, H * scale), Image.NEAREST).save(out)
