#!/bin/bash
# 0.38: BOSS HP on the PC. The reader (BossWatch.java, BossWatchTest.java) over the fights' RAM dumps
# (tests/boss/mkdumps.py makes them, ~/por-work/boss/dumps) and the endings' (tests/endcard); the bars over the game
# (BossBars.java, BossBarsTest.java) with made-up time and through real fights, on the PC's JVM; then the panel's BOSS
# page (bosspage.py, headless Chromium) fed the reader's own readings of those dumps. About a minute.
# Run it in place: wsl -e bash '<por-dual>/tests/boss/boss.sh'
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
javac -nowarn --release 8 -encoding UTF-8 -d "$O" \
  "$ROOT/app/src/com/jack/pordual/BossWatch.java" "$ROOT/app/src/com/jack/pordual/BossBars.java" \
  "$ROOT/tests/boss/BossWatchTest.java" "$ROOT/tests/boss/BossBarsTest.java"
java -cp "$O" com.jack.pordual.BossWatchTest "$W/boss/dumps" "$W/end/dumps" "$W/badend/dumps"
java -cp "$O" com.jack.pordual.BossBarsTest "$W/boss/dumps"
java -cp "$O" com.jack.pordual.BossWatchTest --json "$W"/boss/dumps/*.bin > "$O/readings.txt"
python3 "$ROOT/tests/boss/bosspage.py" "$W/rom.nds" "$W/dumps/save35480_keep.bin" "$O/readings.txt" "$W/boss/dumps"
