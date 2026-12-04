#!/usr/bin/env python3
"""Make the edges-0.4 renders: device-size pictures (Retroid Pocket Duo top
display, 1920x1080) and a labelled options sheet."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
E = os.path.expanduser('~/por-work/edge')
os.makedirs(out, exist_ok=True)


def device(src):
    im = Image.open(src).convert('RGB')
    w, h = im.size
    s = min(1920 / w, 1080 / h)
    big = im.resize((round(w * s), round(h * s)), Image.NEAREST)
    canvas = Image.new('RGB', (1920, 1080))
    canvas.paste(big, ((1920 - big.size[0]) // 2, (1080 - big.size[1]) // 2))
    return canvas


items = [
    ('1 room end 16x9 - 0.3 (past the room).png', 'oc0/f20.ppm'),
    ('1 room end 16x9 - 0.4 (stops at the room).png', 'oc1/f20.ppm'),
    ('2 narrow room 16x9 - 0.3 (nothing).png', 'bd/s0_43.ppm'),
    ('2 narrow room 16x9 - A stone with a gold edge.png', 'bd/s1_43.ppm'),
    ('2 narrow room 16x9 - B gilded picture frame.png', 'bd/s3_43.ppm'),
    ('2 narrow room 16x9 - C the room mirrored, dimmed.png', 'bd/s4_43.ppm'),
    ('3 narrow room 3x2 - A stone with a gold edge.png', 'bd/s1_16.ppm'),
    ('3 narrow room 3x2 - B gilded picture frame.png', 'bd/s3_16.ppm'),
    ('3 narrow room 3x2 - C the room mirrored, dimmed.png', 'bd/s4_16.ppm'),
    ('4 pages - title, gilded frame.png', 't4.ppm'),
    ('4 pages - pause menu, gilded frame.png', 't3.ppm'),
]
for name, src in items:
    device(os.path.join(E, src)).save(os.path.join(out, name))

# the options sheet: each option at 2x, 16:9 beside 3:2
font = ImageFont.load_default()
rows = [('A  stone with a gold edge', 1), ('B  gilded picture frame', 3), ('C  the room mirrored, dimmed', 4)]
W = 342 * 2 + 24 + 288 * 2
sheet = Image.new('RGB', (W + 32, len(rows) * (192 * 2 + 40) + 40), (24, 24, 28))
d = ImageDraw.Draw(sheet)
d.text((16, 12), 'Narrow rooms (one screen wide): what goes either side.   Left: 16:9.  Right: 3:2.', fill=(230, 230, 230), font=font)
y = 40
for label, style in rows:
    d.text((16, y), label, fill=(255, 220, 120), font=font)
    a = Image.open(os.path.join(E, 'bd/s%d_43.ppm' % style)).convert('RGB').resize((342 * 2, 384), Image.NEAREST)
    b = Image.open(os.path.join(E, 'bd/s%d_16.ppm' % style)).convert('RGB').resize((288 * 2, 384), Image.NEAREST)
    sheet.paste(a, (16, y + 16))
    sheet.paste(b, (16 + 342 * 2 + 24, y + 16))
    y += 192 * 2 + 40
sheet.save(os.path.join(out, '0 options sheet.png'))
print('wrote', len(items) + 1, 'pictures to', out)
