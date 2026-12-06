#!/bin/bash
# 0.33: a save state's picture (what the launcher and the pause menu's LOAD show) against the screen it was taken
# from. The new game's states (the test root ~/por-work/ng/root: 3 the forest in play, 1 the name entry) loaded,
# shot, saved to slots 5 and 6, shot again, then each slot's picture read as the app reads it (driver `stshot`,
# porjni.c stateShot). The picture is RGB565, so the screens are cut to 5-6-5 bits before comparing.
#   - as built: the picture equal to the screen; 0.32's packer (red taken from the third byte) would have stored
#     the screen with red and blue swapped, counted here as that swap of the screen;
#   - the 0.13-0.31 way (POR_OLD_COLOURS=1, desktop only): the picture equal to that build's screen, 2D swapped.
# Pictures go to ~/por-work/colour33 (game art). Run in place: wsl -e bash '<por-dual>/tests/colour/check33.sh'
T=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$T/../.." && pwd)
W=~/por-work/colour33
O=$W/o33; rm -rf $O $W/root; mkdir -p $O; cp -r ~/por-work/ng/root $W/root
cat > $W/c33.txt <<EOF
wide 43
edges 1
load 3
run 6
shot $O/MODE_3a
save 5
shot $O/MODE_3b
stshot 5 $O/MODE_s3
load 1
run 20
shot $O/MODE_1a
save 6
shot $O/MODE_1b
stshot 6 $O/MODE_s1
quit
EOF
cd "$R"
sed 's/MODE/new/g' $W/c33.txt > $W/new.txt
sed 's/MODE/old/g' $W/c33.txt > $W/old.txt
bash tools/drive.sh $W/new.txt $W/root > $W/new.log 2>&1 || { echo "driver failed (new)"; exit 1; }
POR_QEMU_ENV="-E POR_OLD_COLOURS=1" bash tools/drive.sh $W/old.txt $W/root > $W/old.log 2>&1 || { echo "driver failed (old)"; exit 1; }
grep -h 'drive: stshot\|drive: state' $W/new.log $W/old.log
python3 -I - $O <<'EOF'
import sys
from PIL import Image
o = sys.argv[1]
def px(p):
    return list(Image.open(p).convert('RGB').getdata())
def cut(c):
    return (c[0] & 0xf8, c[1] & 0xfc, c[2] & 0xf8)
def diff(a, b):
    return sum(1 for x, y in zip(a, b) if cut(x) != cut(y))
for m in ('new', 'old'):
    print('==', m)
    for n, name in (('3', 'forest in play (3D and 2D)'), ('1', 'name entry (2D)')):
        for s in ('top', 'bot'):
            st = px('%s/%s_s%s_%s.ppm' % (o, m, n, s))
            a = px('%s/%s_%sa_%s.ppm' % (o, m, n, s))
            b = px('%s/%s_%sb_%s.ppm' % (o, m, n, s))
            line = '%s %s: picture against the screen %d / %d of 49152 differ (before / after the save)' % (
                name, s, diff(st, a), diff(st, b))
            if m == 'new':
                sw = [(c[2], c[1], c[0]) for c in a]
                line += '; 0.32 would have stored %d differing' % diff(sw, a)
            print(line)
EOF
