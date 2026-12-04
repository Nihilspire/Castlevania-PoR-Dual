#!/bin/bash
# 0.23: FAST FORWARD, as the app toggles it mid-game (Native.applyConfig(Ds.config(true, ...)): the core's bit 29,
# x2 with frames skipped), in the desktop driver from a copy of the 1000% save (state 1, Master's Keep), wide on.
# Two runs of the same walk, one plain and one with fast forward on through its middle and off again:
#   - the game's memory must be the same in both at each point (fast forward only paces and skips drawing);
#   - the wide picture after it's off must be the same as the plain run's;
#   - the frame counts the same; each run's times are printed (the driver steps frames as fast as it can, so the
#     real x2 pacing shows only on a device).
# Usage: bash tests/fastforward/ff.sh     (WSL; a few minutes under qemu)
P=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$W/fastforward
rm -rf "$O"; mkdir -p "$O"
for mode in plain ff; do
  R=$O/root_$mode
  cp -r "$W/save35480" "$R"
  on=0; [ $mode = ff ] && on=1
  cat > "$O/$mode.txt" <<EOF
load 1
wide 64
run 60
ff 0
run 300 R
ff $on
run 300 R
dump $O/${mode}_1.bin
frames
run 200 L
ff $on
dump $O/${mode}_2.bin
ff 0
run 120 R
ff 0
dump $O/${mode}_3.bin
wshot $O/${mode}_3.ppm
shot $O/${mode}_3
frames
where
quit
EOF
  echo "== $mode"
  timeout 900 bash "$P/tools/drive.sh" "$O/$mode.txt" "$R" > "$O/$mode.log" 2> "$O/$mode.err"
  echo "exit $?" >> "$O/$mode.log"
  grep -E '^(ff|frames|area|exit|wshot)' "$O/$mode.log"
  grep -E 'drive:' "$O/$mode.err" | tail -3
done
python3 - "$O" <<'PY'
import os, sys
O = sys.argv[1]
ok = True
def check(name, c, info=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + name + (' ' + info if info else ''))
    ok = ok and c
def rd(p):
    return open(p, 'rb').read() if os.path.exists(p) else None
for k in ('1', '2', '3'):
    a, b = rd(os.path.join(O, 'plain_%s.bin' % k)), rd(os.path.join(O, 'ff_%s.bin' % k))
    diff = None if a is None or b is None else sum(1 for x, y in zip(a, b) if x != y)
    check('memory the same at point %s (%s fast forward)' % (k, {'1': 'during', '2': 'still during', '3': 'after'}[k]),
          a is not None and b is not None and diff == 0, '' if diff is None else '(%d bytes differ)' % diff)
for f in ('3.ppm', '3_top.ppm', '3_bot.ppm'):
    a, b = rd(os.path.join(O, 'plain_' + f)), rd(os.path.join(O, 'ff_' + f))
    check('picture %s the same after fast forward' % f, a is not None and a == b)
def lines(mode, pre):
    return [l for l in open(os.path.join(O, mode + '.log')).read().splitlines() if l.startswith(pre)]
check('frame counts the same', lines('plain', 'frames') == lines('ff', 'frames') and len(lines('ff', 'frames')) == 2,
      str(lines('ff', 'frames')))
check('both runs ended well', lines('plain', 'exit') == ['exit 0'] and lines('ff', 'exit') == ['exit 0'])
def times(mode):
    t = [float(l.split(' t ')[1]) for l in lines(mode, 'ff ')]
    return [round(t[i + 1] - t[i], 1) for i in range(len(t) - 1)]
print('seconds per stretch (300 frames before, the 500 fast forward covers in the ff run, a dump, 120 after) plain:',
      times('plain'), 'ff:', times('ff'))
print('PASS' if ok else 'FAILED')
sys.exit(0 if ok else 1)
PY
