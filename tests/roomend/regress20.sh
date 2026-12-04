#!/bin/bash
# 0.20 regression for the perspective K change (wide3d.c), after tests/parallax/regress11.sh:
# (1) the n3 walk (new game, forest into the Entrance) against 0.19's frames (n3_19: the same walk with
#     a driver built from 0.19's wide3d.c; 0.8's frames predate 0.13's colour fix, so all differ)
# (2) ../edges/offcheck.sh: the game's own screens with room edges on and off, wide frames at shift 0
# (3) the Change Cube (drop7 fix run + cubecheck.py)
# (4) City of Haze room 1's end in 2-frame steps (../parallax/px17.py) against its stop-point frame, and
#     the same numbers from 0.11's run (st2) if it is there
# (5) Dark Academy 8:0:3's right end: endref.sh, endcmp.py, colcheck.py (all rows, and the wall rows), endcol.py
# Needs ~/por-work/edge (a copy of ../edges), ~/por-work/show (drop7*), ~/por-work/save35480 (state 8).
cd ~/por-work/edge
echo "== (1) n3"
mkdir -p n3
bash run.sh n3.txt > n3_20.log 2>&1
python3 - <<'EOF'
from PIL import Image, ImageChops
same = diff = 0
for n in range(1, 91):
    try:
        a = Image.open('n3_19/f%d.ppm' % n).convert('RGB'); b = Image.open('n3/f%d.ppm' % n).convert('RGB')
    except FileNotFoundError:
        continue
    box = ImageChops.difference(a, b).getbbox()
    if box is None: same += 1
    else:
        diff += 1; print('f%d differs in %s' % (n, box))
print('n3 wide frames: %d identical to 0.19, %d differ' % (same, diff))
EOF
echo "== (2) offcheck"
bash offcheck.sh oc20 43 | tail -5
echo "== (3) Change Cube"
cd ~/por-work/show
bash ~/por-work/edge/run.sh drop7fix.txt -E POR_WIDE_OAM=all > drop7fix20.log 2>&1
python3 cubecheck.py drop7fix20.log | tail -1
echo "== (4) City of Haze room 1's end"
cd ~/por-work/edge
mkdir -p ~/por-work/px/st20
python3 ~/pd/tests/parallax/px17.py st20
ROOT=~/por-work/save35480 bash run.sh px17_st20.txt -E POR_WIDE_PERSPK=1 > ~/por-work/px/px17_st20.log 2>&1
grep -a '^persp K' ~/por-work/px/px17_st20.log | awk '!seen[$4 $5 $6]++' | head -3
python3 refcheck.py ~/por-work/px/st20 30 15 29 2>/dev/null > /tmp/st20.txt
[ -d ~/por-work/px/st2 ] && python3 refcheck.py ~/por-work/px/st2 30 15 29 2>/dev/null > /tmp/st2.txt
paste -d'|' /tmp/st20.txt /tmp/st2.txt 2>/dev/null | awk -F'|' '{split($1,a," "); split($2,b," "); printf "%s %s px (0.11: %s)\n", a[1], a[4], b[4]}'
echo "== (5) Dark Academy 8:0:3's right end"
O=~/por-work/roomend/reg20_8_0_3r
bash ~/pd/tests/roomend/endref.sh 8 0 3 512 r 175 $O > /dev/null
python3 ~/pd/tests/roomend/endcmp.py $O
python3 ~/pd/tests/roomend/colcheck.py $O end43
python3 ~/pd/tests/roomend/colcheck.py $O end43 20 79
python3 ~/pd/tests/roomend/endcol.py $O
