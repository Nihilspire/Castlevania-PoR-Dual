#!/bin/bash
# The pause menu's pages at 16:9 and 3:2 (1000% save) and at 16:9 in the new game: each side of every
# frame must be the border, the room, or black; never the page wrapping round.
cd ~/por-work/edge
for e in 43 16; do
    python3 mkpause.py pz$e.txt ~/por-work/edge/pz$e $e > /dev/null
    ROOT=~/por-work/save35480 bash run.sh pz$e.txt > pz$e.log 2>&1
    echo "1000% save, extra $e: $(python3 pagecheck.py pz$e.log | tail -1)"
done
python3 mkpause.py pn43.txt ~/por-work/edge/pn43 43 --state 4 > /dev/null
bash run.sh pn43.txt > pn43.log 2>&1
echo "new game, extra 43: $(python3 pagecheck.py pn43.log | tail -1)"
