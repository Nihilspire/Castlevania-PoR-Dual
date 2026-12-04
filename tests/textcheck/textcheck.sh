#!/bin/bash
# 0.12: the panel's text at every layout's size, three RAM dumps, every tab (every quest): no two texts
# may meet. Sizes: the lower display (1100 x 960), ORIGINAL's top display (1651 x 1080), DOMINUS's column
# (768 x 696 at 3x, no back button), the WIDE SINGLE SCREEN drawer (768 x 1080 at 3x).
# 0.26: at each TAB SIZE (0 NORMAL, 1 LARGE, 2 LARGER; TABSIZES="0" for NORMAL alone).
P=$(cd "$(dirname "$0")/../.." && pwd)
cd "$P"
D=~/por-work/dumps
python3 ~/por-work/show/mkpartial.py $D/newgame_entrance.bin $D/partial.bin > /dev/null
mkdir -p ~/por-work/textcheck
fail=0
for ts in ${TABSIZES:-0 1 2}; do
for ram in partial newgame_entrance save35480_keep; do
  for spec in "1100x960" "1651x1080" "768x696 --minscale=3 --fixed=1" "768x1080 --minscale=3"; do
    set -- $spec
    sz=$1; shift
    echo "== tab size $ts, $ram $sz $*"
    python3 tests/linktest.py ~/por-work/rom.nds $D/$ram.bin ~/por-work/textcheck/${ram}_${sz}_t$ts --size=$sz "$@" --tabsize=$ts --textcheck=1 2>&1 \
      | grep -E '^(text |   |TEXT|PAGE|  )' | head -30
    [ ${PIPESTATUS[0]} -ne 0 ] && fail=$((fail+1))
  done
done
done
echo "runs with faults: $fail"
