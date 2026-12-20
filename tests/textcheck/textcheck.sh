#!/bin/bash
# 0.12: the panel's text at every layout's size, three RAM dumps, every tab (every quest): no two texts
# may meet. Sizes: the lower display (1100 x 960), ORIGINAL's top display (1651 x 1080), DOMINUS's column
# (768 x 540 at 3x, no back button), the WIDE SINGLE SCREEN drawer (768 x 1080 at 3x).
# 0.26: at each TAB SIZE (0 NORMAL, 1 LARGE, 2 LARGER; TABSIZES="0" for NORMAL alone).
# 0.27: another ROM and its dumps: ROM=<rom.nds> DUMPS=<dir> RAMS="<names without .bin>" (Europe: README.md).
# 0.38: and the boss page through every fight in linktest.py's BOSS_FIGHTS (TABS= to pick others); "boss" isn't a
# tab since 0.39 (the page takes the panel over in a fight), but linktest takes it here; the hint hidden and shown.
# 0.40: and the Konkr's WIDE SINGLE SCREEN drawer (960 x 640: MainActivity.panelScale 2, the drawer PANEL_COLS
# columns, 512 x 640 at 2x; Order of Ecclesia Dual 0.9's). SIZES="512x640 --minscale=2;..." (specs split by ;)
# runs only those.
# 0.47: and PLANNER's view of drops (linktest.py's "plan": the target, pinned, a preview, the Link's without PIN).
# 0.50: and DROPS' enemy page for every ordinary enemy ("enemy"); and three more sizes: DOMINUS on the Konkr
# (384 x 448 at 2x), the Pocket S's drawer and DOMINUS at 4x (1024 x 1440, 1024 x 1056: panelScale's cap 4).
# 0.61: DOMINUS's panel is its column's lower half: 768 x 540, 384 x 320, 1024 x 720.
# 0.52: no planner view ("plan" left out); "enemy" has TRACK on each drop, half the enemies with one of their own
# drops tracked (its count on its bar at 99999, RESET and STOP beside BACK).
# 0.56: the other modes' pages with their dumps: DUMPS=~/por-work/alt RAMS="richter sisters axe rush" TABS=run,foes,map,boss,enemy.
P=$(cd "$(dirname "$0")/../.." && pwd)
cd "$P"
D=${DUMPS:-~/por-work/dumps}
ROM=${ROM:-~/por-work/rom.nds}
[ -z "$RAMS" ] && python3 ~/por-work/show/mkpartial.py $D/newgame_entrance.bin $D/partial.bin > /dev/null
mkdir -p ~/por-work/textcheck
fail=0
for ts in ${TABSIZES:-0 1 2}; do
for ram in ${RAMS:-partial newgame_entrance save35480_keep}; do
  SPECS=("1100x960" "1651x1080" "768x540 --minscale=3 --fixed=1" "768x1080 --minscale=3" "512x640 --minscale=2"
         "384x320 --minscale=2 --fixed=1" "1024x1440 --minscale=4" "1024x720 --minscale=4 --fixed=1")
  [ -n "$SIZES" ] && IFS=';' read -ra SPECS <<< "$SIZES"
  for spec in "${SPECS[@]}"; do
    set -- $spec
    sz=$1; shift
    echo "== tab size $ts, $ram $sz $*"
    python3 tests/linktest.py "$ROM" $D/$ram.bin ~/por-work/textcheck/${ram}_${sz}_t$ts --size=$sz "$@" --tabsize=$ts --textcheck=1 \
      --tabs=${TABS:-mastery,quests,drops,talk,boss,enemy} 2>&1 \
      | grep -E '^(text |   |TEXT|PAGE|run|foes|map|  )' | head -30
    [ ${PIPESTATUS[0]} -ne 0 ] && fail=$((fail+1))
  done
done
done
echo "runs with faults: $fail"
