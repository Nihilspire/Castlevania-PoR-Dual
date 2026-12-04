#!/usr/bin/env python3
"""Convert driver PPM shots to PNG, optionally stacking a top/bottom pair
and scaling up.   ppm2png.py out.png in1.ppm [in2.ppm ...] [--scale N]
Several inputs are stacked vertically with a 4 px grey gap."""
import sys
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
scale = 1
for a in sys.argv[1:]:
    if a.startswith('--scale='):
        scale = int(a.split('=')[1])
out, ins = args[0], args[1:]
ims = [Image.open(p).convert('RGB') for p in ins]
w = max(i.width for i in ims)
h = sum(i.height for i in ims) + 4 * (len(ims) - 1)
canvas = Image.new('RGB', (w, h), (64, 64, 64))
y = 0
for i in ims:
    canvas.paste(i, ((w - i.width) // 2, y))
    y += i.height + 4
if scale > 1:
    canvas = canvas.resize((w * scale, h * scale), Image.NEAREST)
canvas.save(out)
