#!/usr/bin/env python3
"""refcheck.py dir ref N1 N2: compare frames fN1..fN2 with fref (where they differ)."""
import sys
from PIL import Image, ImageChops
d, ref, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
r = Image.open('%s/f%s.ppm' % (d, ref)).convert('RGB')
for n in range(a, b + 1):
    im = Image.open('%s/f%d.ppm' % (d, n)).convert('RGB')
    m = ImageChops.difference(r, im).convert('L').point(lambda v: 255 if v else 0)
    print('f%d vs f%s: %6d px  box %s' % (n, ref, sum(1 for v in m.getdata() if v), m.getbbox()))
