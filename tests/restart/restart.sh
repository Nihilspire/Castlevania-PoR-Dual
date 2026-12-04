#!/bin/bash
# 0.17: QUIT TO TITLE then CONTINUE in one process (the user's crash on 0.16), in the desktop driver, from a copy of
# the 1000% save (state 1, Master's Keep). The driver's "restart N" does what MainActivity does: the core quits and its
# thread returns, then a new game starts loading state slot N. Run twice:
#   fixed  restart 8      nds_create again first, as porjni.c does from 0.17
#   old    restart 8 old  not, as 0.1-0.16 did
# Each prints the video context (picture pages, mutex) in the game, after quit and before the new game, then plays on
# in the new game. On the device the old way aborts at the new game's first frame (bionic: a lock on the destroyed
# mutex); glibc only refuses the lock, so here the "vctx" lines show it.
# Also checks CONTINUE's state is the moment of quitting: the app asks for slot 8 and quits at once ("asave 8").
# Usage: bash tests/restart/restart.sh     (WSL; ~5 min under qemu)
P=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$W/restart
rm -rf "$O"; mkdir -p "$O"
fail=0
for mode in fixed old; do
  R=$O/root_$mode
  cp -r "$W/save35480" "$R"
  rm -f "$R"/User/savestates/rom_8.dss
  arg=""; [ $mode = old ] && arg=" old"
  cat > "$O/$mode.txt" <<EOF
load 1
run 60
run 90 R
echo before-quit
peek 021119E0 4
where
shot $O/${mode}_before
asave 8
restart 8$arg
run 200
echo after-continue
peek 021119E0 4
peek 020F6284 1
where
frames
shot $O/${mode}_after
run 120 L
where
vctx
quit
EOF
  echo "== $mode"
  timeout 600 bash "$P/tools/drive.sh" "$O/$mode.txt" "$R" > "$O/$mode.log" 2> "$O/$mode.err"
  echo "exit $?" >> "$O/$mode.log"
  grep -E 'vctx|restart|before|after|021119E0|020F6284|area|frames|exit' "$O/$mode.log"
  grep -E 'drive:' "$O/$mode.err" | tail -4
done
python3 - "$O" <<'PY'
import os, sys
O = sys.argv[1]
def parse(mode):
    lines = open(os.path.join(O, mode + '.log')).read().splitlines()
    t = [int(''.join(reversed(l.split(':')[1].split())), 16) for l in lines if l.startswith('021119e0:')]
    st = [int(l.split(':')[1], 16) for l in lines if l.startswith('020f6284:')]
    v = [l for l in lines if l.startswith('vctx')]
    return t, st, v, lines
ok = True
def check(name, c, info=''):
    global ok
    print('%s %s%s' % ('PASS' if c else 'FAIL', name, '  (%s)' % (info,) if info != '' else ''))
    ok = ok and c
t, st, v, lines = parse('fixed')
check('fixed: the new game gets a live video context (pages, mutex)', any('nds_create again' in l and 'allocated' in l and 'live' in l for l in v), v)
check('fixed: still live after playing on', v and 'allocated' in v[-1] and 'live' in v[-1], v[-1:])
check('fixed: CONTINUE is in play (game state 2)', st and st[-1] == 2, st)
check('fixed: CONTINUE is where QUIT left off (play time within 2 s)', len(t) == 2 and 0 <= t[1] - t[0] <= 120 + 200, t)
check('fixed: the driver ran to the end', 'exit 0' in lines[-1], lines[-1])
def lit(p):
    px = open(p, 'rb').read().split(b'\n', 3)[3]
    return sum(1 for i in range(0, len(px), 3) if px[i] + px[i + 1] + px[i + 2] > 30) * 3 / len(px)
shots = {s: lit(os.path.join(O, 'fixed_after_%s.ppm' % s)) for s in ('top', 'bot')}
check('fixed: both screens drawn after CONTINUE', all(v > 0.5 for v in shots.values()), {k: '%.0f%% lit' % (v * 100) for k, v in shots.items()})
t, st, v, lines = parse('old')
check('old (0.16): after quit the context is torn down (what the device aborts on)', any('after quit' in l and ('FREED' in l or 'DESTROYED' in l) for l in v), v)
check('old (0.16): the new game runs on it, not built again', any('not created again' in l and ('FREED' in l or 'DESTROYED' in l) for l in v), v)
print('all passed' if ok else 'FAILED')
sys.exit(0 if ok else 1)
PY
