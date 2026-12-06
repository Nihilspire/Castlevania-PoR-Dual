#!/bin/bash
# HIGHLIGHT LAST KILL (0.34): real RAM for the panel test. The 1000% save (~/por-work/scan/root, slot 1) in Forest of
# Doom's long room (7:0:9, clip 14's), Jonathan whipping as he walks right; a dump every swing (kNN.bin), so some pairs
# have a kill between them. Then the new game's forest (~/por-work/ng/root, slot 3) as a far-off state to "load".
# Dumps go to ~/por-work/lastkill (game RAM, local). Run in place: wsl -e bash '<por-dual>/tests/lastkill/mkdumps.sh'
T=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$T/../.." && pwd)
W=~/por-work/lastkill
O=$W/dumps; rm -rf $O $W/root $W/ngroot; mkdir -p $O $W/root/User/savestates $W/root/User/backup
cp -r ~/por-work/scan/root/system $W/root/
cp ~/por-work/scan/root/User/backup/* $W/root/User/backup/
cp ~/por-work/scan/root/User/savestates/rom_1.dss $W/root/User/savestates/
cp -r ~/por-work/ng/root $W/ngroot
{
  echo 'load 1'; echo 'run 4'; echo 'god 1'; echo 'phase 1'; echo 'run 2'
  echo 'warp 7 0 9 470 150'; echo 'settle 600 40'
  echo 'tap X 4'; echo 'run 90'; echo 'where'
  echo "dump $O/k00.bin"
  for i in $(seq 1 30); do
    echo 'run 12 R'; echo 'tap Y 3'; echo 'run 14'
    printf 'dump %s/k%02d.bin\n' $O $i
  done
  echo 'where'; echo 'quit'
} > $W/kills.txt
printf 'load 3\nrun 6\nwhere\ndump %s/forest.bin\nquit\n' $O > $W/forest.txt
cd "$R"
bash tools/drive.sh $W/kills.txt $W/root > $W/kills.log 2>&1 || { echo "driver failed (kills)"; tail -5 $W/kills.log; exit 1; }
bash tools/drive.sh $W/forest.txt $W/ngroot > $W/forest.log 2>&1 || { echo "driver failed (forest)"; exit 1; }
grep -h '^where' $W/kills.log $W/forest.log
python3 -I - $O <<'EOF'
import glob, os, struct, sys
o = sys.argv[1]
def kills(p):
    b = open(p, 'rb').read()
    return struct.unpack_from('<155H', b, 0x111D76)
ks = sorted(glob.glob(os.path.join(o, 'k*.bin')))
prev = kills(ks[0])
print('k00: total kills %d' % sum(prev))
for p in ks[1:]:
    k = kills(p)
    d = {e: k[e] - prev[e] for e in range(155) if k[e] != prev[e]}
    if d:
        print('%s: %s' % (os.path.basename(p), d))
    prev = k
print('forest: total kills %d' % sum(kills(os.path.join(o, 'forest.bin'))))
EOF
