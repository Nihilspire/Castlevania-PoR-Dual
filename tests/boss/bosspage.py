#!/usr/bin/env python3
"""BOSS (0.38) on the panel page in headless Chromium: the boss page taking the panel over in a fight (0.39: no tabs,
the way to win behind its HINT plate) and its tips, with a stand-in window.Native whose boss() answers what the app's
BossWatch read (WSL python3; README.md here).

  python3 tests/boss/bosspage.py ROM BASEDUMP READINGS DUMPDIR

BASEDUMP: a RAM dump in play (the 1000% save, ~/por-work/dumps/save35480_keep.bin). READINGS: BossWatchTest --json's
lines over the fight dumps in DUMPDIR (boss.sh makes them), "name json" each. The page's own 250 ms polls are stopped:
each step is one poll (__test.poll), with the RAM the server then serves and window.__boss as Native.boss's answer.
Native.panel records each open and close and calls onPanel afterwards, as the app does.
Fails on any page error."""
import base64, http.server, json, os, struct, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', '..', 'app', 'assets', 'link')
rom = open(sys.argv[1], 'rb').read()
BASE = open(sys.argv[2], 'rb').read()
READINGS = [l.split(' ', 1) for l in open(sys.argv[3]).read().splitlines() if l.strip()]
DUMPS = sys.argv[4]
RAM = {'cur': BASE}
OWNED, SANCTUARY = 0x111A6C, 41
fails = []


def check(name, ok, info=''):
    print('%s %s%s' % ('PASS' if ok else 'FAIL', name, '  (%s)' % (info,) if info != '' else ''), flush=True)
    if not ok:
        fails.append(name)


STORY, AREA = 0x111BB0, 0x111785
WIND_NAMED, COG_IN = 1 << 30, 1 << 10   # story bits (app.js stellaSolo, 0.50)


def with_story(b, clear=0, area=None):
    """a copy of dump b with story bits clear cleared at 0x02111BB0, and the area byte set if given"""
    b = bytearray(b)
    s = struct.unpack_from('<I', b, STORY)[0] & ~clear
    struct.pack_into('<I', b, STORY, s)
    if area is not None:
        b[AREA] = area
    return bytes(b)


def with_sanctuary(b, on):
    """a copy of dump b with Charlotte's Sanctuary (skill 41: a 4-bit count, high nibble of its byte) owned or not"""
    b = bytearray(b)
    o = OWNED + (SANCTUARY >> 1)
    b[o] = (b[o] & 0x0F) | ((1 if on else 0) << 4)
    return bytes(b)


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
  localStorage.setItem('pd.tab', 'drops'); localStorage.removeItem('pd.ended'); localStorage.removeItem('pd.hall');
  window.__stopPoll = true; window.__playing = true; window.__boss = '[]'; window.__opens = true; window.__open = false;
  window.__calls = [];
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); }, ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return window.__playing; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, minScale: function(){ return window.__minScale || 0; },
    fixed: function(){ return false; }, tabSize: function(){ return window.__tabSize || 0; },
    followKills: function(){ return false; }, markHeld: function(){ return false; },
    // the app: setPanel on the UI thread, then onPanel(open) in the page
    panel: function(o){ window.__calls.push(o ? 'open' : 'close'); window.__open = o;
                        setTimeout(function(){ if (window.onPanel) onPanel(o); }, 0); },
    boss: function(){ return window.__boss; }, bossOpens: function(){ return window.__opens; },
    panelOpen: function(){ return window.__open; }
  };
})();
""" % srv.server_address[1]

errors = []
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 1100, 'height': 960})
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(MOCK)
    pg.goto('file://' + os.path.abspath(os.path.join(PAGE, 'index.html')))
    pg.wait_for_function('window.POR && POR.ok && window.__test', timeout=60000)
    pg.wait_for_timeout(500)

    def step(fight=None, ram=None, n=1):
        """n polls with Native.boss answering fight (a list, or a raw string), the RAM ram"""
        if fight is not None:
            pg.evaluate('window.__boss = %s' % json.dumps(fight if isinstance(fight, str) else json.dumps(fight)))
        if ram is not None:
            RAM['cur'] = ram
        for _ in range(n):
            pg.evaluate('__test.poll()')
        pg.wait_for_timeout(40)   # the stand-in's onPanel
        return pg.evaluate('__test.boss()')

    def tabs():
        return [n[4:] for n in pg.evaluate('__test.names()') if n.startswith('tab:')]

    def calls():
        c = pg.evaluate('window.__calls')
        pg.evaluate('window.__calls = []')
        return c

    def tap(name):
        pg.evaluate('__test.tap(%s)' % json.dumps(name))
        pg.wait_for_timeout(20)
        return pg.evaluate('__test.boss()')

    def over():
        """end a fight: Native.boss empty for 3 s of polls"""
        return step([], n=12)

    def b(i, hp, mx, n=0):
        return {'id': i, 'n': n, 'hp': hp, 'max': mx}

    TIPS = pg.evaluate('__test.bossTips()')
    def tip(k):
        return TIPS[str(k)]
    used = set()

    def names():
        return pg.evaluate('__test.names()')

    def rects():
        """the tap and drag areas by name ('boss' for the list's drag area), [x, y, w, h] in CSS pixels"""
        return {h['name'] or h['scroll']: h['r'] for h in pg.evaluate('__test.hits()') if h['name'] or h['scroll']}

    # 1. no fight: the four tabs, no page; THE END's tab after an ending
    s = step([])
    check('no fight: nothing', not s['on'] and not s['shown'] and tabs() == ['mastery', 'quests', 'drops', 'talk'],
          (s['on'], tabs()))
    pg.evaluate("localStorage.setItem('pd.ended', '1')")
    s = step([])
    check('after an ending: THE END tab', tabs() == ['mastery', 'quests', 'drops', 'talk', 'end'], tabs())

    # 2. a fight starts: the page takes the panel over (no tabs, not even THE END's), the panel opened, the hint
    # hidden behind its plate
    s = step([b(0x8A, 600, 600)])
    check('fight: the page', s['on'] and s['shown'], s)
    check('fight: the panel opened by the page', calls() == ['open'] and s['auto'])
    check('fight: no tabs', tabs() == [], tabs())
    check('fight: the HINT plate, the hint hidden', 'hint' in names() and not s['hint'], (names(), s['hint']))
    check('fight: its tip ready', s['tip'] == tip(0x8A), s['tip'][:40])
    used.add('138')
    check('fight: the help line', s['help'] == 'HP as the game counts it. The tabs come back when the fight ends.', s['help'])
    s = step([b(0x8A, 450, 600)])
    check('a hit: the new HP, nothing else asked', s['list'] == [b(0x8A, 450, 600)] and calls() == [], s['list'])
    # 3. HINT: tapped, the way to win; again, hidden; a hit keeps it as it is
    s = tap('hint')
    check('HINT tapped: shown', s['hint'], s['hint'])
    s = step([b(0x8A, 400, 600)])
    check('a hit: the hint still shown', s['hint'], s['hint'])
    s = tap('hint')
    check('HINT tapped again: hidden', not s['hint'], s['hint'])
    tap('hint')
    # 4. beaten, then gone: the last cards stay 3 s, then the tabs come back as they were and the panel shuts
    s = step([b(0x8A, 0, 600)])
    check('beaten: still shown at 0', s['shown'] and s['list'][0]['hp'] == 0, s['list'])
    s = step([], n=11)
    check('gone 11 polls: still there, its last cards', s['on'] and s['shown'] and s['last'][0]['hp'] == 0 and s['list'] == [],
          (s['on'], s['gone']))
    check('gone: the help line says so', s['help'] == 'The tabs come back in a moment.', s['help'])
    s = step([])
    check('gone 12 polls: over, the panel shut', not s['on'] and not s['shown'] and calls() == ['close'], (s['on'], s['auto']))
    check('over: the tabs back, THE END\'s too', tabs() == ['mastery', 'quests', 'drops', 'talk', 'end'], tabs())
    st = pg.evaluate('__test.state()')
    check('over: the tab you had', st['tab'] == 'drops', st['tab'])
    check('over: the hint hidden for the next fight', not s['hint'], s['hint'])

    # 5. the panel already open (by hand): not opened, not shut after
    pg.evaluate('window.__open = true')
    s = step([b(0x95, 4500, 4500)])
    check('open already: no call, not its to shut', s['shown'] and not s['auto'] and calls() == [], (s['auto'],))
    check('Werewolf tip', s['tip'] == tip(0x95)); used.add(str(0x95))
    s = over()
    check('open already: left open after', not s['on'] and calls() == [])
    pg.evaluate('window.__open = false')

    # 6. opened by the page, shut by hand mid-fight: not shut again after
    s = step([b(0x81, 3000, 3000)])
    check('opened again for a new fight', calls() == ['open'] and s['auto'])
    pg.evaluate('window.__open = false; onPanel(false)')
    s = pg.evaluate('__test.boss()')
    check('shut by hand: the player\'s now', not s['auto'], s['auto'])
    s = over()
    check('shut by hand: no call at the end', calls() == [])

    # 7. WIDE SINGLE SCREEN (bossOpens false): the page, no panel
    pg.evaluate('window.__opens = false')
    s = step([b(0x83, 3210, 3210)])
    check('drawer: the page but no opening', s['shown'] and not s['auto'] and calls() == [], s['auto'])
    over(); calls()
    pg.evaluate('window.__opens = true')

    # 8. opened by hand in a fight: the boss page
    pg.evaluate('window.__open = true')
    step([b(0x97, 4500, 4500)])
    pg.evaluate('onPanel(true)')
    pg.wait_for_timeout(20)
    s = pg.evaluate('__test.boss()')
    check('opened by hand mid-fight: the boss page', s['shown'] and tabs() == [], (s['shown'], tabs()))
    over(); calls()
    pg.evaluate('window.__open = false')

    # 9. Dracula and Death, a scene, then True Dracula: one fight; the hint hidden again for the new boss
    s = step([b(0x99, 6666, 6666), b(0x90, 4444, 4444)])
    check('Dracula and Death: their tip', s['tip'] == TIPS['dracula'], s['tip'][:40]); used.add('dracula')
    check('Dracula: opened', calls() == ['open'])
    s = tap('hint')
    s = step([], n=5)
    check('the scene: still on and shown, the hint kept', s['on'] and s['shown'] and s['gone'] == 5 and s['hint'],
          (s['on'], s['shown'], s['gone'], s['hint']))
    s = step([b(0x9A, 6666, 6666)])
    check('True Dracula: same fight, nothing asked', s['shown'] and s['gone'] == 0 and calls() == [], (s['shown'], s['gone']))
    check('True Dracula: the hint hidden again', not s['hint'], s['hint'])
    check('True Dracula: his tip', s['tip'] == tip(0x9A)); used.add(str(0x9A))
    over(); calls()

    # 9b. where the plate and the list go, the trio at the panel's sizes and TAB SIZEs: the plate inside the page
    # and under the list, its tap area 48 dp (CSS px) or more; the hint scrolled to when shown
    trio = [b(0x87, 3800, 3800), b(0x88, 3500, 3500), b(0x89, 3200, 3200)]
    for (w, h, ms) in ((768, 696, 3), (768, 1080, 3), (1100, 960, 0), (1651, 1080, 0)):
        for ts in (0, 2):
            pg.set_viewport_size({'width': w, 'height': h})
            pg.evaluate('window.__minScale = %d; window.__tabSize = %d; relayout()' % (ms, ts))
            over(); calls()
            s = step(trio)
            rc = rects()
            vp = pg.evaluate('[innerWidth, innerHeight]')
            hr, lr = rc.get('hint'), rc.get('boss')
            where = '%dx%d minscale %d tab size %d' % (w, h, ms, ts)
            ok = hr and lr and hr[0] >= 0 and hr[1] + hr[3] <= vp[1] + 0.5 and hr[1] >= lr[1] + lr[3] - 3.5 and lr[3] > 20
            check('%s: the plate under the list, in the page' % where, ok, (hr, lr, vp))
            check('%s: its tap area 48 dp tall or more' % where, hr and hr[3] >= 47.5, hr)
            m = pg.evaluate("__test.scroll('boss', 0)")
            tap('hint')
            st = pg.evaluate('__test.state()')['scroll']['boss']
            m2 = pg.evaluate("__test.scroll('boss', %d)" % st)
            # all of it fits: no scroll; else scrolled towards the hint, the list longer than with it hidden
            ok = (st == 0 and m2 == 0) or (0 < st <= m2 and m2 > m)
            check('%s: shown, scrolled to it (%d of %d)' % (where, st, m2), s['shown'] and ok, (st, m, m2))
            tap('hint')
    pg.set_viewport_size({'width': 1100, 'height': 960})
    pg.evaluate('window.__minScale = 0; window.__tabSize = 0; relayout()')
    over(); calls()

    # 10. which tip: every boss alone, the fights of several, Stella by the story (0.50) or her full HP, Death by his
    # full HP, two Creatures
    for i in range(0x81, 0x9B):
        s = step([b(i, 1000, 1000)])
        check('0x%x alone: a tip' % i, bool(s['tip']), s['tip'][:30])
        if str(i) in TIPS and s['tip'] == TIPS[str(i)]:
            used.add(str(i))
    stella, sisters = [b(0x91, 1875, 1875)], [b(0x91, 2500, 2500), b(0x92, 2500, 2500)]
    neither, cog, named = (with_story(BASE, WIND_NAMED | COG_IN), with_story(BASE, WIND_NAMED),
                           with_story(BASE, COG_IN))
    for name, fight, ram, want in (
            ('trio', [b(0x87, 3800, 3800), b(0x88, 3500, 3500), b(0x89, 3200, 3200)], BASE, 'trio'),
            ('Grant left', [b(0x88, 900, 3500)], BASE, 'trio'),
            # the user's rule (0.50): her solo fight's tip until Wind has told his name and the cog is in
            ('Stella, neither flag', stella, neither, str(0x91)),
            ('Stella, the cog in, Wind not named', stella, cog, str(0x91)),
            ('Stella, Wind named, no cog', stella, named, str(0x91)),
            ('Stella at 2500, neither flag', [b(0x91, 2500, 2500)], neither, str(0x91)),
            ('Loretta alone, neither flag (after the solo fight)', [b(0x92, 2500, 2500)], neither, str(0x91)),
            ('the sisters, neither flag', sisters, neither, str(0x91)),
            ('Stella at 1875, both flags', stella, BASE, 'sisters'),
            ('Stella at 2500, both flags', [b(0x91, 2500, 2500)], BASE, 'sisters'),
            ('the sisters, both flags', sisters, BASE, 'sisters'),
            ('Loretta alone, both flags', [b(0x92, 2500, 2500)], BASE, 'sisters'),
            # the Boss Rush (area 10): by her full HP, as 0.38-0.49 did everywhere
            ('Boss Rush: Stella at 1875', stella, with_story(neither, area=10), str(0x91)),
            ('Boss Rush: Stella at 2500', [b(0x91, 2500, 2500)], with_story(neither, area=10), 'sisters'),
            ('Boss Rush: the sisters', sisters, with_story(neither, area=10), 'sisters'),
            ('Death in his tower (3333)', [b(0x90, 3333, 3333)], BASE, str(0x90)),
            ('Death in the last fight (4444)', [b(0x90, 4444, 4444)], BASE, 'dracula')):
        s = step(fight, ram=ram)
        check('tip for %s' % name, s['tip'] == TIPS[want], s['tip'][:40])
        used.add(want)
    RAM['cur'] = BASE
    over(); calls()
    s = step([b(0x94, 4000, 4000), b(0x94, 4000, 4000, 1)])
    check('two Creatures: the note', s['tip'] == tip(0x94) and s['note'] == 'Two of them: each has its own bar.', s['note'])
    s = step([b(0x94, 4000, 4000)])
    check('one Creature: no note', s['note'] == '', s['note'])
    check('every tip reached', used == set(TIPS), sorted(set(TIPS) - used))
    over(); calls()

    # 11. the sisters: whether you own Sanctuary, from the game
    check('Sanctuary is skill 41', pg.evaluate("POR.findItem('Sanctuary') - 0x150") == SANCTUARY)
    sis = [b(0x91, 2500, 2500), b(0x92, 2500, 2500)]
    s = step(sis, ram=with_sanctuary(BASE, True))
    check('Sanctuary owned', s['note'] == 'You have Sanctuary.', s['note'])
    s = step(sis, ram=with_sanctuary(BASE, False))
    check('Sanctuary not owned', s['note'] == 'You don\'t have Sanctuary yet.', s['note'])
    RAM['cur'] = BASE
    over(); calls()

    # 12. odd answers: not playing, nonsense, an id that isn't a boss, no Native.boss (the Link)
    pg.evaluate('window.__playing = false')
    s = step([b(0x8A, 600, 600)])
    check('menu up: nothing read', not s['on'], s['on'])
    pg.evaluate('window.__playing = true')
    over(); calls()
    s = step('not json')
    check('nonsense: no fight', not s['on'])
    s = step([{'id': 0x300, 'n': 0, 'hp': 5, 'max': 5}, None])
    check('not a boss: no fight', not s['on'])
    pg.evaluate('delete Native.boss')
    s = step()
    check('no Native.boss: no fight', not s['on'] and tabs()[-1] == 'end', tabs())
    pg.evaluate('Native.boss = function(){ return window.__boss; }')

    # 13. the real reader's readings over the fight dumps (BossWatchTest --json), the page fed each dump's RAM too
    WANT = {'abaddon': 0x85, 'aguni': 0x84, 'astarte': 0x8D, 'balore': 0x81, 'behemoth1': 0x8B, 'brauner': 0x93,
            'creature': 0x94, 'creature2': 0x94, 'dagon': 0x8F, 'death': 0x90, 'doppel': 0x86, 'dracula': 'dracula',
            'dullahan': 0x8A, 'gergoth': 0x82, 'keremet': 0x8C, 'legion': 0x8E, 'medusa': 0x96, 'mummy': 0x97,
            'sisters': 'sisters', 'stella': 0x91, 'trio': 'trio', 'werewolf': 0x95, 'whip': 0x98, 'zephyr': 0x83}
    shown = empty = 0
    for name, js in READINGS:
        if name.startswith('eu_'):
            continue   # Europe: the reader's own test; the page here has the USA ROM
        over(); calls()
        want = json.loads(js)
        ram = open(os.path.join(DUMPS, name + '.bin'), 'rb').read()
        if name.startswith('stella'):
            # made from the 1000% save, where Wind has told his name and the cog is in; at her solo fight in a
            # playthrough neither has happened yet (0.50)
            ram = with_story(ram, WIND_NAMED | COG_IN)
        s = step(js, ram=ram)
        if not want:
            check('%s: no boss, no page' % name, not s['on'], s['on'])
            empty += 1
            continue
        shown += 1
        check('%s: the cards as read' % name, s['shown'] and s['list'] == want, (s['shown'], len(s['list']), len(want)))
        k = WANT.get(name.split('_')[0])
        ok = s['tip'] == TIPS.get(str(k)) or (k == 'dracula' and s['tip'] == tip(0x9A))
        check('%s: its tip' % name, ok, s['tip'][:40])
    print('real readings: %d fights shown, %d with no boss yet' % (shown, empty))
    over()
    RAM['cur'] = BASE
    br.close()
srv.shutdown()

if errors:
    print('PAGE ERRORS:')
    for e in errors:
        print(' ', e)
    sys.exit(1)
print('bosspage: %d failed' % len(fails) if fails else 'bosspage: all passed')
sys.exit(1 if fails else 0)
