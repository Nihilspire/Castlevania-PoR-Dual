#!/usr/bin/env python3
"""sheet.py out.png N1 N2 ...: showcase shots (by number) side by side, scaled down, for checking."""
import glob, os, sys
from PIL import Image
# the project's Renders folder, beside por-dual
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'Renders', 'showcase-0.7'))
ims = []
for n in sys.argv[2:]:
    f = sorted(glob.glob('%s/%02d *.png' % (R, int(n))))[0]
    im = Image.open(f).convert('RGB')
    ims.append(im.resize((im.width // 3, im.height // 3), Image.LANCZOS))
W = sum(i.width for i in ims) + 8 * (len(ims) - 1)
s = Image.new('RGB', (W, ims[0].height), (60, 60, 60))
x = 0
for im in ims:
    s.paste(im, (x, 0)); x += im.width + 8
s.save(sys.argv[1])
