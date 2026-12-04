#!/bin/bash
# 0.7's panel pages into Renders/link-0.7: the 1000% save (two columns, the Duo's lower display),
# a new game, ORIGINAL mode's one-column panel on the top display, a card turning over, the pull tab.
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
R="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/Renders/link-0.7"
mkdir -p "$R"
rm -f "$R"/*.png
cd "$P"
L=~/por-work/theme/lt
python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/save35480_keep.bin $L/k --size=1066x1080 --card=75 --flip=1,0 | tail -1
python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/newgame_entrance.bin $L/n --size=1066x1080 --tabs=mastery,drops | tail -1
python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/save35480_keep.bin $L/o --size=1650x1080 --tabs=mastery,drops | tail -1
for t in mastery quests drops card flip flipped; do cp $L/k_$t.png "$R/1 lower display, 1000 save - $t.png"; done
for t in mastery drops; do cp $L/n_$t.png "$R/2 lower display, new game - $t.png"; done
for t in mastery drops; do cp $L/o_$t.png "$R/3 top display (ORIGINAL), 1000 save - $t.png"; done
python3 ~/por-work/theme/shot.py tests/tabpreview.html "$R/4 pull tab - shut and open.png" 420 260
ls "$R"
