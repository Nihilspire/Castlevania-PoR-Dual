#!/usr/bin/env python3
"""up2.py OUT.png IN.ppm...: the pictures stacked, each 2x nearest."""
import sys
from PIL import Image
ims = [Image.open(p).convert('RGB') for p in sys.argv[2:]]
ims = [im.resize((im.width * 2, im.height * 2), Image.NEAREST) for im in ims]
W = max(i.width for i in ims); H = sum(i.height + 6 for i in ims)
c = Image.new('RGB', (W, H), (60, 60, 60)); y = 0
for i in ims:
    c.paste(i, (0, y)); y += i.height + 6
c.save(sys.argv[1])
