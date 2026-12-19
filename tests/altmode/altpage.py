#!/usr/bin/env python3
"""The other modes' pages (0.56) in headless Chromium, from the real ROM and the modes' RAM dumps: RUN, ENEMIES, MAP, the boss
page's clock and hints, THE END's numbers, with the app's run made up (Native.run). python3 altpage.py ROM DUMPS [PICS]
DUMPS: jon, richter, sisters, axe, rush .bin (README.md). PICS: a folder for pictures (game art: local only). ENDS=dir: mkend.py's
real endings (~/por-work/altmode/end)."""
import base64, json, os, struct, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); LINK = os.path.join(HERE, '..', '..', 'app', 'assets', 'link')
ROM = open(sys.argv[1], 'rb').read(); DIR = sys.argv[2]; PICS = sys.argv[3] if len(sys.argv) > 3 else None
RAM = {k: bytearray(open(os.path.join(DIR, k + '.bin'), 'rb').read()) for k in ('jon', 'richter', 'sisters', 'axe', 'rush')}
cur = {'ram': RAM['jon']}
n = bad = 0
def ok(c, what):
    global n, bad
    n += 1
    if not c: bad += 1; print('FAIL', what)
def put(name, addr, data):
    r = bytearray(RAM[name]); r[addr - 0x02000000:addr - 0x02000000 + len(data)] = data; return r
BITS = 0x021119DC
def b64(x): return base64.b64encode(bytes(x)).decode()
MOCK = """
(function(){
  window.__run = 'null'; window.__boss = '[]'; window.__pad = true; window.__dev = false;
  window.Native = { rom: function(o, l){ return window.__b('rom', o, l); }, ram: function(a, l){ return window.__b('ram', a, l); } };
  var x = window.Native;
  function get(kind, o, l) { var q = new XMLHttpRequest(); q.open('GET', 'http://por.test/' + kind + '?o=' + o + '&l=' + l, false); q.send(); return q.responseText; }
  x.rom = function(o, l){ return get('rom', o, l); }; x.ram = function(a, l){ return get('ram', a, l); };
  x.romReady = x.playing = x.dual = function(){ return true; }; x.version = function(){ return 'test'; };
  x.panel = function(o){ window.__panel = o; }; x.panelOpen = function(){ return true; };
  x.minScale = function(){ return window.__ms || 0; }; x.fixed = function(){ return !!window.__fixed; }; x.tabSize = function(){ return 0; };
  x.boss = function(){ return window.__boss; }; x.bossOpens = function(){ return true; };
  x.devUsed = function(){ return window.__dev; };
  x.saveCards = function(j){ window.__cards = j; }; x.signedCards = function(){ return window.__cards || '[]'; };
  if (!window.__link) { x.run = function(){ return window.__run; }; x.rightStick = function(){ return window.__pad; }; }
})();
"""
from urllib.parse import urlparse, parse_qs
def serve(route):
    u = urlparse(route.request.url); q = parse_qs(u.query); o, l = int(q['o'][0]), int(q['l'][0])
    d = b64(ROM[o:o + l]) if u.path == '/rom' else bytes(cur['ram'][o - 0x02000000:o - 0x02000000 + l]).hex()
    route.fulfill(status=200, body=d, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/plain'})
errors = []
def page(b, size=(768, 1080), init=''):
    pg = b.new_page(viewport={'width': size[0], 'height': size[1]})
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.route('http://por.test/**', serve)
    pg.add_init_script(init + MOCK)
    pg.goto('file://' + os.path.abspath(os.path.join(LINK, 'index.html')))
    pg.wait_for_function('window.POR && POR.placed', timeout=60000)
    pg.wait_for_timeout(1200)
    return pg
def st(pg): return pg.evaluate('__test.run()')
def step(pg, ram=None, run=None, boss=None, wait=900):
    if ram is not None: cur['ram'] = ram
    if run is not None: pg.evaluate('r => { window.__run = r; }', json.dumps(run) if run != 'null' else 'null')
    if boss is not None: pg.evaluate('r => { window.__boss = r; }', json.dumps(boss))
    pg.wait_for_timeout(wait)
    return st(pg)
def pic(pg, name):
    if PICS: os.makedirs(PICS, exist_ok=True); pg.screenshot(path=os.path.join(PICS, name + '.png'))
def texts(pg):
    """Every text the page draws, in one redraw."""
    return pg.evaluate("""() => { var log = [], o = ART.text; ART.text = function(cx, s) { if (String(s).trim()) log.push(String(s)); return o.apply(this, arguments); };
        window.relayout(); ART.text = o; return log; }""")
def hits(pg): return pg.evaluate('__test.hits()')
def tabs(pg): return [h['name'][4:] for h in hits(pg) if h['name'].startswith('tab:')]
def tap(pg, k):
    h = [h for h in hits(pg) if h['name'] == 'tab:' + k]
    ok(len(h) == 1, 'the tab ' + k)
    if h: click(pg, h[0])
def click(pg, h):
    x, y, w, v = h['r']; pg.mouse.click(x + w / 2, y + min(v / 2, 40)); pg.wait_for_timeout(250)

T = lambda h, m, s: ((h * 60 + m) * 60 + s) * 60
with sync_playwright() as p:
    b = p.chromium.launch()
    # ---- the main game first: its tabs, and nothing of the others'
    cur['ram'] = RAM['jon']; pg = page(b)
    s = st(pg); ok(s['alt'] == 0 and s['d'] is None, 'the main game: no run')
    ok(tabs(pg)[:4] == ['mastery', 'quests', 'drops', 'talk'], 'the main game\'s tabs: %s' % tabs(pg))
    # ---- Richter: a file with every boss down, then one part-way with a best to beat
    s = step(pg, RAM['richter'])
    ok(s['alt'] == 1 and s['page'] == 'run' and tabs(pg)[:3] == ['run', 'foes', 'map'], 'Richter: RUN %s %s' % (s['page'], tabs(pg)))
    ok(len(s['rows']) >= 17 and sum(1 for r in s['rows'] if not r.get('nest')) == 17, 'Richter\'s bosses %d' % len(s['rows']))
    names = [r['name'] for r in s['rows']]
    ok("Whip's Memory" not in names and any('Brauner' == x for x in names), 'who is in the list: %s' % names)
    t = texts(pg)
    ok('RICHTER & MARIA  HARD' in t and 'NO BEST YET' in t, 'title and best: %s' % t[:12]); pic(pg, 'richter-run')
    part = put('richter', BITS, struct.pack('<II', 1 << 1 | 1 << 2 | 1 << 4 | 1 << 3, T(0, 41, 7)))
    best = {'t': T(2, 10, 0), 's': {'1': T(0, 5, 0), '2': T(0, 12, 0), '4': T(0, 20, 0), '3': T(0, 30, 0), '7': T(0, 45, 0), '17': T(2, 5, 0), '18': T(2, 10, 0)}}
    d = {'mode': 1, 'time': T(0, 41, 7), 's': {'1': T(0, 4, 48), '2': T(0, 13, 5), '3': T(0, 31, 0)}, 'done': -1, 'best': best, 'ref': best, 'course': -1, 'room': -1}
    s = step(pg, part, d); t = texts(pg); R = {r['k']: r for r in s['rows']}
    ok([r['k'] for r in s['rows']][:4] == [4, 1, 2, 3], 'beaten first, by time, the untimed before them: %s' % [r['k'] for r in s['rows']][:5])
    ok(R[4]['down'] and R[4]['t'] == -1 and 'BEATEN' in t, 'beaten with no time')
    ok('0:41:07' in t and '2:10:00' in t, 'the clock and the best')
    ok('-0:12' in t and '+1:05' in t and '+1:00' in t, 'ahead and behind: %s' % [x for x in t if x[:1] in '+-'])
    ok([r['k'] for r in s['rows']][4] == 7, 'next: the best run\'s next boss'); pic(pg, 'richter-run-part')
    ok('4/17' in t, 'the count: %s' % [x for x in t if '/' in x])
    for who, name in (('richter', 'Doppelganger'), ('sisters', 'Stella & Loretta')):   # the Nest's Doppelganger: bit 25, the pair themselves in the Sisters'
        s = step(pg, put(who, BITS, struct.pack('<II', 1 << 25 | 1 << 19, T(1, 0, 0)))); nest = [r['name'] for r in s['rows'] if r.get('nest')]
        ok(nest == ['Balore', name], '%s: the Nest\'s beaten: %s' % (who, nest))
    over = dict(d, done=T(2, 1, 2), time=T(2, 1, 2), ref=best, best={'t': T(2, 1, 2), 's': {}})
    s = step(pg, RAM['richter'], over); t = texts(pg)
    ok('2:01:02' in t and 'A new best.' in s['help'] and 'Against 2:10:00 before.' in s['help'], 'over: ' + s['help']); pic(pg, 'richter-run-over')
    s = step(pg, run=dict(d, mode=2)); ok(s['d'] is None, 'another mode\'s run isn\'t shown')
    # ENEMIES and an enemy's page
    tap(pg, 'foes'); s = step(pg, wait=400); t = texts(pg)
    ok(s['page'] == 'foes' and any('kinds' in x for x in t) or 'NO ENEMIES HERE' in t, 'ENEMIES: %s' % t[:6])
    ok(not any(x.startswith('KILLED') or x == 'SP' or x == 'DROPS' for x in t), 'no kills, SP or drops on the cards')
    pic(pg, 'richter-enemies')
    cards = [h for h in hits(pg) if h['card'] >= 0]; ok(len(cards) > 0, 'cards to tap: %d' % len(cards))
    pg.evaluate('id => __test.enemyOpen(id)', 0x25 if not cards else cards[0]['card']); pg.wait_for_timeout(400); t = texts(pg)
    ok(not any(x in ('KILLED', 'SP', 'TRACK', 'RESET', 'STOP') or x.startswith('KILLED') for x in t), 'the enemy page without drops: %s' % t)
    ok('BACK' in t, 'its BACK'); pic(pg, 'richter-enemy')
    tap(pg, 'map'); s = step(pg, wait=400); t = texts(pg)
    ok('MAP RATE' in t and any('%' in x for x in t), 'MAP'); ok('You are in' in s['help'], 'MAP help: ' + s['help']); pic(pg, 'richter-map')
    # the page kept for the mode; the main game's own tab untouched
    s = step(pg, RAM['jon'], 'null'); ok(pg.evaluate('__test.state().tab') == 'mastery' and s['page'] == 'mastery', 'back in the main game: its own tab: %s %s' % (pg.evaluate('JSON.stringify(__test.state())'), s['page']))
    s = step(pg, RAM['sisters']); ok(s['page'] == 'map', 'the other modes\' tab kept')
    tap(pg, 'run'); s = step(pg, wait=400); t = texts(pg)
    ok('STELLA & LORETTA  HARD' in t or 'STELLA & LORETTA' in t, 'the Sisters'); ok(sum(1 for r in s['rows'] if not r.get('nest')) == 14, 'their bosses: %d' % len(s['rows']))
    ok('right stick' in s['help'], 'the stick\'s line: ' + s['help']); pic(pg, 'sisters-run')
    pg.evaluate('() => { window.__pad = false; }'); s = step(pg, wait=700); ok('right stick' not in s['help'], 'no pad, no line'); pg.evaluate('() => { window.__pad = true; }')
    pg.evaluate('() => { window.__dev = true; }'); s = step(pg, wait=700); ok('DEV' in s['help'], 'the DEV line'); pg.evaluate('() => { window.__dev = false; }')
    s = step(pg, RAM['axe']); ok('OLD AXE ARMOR  HARD' in texts(pg) or 'OLD AXE ARMOR' in texts(pg), 'Old Axe Armor'); pic(pg, 'axe-run')
    # ---- the boss page: the clock, each party's own hint
    tips = {}
    for who in ('jon', 'richter', 'sisters', 'axe'):
        for name, bs in (('astarte', [{'id': 0x8D, 'n': 0, 'hp': 900, 'max': 1500}]), ('doppel', [{'id': 0x86, 'n': 0, 'hp': 900, 'max': 3360}]),
                         ('pair', [{'id': 0x91, 'n': 0, 'hp': 900, 'max': 2500}, {'id': 0x92, 'n': 0, 'hp': 900, 'max': 2500}]), ('stella', [{'id': 0x91, 'n': 0, 'hp': 900, 'max': 1875}])):
            s = step(pg, RAM[who], 'null', bs, wait=800)
            tips[who, name] = pg.evaluate('JSON.stringify(__test.boss())')
            if who != 'jon' and name == 'pair': t = texts(pg); ok(any(len(x) in (7, 8) and x.count(':') == 2 for x in t), who + '\'s clock on the boss page'); pic(pg, who + '-boss')
    for who, name, want, no in (('jon', 'astarte', 'Jonathan', 'Richter'), ('richter', 'astarte', 'attacks Maria', 'Charlotte'), ('sisters', 'astarte', "don't charm you", 'Jonathan'), ('axe', 'astarte', "don't charm you", 'Jonathan'),
                                ('richter', 'doppel', 'as Maria', 'hero'), ('axe', 'doppel', 'Old Axe Armor', 'hero'), ('richter', 'pair', 'tall crystal', 'Sanctuary'), ('sisters', 'pair', 'tall crystal', 'Sanctuary'),
                                ('axe', 'pair', 'tall crystal', 'Sanctuary'), ('richter', 'stella', 'She dashes', 'Sanctuary'), ('axe', 'stella', 'She dashes', 'Loretta fires')):
        v = tips[who, name]; ok(want in v and no not in v, '%s against %s: %s' % (who, name, v[:300]))
    step(pg, RAM['jon'], 'null', [], wait=5000)
    # ---- Boss Rush: RUN alone, each course's fights, who plays it
    s = step(pg, RAM['rush'], 'null', []); t = texts(pg)
    ok(s['alt'] == 4 and s['page'] == 'run' and [x for x in tabs(pg) if x in ('run', 'foes', 'map', 'drops')] == ['run'], 'Boss Rush: %s %s' % (s['page'], tabs(pg)))
    ok(len(s['rows']) in (6, 8, 10), 'its fights: %s' % [r['name'] for r in s['rows']]); pic(pg, 'rush-run')
    rb = {'t': 9000, 's': {'0': 300, '1': 1500, '2': 2900, '3': 4000}}
    s = step(pg, RAM['rush'], {'mode': 4, 'time': 3000, 's': {'0': 240, '1': 1600, '2': 2500}, 'done': -1, 'best': rb, 'ref': rb, 'course': 0, 'room': 3}); t = texts(pg)
    ok('+1.6' in t and '-6.6' in t and '00:41:66' in t, 'its splits in hundredths: %s' % t); ok('02:30:00' in t, 'its best'); pic(pg, 'rush-run-part')
    party = put('rush', 0x02111F52, b'\x02'); s = step(pg, party, 'null'); ok(any(x.startswith('BOSS RUSH COURSE') and 'RICHTER' in x for x in texts(pg)), 'Boss Rush as Richter')
    party = put('rush', 0x02111F52, b'\x01'); s = step(pg, party); ok('right stick' in s['help'], 'Boss Rush as the Sisters: the stick\'s line'); pg.close()
    # ---- the real endings: THE END's card opens in the epilogue with the mode's own numbers, and is up through the credits
    ENDS = os.environ.get('ENDS') or os.path.expanduser('~/por-work/altmode/end')
    for who, mode, title, every in (('richter', 1, 'RICHTER & MARIA', 17), ('sisters', 2, 'STELLA & LORETTA', 14), ('axe', 3, 'OLD AXE ARMOR', 17)):
        D = os.path.join(ENDS, who)
        if not os.path.isdir(D): print('no dumps in', D); continue
        ram = [open(os.path.join(D, f), 'rb').read() for f in sorted(os.listdir(D))]
        at = [(r[0xF6284], r[0x111785], struct.unpack_from('<II', r, 0x1119DC)) for r in ram]
        fall = next(t[1] for s, a, t in at if t[0] >> 18 & 1)
        cur['ram'] = bytearray(ram[0]); pg = page(b)
        bt = {'t': fall - 3600, 's': {}}
        R = {'mode': mode, 'time': fall, 's': {'17': fall - 900, '18': fall}, 'done': fall, 'best': bt, 'ref': bt, 'course': -1, 'room': -1}
        first = None
        for k, r in enumerate(ram):
            st_, area, t = at[k]
            s = step(pg, bytearray(r), R if t[1] >= fall and st_ == 2 else {'mode': mode, 'time': t[1], 's': {}, 'done': -1, 'best': bt, 'ref': bt, 'course': -1, 'room': -1} if st_ == 2 else 'null', wait=330)
            e = pg.evaluate('__test.end()')
            if e['open'] and first is None:
                first = k; ok(st_ == 2 and r[0x111A32] == 12 and t[0] >> 18 & 1, '%s: the card opens as the epilogue starts (dump %d)' % (who, k)); t_ = texts(pg)
                ok(not any('BAD' in x for x in t_), '%s: not the bad ending: %s' % (who, t_))
                ok(title in t_ or any(title in x for x in t_), '%s: who, on the card: %s' % (who, t_[:8]))
                ok(all(x in t_ for x in ('TIME', 'BEST', 'BOSSES', 'MAP', 'LEVEL', 'EXP')) and not any(x in t_ for x in ('QUESTS', 'MASTERED', 'ENEMIES', 'KILLS', 'GOLD')), '%s: the tiles: %s' % (who, t_))
                pic(pg, who + '-end')
            if e['open'] and st_ == 12: cred = e
        ok(first is not None, who + ': the card opened')
        if first is not None:
            c = pg.evaluate('__test.end()')
            ok(cred['open'], who + ': up in the credits'); c = cred['snap']
            ok(c.get('bossesAll') == every and c.get('bosses') == every, '%s: bosses %s of %s' % (who, c.get('bosses'), c.get('bossesAll')))
            ok(c.get('time') == fall, '%s: the run\'s own end: %s, not %s' % (who, c.get('time'), fall)); ok(c.get('best') == bt['t'], '%s: the best %s' % (who, c.get('best')))
        pg.close()
    # ---- without the app's timer (the Link): the list ticked off, no times, no errors
    cur['ram'] = part; pg = page(b, init='window.__link = true;')
    s = st(pg); t = texts(pg); ok(s['page'] == 'run' and s['d'] is None and 'BEATEN' in t and '0:41:07' in t and 'NO BEST YET' not in t, 'the Link\'s RUN: %s' % t[:14]); pic(pg, 'link-run'); pg.close()
    # ---- every panel's size: the clock, the tabs and the first bosses in view (the texts themselves: linktest --textcheck)
    for size, init in (((960, 1080), ''), ((768, 1080), ''), ((512, 640), 'window.__ms = 2;'), ((384, 448), 'window.__ms = 2; window.__fixed = true;'), ((768, 432), 'window.__ms = 3; window.__fixed = true;')):
        cur['ram'] = part; pg = page(b, size, init); s = step(pg, part, d); t = texts(pg)
        ok('0:41:07' in t and '4/17' in t, 'RUN at %s' % (size,)); pic(pg, 'run-%dx%d' % size)
        for k in ('foes', 'map'): tap(pg, k); pg.wait_for_timeout(300); pic(pg, '%s-%dx%d' % ((k,) + size))
        pg.close()
    b.close()
for e in errors: print('page error', e)
print('altpage: %d of %d checks pass, %d page errors' % (n - bad, n, len(errors)))
sys.exit(1 if bad or errors else 0)
