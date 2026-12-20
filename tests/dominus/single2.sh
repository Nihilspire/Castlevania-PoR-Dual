#!/bin/bash
# The one-display layouts on the Duo's top display from the 1000% save's save room (0.12): the panel at
# 3x in DOMINUS's 768 x 540 (its column's lower half, no back button) and in WIDE SINGLE SCREEN's 768 x 1080 drawer (with
# it), DOMINUS with each tab and swapped, with LINK PANEL off and the status page (0.61), WIDE SINGLE SCREEN shut, open, and with R2's map; into $1
# (default ~/por-work/single). Game art: local only.
T="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$T/../.." && pwd)"
OUT=${1:-$HOME/por-work/single}
mkdir -p "$OUT"
C=~/por-work/show/cap
RAM=~/por-work/dumps/save35480_keep.bin
python3 "$P/tests/linktest.py" ~/por-work/rom.nds $RAM "$OUT/col" --size=768x540 --minscale=3 --fixed=1 --tabs=mastery,quests,drops 2>&1 | tail -1
python3 "$P/tests/linktest.py" ~/por-work/rom.nds $RAM "$OUT/drawer" --size=768x1080 --minscale=3 --tabs=mastery,quests,drops 2>&1 | tail -1
for t in drops mastery quests; do
    python3 "$T/dominusmock.py" $C/saveroom_bot.ppm $C/saveroom_top.ppm "$OUT/col_$t.png" "$OUT/dominus_$t.png"
done
python3 "$T/dominusmock.py" $C/saveroom_bot.ppm $C/saveroom_top.ppm "$OUT/col_drops.png" "$OUT/dominus_swapped.png" --swap
[ -f ~/por-work/status/usa/0_top.ppm ] && python3 "$T/dominusmock.py" $C/saveroom_bot.ppm $C/saveroom_top.ppm ~/por-work/status/usa/0_top.ppm "$OUT/dominus_off.png" --off
python3 "$T/dominusmock.py" $C/saveroom_bot.ppm $C/saveroom_top.ppm none "$OUT/dominus_off_nopage.png" --off
python3 "$T/dominusmock.py" $C/saveroom_wide.ppm $C/saveroom_top.ppm "$OUT/drawer_drops.png" "$OUT/widesingle_shut.png" --drawer=0
python3 "$T/dominusmock.py" $C/saveroom_wide.ppm $C/saveroom_top.ppm "$OUT/drawer_drops.png" "$OUT/widesingle_open.png" --drawer=1
python3 "$T/dominusmock.py" $C/saveroom_wide.ppm $C/saveroom_top.ppm "$OUT/drawer_quests.png" "$OUT/widesingle_map_open.png" --drawer=1 --swap
