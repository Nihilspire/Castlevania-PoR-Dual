#!/bin/bash
# 0.37: a save SAVE FILE imports is read and written by the game, in the desktop driver (the core and the game as on a
# device; the import is SaveFile.java itself, through SaveFileTest's convert).
#   - the 1000% save as a raw .sav, as an Action Replay .duc and padded to 512 KiB: each imported file byte for byte
#     the core's own rom.dsv of that save;
#   - booted from the title: SELECT DATA shows the same files, file 1 loads (LV 50, its play time, the save room) the
#     same as from the core's own file (the game's memory compared), and saving at the statue writes into the
#     imported file (it changes, keeps the footer, EXPORT gives a save IMPORT takes again); booted again, file 1
#     loads with the time just saved;
#   - DUO_SAV=path (optional; a real .sav from another emulator, kept outside the tree): imported, then booted
#     against the same file given to the core raw: the same SELECT DATA and the same memory after file 1. A .sav
#     with no games in it (all six slots NEW GAME, as the one beside the user's ROM on the Duo, Dec 9) must be
#     refused, and the core reading it raw must find no saved game.
# Usage: DUO_SAV=~/por-work/import/duo.sav bash tests/savefile/boot.sh     (WSL; about 4 minutes under qemu)
# Pictures (game art) and memory dumps stay in ~/por-work/savefile.
set -u
P=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$W/savefile
DUO=${DUO_SAV:-}
rm -rf "$O"; mkdir -p "$O"
J=$O/classes
javac -nowarn --release 8 -encoding UTF-8 -d "$J" "$P/app/src/com/jack/pordual/SaveFile.java" "$P/tests/savefile/SaveFileTest.java" || exit 1
conv() { java -cp "$J" com.jack.pordual.SaveFileTest convert "$1" "$O/$2/User/backup" | sed "s/^/$2: /"; }
mkroot() { rm -rf "$O/$1"; cp -r "$W/root" "$O/$1"; mkdir -p "$O/$1/User/backup"; }

# the inputs: the 1000% save (the core's own rom.dsv) as other emulators write it
CORE=$W/save35480/User/backup/rom.dsv
head -c 65536 "$CORE" > "$O/k.sav"
python3 - "$O" <<'PY'
import sys, os
O = sys.argv[1]
k = open(os.path.join(O, 'k.sav'), 'rb').read()
open(os.path.join(O, 'k.duc'), 'wb').write(b'ARDS000000000001' + bytes(484) + k)
open(os.path.join(O, 'k512.sav'), 'wb').write(k + b'\xff' * (512 * 1024 - len(k)))
PY
mkroot ref; cp "$CORE" "$O/ref/User/backup/rom.dsv"
mkroot raw; conv "$O/k.sav" raw
mkroot duc; conv "$O/k.duc" duc
mkroot pad; conv "$O/k512.sav" pad
for n in raw duc pad; do cp "$O/$n/User/backup/rom.dsv" "$O/${n}_before.dsv"; done   # the game writes into them
DUOOK=0
if [ -n "$DUO" ]; then
  mkroot duoraw; cp "$DUO" "$O/duoraw/User/backup/rom.dsv"
  mkroot duo; conv "$DUO" duo | tee "$O/duo_import.txt"
  if [ -f "$O/duo/User/backup/rom.dsv" ]; then DUOOK=1; cp "$O/duo/User/backup/rom.dsv" "$O/duo_before.dsv"; fi
fi

# title, SELECT DATA (a picture), file 1 (its level, play time and place, the game's memory); SAVE=1 saves at the statue
script() {
  local n=$1 save=$2
  cat <<EOF
run 700
tap T 4
run 100
tap T 4
run 60
tap T 4
run 60
tap A 4
run 60
tap A 4
run 120
tap A 4
run 240
shot $O/${n}_select
tap A 4
run 60
tap A 4
run 300
echo LOADED
peek 02112168 1
peek 021119E0 4
where
dump $O/${n}_loaded.bin
EOF
  if [ "$save" = 1 ]; then cat <<EOF
tap U 4
run 60
tap L 4
run 10
tap A 4
run 240
echo SAVED
peek 021119E0 4
shot $O/${n}_saved
run 120
EOF
  fi
  echo quit
}
boot() {
  script "$1" "$2" > "$O/$1.txt"
  timeout 900 bash "$P/tools/drive.sh" "$O/$1.txt" "$O/$1" > "$O/$1.log" 2> "$O/$1.err"
  echo "exit $?" >> "$O/$1.log"
}
boot ref 1 &
boot raw 1 &
if [ -n "$DUO" ]; then boot duoraw 0 & [ $DUOOK = 1 ] && boot duo 0 & fi
wait
# again, from what the statue wrote into the imported file
mkroot raw2; cp "$O/raw/User/backup/rom.dsv" "$O/raw2/User/backup/rom.dsv"
boot raw2 0
java -cp "$J" com.jack.pordual.SaveFileTest export "$O/raw/User/backup" "$O/raw_export.sav" | sed 's/^/export: /'

DUOSLOTS=""
[ -n "$DUO" ] && DUOSLOTS=$(java -cp "$J" com.jack.pordual.SaveFileTest slots "$DUO")
python3 - "$O" "$CORE" "$DUO" "$DUOOK" "$DUOSLOTS" <<'PY'
import os, sys
O, CORE, DUO, DUOOK, DUOSLOTS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == '1', sys.argv[5]
ok = True
def check(c, what):
    global ok
    print(('PASS ' if c else 'FAIL ') + what)
    ok = ok and bool(c)
rd = lambda p: open(p, 'rb').read() if os.path.exists(p) else None
core = rd(CORE)
for n in ('raw', 'duc', 'pad'):
    check(rd(os.path.join(O, n + '_before.dsv')) == core, '%s: the imported file is byte for byte the core\'s own' % n)
def log(n):
    t = rd(os.path.join(O, n + '.log')) or b''
    return t.decode('latin-1').splitlines()
def after(n, mark):
    L = log(n)
    return L[L.index(mark) + 1:] if mark in L else []
def peek(lines, addr):
    for l in lines:
        if l.startswith(addr + ':'): return bytes(int(x, 16) for x in l.split(':')[1].split())
    return None
for n in ['ref', 'raw', 'raw2'] + (['duoraw'] if DUO else []) + (['duo'] if DUOOK else []):
    check('exit 0' in log(n), '%s: the driver ran to the end' % n)
L = {n: after(n, 'LOADED') for n in ('ref', 'raw', 'raw2')}
lv = {n: peek(L[n], '02112168') for n in L}
tm = {n: int.from_bytes(peek(L[n], '021119e0') or b'\0\0\0\0', 'little') for n in L}
where = {n: [l for l in L[n] if l.startswith('where')] for n in L}
print('loaded:', {n: (lv[n] and lv[n][0], tm[n], where[n][:1]) for n in L})
check(lv['ref'] == lv['raw'] == b'\x32', 'file 1 loads at LV 50 from the core\'s file and the imported one')
check(tm['ref'] == tm['raw'] > 0 and where['ref'] == where['raw'], 'the same play time and place')
check(rd(os.path.join(O, 'ref_select_bot.ppm')) == rd(os.path.join(O, 'raw_select_bot.ppm')) is not None,
      'SELECT DATA the same from both')
check(rd(os.path.join(O, 'ref_loaded.bin')) == rd(os.path.join(O, 'raw_loaded.bin')) is not None,
      'the game\'s memory with file 1 loaded the same from both')
before, after_ = rd(os.path.join(O, 'raw_before.dsv')), rd(os.path.join(O, 'raw/User/backup/rom.dsv'))
saved = int.from_bytes(peek(after('raw', 'SAVED'), '021119e0') or b'\0\0\0\0', 'little')
check(after_ != before and len(after_) == len(before) == 65536 + 122 and after_[65536:] == before[65536:],
      'saving at the statue wrote into the imported file (footer kept)')
check(rd(os.path.join(O, 'ref/User/backup/rom.dsv')) == after_, 'and wrote it exactly as into the core\'s own file')
exp = rd(os.path.join(O, 'raw_export.sav'))
check(exp == after_[:65536], 'EXPORT gives the saved 64 KiB')
check(lv['raw2'] == b'\x32' and tm['raw2'] > tm['raw'] and abs(tm['raw2'] - saved) < 600,
      'booted again, file 1 loads with the time just saved (%d, saved at %d, first %d)' % (tm['raw2'], saved, tm['raw']))
if DUO:
    print('real .sav:', DUOSLOTS, '/', (rd(os.path.join(O, 'duo_import.txt')) or b'').decode().strip())
if DUO and not DUOOK:
    # SELECT DATA all NEW GAME when the core reads it raw, and the import refused it for that
    check(DUOSLOTS == 'NO GAMES' and b'NO GAMES' in (rd(os.path.join(O, 'duo_import.txt')) or b''),
          'the real .sav has no games and the import refused it, nothing installed')
    d = after('duoraw', 'LOADED')
    check(peek(d, '02112168') == b'\x00', 'the real .sav read raw by the core: A on slot 1 starts no saved game')
if DUOOK:
    check(rd(os.path.join(O, 'duo_before.dsv'))[:65536] == rd(DUO)[:65536], 'the real .sav imported: its 64 KiB unchanged')
    check(rd(os.path.join(O, 'duo/User/backup/rom.dsv'))[:65536] == rd(os.path.join(O, 'duoraw/User/backup/rom.dsv'))[:65536],
          'the real .sav: what the game wrote the same in both')
    check(rd(os.path.join(O, 'duoraw_select_bot.ppm')) == rd(os.path.join(O, 'duo_select_bot.ppm')) is not None,
          'the real .sav: SELECT DATA the same as the core reading the raw file')
    check(rd(os.path.join(O, 'duoraw_loaded.bin')) == rd(os.path.join(O, 'duo_loaded.bin')) is not None,
          'the real .sav: the game\'s memory after file 1 the same')
    d = after('duo', 'LOADED')
    print('real .sav, file 1:', peek(d, '02112168'), int.from_bytes(peek(d, '021119e0') or b'\0\0\0\0', 'little'), [l for l in d if l.startswith('where')][:1])
print('PASS' if ok else 'FAILED')
sys.exit(0 if ok else 1)
PY
