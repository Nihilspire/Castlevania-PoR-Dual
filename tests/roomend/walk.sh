#!/bin/bash
# walk.sh [A S R X Y] [FRAMES] [KEY] [OUT] [qemu -E ...]
# The showcase reel's clip 12 fault, as found (2026-12-03): warp into a room, settle, then hold a direction
# for FRAMES game frames with the wide picture (wshot) and the game's screen (shot) every frame. Default:
# Dark Academy 8:0:3 from x 60, R for 300 frames (its right end from frame ~151 to ~213, then the door).
# The game's screen of a frame is s<i+1> (shot lags a frame). Check with percol.py / pixmap.py.
# Pictures are game art: they stay in ~/por-work.
A=${1:-8}; S_=${2:-0}; R=${3:-3}; X=${4:-60}; Y=${5:-110}; N=${6:-300}; KEY=${7:-R}
out=${8:-$HOME/por-work/roomend/walk_${A}_${S_}_${R}}
shift 8 2>/dev/null || shift $#
mkdir -p "$out"
rm -f "$out"/*.ppm
S=$out/script.txt
{
  echo "wide 43"; echo "edges 1"; echo "border 3"; echo "load 1"; echo "run 4"; echo "god 1"; echo "phase 1"
  echo "warp $A $S_ $R $X $Y"; echo "settle 600 40"; echo "where"; echo "room start"
  for i in $(seq 0 $((N - 1))); do
    echo "run 1 $KEY"; echo "wshot $out/w$i.ppm"; echo "shot $out/s$i"
  done
  echo "where"
} > "$S"
cd ~/pd
ROOT=${ROOT:-$HOME/por-work/roomend/root} bash tests/roomscan/run.sh "$S" -E POR_WIDE_PERSPK=1 "$@" > "$out/log" 2> "$out/err"
grep -E '^(where|warp|settle)' "$out/log"
grep '^wshot' "$out/log" | awk '{print $4}' | uniq -c | awk '{printf "%s x%s  ", $2, $1} END {print ""}'
grep -a 'persp K' "$out/err" | awk '!seen[$4 $5 $6]++' | head -6
