#!/usr/bin/env python3
"""The Link page (app/assets/link) in headless Chromium with a mock window.Native: any range of
the ROM, served on request by a small local server (the page asks with a synchronous request,
as the app's Native.rom answers), and a RAM dump from the desktop driver.

  python3 tests/linktest.py rom.nds ram.bin outprefix [--size=1100x960] [--tabs=mastery,quests,drops,talk]
                            [--quest=24] [--card=ENEMY_ID] [--flip=AREA,SECTOR] [--eval="POR.text(0x349)"]
                            [--minscale=3] [--fixed=1]   (the app's Native.minScale and Native.fixed:
                            DOMINUS asks for 3 and has no back button; the WIDE SINGLE SCREEN drawer 3)
                            [--textcheck=1]   (every text drawn: any two that meet, or past the edge,
                            fail; on QUESTS every quest's page)
                            [--tabsize=0|1|2]   (0.26: SETTINGS > TAB SIZE, the app's Native.tabSize)
                            (0.38: --tabs=...,boss: the boss page through every fight in BOSS_FIGHTS;
                            0.39: hint hidden and shown, outprefix_boss_hint.png;
                            0.47-0.51: --tabs=...,plan: DROPS' planner view; gone in 0.52 with the view;
                            0.50: --tabs=...,enemy: every ordinary enemy's page, outprefix_enemy.png; 0.52 with a
                            target elsewhere or one of its drops tracked, outprefix_enemy_tracked.png;
                            0.64: --textcheck also checks QUESTS' four views and DROPS' three FILTERs, each at
                            its top and its end; every place: tests/textcheck/areas.sh)

Writes outprefix_<tab>.png; with --card, outprefix_card.png (DROPS with that enemy's card picked);
with --flip, outprefix_flip.png and outprefix_flipped.png (DROPS just after a move to another place;
until 0.63 the cards mid-turn).
Fails on any page error."""
import base64
import http.server
import json
import os
import sys
import threading
import urllib.parse

from playwright.sync_api import sync_playwright

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
rom_path, ram_path, out = args[0], args[1], args[2]
size = [int(v) for v in opts.get('size', '1100x960').split('x')]
tabs = [t for t in opts.get('tabs', 'mastery,quests,drops,talk').split(',') if t]
quest = int(opts.get('quest', '24'))
rom = open(rom_path, 'rb').read()
ram = open(ram_path, 'rb').read()


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        off, n = int(q['off'][0]), int(q['len'][0])
        if self.path.startswith('/rom'):
            body = base64.b64encode(rom[off:off + n]) if 0 <= off and off + n <= len(rom) else b''
        else:
            o = off - 0x02000000
            body = ram[o:o + n].hex().encode() if 0 <= o and o + n <= len(ram) else b''
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(body)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

page_dir = opts.get('page') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'assets', 'link')
mock = """
(function(){
  function get(kind, off, len) {
    var x = new XMLHttpRequest();
    x.open('GET', 'http://127.0.0.1:%d/' + kind + '?off=' + off + '&len=' + len, false);
    x.send();
    window.__reads = (window.__reads || 0) + 1;
    return x.responseText;
  }
  window.__panel = null;
  window.Native = {
    rom: function(off, len){ var s = get('rom', off, len); if (!s) window.__miss = (window.__miss || 0) + 1; return s; },
    // 0.64: window.__over {address: 'hex bytes'} laid over the dump's memory (tests/textcheck/areas.py: the place, every
    // quest accepted, nothing held)
    ram: function(a, len){ var s = get('ram', a, len), o = window.__over;
      if (o && s) Object.keys(o).forEach(function(k){ var at = +k, v = o[k];
        for (var i = 0; i < v.length / 2; i++) { var p = at + i - a; if (p >= 0 && p < len) s = s.substr(0, p * 2) + v.substr(i * 2, 2) + s.substr(p * 2 + 2); } });
      return s; },
    romReady: function(){ return true; }, playing: function(){ return true; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, panel: function(o){ window.__panel = o; },
    minScale: function(){ return %d; }, fixed: function(){ return %s; }, tabSize: function(){ return %d; },
    // 0.38: BOSS, the fight as the app's BossWatch gives it (window.__boss, a JSON string)
    boss: function(){ return window.__boss || '[]'; }, bossOpens: function(){ return true; },
    panelOpen: function(){ return !!window.__panel; },
    // 0.47: PLANNER, the target and count as the app's TargetWatch gives them (window.__nplan; none: 'null'), the
    // page's calls noted in window.__ncalls (0.52: no planPin, the app shows every target)
    plan: function(){ return window.__nplan ? JSON.stringify(window.__nplan) : 'null'; },
    planSet: function(j){ (window.__ncalls = window.__ncalls || []).push(['set', j]); var o = JSON.parse(j);
      window.__nplan = {g: o.g, kills: 0, held: 0, got: -1, heldNow: -1}; },
    planReset: function(){ (window.__ncalls = window.__ncalls || []).push(['reset']); if (window.__nplan) { window.__nplan.kills = 0; window.__nplan.got = -1; } },
    planInfo: function(n, o){ (window.__ncalls = window.__ncalls || []).push(['info', n, o]); },
    // 0.56: the other modes' run as the app's RunWatch gives it (window.__run, a JSON string)
    run: function(){ return window.__run || 'null'; }, rightStick: function(){ return true; }
  };
})();
""" % (port, int(opts.get('minscale', '0')), 'true' if opts.get('fixed') == '1' else 'false', int(opts.get('tabsize', '0')))

# 0.38: the BOSS page's fights for --tabs=...,boss: every boss alone, then the fights of several and the odd ones
# (numbers at 9999 for the widest text)
def fight(*bosses):
    return json.dumps([{'id': i, 'n': n, 'hp': hp, 'max': mx} for i, n, hp, mx in bosses])
BOSS_FIGHTS = [('0x%x' % i, fight((i, 0, 9999, 9999))) for i in range(0x81, 0x9B)] + [
    ('trio', fight((0x87, 0, 9999, 9999), (0x88, 0, 9999, 9999), (0x89, 0, 9999, 9999))),
    ('sisters', fight((0x91, 0, 2500, 2500), (0x92, 0, 9999, 9999))),
    ('stella alone', fight((0x91, 0, 1875, 1875))),
    ('dracula and death', fight((0x99, 0, 9999, 9999), (0x90, 0, 9999, 9999))),
    ('two creatures', fight((0x94, 0, 9999, 9999), (0x94, 1, 9999, 9999))),
    ('defeated', fight((0x8A, 0, 0, 600))),
]

# --textcheck (0.12): every text the page draws through ART.text, as a box in screen pixels cut to the
# canvas clip in force (tracked by wrapping the context's save/restore/rect/clip); two boxes that meet,
# or a box past the canvas, is a fault. The page redraws (relayout) with the log on.
CLIPTRACK = """
(function(){
  var C = CanvasRenderingContext2D.prototype, save = C.save, restore = C.restore, rect = C.rect, clip = C.clip, bp = C.beginPath;
  function cut(a, b) { var x = Math.max(a[0], b[0]), y = Math.max(a[1], b[1]);
    return [x, y, Math.max(0, Math.min(a[0] + a[2], b[0] + b[2]) - x), Math.max(0, Math.min(a[1] + a[3], b[1] + b[3]) - y)]; }
  C.save = function(){ (this.__st = this.__st || []).push(this.__clip || null); return save.apply(this, arguments); };
  C.restore = function(){ this.__clip = (this.__st || []).pop() || null; return restore.apply(this, arguments); };
  C.beginPath = function(){ this.__path = null; return bp.apply(this, arguments); };
  C.rect = function(x, y, w, h){ var m = this.getTransform(); this.__path = [m.a * x + m.e, m.d * y + m.f, m.a * w, m.d * h]; return rect.apply(this, arguments); };
  C.clip = function(){ if (this.__path) this.__clip = this.__clip ? cut(this.__clip, this.__path) : this.__path; return clip.apply(this, arguments); };
  window.__cut = cut;
})();
"""
TEXTCHECK = """
(function(){
  if (!window.ART || !ART.text) return {n: 0, bad: ['no ART.text']};
  var log = [], faces = [], orig = ART.text, cv = document.querySelector('canvas');
  ART.text = function(cx, s, x, y, col, sh) {
    var m = cx.getTransform(), w = ART.textW(String(s));
    if (String(s).trim() && m.b === 0 && m.c === 0) {
      var box = [m.a * x + m.e, m.d * y + m.f, m.a * w, m.d * 8];
      if (cx.__clip) box = window.__cut(box, cx.__clip);
      if (box[2] > 0 && box[3] > 0) log.push({s: String(s), b: box});
    }
    return orig.apply(this, arguments);
  };
  // 0.18: the TALK tab's portraits (canvases ART.portrait marks __face) are boxes no text may meet
  var P = CanvasRenderingContext2D.prototype, di = P.drawImage;
  P.drawImage = function(img) {
    if (img && img.__face && arguments.length === 9) {
      var m = this.getTransform(), a = arguments, box = [m.a * a[5] + m.e, m.d * a[6] + m.f, m.a * a[7], m.d * a[8]];
      if (this.__clip) box = window.__cut(box, this.__clip);
      if (box[2] > 0 && box[3] > 0) faces.push(box);
    }
    return di.apply(this, arguments);
  };
  window.relayout();
  ART.text = orig; P.drawImage = di;
  var bad = [], W = cv.width, H = cv.height, S = Math.round(cv.width / (window.innerWidth || 1)) || 1;
  log.forEach(function (t) {
    var b = t.b;
    if (b[0] < -0.5 || b[1] < -0.5 || b[0] + b[2] > W + 0.5 || b[1] + b[3] > H + 0.5) bad.push('past the edge: "' + t.s + '"');
  });
  function meet(a, c) {
    var ox = Math.min(a[0] + a[2], c[0] + c[2]) - Math.max(a[0], c[0]), oy = Math.min(a[1] + a[3], c[1] + c[3]) - Math.max(a[1], c[1]);
    return ox > 0.5 && oy > 0.5 ? [ox, oy] : null;
  }
  for (var i = 0; i < log.length; i++) for (var j = i + 1; j < log.length; j++) {
    var o = meet(log[i].b, log[j].b);
    if (o) bad.push('"' + log[i].s + '" meets "' + log[j].s + '" (' + Math.round(o[0]) + ' x ' + Math.round(o[1]) + ' px)');
  }
  faces.forEach(function (f, k) {
    log.forEach(function (t) { var o = meet(t.b, f); if (o) bad.push('"' + t.s + '" meets portrait ' + k + ' (' + Math.round(o[0]) + ' x ' + Math.round(o[1]) + ' px)'); });
  });
  return {n: log.length, faces: faces.length, bad: bad};
})()
"""

errors = []
faults = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': size[0], 'height': size[1]})
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    pg.add_init_script(CLIPTRACK)
    pg.add_init_script(mock)
    pg.goto('file://' + os.path.abspath(os.path.join(page_dir, 'index.html')))
    pg.wait_for_timeout(3000)
    if 'eval' in opts:
        print('eval:', pg.evaluate(opts['eval']))
    for t in tabs:
        if t == 'boss':
            # 0.38: the boss page, each fight in BOSS_FIGHTS as one poll, at the top and scrolled to its end; 0.39: it
            # takes the panel over (no tabs), with the hint hidden behind its plate and then shown
            pg.evaluate("localStorage.setItem('pd.tab', 'drops')")
            pg.reload()
            pg.wait_for_timeout(1500)
            pg.evaluate("window.__stopPoll = true")
            for k, (name, js) in enumerate(BOSS_FIGHTS):
                pg.evaluate("window.__boss = %s; __test.poll()" % json.dumps(js))
                st = pg.evaluate("__test.boss()")
                if st['hint']:
                    pg.evaluate("__test.tap('hint')")
                nm = pg.evaluate("__test.names()")
                tabs_up = [n for n in nm if n.startswith('tab:')]
                if not st['shown'] or not st['tip'] or 'hint' not in nm or tabs_up:
                    faults.append('boss %s: page %s, tip %r, names %s' % (name, st['shown'], st['tip'][:30], nm))
                    print('   boss %s: page %s, tip %r, names %s' % (name, st['shown'], st['tip'][:30], nm))
                if k == 0:
                    pg.screenshot(path='%s_boss.png' % out)
                if name == 'trio':
                    pg.screenshot(path='%s_boss_trio.png' % out)
                for hint in (False, True):
                    if hint:
                        pg.evaluate("__test.tap('hint')")
                        if not pg.evaluate("__test.boss()")['hint']:
                            faults.append('boss %s: HINT tapped, not shown' % name)
                        if k == 0:
                            pg.screenshot(path='%s_boss_hint.png' % out)
                    if 'textcheck' in opts:
                        for end in (0, 9999):
                            pg.evaluate("__test.scroll('boss', %d)" % end)
                            r = pg.evaluate(TEXTCHECK)
                            for f in r['bad']:
                                where = ('hint, ' if hint else '') + ('scrolled' if end else 'top')
                                print('   boss %s (%s): %s' % (name, where, f))
                                faults.append('boss %s: %s' % (name, f))
                pg.evaluate("__test.tap('hint')")
            if 'textcheck' in opts:
                print('text boss: %d fights' % len(BOSS_FIGHTS))
            continue
        if t in ('run', 'foes', 'map'):
            # 0.56: the other modes' pages (a dump of one of them: ~/por-work/alt; Boss Rush has RUN alone). RUN with no run
            # kept, then the widest times there are (part-way, over, a new best); ENEMIES in every area; each at its top and end
            pg.evaluate("localStorage.setItem('pd.altTab', '%s')" % t)
            pg.reload()
            pg.wait_for_timeout(3500)
            pg.evaluate("window.__stopPoll = true")
            s = pg.evaluate("__test.run()")
            if s['page'] != t:
                print('%s: not a page of this dump (%s)' % (t, s['page']))
                continue
            big = {str(k): 21595000 + k for k in range(26)}   # 99:58:36
            def rn(done, best, ref):
                return json.dumps({'mode': s['alt'], 'time': 21599999, 's': {k: v for k, v in big.items() if int(k) % 3}, 'done': done, 'best': best, 'ref': ref, 'course': -1, 'room': -1})
            old = {'t': 21599000, 's': {str(k): 1000 + k if k % 2 else 21599000 for k in range(26)}}
            sts = [('none', 'null'), ('part', rn(-1, old, old)), ('over', rn(21599999, old, old)), ('best', rn(21599999, {'t': 21599999, 's': {}}, old))] if t == 'run' else \
                  [('area %d' % a, a) for a in range(12)] if t == 'foes' else [('map', None)]
            n = 0
            for k, (name, v) in enumerate(sts):
                if t == 'run':
                    pg.evaluate("v => { window.__run = v; __test.poll(); }", v)
                elif t == 'foes':
                    pg.evaluate("a => { __test.place(a, 0); __test.place(a, 0); }", v)
                if k <= 1:
                    pg.screenshot(path='%s_%s%s.png' % (out, t, '_' + name if k else ''))
                if 'textcheck' in opts:
                    for end in (0, 99999):
                        pg.evaluate("e => __test.scroll('%s', e)" % t, end)
                        r = pg.evaluate(TEXTCHECK)
                        n += r['n']
                        for f in r['bad']:
                            print('   %s %s (%s): %s' % (t, name, 'scrolled' if end else 'top', f))
                            faults.append('%s %s: %s' % (t, name, f))
            if 'textcheck' in opts:
                print('text %s: %d states, %d pieces' % (t, len(sts), n))
            continue
        if t == 'plan':
            # 0.47-0.51: PLANNER's view of a drop; 0.52 took the view out (the enemy page has TRACK, RESET, STOP)
            print('plan: no planner view since 0.52 (the enemy page: --tabs=...,enemy)')
            continue
        if t == 'enemy':
            # 0.50: DROPS' enemy page (a card tapped) for every ordinary enemy in the game, at the top and scrolled to
            # its end. 0.52: even ids with the longest-named drop of all tracked elsewhere (TRACK on each bar, the help
            # naming it), odd ids with one of their own drops tracked (its count on its bar: TRACKING: KILLED 99999 or
            # GOT ONE AFTER 99999 KILLS; RESET and STOP beside BACK), drop 1 and drop 2 in turn
            pg.evaluate("localStorage.setItem('pd.tab', 'drops')")
            pg.reload()
            pg.wait_for_timeout(3500)
            pg.evaluate("window.__stopPoll = true")
            ids = pg.evaluate("POR.enemies.filter(function (e) { return e && !e.boss; }).map(function (e) { return e.id; })")
            longest = pg.evaluate("""(function(){ var best = -1; POR.enemies.forEach(function (e) { if (e && !e.boss)
              [e.drop1, e.drop2].forEach(function (g) { if (g >= 0 && POR.itemName(g) && (best < 0 || POR.itemName(g).length > POR.itemName(best).length)) best = g; }); });
              return best; })()""")
            shots = 0
            alt = pg.evaluate("__test.run().alt")   # 0.56: the other modes' page: no drops, nothing to track
            if alt == 4:
                print('enemy: not a page of this dump (Boss Rush)')
                continue
            for eid in ids:
                ds = pg.evaluate("[POR.enemies[%d].drop1, POR.enemies[%d].drop2].map(function (g) { return g >= 0 && POR.itemName(g) ? g : -1; })" % (eid, eid))
                own = [g for g in ds if g >= 0] if not alt else []
                nd = len(own)
                mine = eid % 2 and own
                if mine:
                    tg = own[(eid // 2) % len(own)]
                    got = (eid // 4) % 2 == 1
                    st = {'kills': 99999, 'held': -1 if got else 0, 'got': 99999 if got else -1, 'g': tg, 'heldNow': -1}
                else:
                    tg = longest if longest not in own else -1
                    st = {'kills': 0, 'held': 0, 'got': -1, 'g': tg, 'heldNow': -1}
                pg.evaluate("window.__nplan = %s; __test.poll(); __test.enemyOpen(%d)" % (json.dumps(st), eid))
                s = pg.evaluate("__test.state()")
                nm = pg.evaluate("__test.names()")
                ctl = {'plan:reset', 'plan:stop'} & set(nm)
                if (s['enemyView'] != eid or 'enemy:back' not in nm or len([x for x in nm if x.startswith('drop:')]) > nd
                        or (ctl == {'plan:reset', 'plan:stop'}) != bool(mine) or (ctl and not mine)):
                    faults.append('enemy %d: page %s, names %s' % (eid, s['enemyView'], nm))
                    print('   enemy %d: page %s, names %s' % (eid, s['enemyView'], nm))
                if shots < 1 and nd == 2 and not mine:
                    pg.screenshot(path='%s_enemy.png' % out)
                    shots += 1
                if shots == 1 and nd == 2 and mine:
                    pg.screenshot(path='%s_enemy_tracked.png' % out)
                    shots += 1
                if 'textcheck' in opts:
                    for end in (0, 99999):
                        pg.evaluate("__test.scroll('enemy', %d)" % end)
                        r = pg.evaluate(TEXTCHECK)
                        for f in r['bad']:
                            print('   enemy %d%s (%s): %s' % (eid, ' tracked' if mine else '', 'scrolled' if end else 'top', f))
                            faults.append('enemy %d: %s' % (eid, f))
            pg.evaluate("__test.enemyOpen(-1)")
            if 'textcheck' in opts:
                print('text enemy: %d enemies' % len(ids))
            continue
        pg.evaluate("localStorage.setItem('pd.tab', '%s')" % t)
        pg.reload()
        pg.wait_for_timeout(3500 if t == 'drops' else 1500)
        if t == 'quests' and pg.evaluate("!!window.__test"):
            pg.evaluate("__test.quest(%d)" % quest)
            pg.wait_for_timeout(300)
        pg.screenshot(path='%s_%s.png' % (out, t))
        if 'textcheck' in opts:
            r = pg.evaluate(TEXTCHECK)
            print('text %s: %d pieces, %d portraits, %d faults' % (t, r['n'], r.get('faces', 0), len(r['bad'])))
            for f in r['bad']:
                print('  ', f)
            faults += ['%s: %s' % (t, f) for f in r['bad']]
            if t == 'quests' and pg.evaluate("!!window.__test"):
                for k in range(37):          # every quest's detail
                    pg.evaluate("__test.quest(%d)" % k)
                    for end in (0, 99999):   # 0.64: its page scrolls, BACK under it
                        pg.evaluate("__test.scroll('detail', %d)" % end)
                        r = pg.evaluate(TEXTCHECK)
                        for f in r['bad']:
                            if f not in faults:
                                print('   quest %d: %s' % (k, f)); faults.append('quest %d: %s' % (k, f))
                # 0.64: each view's list (HERE, ACTIVE, READY, ALL), at its top and its end
                for v in ('here', 'active', 'ready', 'list'):
                    pg.evaluate("__test.qview('%s')" % v)
                    pg.screenshot(path='%s_quests_%s.png' % (out, v))
                    for end in (0, 99999):
                        pg.evaluate("__test.scroll('%s', %d)" % ('quests' if v == 'list' else 'q.' + v, end))
                        r = pg.evaluate(TEXTCHECK)
                        for f in r['bad']:
                            print('   quests %s (%s): %s' % (v, 'scrolled' if end else 'top', f)); faults.append('quests %s: %s' % (v, f))
                print('text quests: 37 pages, 4 views')
            if t == 'drops' and pg.evaluate("!!window.__test"):
                # 0.64: each FILTER (all, quest only, missing), the list at its top and its end
                for fl in (0, 1, 2):
                    pg.evaluate("__test.filter(%d)" % fl)
                    for end in (0, 99999):
                        pg.evaluate("__test.scroll('drops', %d)" % end)
                        r = pg.evaluate(TEXTCHECK)
                        for f in r['bad']:
                            print('   drops filter %d (%s): %s' % (fl, 'scrolled' if end else 'top', f)); faults.append('drops filter %d: %s' % (fl, f))
                pg.evaluate("__test.filter(0); __test.scroll('drops', 0)")
        if t == 'drops' and 'card' in opts and pg.evaluate("!!window.__test"):
            pg.evaluate("__test.card(%d)" % int(opts['card']))
            pg.wait_for_timeout(100)
            pg.screenshot(path='%s_card.png' % out)
        if t == 'drops' and 'flip' in opts and pg.evaluate("!!window.__test"):
            a, s = (int(v) for v in opts['flip'].split(','))
            # the page polls RAM every 250 ms: stop that, then move "there" and catch the cards turning
            pg.evaluate("window.__stopPoll = true; __test.place(%d, %d)" % (a, s))
            pg.wait_for_timeout(230)
            pg.screenshot(path='%s_flip.png' % out)
            pg.wait_for_timeout(1500)
            pg.screenshot(path='%s_flipped.png' % out)
    miss = pg.evaluate('window.__miss||0')
    reads = pg.evaluate('window.__reads||0')
    b.close()
srv.shutdown()
print('rom reads:', reads, 'misses:', miss)
if errors:
    print('PAGE ERRORS:')
    for e in errors:
        print(' ', e)
    sys.exit(1)
if faults:
    print('TEXT FAULTS: %d' % len(faults))
    sys.exit(2)
print('ok', ', '.join('%s_%s.png' % (out, t) for t in tabs if t != 'plan'))
