#!/bin/bash
# 0.28: RetroAchievements (softcore) in the desktop driver, native/ra.c with rcheevos 12.3.0, against the driver's
# mock server (drive.c "ra" commands; never RA's real server). The set is made up (mock/, game 9407 under the
# Europe ROM's hash): three achievements on Europe addresses (USA + 0x3520):
#   900001 TEST MOVE       60 frames with the player's X changing (through the player pointer, 0x021154B8)
#   900002 TEST LOW HP     HP (0x0211568C) under 16 in play (game state 0x020F97A4 = 2)
#   900003 TEST 600 FRAMES a measured hit count, 600 frames in play
# and (0.30) RA's warning entry as its server adds it for an unknown client (101000001 "Warning: Unknown Emulator",
# 0 points, unlocks itself at 300 frames) plus a made-up second (101000002, known by its title alone): both kept out
# of the events and the counts, so it all still reads "of 3"
# Runs (each from a copy of a save, the mock's requests logged):
#   A  Europe: password login, the set loads by the ROM's hash, MOVE and LOW HP unlock with h=0, progress kept
#      beside a state (eu_2.dss.ra) and restored by its load, so 600 FRAMES unlocks when the restored count says
#   B  Europe: a state saved with no set loaded has no progress file; loading it starts the count again
#   C  USA: its hash isn't RA's, so nothing loads and nothing is asked past achievementsets
#   D  Europe: an unlock with the connection dropped (DISCONNECTED), retried until it's back (RECONNECTED)
#   E  Europe: token login (no password sent), then QUIT TO TITLE and CONTINUE (restart) with RA on
#   F  0.31: a state with progress loaded while no set is loaded (CONTINUE at the app's start: the state comes before
#      the set): its progress waits and goes in when the set loads, so the count goes on from the save's
# Then tests/ra/racheck.py checks it all. Usage: bash tests/ra/ra.sh   (WSL; about 10 minutes under qemu)
P=$(cd "$(dirname "$0")/../.." && pwd)
T="$P/tests/ra"
W=${POR_WORK:-$HOME/por-work}
O=$W/ra/test
EU=$W/eu/eu.nds
DRIVE=${POR_BUILD:-$HOME/.cache/por-dual-build}/tools/drive.sh
rm -rf "$O"; mkdir -p "$O"

scene() {   # name rom root-to-copy
  mkdir -p "$O/$1"
  cp -r "$T/mock" "$O/$1/mock"
  cp -r "$3" "$O/$1/root"
  POR_ROM="$2" POR_QEMU_ENV="-E POR_RA_VERBOSE=1" bash "$DRIVE" "$O/$1/script.txt" "$O/$1/root" \
    > "$O/$1/out.txt" 2> "$O/$1/err.txt"
  echo "$1: exit $?"
}

mkdir -p $O/A $O/B $O/C $O/D $O/E $O/F
cat > $O/A/script.txt <<EOF
ra init $O/A/mock
ra login TestUser mockpass
ra sync
ra events
ra user
ra load
ra sync
ra events
ra game
load 1
run 2
echo MARK loaded
ra events
peek 020F97A4 1
peek 0211568C 4
run 30
run 45 R
run 45 L
run 2
ra sync
echo MARK moved
ra events
poke 0211568C a 2
run 4
ra sync
echo MARK lowhp
ra events
run 60
save 2
echo MARK saved
ra events
run 150
echo MARK before-load
ra events
load 2
run 3
echo MARK restored
ra events
run 500
ra sync
echo MARK end
ra events
ra game
quit
EOF
scene A "$EU" "$W/eu/root" &

cat > $O/B/script.txt <<EOF
ra init $O/B/mock
ra login TestUser mockpass
ra sync
load 1
run 100
save 2
ra load
ra sync
ra events
run 150
echo MARK before-load
ra events
load 2
run 3
echo MARK restored
ra events
quit
EOF
scene B "$EU" "$W/eu/root" &

cat > $O/C/script.txt <<EOF
ra init $O/C/mock
ra login TestUser mockpass
ra sync
ra load
ra sync
echo MARK loaded
ra events
ra game
load 1
run 60
echo MARK play
ra events
quit
EOF
scene C "$W/rom.nds" "$W/save35480" &
wait

cat > $O/D/script.txt <<EOF
ra init $O/D/mock
ra login TestUser mockpass
ra sync
ra load
ra sync
load 1
run 5
ra events
ra offline 1
poke 0211568C a 2
run 4
ra sync 500
run 300
ra sync 500
echo MARK offline
ra events
ra offline 0
run 600
ra sync
echo MARK back
ra events
ra game
quit
EOF
scene D "$EU" "$W/eu/root" &

cat > $O/E/script.txt <<EOF
ra init $O/E/mock
ra login TestUser mocktoken123 token
ra sync
ra events
ra load
ra sync
ra events
load 1
run 30
echo MARK before
ra events
restart 1
run 60
echo MARK after
ra events
ra game
quit
EOF
scene E "$EU" "$W/eu/root" &

cat > $O/F/script.txt <<EOF
ra init $O/F/mock
ra login TestUser mockpass
ra sync
ra load
ra sync
load 1
run 2
run 200
save 2
echo MARK saved
ra events
ra unload
load 2
run 3
ra load
ra sync
run 2
echo MARK restored
ra events
run 100
echo MARK on
ra events
ra game
quit
EOF
scene F "$EU" "$W/eu/root" &
wait

python3 -I "$T/racheck.py" "$O"
