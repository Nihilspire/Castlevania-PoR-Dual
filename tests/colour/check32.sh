#!/bin/bash
# 0.32: every colour the core hands out, 2D and 3D, against the game's own palettes. The new game's states (the
# test root ~/por-work/ng/root: 1 name entry, 3 the forest in play) shot as built and the 0.13-0.31 way
# (POR_OLD_COLOURS=1, desktop only). Checks:
#   - the HP bar (2D sprites) and the name entry (2D layers) against the play engine's palette RAM (`vdump`):
#     0.32 explained as is, 0.31 swapped;
#   - Jonathan and the forest (3D) against their ROM palettes (0.13's tint5.py / tint8.py, below the HUD): as is
#     both ways (the 3D is unchanged);
#   - the wide picture's middle equal to the game's screen.
# Pictures go to ~/por-work/colour32 (game art). Run in place: wsl -e bash '<por-dual>/tests/colour/check32.sh'
T=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$T/../.." && pwd)
W=~/por-work/colour32
O=$W/o32; rm -rf $O $W/root; mkdir -p $O; cp -r ~/por-work/ng/root $W/root
cat > $W/c32.txt <<EOF
wide 43
edges 1
load 3
run 6
wshot $O/MODE_jw.ppm
run 1
shot $O/MODE_j
run 14
vdump $O/MODE_v3.bin
run 1
shot $O/MODE_3
load 1
run 20
vdump $O/MODE_v1.bin
wshot $O/MODE_1w.ppm
run 1
shot $O/MODE_1
quit
EOF
cd "$R"
sed 's/MODE/new/g' $W/c32.txt > $W/new.txt
sed 's/MODE/old/g' $W/c32.txt > $W/old.txt
bash tools/drive.sh $W/new.txt $W/root > $W/new.log 2>&1 || { echo "driver failed (new)"; exit 1; }
POR_QEMU_ENV="-E POR_OLD_COLOURS=1" bash tools/drive.sh $W/old.txt $W/root > $W/old.log 2>&1 || { echo "driver failed (old)"; exit 1; }
for m in old new; do
  echo "== $m"
  python3 -I "$T/palcheck.py" $O/${m}_v3.bin $O/${m}_3_bot.ppm 36,2,100,18 'HP bar (2D sprites)' | head -1
  python3 -I "$T/palcheck.py" $O/${m}_v1.bin $O/${m}_1_bot.ppm 0,0,256,192 'name entry (2D layers)' | head -1
  echo -n 'Jonathan (3D): '; python3 -I "$T/tint5.py" $O/${m}_j_bot.ppm 122,113,139,160 | tail -1
  echo -n 'forest below the HUD (3D): '; python3 -I "$T/tint8.py" $O/${m}_j_bot.ppm 0,20,150,37 1460 34c0 34e1 3902 3923 3d44 4164 4585 49c6 4e08 522a 5a6c 741e 5143 4d22 4502 | head -1
done
python3 -I - $O <<'EOF'
import sys
from PIL import Image
o = sys.argv[1]
for n in ('j', '1'):
    w = Image.open('%s/new_%sw.ppm' % (o, n)).convert('RGB')
    s = Image.open('%s/new_%s_bot.ppm' % (o, n)).convert('RGB')
    ex = (w.width - 256) // 2
    m = w.crop((ex, 0, ex + 256, 192))
    d = sum(1 for y in range(192) for x in range(256) if m.getpixel((x, y)) != s.getpixel((x, y)))
    print('wide middle against the game screen (%s): %d of 49152 differ' % (n, d))
EOF
