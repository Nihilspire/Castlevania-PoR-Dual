#!/bin/bash
# 0.8 regression: (1) the n3 walk (new game, forest into the Entrance, 90 wide shots) again, against
# its frames from 0.4-0.7: differences only where a room sprite (the Change Cube) moved; (2) offcheck.
cd ~/por-work/edge
if [ ! -d n3_old ]; then cp -r n3 n3_old; fi
bash run.sh n3.txt -E POR_WIDE_OAM=all > n3_new.log 2>&1
python3 - <<'EOF'
import re
from PIL import Image, ImageChops
shifts = {}
for ln in open('/home/nihilspire/por-work/edge/n3_new.log', errors='replace'):
    m = re.match(r'wshot \S+/(f\d+)\.ppm shift (-?\d+)', ln)
    if m: shifts[m.group(1)] = int(m.group(2))
same = diff = 0
for n in range(1, 91):
    f = 'f%d' % n
    try:
        a = Image.open('n3_old/%s.ppm' % f).convert('RGB'); b = Image.open('n3/%s.ppm' % f).convert('RGB')
    except FileNotFoundError:
        continue
    box = ImageChops.difference(a, b).getbbox()
    if box is None: same += 1
    else:
        diff += 1
        print('%s shift %s differs in %s (%dx%d)' % (f, shifts.get(f), box, box[2] - box[0], box[3] - box[1]))
print('n3 wide frames: %d identical to before, %d differ' % (same, diff))
EOF
bash offcheck.sh oc8 43 | tail -6
