#!/bin/bash
# 0.37: SaveFile (the launcher's SAVE FILE page: IMPORT, EXPORT, PUT BACK) on the PC's JVM (SaveFileTest.java):
# the formats taken and refused, byte identity with rom.dsv files the core wrote itself, and the store (nothing lost
# through imports and put-backs, export following the game's writes). A second.
# Run it in place: wsl -e bash '<por-dual>/tests/savefile/savefile.sh'
# Needs the core-made saves in ~/por-work (POR_WORK): ng/root (a new game) and save35480 (the 1000% file).
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
javac -nowarn --release 8 -encoding UTF-8 -d "$O" \
  "$ROOT/app/src/com/jack/pordual/SaveFile.java" "$ROOT/tests/savefile/SaveFileTest.java"
java -cp "$O" com.jack.pordual.SaveFileTest "$W/save35480/User/backup/rom.dsv" "$W/ng/root/User/backup/rom.dsv"
# the slots with a game, against what the game's SELECT DATA showed for each save (Dec 9, the driver)
bad=0
for want in "save16524:GAMES IN ALL SIX SLOTS" "save18639:GAMES IN SLOTS 2 AND 5" \
            "save21719:GAMES IN SLOTS 1, 2, 3, 4 AND 5" "save35480:GAMES IN ALL SIX SLOTS" "ng/root:NO GAMES"; do
  f="$W/${want%%:*}/User/backup/rom.dsv"
  [ -f "$f" ] || { echo "skip ${want%%:*} (not in $W)"; continue; }
  got=$(java -cp "$O" com.jack.pordual.SaveFileTest slots "$f")
  [ "$got" = "${want#*:}" ] && echo "PASS ${want%%:*}: $got" || { echo "FAIL ${want%%:*}: $got, SELECT DATA: ${want#*:}"; bad=1; }
done
exit $bad
