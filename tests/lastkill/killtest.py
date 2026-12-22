#!/usr/bin/env python3
"""HIGHLIGHT LAST KILL and HELD DROPS IN GREEN (0.34; skill drops 0.35) on the panel page, in headless Chromium, fed the RAM dumps
mkdumps.sh took around real kills (WSL python3; README.md here).

  python3 tests/lastkill/killtest.py ROM DUMPDIR [PICDIR]

DUMPDIR: k00..k30.bin (Forest of Doom 7:0:9 in the 1000% save, Jonathan whipping: enemy 71 killed between k05 and
k06, 68 between k13 and k14, 67 by k20 and again by k30) and forest.bin (the new game's forest: no kills at all).
The page's own 250 ms polls are stopped; each step is one poll (__test.poll) with the RAM the server then serves.
PICDIR (optional): DROPS pictures for a look (game art: keep them in Renders).
0.64: DROPS has one large card (the enemy picked or last killed) over a row for each other enemy, so "in view" is that
enemy on the large card with the list at its top (Order of Ecclesia Dual 0.26's test)."""
import base64, http.server, os, struct, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', '..', 'app', 'assets', 'link')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
rom = open(args[0], 'rb').read()
D = args[1]
PICS = args[2] if len(args) > 2 else None
if PICS:
    os.makedirs(PICS, exist_ok=True)
K = {i: open(os.path.join(D, 'k%02d.bin' % i), 'rb').read() for i in range(31)}
FOREST = open(os.path.join(D, 'forest.bin'), 'rb').read()
RAM = {'cur': K[5]}
KILLS, ITEMS, EQ1, EQ2 = 0x111D76, 0x111BF8, 0x11217C, 0x1121E8
fails = []


def check(name, ok, info=''):
    print('%s %s%s' % ('PASS' if ok else 'FAIL', name, '  (%s)' % (info,) if info != '' else ''), flush=True)
    if not ok:
        fails.append(name)


def bump(b, changes):
    """a copy of dump b with enemy kill counts raised: {enemy id: by}"""
    b = bytearray(b)
    for e, n in changes.items():
        v = struct.unpack_from('<H', b, KILLS + 2 * e)[0]
        struct.pack_into('<H', b, KILLS + 2 * e, v + n)
    return bytes(b)


# what the game holds, read here on its own: a 4-bit count per item in each kind's block, and what both players wear;
# 0.35: and the skills owned (a 4-bit count per skill from 0x02111A6C, low nibble first), for drops that are skills
# (global id 0x150 + skill index)
HELD = [(0, 96, 0x00), (96, 73, 0x34), (169, 58, 0x5C), (227, 38, 0x7C), (265, 29, 0x90), (294, 42, 0xA0)]
WORN = [(0, 96), (2, 169), (3, 227), (4, 265), (5, 294), (6, 294)]
OWNED, SKILL0 = 0x111A6C, 0x150


def skill(b, s):
    return (b[OWNED + (s >> 1)] >> ((s & 1) * 4)) & 15


def game_holds(b, g):
    """the test's own answer to 'does the game hold drop g'"""
    if g < 0:
        return False
    if g >= SKILL0:
        return skill(b, g - SKILL0) > 0
    return bag(b, g) > 0 or worn(b, g)


def bag(b, g):
    for first, n, off in HELD:
        i = g - first
        if 0 <= i < n:
            return (b[ITEMS + off + (i >> 1)] >> ((i & 1) * 4)) & 15
    return 0


def worn(b, g):
    for base in (EQ1, EQ2):
        eq = struct.unpack_from('<7H', b, base)
        if any(eq[s] and first + eq[s] == g for s, first in WORN):
            return True
    return False


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        off, n = int(q['off'][0]), int(q['len'][0])
        if self.path.startswith('/rom'):
            body = base64.b64encode(rom[off:off + n]) if 0 <= off and off + n <= len(rom) else b''
        else:
            ram, o = RAM['cur'], off - 0x02000000
            body = ram[o:o + n].hex().encode() if 0 <= o and o + n <= len(ram) else b''
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(body)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
MOCK = """
(function(){
  function get(kind, off, len) {
    var x = new XMLHttpRequest();
    x.open('GET', 'http://127.0.0.1:%d/' + kind + '?off=' + off + '&len=' + len, false);
    x.send(); return x.responseText;
  }
  localStorage.setItem('pd.tab', 'drops');
  window.__stopPoll = true; window.__follow = true; window.__mark = true; window.__playing = true;
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); }, ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return window.__playing; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, panel: function(){}, minScale: function(){ return 0; },
    fixed: function(){ return false; }, tabSize: function(){ return 0; },
    followKills: function(){ return window.__follow; }, markHeld: function(){ return window.__mark; }
  };
})();
""" % srv.server_address[1]

errors = []
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 420, 'height': 400})
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(MOCK)
    pg.goto('file://' + os.path.abspath(os.path.join(PAGE, 'index.html')))
    pg.wait_for_function('window.POR && POR.placed', timeout=60000)

    def poll(ram=None):
        if ram is not None:
            RAM['cur'] = ram
        pg.evaluate('__test.poll()')
        return pg.evaluate('__test.state()')

    def hits():
        return pg.evaluate('__test.hits()')

    def in_view(eid):
        """0.64: eid on DROPS' large card, the list at its top, the card above the others' rows (Order of Ecclesia Dual
        0.26's test). 0.34-0.63: card eid wholly in the list's view (68 page px tall)"""
        cards = [x for x in hits() if x['card'] >= 0]
        return (bool(cards) and cards[0]['card'] == eid and pg.evaluate('__test.state().scroll.drops') == 0
                and (len(cards) < 2 or cards[0]['r'][3] > cards[1]['r'][3]))

    def scroll(v):
        return pg.evaluate('__test.scroll("drops", %d)' % v)

    def tap_card(eid, back=True):
        """the player picks eid with a real tap on its row or card (scrolling to it first if need be). Since 0.50 the tap
        opens its enemy page; with back, its BACK then taps back to DROPS, eid picked (0.64: on the large card)"""
        st = pg.evaluate('__test.state()')
        if back and st['dropSel'] == eid and st['enemyView'] < 0:
            return
        top = scroll(99999); scroll(st['scroll']['drops'])   # the list's end, then back where it was
        for v in [None] + list(range(0, top + 23, 23)):
            if v is not None:
                scroll(v)
            h = [x for x in hits() if x['card'] == eid and not x['name']]
            if h:
                r = h[0]['r']
                pg.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2)
                if pg.evaluate('__test.state().enemyView') != eid:
                    raise SystemExit('card %d tapped: no enemy page' % eid)
                if back:
                    pg.evaluate('__test.tap("enemy:back")')
                return
        raise SystemExit('card %d never in view' % eid)

    mx = 0

    def shot(name):
        if PICS:
            pg.screenshot(path=os.path.join(PICS, name + '.png'))

    # 1. the first polls: nothing picked
    poll(K[5]); s = poll()
    names = pg.evaluate('(function(){var o={};[67,68,71].forEach(function(i){o[i]=POR.enemies[i].name;});return o;})()')
    print('the kills: %s; DROPS here: %s' % (names, s['drops']))
    check('no pick before a kill', s['dropSel'] == -1 and s['lastKill'] == -1, (s['dropSel'], s['lastKill']))
    mx = scroll(99999)
    check('the list scrolls at this size', mx > 0, mx)
    # put 71's card out of view
    for v in (0, mx):
        scroll(v)
        if not in_view(71):
            break
    away = s0 = pg.evaluate('__test.state().scroll.drops')
    check('71 out of view first', not in_view(71), s0)

    # 2. a real kill (71): picked, in view, LAST KILL in the text box, the tab unchanged
    s = poll(K[6])
    check('kill 71 picks its card', s['dropSel'] == 71 and s['lastKill'] == 71, (s['dropSel'], s['lastKill']))
    check('71 scrolled into view', in_view(71), s['scroll']['drops'])
    check('the text box says LAST KILL', s['help'].startswith('LAST KILL: ' + names['71'] + ': '), s['help'][:60])
    check('still on DROPS', s['tab'] == 'drops', s['tab'])
    shot('lastkill_71')

    # 3. the player's own pick and scroll stay through polls with no kill (k06..k13)
    other = [x['card'] for x in hits() if x['card'] >= 0 and x['card'] not in (67, 68, 71)][0]
    tap_card(other)
    s = pg.evaluate('__test.state()')
    check('a tap picks another card', s['dropSel'] == other, (other, s['dropSel']))
    v = mx // 2
    scroll(v)
    kept = True
    for i in range(6, 14):
        s = poll(K[i])
        kept = kept and s['dropSel'] == other and s['scroll']['drops'] == v
    check('their pick and scroll kept with no new kill (k06-k13)', kept, (s['dropSel'], s['scroll']['drops']))
    check('the text box without LAST KILL on another card', not s['help'].startswith('LAST KILL'), s['help'][:40])

    # 4. the next real kill (68) picks again; (0.50) with another card's enemy page open, the page stays and the
    # cards after its BACK show 68 picked and in view
    scroll(0 if mx // 2 != 0 else mx)
    tap_card(other, back=False)
    s = poll(K[14])
    check('kill 68 picks its card', s['dropSel'] == 68 and s['lastKill'] == 68, (s['dropSel'], s['lastKill']))
    check('kill 68 with %d\'s enemy page open: the page kept' % other, s['enemyView'] == other, s['enemyView'])
    pg.evaluate('__test.tap("enemy:back")')
    s = pg.evaluate('__test.state()')
    check('its BACK: the cards, 68 picked', s['enemyView'] == -1 and s['dropSel'] == 68, (s['enemyView'], s['dropSel']))
    check('68 in view', in_view(68), s['scroll']['drops'])

    # 5. a rewind (counts go down), a far-off state and back: nothing picked
    s = poll(K[10])
    check('rewind: nothing picked', s['dropSel'] == 68 and s['lastKill'] == 68, (s['dropSel'], s['lastKill']))
    s = poll(FOREST)
    s = poll(K[20])
    check('a state from far off and back: nothing picked', s['lastKill'] == 68, s['lastKill'])
    pg.wait_for_timeout(1500)   # the cards turning over to Forest of Doom's again

    # 6. the menu: the counts start again, so a change made meanwhile isn't a kill
    pg.evaluate('window.__playing = false'); poll()
    RAM['cur'] = K[30]
    pg.evaluate('window.__playing = true'); s = poll()
    check('after the menu: nothing picked on the first poll', s['lastKill'] == 68, s['lastKill'])

    # 7. a kill on another tab: picked, the tab kept; DROPS then shows it in view
    poll(K[29])
    for v in (0, mx):
        scroll(v)
        if not in_view(67):
            break
    pg.evaluate('__test.tap("tab:mastery")')
    s = poll(K[30])
    check('kill 67 on MASTERY: the tab kept, the card picked', s['tab'] == 'mastery' and s['dropSel'] == 67, (s['tab'], s['dropSel']))
    pg.evaluate('__test.tap("tab:drops")')
    check('DROPS opened: 67 in view', in_view(67), pg.evaluate('__test.state().scroll.drops'))

    # 8. what isn't a kill (made-up counts from k05): several kinds at once, a big jump, a boss; a small one is
    boss = pg.evaluate('(function(){for(var i=0;i<155;i++)if(POR.enemies[i]&&POR.enemies[i].boss)return i;return -1;})()')
    here = pg.evaluate('__test.state().drops')
    away_id = pg.evaluate('(function(h){for(var i=0;i<155;i++)if(POR.enemies[i]&&!POR.enemies[i].boss&&h.indexOf(i)<0)return i;return -1;})(%s)' % here)
    poll(K[5]); tap_card(other)
    fourth = next(x for x in here if x not in (67, 68, 71))
    s = poll(bump(K[5], {67: 1, 68: 1, 71: 1, fourth: 1}))
    check('four kinds at once: not a kill', s['dropSel'] == other and s['lastKill'] == 67, (s['dropSel'], s['lastKill']))
    poll(K[5]); s = poll(bump(K[5], {68: 9}))
    check('nine of one at once: not a kill', s['dropSel'] == other and s['lastKill'] == 67, (s['dropSel'], s['lastKill']))
    poll(K[5]); s = poll(bump(K[5], {boss: 1}))
    check('a boss (%d): not picked' % boss, s['dropSel'] == other and s['lastKill'] == 67, (s['dropSel'], s['lastKill']))
    poll(K[5]); s = poll(bump(K[5], {68: 2}))
    check('two of one: a kill', s['dropSel'] == 68 and s['lastKill'] == 68, (s['dropSel'], s['lastKill']))
    # an enemy this place's list doesn't have (as the Great Ghost, called up by Ghosts): a card at the end
    poll(K[5]); s = poll(bump(K[5], {away_id: 1}))
    check('an enemy not in the list (%d): picked, its card added at the end' % away_id,
          s['dropSel'] == away_id and s['drops'][-1] == away_id and s['drops'][:-1] == here, s['drops'])
    check('its card in view', in_view(away_id))
    shot('lastkill_extra')
    # another place whose own list doesn't have that enemy either
    pa, ps = pg.evaluate('(function(x){for(var a=0;a<13;a++)for(var s=0;s<4;s++){var l=POR.enemiesIn(a,s).filter(function(e){return !e.boss;});'
                         'if(l.length&&!l.some(function(e){return e.id===x;}))return [a,s];}return [-1,-1];})(%d)' % away_id)
    s = pg.evaluate('__test.place(%d, %d); __test.state()' % (pa, ps))
    own = pg.evaluate('POR.enemiesIn(%d, %d).filter(function (e) { return !e.boss; }).map(function (e) { return e.id; })' % (pa, ps))
    check('another place (%d:%d): its own list, the added card gone' % (pa, ps), s['drops'] == own and away_id not in s['drops'], s['drops'])

    # 9. HIGHLIGHT LAST KILL off: a kill is noted but nothing picked or scrolled
    pg.evaluate('window.__follow = false')
    poll(K[13]); pg.wait_for_timeout(1500)   # the cards turning back over to Forest of Doom's
    tap_card(other)
    s0 = pg.evaluate('__test.state()')
    s = poll(K[14])
    check('off: a kill picks nothing, scrolls nothing', s['dropSel'] == other and s['scroll']['drops'] == s0['scroll']['drops']
          and s['lastKill'] == 68, (s['dropSel'], s['scroll']['drops'], s['lastKill']))
    pg.evaluate('window.__follow = true')

    # 10. HELD DROPS IN GREEN: each drop marked as the bag and both players' gear say (read here on their own)
    def marks_ok(b):
        m = pg.evaluate('__test.marks()')
        want = [[[g, game_holds(b, g)] for g, _ in c['drops']] for c in m]
        got = [c['drops'] for c in m]
        return got == want, m
    s = poll(K[6])
    ok, m = marks_ok(K[6])
    held = sum(1 for c in m for g, h in c['drops'] if h)
    shown = sum(1 for c in m for g, h in c['drops'] if g >= 0)
    check('held drops marked as the game holds them', ok, '%d of %d drops held' % (held, shown))
    # 0.34 left this place's four skill drops white (Skelerang's Boomerang, the Frog's Summon Frog, Dogether's Stone
    # Circle, Malachi's Nightmare: 17 of 21 marked); the 1000% file owns them, so since 0.35 all 21 are. The cases
    # not held are made below (an item out of the bag, a skill not owned)
    here_skills = [g for c in m for g, h in c['drops'] if g >= SKILL0]
    check('this place\'s skill drops marked (%s)' % here_skills,
          here_skills and all(h for c in m for g, h in c['drops'] if g >= SKILL0), here_skills)
    shot('held_on')
    # a held drop taken out of the bag: unmarked; then worn by the second player: marked again
    # (gear if a held drop here is gear, so it can be worn next; else any held drop, and the wearing is skipped)
    held_ids = [g for c in m for g, h in c['drops'] if h and not worn(K[6], g)]
    gear = [g for g in held_ids if g >= 96]
    g = (gear or held_ids)[0]
    first, n, off = next(t for t in HELD if 0 <= g - t[0] < t[1])
    i = g - first
    b = bytearray(K[6]); b[ITEMS + off + (i >> 1)] &= ~(15 << ((i & 1) * 4)) & 0xFF
    s = poll(bytes(b))
    gm = lambda: [h for c in pg.evaluate('__test.marks()') for gg, h in c['drops'] if gg == g]
    check('item %d out of the bag: not marked' % g, gm() and not any(gm()), gm())
    if gear:
        base = max(f2 for _, f2 in WORN if f2 <= g)
        slot = next(sl for sl, f in WORN if f == base)
        struct.pack_into('<H', b, EQ2 + slot * 2, g - base)
        s = poll(bytes(b))
        check('item %d worn by the second player: marked' % g, gm() and all(gm()), gm())
        ok, _ = marks_ok(bytes(b))
        check('every mark still as the game holds them', ok)
    else:
        print('SKIP wearing: no held gear among the drops here')

    # 11. (0.35) drops that are skills: green once owned, Jonathan's sub-weapons and Charlotte's spells alike (0.34
    # left them all white). The page is put at the first place with each kind (__test.place polls the RAM served,
    # then moves); the 1000% save owns every one of them; then the skill taken away: white
    sk = pg.evaluate('(function(){var o=[];for(var a=0;a<13;a++)for(var s=0;s<4;s++){var l=POR.enemiesIn(a,s).filter(function(e){return !e.boss;});'
                     'var d=[];l.forEach(function(e){[e.drop1,e.drop2].forEach(function(g){if(g>=0x150)d.push(g-0x150);});});'
                     'if(d.length)o.push([a,s,d]);}return o;})()')
    SPELL0 = 0x27   # Charlotte's spells start at skill 0x27 (research/por-rom-format.md)
    sub_at = next((x for x in sk if any(s < SPELL0 for s in x[2])), None)
    spell_at = next((x for x in sk if any(s >= SPELL0 for s in x[2])), None)
    print('places with skill drops: %d; a sub-weapon at %s, a spell at %s' % (len(sk), sub_at, spell_at))
    check('skill drops found in the ROM, both kinds', sub_at is not None and spell_at is not None, (sub_at, spell_at))
    for x, kind in ((sub_at, 'sub-weapon'), (spell_at, 'spell')):
        if x is None:
            continue
        a, sct, ss = x
        s_id = next(s for s in ss if (s < SPELL0) == (kind == 'sub-weapon'))
        g = SKILL0 + s_id
        RAM['cur'] = K[6]
        pg.evaluate('__test.place(%d, %d)' % (a, sct))
        ok, m = marks_ok(K[6])
        check('%s drop %d (skill %d) at %d:%d: every mark as the game holds them' % (kind, g, s_id, a, sct), ok)
        check('%s drop %d owned in the save: marked' % (kind, g), skill(K[6], s_id) > 0 and gm() and all(gm()), gm())
        # the picture: the list scrolled to about this drop's enemy (0.64: rows 23 page px apart under the large card;
        # 0.34-0.63 cards 74 apart, once they had turned over); __test.scroll only draws, so the place stays
        pg.wait_for_timeout(1500)
        at = [c['id'] for c in m].index(next(c['id'] for c in m if any(gg == g for gg, _ in c['drops'])))
        scroll(at * 23)
        shot('held_skill_%d_owned' % g)
        b = bytearray(K[6]); b[OWNED + (s_id >> 1)] &= ~(15 << ((s_id & 1) * 4)) & 0xFF
        RAM['cur'] = bytes(b)
        pg.evaluate('__test.place(%d, %d)' % (a, sct))
        check('%s drop %d not owned: not marked' % (kind, g), gm() and not any(gm()), gm())
        ok, _ = marks_ok(bytes(b))
        check('%s drop %d not owned: every other mark unchanged' % (kind, g), ok)
        scroll(at * 23)
        shot('held_skill_%d_not_owned' % g)
    pg.evaluate('window.__mark = false')
    s = poll(K[6])
    check('HELD DROPS IN GREEN off: nothing marked', not any(h for c in pg.evaluate('__test.marks()') for _, h in c['drops']))
    shot('held_off')
    br.close()
srv.shutdown()
if errors:
    print('PAGE ERRORS:'); [print(' ', e) for e in errors]
    sys.exit(1)
print('%d failed' % len(fails) if fails else 'all passed')
sys.exit(1 if fails else 0)
