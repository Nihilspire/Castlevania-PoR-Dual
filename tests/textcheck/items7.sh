#!/bin/bash
# 0.18: held items read a block per kind (the game's own count read, ov0 0x021E45A4); 0.14-0.17 read one run by
# global id, right for consumables only. Checks: (1) mkshop.py's shop dump (a new game holding the Long Sword, a
# weapon, the Moldy Bread and two Amanita, in a shop): the shop view lists them marked KEEP / KEEP / QUEST; (2) the
# 1000% save: the kinds held of each sort match the game's blocks counted directly; (3) the text check on the shop
# view at the four panel sizes.
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
cd "$P"
D=~/por-work/dumps
O=~/por-work/items7
mkdir -p $O
python3 -I tests/textcheck/mkshop.py $D/partial.bin $O/shop.bin > /dev/null
JS='JSON.stringify(__test.held())'
fail=0
python3 tests/linktest.py ~/por-work/rom.nds $O/shop.bin $O/held_shop --tabs= --eval="$JS" 2>&1 | grep '^eval:' > $O/shop.txt
python3 tests/linktest.py ~/por-work/rom.nds $D/save35480_keep.bin $O/held_1000 --tabs= --eval="$JS" 2>&1 | grep '^eval:' > $O/k1000.txt
python3 - "$O" "$D/save35480_keep.bin" <<'PY' || fail=$((fail+1))
import json, sys
O, dump = sys.argv[1], sys.argv[2]
ok = True
def check(name, c, info=''):
    global ok
    print('%s %s%s' % ('PASS' if c else 'FAIL', name, '  (%s)' % (info,) if info != '' else '')); ok = ok and c
shop = json.loads(open(O + '/shop.txt').read()[len('eval: '):])
got = {e['name']: (e['n'], e['mark']) for e in shop}
for nm, want in (('Long Sword', (1, 'KEEP')), ('Moldy Bread', (1, 'KEEP')), ('Amanita', (2, 'QUEST'))):
    check('shop dump: %s held and marked' % nm, got.get(nm) == want, got.get(nm))
k = json.loads(open(O + '/k1000.txt').read()[len('eval: '):])
m = open(dump, 'rb').read()
blocks = [('consumable', 0x02111BF8, 96), ('weapon', 0x02111C2C, 73), ('body', 0x02111C54, 58),
          ('head', 0x02111C74, 38), ('legs', 0x02111C88, 29), ('accessory', 0x02111C98, 42)]
for kind, base, n in blocks:
    direct = sum(1 for i in range(n) if (m[base - 0x02000000 + (i >> 1)] >> ((i & 1) * 4)) & 15)
    page = sum(1 for e in k if e['kind'] == kind)
    # the page leaves out the tables' unused "---" entries; they may hold a count
    check('1000%% save: %s kinds held' % kind, 0 <= direct - page <= 3, 'page %d, block %d' % (page, direct))
sys.exit(0 if ok else 1)
PY
for spec in "1100x960" "768x696 --minscale=3 --fixed=1" "768x1080 --minscale=3" "1651x1080"; do
  set -- $spec; sz=$1; shift
  echo "== shop $sz $*"
  python3 tests/linktest.py ~/por-work/rom.nds $O/shop.bin $O/shop_$sz --size=$sz "$@" --tabs=drops --textcheck=1 \
    2>&1 | grep -E '^(text|   |TEXT|PAGE)' | head -8
  [ ${PIPESTATUS[0]} -ne 0 ] && fail=$((fail+1))
done
echo "runs with faults: $fail"
