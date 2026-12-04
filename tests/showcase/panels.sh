#!/bin/bash
# The panel's pages for the showcase (the 1000% save's RAM, Master's Keep), and a title retake.
cd "/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
O=~/por-work/show/pages
python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/save35480_keep.bin $O/low --size=1100x960 --quest=24 --card=77 --flip=1,0 | tail -1
python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/save35480_keep.bin $O/top --size=1651x1080 --tabs=mastery,drops | tail -1
cat > ~/por-work/edge/showD.txt <<'EOF'
wide 43
edges 1
border 3
run 700
tap T 4
run 100
tap T 4
run 60
wshot /home/nihilspire/por-work/show/cap/title1_wide.ppm
run 1
shot /home/nihilspire/por-work/show/cap/title1
run 120
wshot /home/nihilspire/por-work/show/cap/title2_wide.ppm
run 1
shot /home/nihilspire/por-work/show/cap/title2
run 200
wshot /home/nihilspire/por-work/show/cap/title3_wide.ppm
run 1
shot /home/nihilspire/por-work/show/cap/title3
quit
EOF
ROOT=~/por-work/save35480 bash ~/por-work/edge/run.sh showD.txt > ~/por-work/show/showD.log 2>&1
grep -c '^wshot' ~/por-work/show/showD.log
ls $O | tr '\n' ' '
