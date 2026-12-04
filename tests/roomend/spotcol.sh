#!/bin/bash
# spotcol.sh A S R WIDTH X [Y] [OUT] [qemu -E ...]
# A wide picture anywhere in a room (the player held at X, Y: the camera X - 128) against the game's own
# screens that show its sides' room columns: the camera 43 px left and right of it (or the room's end, if
# nearer). For the room scan's mid-room shots flagged `black` (0.20): a side black where the game's screen
# isn't is a fault; a dark place in the room is black on the game's screen too. Check with
#   python3 endcol.py OUT --wide mid --games mid,left,right
# Pictures are game art: they stay in ~/por-work.
A=$1; S_=$2; R=$3; RW=$4; X=$5; Y=${6:-175}
out=${7:-$HOME/por-work/roomend/spot_${A}_${S_}_${R}_x$X}
shift 7 2>/dev/null || shift $#
mkdir -p "$out"
rm -f "$out"/*.ppm
S=$out/script.txt
c=$((X - 128)); l=$((c - 43)); r=$((c + 43))
[ $l -lt 0 ] && l=0
[ $r -gt $((RW - 256)) ] && r=$((RW - 256))
shot() { echo "hold $(($1 + 128)) $Y"; echo "run 30"; echo "room c$1"; echo "wshot $out/w$2.ppm"; echo "run 1"; echo "shot $out/s$2"; }
{
  echo "wide 43"; echo "edges 1"; echo "border 3"; echo "load 1"; echo "run 4"; echo "god 1"; echo "phase 1"
  echo "warp $A $S_ $R $X 110"; echo "settle 600 40"; echo "where"
  echo "hold $((RW / 2 - 60)) $Y"; echo "run 30"; echo "hold $((RW / 2 + 60)) $Y"; echo "run 30"
  shot $c mid; shot $l left; shot $r right
  echo "where"
} > "$S"
cd ~/pd
ROOT=${ROOT:-$HOME/por-work/roomend/root} bash tests/roomscan/run.sh "$S" -E POR_WIDE_PERSPK=1 "$@" > "$out/log" 2> "$out/err"
grep '^wshot' "$out/log" | sed 's/.*\/w//'
