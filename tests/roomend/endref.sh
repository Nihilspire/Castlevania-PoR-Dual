#!/bin/bash
# endref.sh A S R WIDTH SIDE [Y] [OUT] [qemu -E ...]
# The stop point at a room's end, frame by frame against the game's own frame there (0.20).
#   SIDE  r or l: the room's right or left end
#   Y     the player's held y (default 175: the floor of a one-screen-high room)
#   OUT   the output folder (default ~/por-work/roomend/<A>_<S>_<R><SIDE>)
# The player is held (DEV `hold`) so the game's camera sits at exact pixels (camera = x - 128):
#   ref   the camera exactly where the wide camera stops (WIDTH-256-43 at the right end, 43 at the left):
#         its wide picture (shift 0) is what every picture nearer the end must show, but for things that move;
#   end   the camera 0, 1, 9, 20, 30, 42 and 43 px nearer the end (shift up to +-43).
# By default the room is panned first (the camera moves 120 px, so K is learnt there), then ref, then end.
# PRE="A S R" warps to another room first and pans it (its K is learnt), then into this room at its end,
# end frames first, then ref: the room's own K isn't known yet and its sector's is used if another room
# of its sector learnt one (wide3d.c k_recall).
# Check with endcmp.py OUT and colcheck.py OUT. Pictures are game art: they stay in ~/por-work.
# WIDE_E (0.36): the width each side, 43 (16:9) unless set; 16 is 3:2. The distances scale with it (43: 43 42 30
# 20 9 1 0), the folder gets _w<E> for any other width.
E=${WIDE_E:-43}
DS=$(python3 -c "E=$E; print(' '.join(str(d) for d in sorted({E, E - 1, round(E * 0.7), round(E * 0.47), round(E * 0.21), 1, 0}, reverse=True) if d >= 0))")
WS=$([ "$E" = 43 ] || echo "_w$E")
A=$1; S_=$2; R=$3; RW=$4; SIDE=${5:-r}; Y=${6:-175}
out=${7:-$HOME/por-work/roomend/${A}_${S_}_${R}$SIDE${PRE:+_pre}$WS}
shift 7 2>/dev/null || shift $#
mkdir -p "$out"
rm -f "$out"/*.ppm
S=$out/script.txt
if [ "$SIDE" = r ]; then wc=$((RW - 256 - E)); step=1; else wc=$E; step=-1; fi
pan() { echo "hold $(($2 / 2 - 60)) $3"; echo "run 30"; echo "hold $(($2 / 2 + 60)) $3"; echo "run 30"; }
shot() { echo "hold $(($1 + 128)) $Y"; echo "run 30"; echo "room c$1"; echo "wshot $out/w$2.ppm"; echo "run 1"; echo "shot $out/s$2"; }
{
  echo "wide $E"; echo "edges 1"; echo "border 3"; echo "load 1"; echo "run 4"; echo "god 1"; echo "phase 1"
  if [ -n "$PRE" ]; then
    read -r pa ps pr <<< "$PRE"
    echo "warp $pa $ps $pr 128 110"; echo "settle 600 40"; echo "where"; pan x 512 $Y
    if [ "$SIDE" = r ]; then echo "warp $A $S_ $R $((RW - 90)) 110"; else echo "warp $A $S_ $R 90 110"; fi
    echo "settle 600 10"; echo "where"
  else
    echo "warp $A $S_ $R $((RW / 2)) 110"; echo "settle 600 40"; echo "where"; pan x $RW $Y
  fi
  [ -z "$PRE" ] && shot $wc ref
  for d in $DS; do shot $((wc + step * d)) end$d; done
  [ -n "$PRE" ] && shot $wc ref
  echo "where"
} > "$S"
cd ~/pd
ROOT=${ROOT:-$HOME/por-work/roomend/root} bash tests/roomscan/run.sh "$S" -E POR_WIDE_PERSPK=1 "$@" > "$out/log" 2> "$out/err"
grep -E '^(where|warp|settle)' "$out/log"
grep '^wshot' "$out/log" | sed 's/.*\/w//'
grep -a 'persp K' "$out/err" | grep -v '^persp K 0.000 none room [0-9a-f]* area 0 ' | awk '!seen[$4 $5 $6]++' | head -8
