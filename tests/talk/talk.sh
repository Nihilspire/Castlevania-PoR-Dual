#!/bin/bash
# 0.18 TALK tab: the page's pick against the game's. Each case loads a state, sets up the RAM by pokes, dumps it,
# then picks TALK in the pause menu (its fifth row) in the desktop driver and prints the talk flags the game wrote
# (0x02111ED4, a byte per talk 0x714-0x747: bit 0 unlocked, bit 1 heard). The talk the game played is the one whose
# heard bit came on. Then each dump goes to the panel page (tests/linktest.py) and its pick (talkNow) must be that
# one, with the same talks unlocked.
#   k1    the 1000% save as it is: nothing heard            -> the first unlocked talk, 0x714
#   k2    0x714 heard                                       -> the next, 0x71B
#   k3    every talk it unlocks heard, story flag 0x40000000 of 0x02111BB0 cleared -> 0x725 (it needs the
#         accessory 0x129 held, which only the per-kind item blocks read right)
#   room  the room's own talk set to 0x72D (0x02122BE6)    -> 0x72D, though others are new
#   rand  every talk it unlocks heard                       -> one heard before at random (no new heard bit)
#   ng3   a new game in the forest                          -> whatever the page says, the game must agree
# The talk the tab shows (the random case: one of those heard, picked by the page) must be the pick, or one of the
# heard ones, and each of its speeches must have a portrait that loads, Jonathan's (0x00-0x09, drawn on the right)
# exactly on his lines.
# Usage: bash tests/talk/talk.sh     (WSL; about 4 minutes under qemu)
#        PAGE_ONLY=1 bash tests/talk/talk.sh   (the page against the last run's dumps and game log, a minute)
P=$(cd "$(dirname "$0")/../.." && pwd)
W=${POR_WORK:-$HOME/por-work}
O=$W/talk
mkdir -p "$O"
if [ -z "$PAGE_ONLY" ]; then
rm -rf "$O/root" "$O/ngroot"; cp -r "$W/save35480" "$O/root"; cp -r "$W/ng/root" "$O/ngroot"
UNLOCKED="714 71B 71C 71D 71E 71F 721 722 723 724 746"   # what the 1000% save unlocks (k1's flags after)
heard_all() { for id in $UNLOCKED; do printf 'poke %08X 3 1\n' $((0x02111ED4 + 0x$id - 0x714)); done; }
case_() {   # $1 tag, $2 state, then the setup lines on stdin
  echo "load $2"; echo "run 30"; cat; echo "run 2"
  echo "dump $O/$1_before.bin"; echo "echo before $1"; echo "peek 02111ED4 52"
  echo "tap T 6"; echo "run 50"
  for k in 1 2 3 4; do echo "tap D 4"; echo "run 6"; done
  echo "tap A 4"; echo "run 90"
  echo "echo after $1"; echo "peek 02111ED4 52"; echo "peek 020F6284 2"
}
{
  case_ k1 1 < /dev/null
  echo "poke 02111ED4 3 1" | case_ k2 1
  { heard_all; echo "poke 02111BB3 0x80 1"; } | case_ k3 1
  echo "poke 02122BE6 0x072D 2" | case_ room 1
  heard_all | case_ rand 1
  echo quit
} > "$O/talk.txt"
{ case_ ng3 3 < /dev/null; echo quit; } > "$O/ng.txt"
timeout 1200 bash "$P/tools/drive.sh" "$O/talk.txt" "$O/root" > "$O/talk.log" 2> "$O/talk.err"; echo "driver (1000% save) exit $?"
timeout 600 bash "$P/tools/drive.sh" "$O/ng.txt" "$O/ngroot" > "$O/ng.log" 2> "$O/ng.err"; echo "driver (new game) exit $?"
cat "$O/ng.log" >> "$O/talk.log"
fi
JS='(function(){__test.poll();var t=__test.talk();if(!t)return "null";var h=function(a){return a.map(function(i){return i.toString(16)})};var sp=POR.speeches(t.shown);return JSON.stringify({id:t.id,why:t.why,fresh:h(t.fresh),pool:h(t.pool),said:sp.length,shown:t.shown,jon:POR.text(0).trim(),who:sp.map(function(s){return s.who}),faces:t.faces.map(function(p){return p===undefined?-1:p}),pics:t.faces.map(function(p){return p!==undefined&&!!POR.portrait(p)})});})()'
: > "$O/page.txt"
for d in k1 k2 k3 room rand ng3; do
  echo "$d $(cd "$P" && python3 tests/linktest.py "$W/rom.nds" "$O/${d}_before.bin" "$O/page_$d" --tabs=talk --eval="$JS" 2>&1 | grep -E '^eval:|rror' | head -2 | tr '\n' ' ')" >> "$O/page.txt"
done
python3 - "$O" <<'PY'
import json, os, re, sys
O = sys.argv[1]
log = open(os.path.join(O, 'talk.log')).read().splitlines()
def flags(tag, when):
    for i, l in enumerate(log):
        if l == '%s %s' % (when, tag):
            return [int(x, 16) for x in log[i + 1].split(':')[1].split()]
    return None
ok = True
def check(name, c, info=''):
    global ok
    print('%s %s%s' % ('PASS' if c else 'FAIL', name, '  (%s)' % info if info != '' else ''))
    ok = ok and c
expect = {'k1': 0x714, 'k2': 0x71B, 'k3': 0x725, 'room': 0x72D, 'rand': -1, 'ng3': None}
for l in open(os.path.join(O, 'page.txt')).read().splitlines():
    tag, rest = l.split(' ', 1)
    m = re.search(r'eval: (\{.*\})', rest)
    b, a = flags(tag, 'before'), flags(tag, 'after')
    if not m or not b or not a:
        check(tag + ': page and game both answered', False, rest[:160]); continue
    pg = json.loads(m.group(1))
    new = [0x714 + i for i in range(52) if a[i] & 2 and not b[i] & 2]
    game = new[0] if len(new) == 1 else (-1 if not new else None)
    unl = sorted('%x' % (0x714 + i) for i in range(52) if a[i] & 1)
    page_unl = sorted(set(pg['fresh']) | set(pg['pool']) | ({'%x' % pg['id']} if pg['id'] >= 0 and pg['why'] != 'room' else set()))
    check('%s: the page picks what the game played' % tag, pg['id'] == game,
          'page %s (%s), game %s' % (hex(pg['id']) if pg['id'] >= 0 else 'random', pg['why'], hex(game) if game and game > 0 else game))
    if expect[tag] is not None:
        check('%s: as the rule says' % tag, game == expect[tag], hex(expect[tag]) if expect[tag] > 0 else 'random')
    check('%s: the same talks unlocked' % tag, unl == page_unl, 'game %s / page %s' % (' '.join(unl), ' '.join(page_unl)))
    check('%s: the talk has lines' % tag, pg['said'] > 0, pg['said'])
    shown = pg['shown']
    check('%s: the tab shows the pick%s' % (tag, ', one of those heard' if pg['id'] < 0 else ''),
          shown == pg['id'] if pg['id'] >= 0 else '%x' % shown in pg['pool'], hex(shown))
    check('%s: every speech has a portrait that loads' % tag, all(pg['pics']), ' '.join('%X' % f for f in pg['faces']))
    check('%s: Jonathan\'s portraits (right) on his lines, none on hers' % tag,
          all((f <= 9) == (w == pg['jon']) for f, w in zip(pg['faces'], pg['who'])), list(zip(pg['who'], pg['faces'])))
print('all passed' if ok else 'FAILED')
sys.exit(0 if ok else 1)
PY
