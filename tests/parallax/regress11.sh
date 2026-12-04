#!/bin/bash
# 0.11 regression for the backdrop and perspective changes:
# (1) the n3 walk (new game, forest into the Entrance) again against its 0.8 frames (n3 as regress.sh left it)
# (2) offcheck.sh (the game's own screens with room edges on and off; wide frames at shift 0)
# (3) the Change Cube check (drop7 fix run + cubecheck.py)
cd ~/por-work/edge
if [ ! -d n3_08 ]; then cp -r n3 n3_08; fi
bash run.sh n3.txt > n3_11.log 2>&1
python3 - <<'EOF'
from PIL import Image, ImageChops
same = diff = 0
for n in range(1, 91):
    try:
        a = Image.open('n3_08/f%d.ppm' % n).convert('RGB'); b = Image.open('n3/f%d.ppm' % n).convert('RGB')
    except FileNotFoundError:
        continue
    box = ImageChops.difference(a, b).getbbox()
    if box is None: same += 1
    else:
        diff += 1; print('f%d differs in %s' % (n, box))
print('n3 wide frames: %d identical to 0.8, %d differ' % (same, diff))
EOF
bash offcheck.sh oc11 43 | tail -5
cd ~/por-work/show
bash ~/por-work/edge/run.sh drop7fix.txt -E POR_WIDE_OAM=all > drop7fix11.log 2>&1
python3 cubecheck.py drop7fix11.log | tail -1
