#!/usr/bin/env python3
"""pagesheet.py walk.log out.png: the last wide shot of each tagged stretch (room TAG lines), 4 a row."""
import re, sys
from PIL import Image, ImageDraw
last = {}
order = []
tag = None
for line in open(sys.argv[1]):
    m = re.match(r'room (\S+) state', line)
    if m:
        tag = m.group(1)
        continue
    m = re.match(r'wshot (\S+) shift', line)
    if m and tag:
        if tag not in last:
            order.append(tag)
        last[tag] = m.group(1)
tags = [t for t in order if t.startswith('page')] + ['closing']
ims = [(t, Image.open(last[t]).convert('RGB')) for t in tags if t in last]
W, H = ims[0][1].size
cols = 4
sheet = Image.new('RGB', (cols * (W + 6), ((len(ims) + cols - 1) // cols) * (H + 6)), (60, 60, 60))
d = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate(ims):
    x, y = (i % cols) * (W + 6), (i // cols) * (H + 6)
    sheet.paste(im, (x, y))
    d.text((x + 3, y + H - 12), t, fill=(255, 255, 0))
sheet.save(sys.argv[2])
