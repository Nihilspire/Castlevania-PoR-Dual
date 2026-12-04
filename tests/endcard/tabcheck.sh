#!/bin/bash
# 0.16: the panel's text check (tests/linktest.py --textcheck=1) with THE END's tab in the row (an ending seen:
# localStorage pd.ended), at the four panel sizes, on the 1000% save's dump: no two texts meeting, every tab.
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
cd "$P"
D=~/por-work/dumps
mkdir -p ~/por-work/textcheck
fail=0
for spec in "1100x960" "1651x1080" "768x696 --minscale=3 --fixed=1" "768x1080 --minscale=3"; do
  set -- $spec
  sz=$1; shift
  echo "== save35480_keep $sz $* (THE END tab)"
  python3 tests/linktest.py ~/por-work/rom.nds $D/save35480_keep.bin ~/por-work/textcheck/endtab_$sz --size=$sz "$@" \
    --eval="localStorage.setItem('pd.ended','1')" --textcheck=1 2>&1 | grep -E '^(text |   |TEXT|PAGE|  |eval|ok)' | head -30
  [ ${PIPESTATUS[0]} -ne 0 ] && fail=$((fail+1))
done
echo "runs with faults: $fail"
