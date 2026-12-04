#!/bin/bash
# 0.24: REWIND (core/rewind.c), in the desktop driver from a copy of the 1000% save (state 1, Master's Keep), wide on.
#   plain / on: the same walk with REWIND off and on (a state every 2 frames): the game's memory must be the same at
#     both points (taking states changes nothing); the time each took is printed (under qemu, so only as a ratio).
#   A / B: REWIND on, the same walk, then two different 90-frame excursions (A jumps right, B walks left), then 70
#     steps back (140 frames, past where the excursions began): both must land on the same state and go on the same
#     (memory, the wide picture and both screens), whatever came after it: the state restored is the whole machine.
#   C: B's excursion but only 20 steps back (inside it): must differ from A, so the test can tell.
#   With POR_RW_VERIFY the core checks every step: the state it rebuilds is the one taken (hash), and a load then a
#     save gives the same bytes, but for what any load works out again (the SPU's ADPCM decoders, by decoding again
#     from a block's start; some 2D engine latches), as a slot load does.
#   D: the edges: an 8 MB budget a state every frame (the oldest dropped), holding past the oldest ("at the oldest"),
#     a slot load clearing the history, REWIND off freeing it.
# Usage: bash tests/rewind/rewind.sh     (WSL; about 15 minutes under qemu)
P=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$W/rewind
rm -rf "$O"; mkdir -p "$O"
export POR_QEMU_ENV="$POR_QEMU_ENV -E POR_RW_VERIFY=1"

walk() {   # $1 name, $2 1 = REWIND on
  cat <<EOF
load 1
wide 64
$( [ "$2" = 1 ] && echo "rewind 1 2 64" )
run 60
rwinfo
run 300 R
rwinfo
dump $O/$1_1.bin
run 90 RA
run 200 L
rwinfo
dump $O/$1_2.bin
frames
quit
EOF
}

excursion() {   # $1 name, $2 keys, $3 steps
  cat <<EOF
load 1
wide 64
rewind 1 2 64
run 60
run 300 R
run 90 $2
rwinfo
rwhold 1
run $3
rwhold 0
rwinfo
dump $O/$1_1.bin
run 200 L
rwinfo
dump $O/$1_2.bin
wshot $O/$1_2.ppm
shot $O/$1_2
frames
quit
EOF
}

edges() {
  cat <<EOF
load 1
wide 64
rewind 1 1 8
run 400 R
rwinfo
rwhold 1
run 450
rwinfo
rwhold 0
run 30 R
rwinfo
load 1
rwinfo
run 20
rwinfo
rewind 0
run 2
rwinfo
quit
EOF
}

runone() {   # $1 name; the script on stdin
  R=$O/root_$1
  cp -r "$W/save35480" "$R"
  cat > "$O/$1.txt"
  echo "== $1"
  timeout 1800 bash "$P/tools/drive.sh" "$O/$1.txt" "$R" > "$O/$1.log" 2> "$O/$1.err"
  echo "exit $?" >> "$O/$1.log"
  grep -E '^(rwinfo|frames|exit)' "$O/$1.log" | sed 's/ t [0-9.]*//'
  grep -E 'drive:' "$O/$1.err" | tail -3
}

walk plain 0 | runone plain
walk on 1 | runone on
excursion A RA 70 | runone A
excursion B LB 70 | runone B
excursion C LB 20 | runone C
edges | runone D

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
def same(a, b):
    a, b = rd(os.path.join(O, a)), rd(os.path.join(O, b))
    if a is None or b is None: return False, '(missing)'
    d = sum(1 for x, y in zip(a, b) if x != y) + abs(len(a) - len(b))
    return d == 0, '(%d bytes differ)' % d
def lines(name, pre):
    return [l for l in open(os.path.join(O, name + '.log')).read().splitlines() if l.startswith(pre)]
def info(name):
    out = []
    for l in lines(name, 'rwinfo'):
        w = l.split()[1:]
        out.append({w[i]: float(w[i + 1]) for i in range(0, len(w) - 1, 2)})
    return out
for n in 'plain on A B C D'.split():
    check('run %s ended well' % n, lines(n, 'exit') == ['exit 0'])
for k in '12':
    c, i = same('plain_%s.bin' % k, 'on_%s.bin' % k)
    check('memory the same with REWIND on at point %s (taking states changes nothing)' % k, c, i)
for k in '12':
    c, i = same('A_%s.bin' % k, 'B_%s.bin' % k)
    check('A and B the same %s (rewound past different excursions)' % ('just after' if k == '1' else '200 frames on'), c, i)
for f in ('2.ppm', '2_top.ppm', '2_bot.ppm'):
    c, i = same('A_' + f, 'B_' + f)
    check('A and B pictures %s the same 200 frames on' % f, c, i)
c, i = same('A_1.bin', 'C_1.bin')
check('C (20 steps, inside its excursion) differs from A, so the test can tell', not c, i)
for n in 'ABC':
    r = info(n)
    check('%s: every step checked and right (the state rebuilt is the one taken)' % n,
          r[1]['verify'] > 0 and r[1]['bad'] == 0, 'checked %d, bad %d' % (r[1]['verify'], r[1]['bad']))
    # a load rebuilds the SPU's ADPCM decoders and some 2D latches, as a slot load does: only those may differ
    check('%s: a load then a save gives the same bytes, but for the ADPCM decoders and 2D latches' % n,
          r[1]['round'] > 0 and r[1]['round_bad'] == 0,
          '%d of %d differed elsewhere (%d bytes); %d sound and %d 2D bytes as a slot load' % (
              r[1]['round_bad'], r[1]['round'], r[1]['round_bytes'], r[1]['round_sound'], r[1]['round_2d']))
    check('%s: still stepping back at the last step (not at the oldest)' % n, r[1]['last'] == 1)
    check('%s: states taken again after letting go' % n, r[2]['takes'] > r[1]['takes'] and r[2]['holding'] == 0)
d = info('D')
check('D: the 8 MB budget kept (oldest dropped)', d[0]['kb'] <= 8192 and d[0]['states'] < 400,
      '%d KB, %d states after 400 frames' % (d[0]['kb'], d[0]['states']))
check('D: holding past the oldest stays at the oldest', d[1]['last'] == 0 and d[1]['states'] == 1,
      'last %d, states %d' % (d[1]['last'], d[1]['states']))
check('D: every step right, also past the budget\'s drops', d[1]['bad'] == 0 and d[1]['verify'] > 0,
      'checked %d, bad %d' % (d[1]['verify'], d[1]['bad']))
check('D: states taken again after letting go', d[2]['states'] > 1, '%d' % d[2]['states'])
check('D: a slot load clears the history', d[3]['states'] == 0, '%d' % d[3]['states'])
check('D: REWIND off frees it', d[5]['states'] == 0 and d[5]['on'] == 0 and d[5]['kb'] == 0)
on = info('on')
print('a state: %d bytes; a step (2 frames) %d bytes on average; taking one %d us on average under qemu'
      % (on[2]['size'], on[2]['step_bytes'], on[2]['mean']))
print('history: %d states in %d KB after 590 frames' % (on[2]['states'], on[2]['kb']))
pl = info('plain')
def span(r): return r[2]['t'] - r[0]['t']
print('590 frames under qemu: %.1f s off, %.1f s on (x%.2f)' % (span(pl), span(on), span(on) / span(pl)))
print('PASS' if ok else 'FAILED')
sys.exit(0 if ok else 1)
PY
