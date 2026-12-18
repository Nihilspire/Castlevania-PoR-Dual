#!/bin/bash
# PLANNER (0.47): TargetWatchTest on the PC's JVM (the count, what's held, the pin's place under the boss bars), then
# plantest.py (the panel's planner in headless Chromium: drops tapped on DROPS cards, the views, the app's count and
# the page's own). Run in place: wsl -e bash '<por-dual>/tests/planner/planner.sh'. About a minute.
# LASTKILL=dir (k00..k30.bin, forest.bin: tests/lastkill/mkdumps.sh), BOSS=dir (tests/boss/mkdumps.py's), ROM=file.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PD="$(cd "$HERE/../.." && pwd)"
LASTKILL="${LASTKILL:-$HOME/por-work/lastkill/dumps}"
BOSS="${BOSS:-$HOME/por-work/boss/dumps}"
ROM="${ROM:-$HOME/por-work/rom.nds}"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
javac -nowarn --release 8 -encoding UTF-8 -d "$OUT" "$PD/app/src/com/jack/pordual/TargetWatch.java" \
  "$PD/app/src/com/jack/pordual/BossBars.java" "$HERE/TargetWatchTest.java"
java -cp "$OUT" com.jack.pordual.TargetWatchTest "$LASTKILL" "$BOSS"
# the page: the app's count stood in for by the same TargetWatch, over the same dumps (plantest.py's --java)
python3 "$HERE/plantest.py" "$ROM" "$LASTKILL" --java="$OUT" ${PICS:+"$PICS"}
