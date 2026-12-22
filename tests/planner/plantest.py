#!/usr/bin/env python3
"""PLANNER (0.47) on the panel page, in headless Chromium, fed tests/lastkill's RAM dumps of real kills (WSL python3;
README.md here). The user: "Let's add the planner tab from Dawn of Sorrow and OoE to this game", then "let it start
by tapping on a drop listed in the DROP tab instead of its own tab".

  python3 tests/planner/plantest.py ROM LASTKILL_DUMPS [--java=CLASSDIR] [PICDIR]

Two pages, each with real pointer taps on the DROPS cards (0.50: a card opens its enemy page) and the drops there
(0.52, the user: "Let's make the TRACK auto pin to game screen. Remove the lowest menu and add the buttons needed for
tracking and reset to the large card of the monster inside": no planner view; TRACK on a drop's bar, RESET and STOP
beside BACK on the enemy page, the app showing every target over the game):
  A. the Link's (no Native.plan: the page counts by its own polls), its count after every poll checked against the
     app's own counter (TargetWatch, run by TargetWatchTest --seq from CLASSDIR) over the same dumps: real kills,
     loads (a rewind, another file, the title), a copy got and spent; TRACK, the odds, the gold edge, TRACK on another
     enemy's drop while counting, a second tap on the tracked drop, RESET, STOP, BACK, the DROPS tab, another tab and
     back, a reload, a boss fight taking the panel;
  B. the Dual's (Native.plan, planSet, planReset, planInfo stood in for): what the page hands the app, the app's
     count shown, the odds sent again when LCK changes, nothing counted by the page, no PIN asked of it.
The page's 250 ms polls are stopped; each step is one poll (__test.poll) with the RAM the server then serves.
PICDIR (optional): pictures (game art: keep them in Renders)."""
import base64, http.server, json, math, os, struct, subprocess, sys, tempfile, threading, urllib.parse
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', '..', 'app', 'assets', 'link', 'index.html')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
rom = open(args[0], 'rb').read()
D = args[1]
PICS = args[2] if len(args) > 2 else None
if PICS:
    os.makedirs(PICS, exist_ok=True)
K = {i: open(os.path.join(D, 'k%02d.bin' % i), 'rb').read() for i in range(31)}
FOREST = open(os.path.join(D, 'forest.bin'), 'rb').read()
TITLE = bytearray(0x400000); TITLE[0x0F6284] = 5; TITLE = bytes(TITLE)   # the title: the game state 5, no file
RAM = {'cur': K[5]}
KILLS, ITEMS, EQ1, EQ2, OWNED, LCK1, LCK2 = 0x111D76, 0x111BF8, 0x11217C, 0x1121E8, 0x111A6C, 0x111FE0, 0x112030
HELD = [(0, 96, 0x00), (96, 73, 0x34), (169, 58, 0x5C), (227, 38, 0x7C), (265, 29, 0x90), (294, 42, 0xA0)]
WORN = [(0, 96), (2, 169), (3, 227), (4, 265), (5, 294), (6, 294)]
SKILL0 = 0x150
fails = []
TMP = tempfile.mkdtemp(prefix='plantest')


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


def with_bag(b, g, n):
    """a copy of dump b holding n of item g in the bag (a skill: owned with n > 0)"""
    b = bytearray(b)
    if g >= SKILL0:
        s = g - SKILL0
        o = OWNED + (s >> 1)
        b[o] = (b[o] & ~(15 << ((s & 1) * 4)) & 0xFF) | (min(n, 1) << ((s & 1) * 4))
        return bytes(b)
    for first, cnt, off in HELD:
        i = g - first
        if 0 <= i < cnt:
            o = ITEMS + off + (i >> 1)
            b[o] = (b[o] & ~(15 << ((i & 1) * 4)) & 0xFF) | (n << ((i & 1) * 4))
    return bytes(b)


def bag(b, g):
    if g >= SKILL0:
        return held_count(b, g)
    for first, n, off in HELD:
        i = g - first
        if 0 <= i < n:
            return (b[ITEMS + off + (i >> 1)] >> ((i & 1) * 4)) & 15
    return 0


def held_count(b, g):
    """the test's own count of g held: the bag and what both players wear; a skill 1 once owned"""
    if g >= SKILL0:
        s = g - SKILL0
        return 1 if (b[OWNED + (s >> 1)] >> ((s & 1) * 4)) & 15 else 0
    n = bag(b, g)
    if g >= 96:
        for base in (EQ1, EQ2):
            eq = struct.unpack_from('<7H', b, base)
            n += sum(1 for s, first in WORN if eq[s] and first + eq[s] == g)
    return n


def java_seq(g, ids, dumps):
    """TargetWatch's count after each dump (TargetWatchTest --seq): [[kills, held, got, heldNow], ...]"""
    if 'java' not in opts:
        return None
    files = []
    for k, b in enumerate(dumps):
        if b is TITLE:
            files.append('-')
            continue
        f = os.path.join(TMP, 'd%03d.bin' % k)
        open(f, 'wb').write(b)
        files.append(f)
    out = subprocess.run(['java', '-cp', opts['java'], 'com.jack.pordual.TargetWatchTest', '--seq', str(g),
                          ','.join(str(i) for i in ids)] + files, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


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
  if (!localStorage.getItem('pd.tab')) localStorage.setItem('pd.tab', 'drops');
  window.__stopPoll = true; window.__mark = true; window.__ncalls = [];
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); }, ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return true; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, panel: function(){}, minScale: function(){ return 0; },
    fixed: function(){ return false; }, tabSize: function(){ return 0; },
    followKills: function(){ return false; }, markHeld: function(){ return window.__mark; },
    boss: function(){ return window.__boss || '[]'; }, bossOpens: function(){ return true; }, panelOpen: function(){ return true; }
  };
  if (%s) {   // the Dual: the app counts (TargetWatch); here window.__nplan, the page's calls in window.__ncalls
    Native.plan = function(){ return window.__nplan ? JSON.stringify(window.__nplan) : 'null'; };
    Native.planSet = function(j){ window.__ncalls.push(['set', j]); var o = JSON.parse(j);
      window.__nplan = {g: o.g, kills: 0, held: 0, got: -1, heldNow: -1}; };
    Native.planReset = function(){ window.__ncalls.push(['reset']); if (window.__nplan) { window.__nplan.kills = 0; window.__nplan.got = -1; } };
    Native.planInfo = function(n, o){ window.__ncalls.push(['info', n, o]); };
  }
})();
"""

errors = []


def page(br, native):
    ctx = br.new_context(viewport={'width': 420, 'height': 400})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(MOCK % (srv.server_address[1], 'true' if native else 'false'))
    pg.goto('file://' + os.path.abspath(PAGE))
    pg.wait_for_function('window.POR && POR.placed', timeout=60000)
    return ctx, pg


def run(pg, native):
    def poll(ram=None):
        if ram is not None:
            RAM['cur'] = ram
        pg.evaluate('__test.poll()')
        return pg.evaluate('__test.plan()')

    def hits():
        return pg.evaluate('__test.hits()')

    def hit(name):
        h = [x for x in hits() if x['name'] == name]
        return h[0]['r'] if h else None

    def click(name):
        r = hit(name)
        if not r:
            return False
        pg.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2)
        return True

    def card_hit(eid):
        """card eid's tap area on the cards (the whole card since 0.50)"""
        h = [x for x in hits() if x['card'] == eid and not x['name']]
        return h[0]['r'] if h else None

    def k():
        """CSS px per page px"""
        return pg.evaluate("document.querySelector('canvas').getBoundingClientRect().width / __test.state().W")

    def open_card(eid):
        """0.50: a real tap on card eid opens its enemy page (from the cards: the DROPS tab first if elsewhere), the
        list scrolled to it first if need be (one column here: card i's top at 74 i)"""
        st = pg.evaluate('__test.state()')
        if st['enemyView'] == eid:
            return
        if st['enemyView'] >= 0:
            click('tab:drops')
        for v in (None, st['drops'].index(eid) * 74):
            if v is not None:
                pg.evaluate('__test.scroll("drops", %d)' % v)
            r = card_hit(eid)
            if r and r[3] > 10:
                pg.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2)
                if pg.evaluate('__test.state()')['enemyView'] != eid:
                    raise SystemExit('card %d tapped: no enemy page' % eid)
                return
        raise SystemExit('card %d never in view' % eid)

    def tap_drop(eid, di):
        """a real tap on enemy eid's drop di (0, 1) on its page (0.52: TRACK), opened by a tap on its card"""
        open_card(eid)
        r = hit('drop:%d:%d' % (eid, di))
        if not r or r[3] < 10:
            raise SystemExit('drop:%d:%d not on the enemy page' % (eid, di))
        pg.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2)

    def pixel(x, y):
        return pg.evaluate("""(function(x, y){ var cv = document.querySelector('canvas'), bb = cv.getBoundingClientRect();
          var d = cv.getContext('2d').getImageData(Math.floor((x - bb.left) * cv.width / bb.width), Math.floor((y - bb.top) * cv.height / bb.height), 1, 1).data;
          return [d[0], d[1], d[2]]; })(%f, %f)""" % (x, y))

    def edge(eid, di):
        """0.64: the canvas pixel on the top edge of the TRACK plate of eid's drop di on DROPS' large card (eid picked;
        the tracked drop's plate and bar get a gold edge): the plate's top row 1 page px under its area's top, 3 px in
        from the area's left. The list at its top. 0.47-0.63: the top edge of the drop's bar on eid's own card"""
        pg.evaluate('__test.scroll("drops", 0)')
        gi = en[str(eid)][1 + di]
        r, q = hit('quick:%d' % gi), k()
        if gi < 0 or not r:
            return None
        return pixel(r[0] + (3 + 25) * q, r[1] + 1.5 * q)

    def page_edge(eid, di):
        """the same on the enemy page: the bar's top row, 2 page px below its tap area's top (half the 4 px gap)"""
        r, q = hit('drop:%d:%d' % (eid, di)), k()
        if not r:
            return None
        return pixel(r[0] + r[2] / 2, r[1] + 2.5 * q)

    def is_gold(p):
        return bool(p) and p[0] > 150 and p[0] > p[2] + 60

    def shot(name):
        if PICS:
            pg.screenshot(path=os.path.join(PICS, ('dual_' if native else 'link_') + name + '.png'))

    def names():
        return pg.evaluate('__test.names()')

    who = 'Dual' if native else 'Link'
    poll(K[5]); poll()
    cards = pg.evaluate('__test.state().drops')
    en = pg.evaluate('(function(){var o={};[67,68,71].forEach(function(i){var e=POR.enemies[i];o[i]=[e.name,e.drop1,e.drop2,e.chance1,e.chance2];});return o;})()')
    print('%s: the cards here %s; 71 %s, 68 %s, 67 %s' % (who, cards, en['71'], en['68'], en['67']))
    g, eid = en['71'][1], 71
    if g < 0:
        g = en['71'][2]
    di = 0 if en['71'][1] == g else 1
    lck = lambda b: max(struct.unpack_from('<H', b, LCK1)[0], struct.unpack_from('<H', b, LCK2)[0])

    # 1. TRACK on a drop with no target: the target at once, the enemy page staying, RESET and STOP beside BACK
    tap_drop(eid, di)
    v = pg.evaluate('__test.plan()')
    gname = pg.evaluate('POR.itemName(%d)' % g)
    check('%s: TRACK on drop %d (%s) of card 71: the target, 0 kills, held as the game holds it (%d), the page kept'
          % (who, g, gname, held_count(K[5], g)),
          v['g'] == g and v['kills'] == 0 and v['got'] == -1 and v['held'] == held_count(K[5], g)
          and v['tab'] == 'drops' and v['dropSel'] == 71 and v['enemyView'] == 71, (v['g'], v['kills'], v['held'], v['dropSel'], v['enemyView']))
    # the odds: every ordinary enemy that drops it, the chance at LCK, the kills to expect, best first (the pin's line)
    want = pg.evaluate('POR.enemies.filter(function(e){return e && !e.boss && (e.drop1===%d || e.drop2===%d);}).map(function(e){'
                       'var c=Math.max(e.drop1===%d?e.chance1:0, e.drop2===%d?e.chance2:0); return [e.id, c ? Math.min(100, POR.dropPct(c, %d)) : 0];})'
                       % (g, g, g, g, lck(K[5])))
    got = [(o['id'], o['pct'], o['avg'], o['nine']) for o in v['odds']]
    ok = sorted(i for i, _ in want) == sorted(i for i, _, _, _ in got) and 71 in [i for i, _, _, _ in got]
    for i, p, avg, nine in got:
        wp = dict(want)[i]
        ok = ok and abs(p - wp) < 1e-9
        if 0 < p < 100:
            q = 1 - p / 100
            ok = ok and avg == max(1, round(100 / p)) and q ** nine <= 0.1 + 1e-12 and (nine == 1 or q ** (nine - 1) > 0.1)
    ok = ok and all(got[k][1] >= got[k + 1][1] for k in range(len(got) - 1))
    check('%s: the odds, every enemy dropping it at LCK %d, best first; avg 100/p, 9 in 10 by n with (1-p)^n <= 0.1' % (who, lck(K[5])), ok, got)
    check('%s: BACK, RESET, STOP on the page; no planner, no PIN' % who,
          all(n in names() for n in ('enemy:back', 'plan:reset', 'plan:stop'))
          and not [n for n in names() if n in ('plan:back', 'plan:pin', 'plan:track')], names())
    check('%s: the help says it\'s counted%s' % (who, ' and shown over the game' if native else ' (no pin on the Link)'),
          'Counting kills' in v['help'] and (('over the game' in v['help']) == native), v['help'])
    shot('enemy_target')
    if native:
        c = pg.evaluate('window.__ncalls')
        sets = [json.loads(x[1]) for x in c if x[0] == 'set']
        best = v['odds'][0]
        line = 'EVERY KILL' if best['pct'] >= 100 else '%.2f%%  AVG %d' % (best['pct'], best['avg'])
        check('Dual: the app handed the target: g, name, the best odds, its enemies',
              len(sets) == 1 and sets[0]['g'] == g and sets[0]['name'] == gname and sets[0]['odds'] == line
              and sorted(sets[0]['enemies']) == sorted(o['id'] for o in v['odds']), (sets, line))
        check('Dual: nothing asked of the app but the target (no PIN call)', all(x[0] in ('set', 'info') for x in c), c)

    # 2. the target's drop edged in gold on the page, the other not; TRACK again on it: nothing changes; enemy BACK:
    # the cards, the same edge on the card's bar
    other_di = 1 - di
    has_other = en['71'][1 + other_di] >= 0 and en['71'][1 + other_di] != g
    p_on, p_off = page_edge(eid, di), page_edge(eid, other_di) if has_other else None
    check('%s: the enemy page: the target\'s drop edged in gold (%s), the other\'s not (%s)' % (who, p_on, p_off),
          is_gold(p_on) and not is_gold(p_off))
    if native:
        pg.evaluate('window.__ncalls = []; window.__nplan.kills = 3'); poll()
    else:
        pg.evaluate('__test.poll()')
    k_before = pg.evaluate('__test.plan()')['kills']
    tap_drop(eid, di)
    v = pg.evaluate('__test.plan()')
    check('%s: the tracked drop tapped again: the count kept (%d)' % (who, k_before),
          v['g'] == g and v['kills'] == k_before and (not native or not [x for x in pg.evaluate('window.__ncalls') if x[0] == 'set']),
          (v['g'], v['kills']))
    st = pg.evaluate('__test.state()') if click('enemy:back') else {}
    check('%s: the enemy page\'s BACK: the cards, the card still picked' % who,
          st.get('enemyView') == -1 and st.get('dropSel') == eid, (st.get('enemyView'), st.get('dropSel')))
    check('%s: the cards have no drop tap areas (0.50: they open the page)' % who, not [n for n in names() if n.startswith('drop:')])
    e_on = edge(eid, di)
    o_on = edge(eid, other_di) if has_other else None
    shot('cards_target')
    if native:
        pg.evaluate('window.__nplan.kills = 0'); poll()

    # 3. the count (the Link's own; the Dual's is the app's)
    ids = [o['id'] for o in v['odds']]
    if not native:
        steps = [('k05', K[5])] + [('k%02d' % i, K[i]) for i in range(6, 31)]
        steps += [('rewind to k10', K[10]), ('k11', K[11]), ('the new game\'s forest', FOREST), ('k20', K[20]),
                  ('the title', TITLE), ('k21', K[21]), ('k21 +1 of 71', bump(K[21], {71: 1})),
                  ('a copy got', with_bag(bump(K[21], {71: 2}), g, bag(K[21], g) + 1)),
                  ('one more kill', with_bag(bump(K[21], {71: 3}), g, bag(K[21], g) + 1)),
                  ('the copy spent', bump(K[21], {71: 3})),
                  ('9 at once (a load)', bump(K[21], {71: 3, 68: 9})),
                  ('a spell through a crowd: 8, 4 its', bump(K[21], {71: 7, 68: 13}))]
        page_seq = []
        for name, b in steps:
            s = poll(b)
            page_seq.append([s['kills'], s['held'], s['got']])
        jv = java_seq(g, ids, [b for _, b in steps])
        print('   the page\'s count: %s' % ' '.join('%s:%d/%d/%d' % (n, *s) for (n, _), s in zip(steps, page_seq)))
        if jv is None:
            print('SKIP the count against TargetWatch (no --java)')
        else:
            bad = [(n, p, j[:3]) for (n, _), p, j in zip(steps, page_seq, jv) if p != j[:3]]
            check('Link: its own count after each of %d polls as the app\'s TargetWatch counts the same dumps' % len(steps), not bad, bad[:4])
        real = sum(1 for i in ids if i in (67, 68, 71))
        check('Link: the real kills counted (71 between k05 and k06%s)' % (', 68, 67' if real > 1 else ''), page_seq[25][0] >= 1, page_seq[25])
        got_step = [n for n, _ in steps].index('a copy got')
        check('Link: a copy got with a kill: GOT ONE AFTER the count with it', page_seq[got_step][2] == page_seq[got_step][0] > 0,
              page_seq[got_step])
        check('Link: spent again: the count goes on', page_seq[got_step + 2][2] == -1 and page_seq[got_step + 2][0] == page_seq[got_step + 1][0],
              page_seq[got_step + 2])
    else:
        before = pg.evaluate('JSON.stringify(window.__nplan)')
        s = poll(bump(K[5], {71: 1}))
        check('Dual: the page counts nothing itself (the app does)', s['kills'] == 0 and pg.evaluate('JSON.stringify(window.__nplan)') == before, s['kills'])
        pg.evaluate('window.__nplan.kills = 7; window.__nplan.held = %d' % held_count(K[5], g))
        s = poll()
        check('Dual: the app\'s count shown (7)', s['kills'] == 7, s['kills'])
        # LCK up 40: the odds handed again (the pin's line), once
        b = bytearray(K[5])
        for a in (LCK1, LCK2):
            struct.pack_into('<H', b, a, struct.unpack_from('<H', b, a)[0] + 40)
        n0 = len(pg.evaluate('window.__ncalls'))
        poll(bytes(b)); poll()
        info = [x for x in pg.evaluate('window.__ncalls')[n0:] if x[0] == 'info']
        check('Dual: LCK up 40: the new odds handed to the app once', len(info) == 1 and info[0][1] == gname, info)
        RAM['cur'] = K[5]

    # 4. TRACK on another enemy's drop while counting: before the tap its page has TRACK and no RESET or STOP, the help
    # naming what's counted; the tap makes it the target from 0 at once
    pre = pg.evaluate('__test.plan()')
    e2, g2 = None, -1
    for cid in cards:
        d = pg.evaluate('[POR.enemies[%d].drop1, POR.enemies[%d].drop2]' % (cid, cid))
        if g in d:
            continue
        for k, gg in enumerate(d):
            if gg >= 0 and gg != g:
                e2, di2, g2 = cid, k, gg
                break
        if e2 is not None:
            break
    open_card(e2)
    v = pg.evaluate('__test.plan()')
    check('%s: card %d\'s page while %d is counted: TRACK, no RESET or STOP, the help naming %s'
          % (who, e2, g, gname), v['g'] == g and v['kills'] == pre['kills'] and 'drop:%d:%d' % (e2, di2) in names()
          and 'plan:reset' not in names() and 'plan:stop' not in names() and gname in v['help'], (v['g'], names(), v['help']))
    shot('other_page')
    if native:
        pg.evaluate('window.__ncalls = []')
    if not native:   # a kill counted first, so the switch visibly starts again from 0
        poll(K[5]); poll(bump(K[5], {ids[0]: 1}))
    tap_drop(e2, di2)
    v = poll()
    check('%s: TRACK on drop %d of card %d: the new target from 0, RESET and STOP there' % (who, g2, e2),
          v['g'] == g2 and v['kills'] == 0 and 'plan:reset' in names() and 'plan:stop' in names(), (v['g'], v['kills'], names()))
    if native:
        sets = [json.loads(x[1]) for x in pg.evaluate('window.__ncalls') if x[0] == 'set']
        check('Dual: TRACK handed the app the new target', len(sets) == 1 and sets[0]['g'] == g2, sets)

    # 5. RESET after kills; STOP
    if native:
        pg.evaluate('window.__nplan.kills = 5'); poll()
        pg.evaluate('window.__ncalls = []')
        click('plan:reset'); v = poll()
        check('Dual: RESET asked of the app, 0 shown', ['reset'] in pg.evaluate('window.__ncalls') and v['kills'] == 0, v['kills'])
        shot('reset')
    else:
        ids2 = [o['id'] for o in v['odds']]
        poll(K[5]); poll(bump(K[5], {ids2[0]: 2}))
        k2 = pg.evaluate('__test.plan()')['kills']
        click('plan:reset'); v = pg.evaluate('__test.plan()')
        check('Link: RESET after %d kills: 0, the start what\'s held now' % k2, k2 == 2 and v['kills'] == 0 and v['held'] == held_count(RAM['cur'], g2), (k2, v['kills']))
    click('plan:stop'); v = pg.evaluate('__test.plan()')
    check('%s: STOP: no target, the page kept, RESET and STOP gone, TRACK back' % who,
          v['g'] == -1 and v['enemyView'] == e2 and 'plan:reset' not in names() and 'plan:stop' not in names()
          and 'drop:%d:%d' % (e2, di2) in names(), (v['g'], names()))
    if native:
        sets = [json.loads(x[1]) for x in pg.evaluate('window.__ncalls') if x[0] == 'set']
        check('Dual: STOP handed the app no target', sets and sets[-1]['g'] == -1, sets[-1:])
    tap_drop(e2, di2)
    check('%s: TRACK again after STOP: the target' % who, pg.evaluate('__test.plan()')['g'] == g2)

    # 6. the tabs: DROPS from the enemy page, the cards; another tab and back, the enemy page kept
    click('tab:drops')
    st = pg.evaluate('__test.state()')
    check('%s: DROPS tapped on the enemy page: the cards' % who, st['enemyView'] == -1, st['enemyView'])
    open_card(e2)
    click('tab:mastery'); click('tab:drops')
    check('%s: MASTERY, then DROPS: the enemy page kept' % who, pg.evaluate('__test.state()')['enemyView'] == e2)

    # 7. a boss fight takes the panel over and gives it back
    pg.evaluate("window.__boss = %s" % json.dumps(json.dumps([{'id': 0x81, 'n': 0, 'hp': 500, 'max': 1000}])))
    poll()
    b = pg.evaluate('__test.boss()')
    check('%s: a fight: the boss page, the enemy page hidden' % who, b['shown'] and 'enemy:back' not in names() and 'plan:reset' not in names(),
          (b['shown'], names()[:6]))
    pg.evaluate("window.__boss = '[]'")
    for _ in range(60):
        poll()
        if not pg.evaluate('__test.boss()')['shown']:
            break
    check('%s: the fight over: the enemy page back, RESET there' % who,
          'enemy:back' in names() and 'plan:reset' in names() and pg.evaluate('__test.state()')['enemyView'] == e2, names()[:6])

    # 8. kept across a reload (the Link's preferences; the app keeps its own)
    k0 = pg.evaluate('__test.plan()')
    # Headless Chromium drops a file:// page's whole localStorage over about 1 reload in 5 when the page touches it as it
    # loads (a 10-line page does it too, 0.54): put back and reloaded then; storage the page itself lost would stay lost.
    kept = pg.evaluate('JSON.stringify(Object.entries(localStorage))')
    for _ in range(8):
        pg.reload()
        if pg.evaluate("localStorage.getItem('pd.target')") is not None:
            break
        pg.evaluate('j => JSON.parse(j).forEach(e => localStorage.setItem(e[0], e[1]))', kept)
    pg.wait_for_function('window.POR && POR.placed', timeout=60000)
    v = poll(K[5])
    check('%s: reloaded: the target kept' % who, v['g'] == k0['g'] == g2 and v['kills'] == k0['kills'], (k0['g'], v['g']))
    return e_on, o_on


with sync_playwright() as p:
    br = p.chromium.launch()
    for native in (False, True):
        ctx, pg = page(br, native)
        e_on, o_on = run(pg, native)
        if not native:
            # the gold edge on the cards: on the target's bar, not on the card's other drop
            gold = e_on and e_on[0] > 150 and e_on[0] > e_on[2] + 60
            check('Link: the large card: the target\'s TRACK plate edged in gold (%s), the other drop\'s not (%s)' % (e_on, o_on),
                  gold and (o_on is None or not (o_on[0] > 150 and o_on[0] > o_on[2] + 60)))
        ctx.close()
    br.close()
srv.shutdown()
if errors:
    print('PAGE ERRORS:'); [print(' ', e) for e in errors]
    sys.exit(1)
print('%d failed' % len(fails) if fails else 'all passed')
sys.exit(1 if fails else 0)
