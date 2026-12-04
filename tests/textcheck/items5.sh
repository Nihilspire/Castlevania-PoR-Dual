#!/bin/bash
# Quest item warnings (0.14): in a shop with Poison vs. Poison's items held: the panel opens itself
# (window.__panel), the text box warns, QUESTS shows HAVE and KEEP IT; out of the shop no warning;
# the text check at the four panel sizes.
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
cd "$P"
D=~/por-work/dumps
python3 ~/por-work/show/mkpartial.py $D/newgame_entrance.bin $D/partial.bin > /dev/null
python3 ~/por-work/show/mkshop.py $D/partial.bin $D/shop.bin
mkdir -p ~/por-work/quest14
for spec in "1100x960" "768x696 --minscale=3 --fixed=1" "768x1080 --minscale=3" "1651x1080"; do
  set -- $spec; sz=$1; shift
  echo "== shop $sz $*"
  python3 tests/linktest.py ~/por-work/rom.nds $D/shop.bin ~/por-work/quest14/shop_$sz --size=$sz "$@" --tabs=quests,drops --quest=24 \
     --textcheck=1 --eval="'panel opened: ' + window.__panel" 2>&1 | grep -E '^(eval|text|   |TEXT|PAGE|ok)' | head -12
done
echo "== not in a shop (partial)"
python3 tests/linktest.py ~/por-work/rom.nds $D/partial.bin ~/por-work/quest14/play --size=1100x960 --tabs=quests --quest=24 \
   --eval="'panel opened: ' + window.__panel" 2>&1 | grep -E '^(eval|ok|PAGE)'
S=/mnt/c/Users/Jackson/AppData/Local/Temp/claude/857e35530b95663d/084b24cf-bb46-4f88-b212-50518281f83f/scratchpad
python3 ~/por-work/show/pair2.py $S/quest14.png ~/por-work/quest14/shop_1100x960_quests.png ~/por-work/quest14/shop_768x696_quests.png
cp ~/por-work/quest14/shop_1100x960_drops.png $S/quest14_drops.png
