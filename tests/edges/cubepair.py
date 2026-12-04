#!/usr/bin/env python3
"""cubepair.py OUT.png: the Change Cube room's right part at shifts 6/13/20, 0.7 (top) against the fix
(bottom), from drop7's frames, 2x. Game art: scratchpad or Renders only."""
import sys
from PIL import Image
D = '/home/nihilspire/por-work/show/drop/'
names = ['13', '14', '32', '3']
crop = (180, 60, 342, 192)
w, h = crop[2] - crop[0], crop[3] - crop[1]
out = Image.new('RGB', (len(names) * (w * 2 + 6), 2 * (h * 2 + 6)), (40, 40, 40))
for r, tag in enumerate(['still', 'fix']):
    for c, n in enumerate(names):
        im = Image.open(D + tag + n + '.ppm').convert('RGB').crop(crop).resize((w * 2, h * 2), Image.NEAREST)
        out.paste(im, (c * (w * 2 + 6), r * (h * 2 + 6)))
out.save(sys.argv[1])
