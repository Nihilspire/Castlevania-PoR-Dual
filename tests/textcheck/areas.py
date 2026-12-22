#!/usr/bin/env python3
"""The panel's text in every place of the game (0.64, Order of Ecclesia Dual 0.26's check; the dumps' own places have
few enemies): in each place DROPS with each enemy as its large card (each enemy once, where it first lives), at the
top and scrolled to the end, every other one with one of its drops tracked (its count on the TRACK plate);
QUEST ONLY and MISSING; QUESTS' HERE view at the top and the end. Every quest accepted and nothing held or worn, so the
pink Q marks are at their widest. No two texts may meet or pass the edge (linktest.py's TEXTCHECK), and no NaN,
Infinity, undefined or null. Writes each view's picture hash, so two copies of the page can be compared (PAGE=).

  python3 tests/textcheck/areas.py W H MINSCALE FIXED TABSIZE PAGE_DIR HASHES.json    (all of them: areas.sh)"""
import hashlib, json, os, sys
w, h, ms, fixed, ts = [int(v) for v in sys.argv[1:6]]; page, outf = sys.argv[6:8]
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'linktest.py')
W = os.environ.get('POR_WORK', os.path.expanduser('~/por-work')) + '/'
sys.argv = ['linktest.py', os.environ.get('ROM', W + 'rom.nds'), os.environ.get('RAM', W + 'dumps/save35480_keep.bin'), '/tmp/x',
            '--size=%dx%d' % (w, h), '--minscale=%d' % ms, '--fixed=%d' % fixed, '--tabsize=%d' % ts, '--page=' + page]
__file__ = T
exec(open(T, encoding='utf-8-sig').read().split('errors = []\nfaults = []')[0])
errors, faults, hashes, n = [], [], {}, 0
SHOTS, shots = os.environ.get('SHOTS'), [0]   # SHOTS=dir: pictures (game art) of the first few cards with a pink Q
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': w, 'height': h})
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(CLIPTRACK); pg.add_init_script(mock)
    pg.goto('file://' + os.path.abspath(os.path.join(page, 'index.html')))
    pg.wait_for_function('window.__test && window.POR && POR.placed', timeout=60000); pg.evaluate('window.__stopPoll = true')
    places = pg.evaluate("""(function(){ var seen = {}, out = [];
      window.hx = function (v, n) { var s = ''; for (var i = 0; i < n; i++) s += ('0' + ((v >>> (8 * i)) & 255).toString(16)).slice(-2); return s; };
      Object.keys(POR.rooms).forEach(function (ptr) { var rm = POR.rooms[ptr], k = rm.area + ':' + rm.sector;
        if (rm.area === 10 || seen[k]) return; seen[k] = 1;
        var es = POR.enemiesIn(rm.area, rm.sector).filter(function (e) { return !e.boss; }).map(function (e) { return e.id; });
        out.push([+ptr, rm.area, rm.sector, es.filter(function (id) { var u = !seen['e' + id]; seen['e' + id] = 1; return u; })]); });
      return out; })()""")
    # every quest accepted (0x02111EAC, 37 bytes), nothing held (the item counts 0x02111BF8, 0xC0 bytes) or worn (both
    # players' gear), no skills owned
    base = ("window.__over = {[0x02111EAC]: '03'.repeat(37), [0x02111BF8]: '00'.repeat(0xC0), [0x0211217C]: '00'.repeat(14), "
            "[0x021121E8]: '00'.repeat(14), [0x02111A6C]: '00'.repeat(54)};")
    def look(label):
        global n
        r = pg.evaluate(TEXTCHECK); n += 1
        for f in r['bad']: faults.append('%s: %s' % (label, f))
        t = pg.evaluate("""(function(){ var o = ART.text, t = []; ART.text = function (c, s) { t.push(String(s)); return o.apply(this, arguments); };
          relayout(); ART.text = o; return [t.filter(function (s) { return /NaN|Infinity|undefined|null/.test(s); }), document.querySelector('canvas').toDataURL()]; })()""")
        for s in t[0]: faults.append('%s: odd text %r' % (label, s))
        hashes[label] = hashlib.sha1(t[1].encode()).hexdigest()
    for ptr, area, sector, ids in places:
        where = '%d:%d' % (area, sector)
        pg.evaluate(base + "window.__over[0x02111768] = hx(%d, 4); window.__over[0x02111785] = hx(%d, 1); window.__nplan = null;"
                    "__test.enemyOpen(-1); __test.filter(0); __test.poll()" % (ptr, area))
        for k, e in enumerate(ids):
            ds = pg.evaluate("[POR.enemies[%d].drop1, POR.enemies[%d].drop2].filter(function (g) { return g >= 0 && POR.itemName(g); })" % (e, e))
            st = {'g': ds[0], 'kills': 99999, 'held': 0, 'got': -1, 'heldNow': -1} if k % 2 and ds else None
            pg.evaluate("window.__nplan = %s; __test.card(%d)" % (json.dumps(st), e))
            for at in (0, 99999):
                pg.evaluate("__test.scroll('drops', %d)" % at); look('%s drops %d%s at %d' % (where, e, ' tracked' if st else '', at))
            if SHOTS and shots[0] < 4 and pg.evaluate("__test.scroll('drops', 0); __test.state().help").startswith('Q:'):
                os.makedirs(SHOTS, exist_ok=True); shots[0] += 1
                pg.screenshot(path='%s/%dx%d_t%d_%s_%d.png' % (SHOTS, w, h, ts, where.replace(':', '_'), e))
        pg.evaluate("window.__nplan = null; __test.poll()")
        for fl in (1, 2):
            pg.evaluate("__test.filter(%d)" % fl)
            for at in (0, 99999):
                pg.evaluate("__test.scroll('drops', %d)" % at); look('%s filter %d at %d' % (where, fl, at))
        pg.evaluate("__test.filter(0); __test.qview('here')")
        for at in (0, 99999):
            pg.evaluate("__test.scroll('q.here', %d)" % at); look('%s quests here at %d' % (where, at))
    b.close()
srv.shutdown()
json.dump(hashes, open(outf, 'w'))
print('%dx%d m%d f%d t%d: %d places, %d views, %d faults, errors %s' % (w, h, ms, fixed, ts, len(places), n, len(faults), errors[:2]))
for f in sorted(set(faults))[:8]: print('   ', f)
sys.exit(1 if faults or errors else 0)
