#!/usr/bin/env python3
"""diffpair.py a.ppm b.ppm out.png: a and b stacked with their difference (red) under, 2x."""
import sys
from PIL import Image, ImageChops
a = Image.open(sys.argv[1]).convert('RGB')
b = Image.open(sys.argv[2]).convert('RGB')
d = ImageChops.difference(a, b).convert('L')
mask = d.point(lambda v: 255 if v else 0)
grey = a.convert('L').point(lambda v: v // 3)
red = Image.merge('RGB', (ImageChops.lighter(grey, mask), grey, grey))
W, H = a.size
out = Image.new('RGB', (W, H * 3 + 8), (60, 60, 60))
out.paste(a, (0, 0)); out.paste(b, (0, H + 4)); out.paste(red, (0, 2 * H + 8))
out = out.resize((W * 2, out.size[1] * 2), Image.NEAREST)
out.save(sys.argv[3])
# column profile of differences
cols = [0] * W
px = mask.load()
for y in range(H):
    for x in range(W):
        if px[x, y]: cols[x] += 1
print('columns with differences:', [x for x in range(W) if cols[x]][:10], '...', sum(1 for c in cols if c), 'columns')
