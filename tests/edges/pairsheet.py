#!/usr/bin/env python3
"""pairsheet.py dir out.png N1 N2 [step]: each wide frame with the game's own
screen (taken a frame later) beside it, one row per frame."""
import sys
from PIL import Image, ImageDraw
d, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
rows = []
for n in range(a, b + 1, step):
    w = Image.open('%s/f%d.ppm' % (d, n)).convert('RGB')
    try:
        g = Image.open('%s/f%d_bot.ppm' % (d, n)).convert('RGB')
    except FileNotFoundError:
        g = Image.new('RGB', (256, 192))
    row = Image.new('RGB', (w.size[0] + 8 + 256, 192), (70, 70, 70))
    row.paste(w, (0, 0)); row.paste(g, (w.size[0] + 8, 0))
    ImageDraw.Draw(row).text((2, 180), 'f%d' % n, fill=(255, 255, 0))
    rows.append(row)
sheet = Image.new('RGB', (rows[0].size[0], len(rows) * 196), (70, 70, 70))
for i, r in enumerate(rows):
    sheet.paste(r, (0, i * 196))
sheet.save(out)
