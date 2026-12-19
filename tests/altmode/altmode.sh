#!/bin/bash
# The other modes (0.56): RunWatchTest and SisterCursorTest on the PC's JVM, then altpage.py (RUN, ENEMIES and MAP in headless
# Chromium). Run in place: wsl -e bash '<por-dual>/tests/altmode/altmode.sh'. About a minute.
# ENDS=dir: mkend.py's real endings, run through both where they are. DUMPS=dir (jon, richter, sisters, axe, rush .bin: README.md), EU=a Europe RAM dump (its tables), ROM=file, PICS=dir.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PD="$(cd "$HERE/../.." && pwd)"
DUMPS="${DUMPS:-$HOME/por-work/alt}"
EU="${EU:-$HOME/por-work/eu/dumps/eu_keep.bin}"
ROM="${ROM:-$HOME/por-work/rom.nds}"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
javac -nowarn --release 8 -encoding UTF-8 -d "$OUT" "$PD/app/src/com/jack/pordual/RunWatch.java" \
  "$PD/app/src/com/jack/pordual/SisterCursor.java" "$HERE/RunWatchTest.java" "$HERE/SisterCursorTest.java"
java -cp "$OUT" com.jack.pordual.SisterCursorTest
java -cp "$OUT" com.jack.pordual.RunWatchTest "$DUMPS" $([ -f "$EU" ] && echo "$EU")
export ENDS="${ENDS:-$HOME/por-work/altmode/end}"
[ -d "$ENDS" ] && java -cp "$OUT" com.jack.pordual.RunWatchTest --seq "$ENDS"/* | tail -1
[ -n "$JVM_ONLY" ] || python3 "$HERE/altpage.py" "$ROM" "$DUMPS" ${PICS:+"$PICS"}
