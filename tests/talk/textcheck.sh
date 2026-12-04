#!/bin/bash
# 0.18: the panel's text check (tests/linktest.py --textcheck=1) on the TALK tab with talk.sh's dumps (a new talk with
# eleven heard below it, the room's own talk, all heard so one at random), at the four panel sizes, with THE END's
# tab in the row too (five tabs: the narrowest plates): no two texts meeting, none past the edge.
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
cd "$P"
O=${POR_WORK:-$HOME/por-work}/talk
fail=0
for d in k3 room rand; do
  for spec in "1100x960" "1651x1080" "768x696 --minscale=3 --fixed=1" "768x1080 --minscale=3"; do
    set -- $spec
    sz=$1; shift
    echo "== $d $sz $*"
    python3 tests/linktest.py ~/por-work/rom.nds "$O/${d}_before.bin" "$O/text_${d}_$sz" --size=$sz "$@" --tabs=talk \
      --eval="localStorage.setItem('pd.ended','1')" --textcheck=1 2>&1 | grep -E '^(text |   |TEXT|PAGE|  )' | head -20
    [ ${PIPESTATUS[0]} -ne 0 ] && fail=$((fail+1))
  done
done
echo "runs with faults: $fail"
