#!/bin/bash
# The shop view (0.14): a new game holding Poison vs. Poison's items, and the 1000% save, each standing in
# a shop: the panel opens itself on the shop view; the text check at the four panel sizes.
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
cd "$P"
D=~/por-work/dumps
python3 ~/por-work/show/mkpartial.py $D/newgame_entrance.bin $D/partial.bin > /dev/null
python3 ~/por-work/show/mkshop.py $D/partial.bin $D/shop.bin > /dev/null
python3 - <<'EOF'
ram = bytearray(open('/home/nihilspire/por-work/dumps/save35480_keep.bin', 'rb').read())
ram[0x020F6284 - 0x02000000] = 8
open('/home/nihilspire/por-work/dumps/shop1000.bin', 'wb').write(ram)
EOF
mkdir -p ~/por-work/quest14
for ram in shop shop1000; do
for spec in "1100x960" "768x696 --minscale=3 --fixed=1" "768x1080 --minscale=3" "1651x1080"; do
  set -- $spec; sz=$1; shift
  echo "== $ram $sz $*"
  python3 tests/linktest.py ~/por-work/rom.nds $D/$ram.bin ~/por-work/quest14/${ram}_$sz --size=$sz "$@" --tabs=drops \
     --textcheck=1 --eval="'panel opened: ' + window.__panel" 2>&1 | grep -E '^(eval|text|   |TEXT|PAGE)' | head -8
done; done
S=/mnt/c/Users/Jackson/AppData/Local/Temp/claude/857e35530b95663d/084b24cf-bb46-4f88-b212-50518281f83f/scratchpad
python3 ~/por-work/show/pair2.py $S/shopview.png ~/por-work/quest14/shop_1100x960_drops.png ~/por-work/quest14/shop1000_1100x960_drops.png
python3 ~/por-work/show/pair2.py $S/shopview3.png ~/por-work/quest14/shop_768x696_drops.png ~/por-work/quest14/shop1000_768x1080_drops.png
