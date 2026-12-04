#!/bin/bash
# Sweep three more portrait worlds: area 3 (castle sector 4 room 18), 5 (sector 6 room 1), 7 (sector 8 room 1).
cd ~/por-work/edge
for spec in a3:020e6700 a5:020e6a18 a7:020e7660; do
    tag=${spec%%:*}; meta=${spec##*:}
    mkdir -p ~/por-work/px/$tag
    python3 ~/por-work/show/px20.py $tag $meta
    ROOT=~/por-work/save35480 bash run.sh px20_$tag.txt > ~/por-work/px/px20_$tag.log 2>&1
    echo "== $tag: area $(grep -E '^02111785' ~/por-work/px/px20_$tag.log | tail -1)"
    python3 ~/por-work/show/walk2.py ~/por-work/px/px20_$tag.log | awk 'NR%4==1' | cut -c1-110
    python3 ~/por-work/show/sidecheck.py ~/por-work/px/$tag | grep side | head -8
done
