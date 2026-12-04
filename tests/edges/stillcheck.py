#!/usr/bin/env python3
"""At a room's end the wide view must stand still: every wide frame with a
non-zero shift of the same sign shows the room from the same place.
Compares each such frame with the first one and reports where they differ
(should be only where the player and effects move).
  stillcheck.py walk.log [--sign -1|1] [--png diff.png]"""
import re, sys
from PIL import Image, ImageChops

log = sys.argv[1]
sign = -1
png = None
for i, a in enumerate(sys.argv):
    if a == '--sign': sign = int(sys.argv[i + 1])
    if a == '--png': png = sys.argv[i + 1]
shots = []
for line in open(log):
    m = re.match(r'wshot (\S+) shift (-?\d+)', line)
    if m and int(m.group(2)) * sign > 0:
        shots.append((m.group(1), int(m.group(2))))
if len(shots) < 2:
    print('fewer than 2 frames at that end'); sys.exit(1)
ref = Image.open(shots[0][0]).convert('RGB')
W, H = ref.size
union = None
print('reference', shots[0][0], 'shift', shots[0][1], 'size', W, H)
for path, sh in shots[1:]:
    im = Image.open(path).convert('RGB')
    d = ImageChops.difference(ref, im).convert('L').point(lambda v: 255 if v else 0)
    box = d.getbbox()
    n = sum(1 for v in d.getdata() if v)
    print('%-40s shift %4d  differing px %6d  box %s' % (path.split('/')[-1], sh, n, box))
    if box:
        union = box if union is None else (min(union[0], box[0]), min(union[1], box[1]), max(union[2], box[2]), max(union[3], box[3]))
    if png and path == shots[-1][0]:
        Image.merge('RGB', (d, ImageChops.multiply(ref.convert('L'), Image.new('L', ref.size, 128)), d)).save(png)
print('union of differences', union)
