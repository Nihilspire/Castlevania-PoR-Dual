#!/usr/bin/env python3
"""panel.py K [WORK]: films clip K's Link panel: the real page (app/assets/link) in headless Chromium,
frame by frame on Playwright's stepped clock (1000/30 ms a film frame), its window.Native answering
from the game's own RAM of that moment (game.py's d%04d.bin) and the ROM. The page polls RAM every
250 ms as on the device, so what it shows follows the game: the shop view opening itself, the DROPS
cards turning over on a new area.

Views (device pixels, one page pixel = 3, as on the Duo):
  low     the lower display's panel, 1100 x 960 (86% of 1280)
  dom     DOMINUS's column, 768 x 696, Native.minScale 3, fixed (no back button)
  drawer  WIDE SINGLE SCREEN's drawer, 768 x 1080, minScale 3
Writes WORK/K/panel/<view>_%04d.png (each view's page every frame it is on screen) and events.json:
the panel's open/shut changes (the clip's tab and L2, and the page's own Native.panel calls: the shop
view opening itself, the back button) and the fingers on it."""
import base64
import datetime
import http.server
import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.parse

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

k = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel')
c = clips.by_key(k)
raw, out = os.path.join(W, k, 'raw'), os.path.join(W, k, 'panel')
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    os.remove(os.path.join(out, f))
P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rom = open(os.path.expanduser('~/por-work/eu/eu.nds' if c.get('rom') == 'eu' else '~/por-work/rom.nds'), 'rb').read()
TABSIZE = dict(c.get('tabsize', []))   # film frame: SETTINGS > TAB SIZE picked then (0.26, Native.tabSize)
# 0.39's boss GIF: the reader's JSON a film frame (bossfilm.py), which Native.boss() gives under HP BAR AND HINTS
BOSS = json.load(open(os.path.join(W, k, 'boss.json'))) if c.get('boss') else None
RUN = json.load(open(os.path.join(W, k, 'run.json'))) if c.get('kept') else None   # 0.59's: RunWatch's answers (runfilm.py)
RAM_LO = 0x020F0000
rams = {}
missed = set()
cur = {'f': 0}


def ram_for(f):
    if f is None:          # no game yet (the launcher)
        return b''
    f -= f % 4
    while f > 0 and not os.path.exists(os.path.join(raw, 'd%04d.bin' % f)):
        f -= 4
    if f not in rams:
        rams[f] = open(os.path.join(raw, 'd%04d.bin' % f), 'rb').read()
    return rams[f]


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        off, n = int(q['off'][0]), int(q['len'][0])
        if self.path.startswith('/rom'):
            body = base64.b64encode(rom[off:off + n]) if 0 <= off and off + n <= len(rom) else b''
        else:
            ram, o = ram_for(cur['f']), off - RAM_LO
            body = ram[o:o + n].hex().encode() if 0 <= o and o + n <= len(ram) else b''
            if ram and not body:   # a read past game.py's slice: widen RAM_HI there (TALK's 0x02122BE6 was one)
                missed.add(off)
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(body)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

# konkr: WIDE SINGLE SCREEN's drawer on a one-display 960 x 640 handheld (0.40: panelScale() 2, the drawer 512 px)
VIEWS = {'low': (1100, 960, 0, False), 'dom': (768, 540, 3, True), 'drawer': (768, 1080, 3, False),
         'konkr': (512, 640, 2, False)}
modes = [m for _, m in c['layout']]
need = sorted({clips.view_of(m) for m in modes} | ({'low'} if c.get('device') != 'konkr' else set()))


def mock(minscale, fixed):
    # the release app's bridge (MainActivity.LinkBridge): no DEV mark (devUsed false) though the take had GOD
    # and PHASE on; TALK's random pick seeded so a take is repeatable
    seed = c.get('seed')
    rnd = ('(function(){ var s = %d; Math.random = function(){ s = (s * 1103515245 + 12345) %% 2147483648; '
           'return s / 2147483648; }; })();' % seed) if seed is not None else ''
    # BOSS (0.38, 0.39; MainActivity.LinkBridge): boss() the reader's JSON under HP BAR AND HINTS, else "[]"; the panel
    # opens itself where it isn't a drawer over the game; panel(o) is setPanel, which answers with the page's onPanel
    boss = """
  window.__help = %d; window.__boss = '[]'; window.__open = %s;
  Native.boss = function(){ return window.__help === 0 ? window.__boss : '[]'; };
  Native.bossOpens = function(){ return %s; };
  Native.panelOpen = function(){ return window.__open; };
  Native.panel = function(o){ window.__calls.push(!!o); window.__open = !!o;
    setTimeout(function(){ window.onPanel && onPanel(!!o); }, 0); };
""" % (clips.bosshelp_at(c, 0), 'true' if c['open'] else 'false',
       'false' if 'single' in [m for _, m in c['layout']] else 'true') if c.get('boss') else ''
    # 0.59's GIFs: the RUN page (run), a pad with a right stick (rightStick), THE END's card as the app has it since 0.54
    # (saveCards and the rest) and its pad over the whole display (panelFull); only for the clips that ask, so the
    # earlier sets' pages are as they were filmed
    if RUN:
        boss += "  window.__run = %s; Native.run = function(){ return window.__run; };\n" % json.dumps(json.dumps(RUN[0]))
    if c.get('aim'):
        boss += "  Native.rightStick = function(){ return true; };\n"
    if c.get('plan'):   # 0.64's: the app counts TRACK's target (plan_state, below) and keeps THE END's cards (no tab for them)
        boss += ("""  window.__nplan = null; window.__plans = [];
  Native.plan = function(){ return window.__nplan ? JSON.stringify(window.__nplan) : 'null'; };
  Native.planSet = function(j){ window.__plans.push(['set', j]); };
  Native.planReset = function(){ window.__plans.push(['reset']); };
  Native.planInfo = function(n, o){ window.__plans.push(['info', n, o]); };
  Native.saveCards = function(){}; Native.signedCards = function(){ return '[]'; }; Native.goneCards = function(){ return '[]'; };
""")
    if c.get('full'):
        boss += ("""  window.__full = false; window.__cards = [];
  Native.saveCards = function(j){ window.__cards = JSON.parse(j); };
  Native.signedCards = function(){ return JSON.stringify(window.__cards); };
  Native.goneCards = function(){ return '[]'; };
  Native.panelFull = function(o){ window.__full = !!o; };
""")
    return """
localStorage.setItem('pd.tab', '%s');
%s
(function(){
  function get(kind, off, len) {
    var x = new XMLHttpRequest();
    x.open('GET', 'http://127.0.0.1:%d/' + kind + '?off=' + off + '&len=' + len, false);
    x.send();
    return x.responseText;
  }
  window.__calls = [];
  window.__playing = true;
  window.__tabSize = 0;
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); },
    ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return window.__playing; }, dual: function(){ return true; },
    version: function(){ return '%s'; }, panel: function(o){ window.__calls.push(!!o); },
    minScale: function(){ return %d; }, fixed: function(){ return %s; }, devUsed: function(){ return false; },
    tabSize: function(){ return window.__tabSize; },
    followKills: function(){ return %s; }, markHeld: function(){ return %s; }
  };
%s
})();
""" % (c['tab'], rnd, port, clips.VERSION, minscale, 'true' if fixed else 'false',
       'true' if c.get('follow') else 'false', 'true' if c.get('mark') else 'false', boss)


# where a named tab plate or button is, in the view's pixels (app.js draw: the plates share the row; __test.layout)
JS_TAB = """(function(name){ var ns = __test.names().filter(function(n){ return n.indexOf('tab:') === 0; });
  var i = ns.indexOf('tab:' + name); if (i < 0) return null; var L = __test.layout();
  var pw = Math.floor((L.W - 8) / ns.length); var bb = document.querySelector('canvas').getBoundingClientRect();
  var k = bb.width / L.W; return [bb.left + (4 + i * pw + pw / 2) * k, bb.top + 12 * k]; })"""
JS_BTN = """(function(name){ var b = __test.layout().btns.filter(function(x){ return x.name === name; })[0];
  return b ? [b.r[0] + b.r[2] / 2, b.r[1] + b.r[3] / 2] : null; })"""
# a named tap area (__test.hits, in CSS pixels): 0.39's 'hint', the TAP FOR HINT plate
JS_HIT = """(function(name){ var h = __test.hits().filter(function(x){ return x.name === name; })[0];
  return h ? [h.r[0] + h.r[2] / 2, h.r[1] + h.r[3] / 2] : null; })"""
# the i-th DROPS card on show, top down (the one-screen GIF's 'cardn': the 2x page's cards aren't where lowxy puts them)
JS_CARD = """(function(i){ var h = __test.hits().filter(function(x){ return x.card >= 0 && x.r[3] > 20; })
  .sort(function(a, b){ return a.r[1] - b.r[1]; })[i]; return h ? [h.r[0] + h.r[2] / 2, h.r[1] + h.r[3] / 2] : null; })"""

# the i-th row of QUESTS' list on show, from the top (0.64: its rows are the unnamed areas inside the list's own)
JS_QUEST = """(function(i){ var hs = __test.hits(), L = hs.filter(function(x){ return /^(q[.]|quests)/.test(x.scroll || ''); })[0];
  if (!L) return null;
  var h = hs.filter(function(x){ return !x.top && !x.scroll && x.act && !x.name && x.r[1] >= L.r[1] - 0.5 && x.r[1] + x.r[3] <= L.r[1] + L.r[3] + 0.5; })
    .sort(function(a, b){ return a.r[1] - b.r[1]; })[i]; return h ? [h.r[0] + h.r[2] / 2, h.r[1] + h.r[3] / 2] : null; })"""

# TRACK's target as the app keeps it (MainActivity.planSetNow, planFrame, planPush): the app's own TargetWatch run over the take's
# RAM from the frame the page hands the target over (PlanFilm.java); per film frame its state for the page and the pin's lines
PLAN = {'at': None, 'states': {}, 'name': '', 'odds': '', 'g': -1}


def plan_set(j, g):
    o = json.loads(j)
    PLAN.update(g=o['g'], name=o.get('name', ''), odds=o.get('odds', ''), states={}, at=g - g % 4)
    if o['g'] < 0:
        return
    cls = os.path.join(W, k, 'javac')
    os.makedirs(cls, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.check_call(['javac', '-nowarn', '--release', '8', '-encoding', 'UTF-8', '-d', cls,
                           os.path.join(P, 'app', 'src', 'com', 'jack', 'pordual', 'TargetWatch.java'), os.path.join(here, 'PlanFilm.java')])
    r = subprocess.check_output(['java', '-cp', cls, 'com.jack.pordual.PlanFilm', raw, str(o['g']), ','.join(str(i) for i in o['enemies']),
                                 str(PLAN['at']), str(clips.gcount(c))], text=True)
    PLAN['states'] = {int(a): json.loads(b) for a, b in (ln.split(' ', 1) for ln in r.splitlines())}


def plan_at(g):
    return PLAN['states'].get(g - g % 4) if PLAN['g'] >= 0 and g is not None else None


def pin_of(s):
    if not s or not PLAN['name']:
        return None
    h = max(0, s['heldNow'] if s['heldNow'] >= 0 else s['held'])
    got = s['got'] >= 0 and h > s['held']
    return [PLAN['name'], 'HELD %d' % h if h else 'NOT HELD',
            'GOT ONE AFTER %d KILL%s' % (s['got'], '' if s['got'] == 1 else 'S') if got else 'KILLED %d' % s['kills'], PLAN['odds'], h > 0, got]


def sig_schedule(rect, f0, f1, strokes, sub=1):
    """a finger signing: each stroke drawn over frames in proportion to its length, two frames apart; sub: the points a
    frame (one until 0.59: a large pad needs more, as a touch screen gives them, or the line has corners)"""
    x, y, w, h = rect
    lens = [sum(((b[0] - a[0]) * w) ** 2 + ((b[1] - a[1]) * h) ** 2 for a, b in zip(s, s[1:])) ** 0.5 for s in strokes]
    avail = (f1 - f0) - 2 * (len(strokes) - 1)
    sched, f = {}, f0
    for s, ln in zip(strokes, lens):
        m = max(4, round(avail * ln / sum(lens)))
        seg = [((b[0] - a[0]) * w, (b[1] - a[1]) * h) for a, b in zip(s, s[1:])]
        segl = [(dx * dx + dy * dy) ** 0.5 for dx, dy in seg]
        for i in range(m):
            d = sum(segl) * i / (m - 1)
            j = 0
            while j < len(segl) - 1 and d > segl[j]:
                d -= segl[j]
                j += 1
            t = d / segl[j] if segl[j] else 0
            px = x + (s[j][0] + (s[j + 1][0] - s[j][0]) * t) * w
            py = y + (s[j][1] + (s[j + 1][1] - s[j][1]) * t) * h
            act = 'down' if i == 0 else 'up' if i == m - 1 else 'move'
            if sub > 1 and i:
                for q in range(1, sub):
                    d, j = sum(segl) * (i - 1 + q / sub) / (m - 1), 0
                    while j < len(segl) - 1 and d > segl[j]:
                        d -= segl[j]
                        j += 1
                    t = d / segl[j] if segl[j] else 0
                    sched.setdefault(f + i, []).append(('move', x + (s[j][0] + (s[j + 1][0] - s[j][0]) * t) * w,
                                                        y + (s[j][1] + (s[j + 1][1] - s[j][1]) * t) * h))
            sched.setdefault(f + i, []).append((act, px, py))
        f += m + 2
    return sched


HOOK = """(function(){ if (!window.ART || ART.__hooked) return; var o = ART.box; ART.__hooked = true;
  ART.box = function(){ var r = o.apply(this, arguments); window.__btn = r; return r; }; })()"""

events = {'open': [], 'fingers': []}   # open: [f, view, bool]; fingers: [f, view, x, y, kind]
# 0.57's pad: the page as large as the display the panel is on while it is up (MainActivity.rectOf); DOMINUS's is the upper one
DISPLAY = {'low': (1280, 960), 'dom': (1920, 1080), 'drawer': (1920, 1080), 'konkr': clips.ONE_SCREEN}
is_full = False
DPR = c.get('dpr', 1)   # the page's CSS pixels are the view's divided by this; the fingers go out in the view's
with sync_playwright() as p:
    b = p.chromium.launch()
    pages, errors = {}, []
    for v in need:
        w, h, ms, fx = VIEWS[v]
        pg = b.new_page(viewport={'width': round(w / DPR), 'height': round(h / DPR)}, device_scale_factor=DPR)
        pg.on('pageerror', lambda e, v=v: errors.append('%s: %s' % (v, e)))
        pg.add_init_script(mock(ms, fx))
        pg.clock.install()
        pg.goto('file://' + os.path.join(P, 'app', 'assets', 'link', 'index.html'))
        pages[v] = pg
    for v, pg in pages.items():
        pg.wait_for_function('window.POR && POR.placed', timeout=120000)
        pg.wait_for_timeout(500)
        pg.evaluate(HOOK)
        # a datetime, not a number: Playwright takes a number as seconds, so Date.now()'s milliseconds put the
        # page in the year 58892 (THE END's date showed it)
        pg.clock.pause_at(datetime.datetime.fromtimestamp(pg.evaluate('Date.now()') / 1000 + 0.05))
    is_open = {v: False for v in pages}
    if c['open']:
        is_open['low'] = True
        pages['low'].evaluate('window.onPanel && onPanel(true)')
        events['open'].append([0, 'low', True])
    drag = {}
    sigs = {}
    t_prev = 0
    pins = []
    NF = clips.n_of(c)
    for f in range(NF):
        g = clips.gframe(c, f)
        cur['f'] = g
        playing = g is not None and not clips.menu_shown(c, f)
        mode = clips.layout_at(c, f)
        v = clips.view_of(mode)
        pg = pages[v]
        for pp in pages.values():
            pp.evaluate('window.__playing = %s' % ('true' if playing else 'false'))
            if f in TABSIZE:   # MainActivity: Host.setInt -> applySettings -> arrangeViews -> relayout()
                pp.evaluate('window.__tabSize = %d; window.relayout && relayout()' % TABSIZE[f])
        if BOSS:   # this moment's reading and BOSS HELP; the panel as the clip has it
            pg.evaluate('window.__help = %d; window.__boss = %s; window.__open = %s' % (
                clips.bosshelp_at(c, f), json.dumps(json.dumps(BOSS[f]['p'])), 'true' if is_open[v] else 'false'))
        if RUN:
            pg.evaluate('window.__run = %s' % json.dumps(json.dumps(RUN[f])))
        for e in c['page']:
            kind = e[0]
            if kind == 'field' and e[1] - 5 <= f < e[1]:   # the finger on the field before it opens
                r = pg.evaluate('window.__test ? __test.layout().sig : null')
                if r:
                    events['fingers'].append([f, v, r[0] + r[2] / 2, r[1] + r[3] / 2, 'drag'])
            if kind == 'field' and e[1] == f:   # THE END card's signature field (its taps open the pad)
                r = pg.evaluate('__test.layout().sig')
                if r:
                    xy = (r[0] + r[2] / 2, r[1] + r[3] / 2)
                    pg.mouse.click(*xy)
                    events['fingers'].append([f, v, xy[0], xy[1], 'tap'])
                else:
                    errors.append('%d: no signature field to tap' % f)
            if kind == 'hit' and e[1] == f:
                xy = pg.evaluate('%s(%s)' % (JS_HIT, json.dumps(e[2])))
                if xy:
                    pg.mouse.click(xy[0], xy[1])
                    events['fingers'].append([f, v, xy[0], xy[1], 'tap'])
                else:
                    errors.append('%d: no tap area %s on the page' % (f, e[2]))
            if kind == 'questn' and e[1] == f:
                xy = pg.evaluate('%s(%d)' % (JS_QUEST, e[2]))
                if xy:
                    pg.mouse.click(xy[0], xy[1])
                    events['fingers'].append([f, v, xy[0], xy[1], 'tap'])
                else:
                    errors.append('%d: no quest row %d on the page' % (f, e[2]))
            if kind == 'cardn' and e[1] == f:
                xy = pg.evaluate('%s(%d)' % (JS_CARD, e[2]))
                if xy:
                    pg.mouse.click(xy[0], xy[1])
                    events['fingers'].append([f, v, xy[0], xy[1], 'tap'])
                else:
                    errors.append('%d: no DROPS card %d on the page' % (f, e[2]))
            if kind in ('tap', 'tapxy') and e[1] == f:
                pg.mouse.click(e[2], e[3])
                events['fingers'].append([f, v, e[2], e[3], 'tap'])
            elif kind in ('tabn', 'btn') and e[1] == f:
                xy = pg.evaluate('%s(%s)' % (JS_TAB if kind == 'tabn' else JS_BTN, json.dumps(e[2])))
                if xy:
                    pg.mouse.click(xy[0], xy[1])
                    events['fingers'].append([f, v, xy[0], xy[1], 'tap'])
                else:
                    errors.append('%d: no %s %s on the page' % (f, kind, e[2]))
            elif kind == 'sig' and e[1] <= f <= e[2] + (12 if c.get('full') else 0):   # rounding can run past e[2]
                if f == e[1]:
                    r = pg.evaluate('__test.layout().sig')
                    sigs[id(e)] = sig_schedule(r, e[1], e[2], e[3], 8 if c.get('full') else 1) if r else {}
                    if not r:
                        errors.append('%d: no signature field' % f)
                for act, x, y in sigs.get(id(e), {}).get(f, []):
                    if act == 'down':
                        pg.mouse.move(x, y)
                        pg.mouse.down()
                    else:
                        pg.mouse.move(x, y, steps=1 if c.get('full') else 2)
                        if act == 'up':
                            pg.mouse.up()
                    if events['fingers'] and c.get('full') and events['fingers'][-1][0] == f:
                        events['fingers'].pop()   # one disc a frame, where the finger got to
                    events['fingers'].append([f, v, x, y, 'drag'])
            elif kind == 'back' and e[1] == f:
                xy = pg.evaluate('%s("back")' % JS_BTN)   # TALK's corner button (named), else the text box's
                if not xy:
                    r = pg.evaluate('window.__btn ? [__btn.x, __btn.y, __btn.w, __btn.h] : null')
                    xy = [(r[0] + r[2] / 2) * 3, (r[1] + r[3] / 2) * 3] if r else None
                if xy:
                    pg.mouse.click(xy[0], xy[1])
                    events['fingers'].append([f, v, xy[0], xy[1], 'tap'])
            elif kind in ('tab', 'l2') and e[1] == f:
                is_open[v] = not is_open[v]
                pg.evaluate('window.onPanel && onPanel(%s)' % ('true' if is_open[v] else 'false'))
                events['open'].append([f, v, is_open[v]])
                if kind == 'tab':
                    events['fingers'].append([f, v, -1, -1, 'tab'])
            elif kind == 'drag' and e[1] <= f <= e[2]:
                t = (f - e[1]) / max(1, e[2] - e[1])
                x, y = e[3] + (e[5] - e[3]) * t, e[4] + (e[6] - e[4]) * t
                if f == e[1]:
                    pg.mouse.move(x, y)
                    pg.mouse.down()
                else:
                    pg.mouse.move(x, y, steps=2)
                if f == e[2]:
                    pg.mouse.up()
                events['fingers'].append([f, v, x, y, 'drag'])
        if c.get('plan'):
            for m in pg.evaluate('var p = window.__plans; window.__plans = []; p'):
                if m[0] == 'set':
                    plan_set(m[1], g)
                elif m[0] == 'info':
                    PLAN['name'], PLAN['odds'] = m[1], m[2]
                else:
                    errors.append('%d: RESET is not filmed' % f)
            s = plan_at(g)
            pg.evaluate('window.__nplan = %s' % json.dumps(s))
            pins.append(pin_of(s))
        t_now = round((f + 1) * 1000 / 30)
        for vv, pp in pages.items():
            pp.clock.run_for(t_now - t_prev)
        t_prev = t_now
        calls = pg.evaluate('var c = window.__calls; window.__calls = []; c')
        for o in calls:
            if o != is_open[v]:
                is_open[v] = o
                events['open'].append([f, v, o])
        pg.evaluate(HOOK)
        for vv, pp in pages.items():
            if vv == v:
                pp.screenshot(path=os.path.join(out, '%s_%04d.png' % (vv, f)))
        if c.get('full'):   # the display's size from the next frame on, as the app lays the panel out again
            now = pg.evaluate('window.__full')
            if now != is_full:   # this frame keeps the last one's picture: not the pad at the card's size, or the card at the pad's
                if f:
                    shutil.copy(os.path.join(out, '%s_%04d.png' % (v, f - 1)), os.path.join(out, '%s_%04d.png' % (v, f)))
                is_full = now
                events.setdefault('full', []).append([f + 1, v, now])
                w, h = DISPLAY[v] if now else VIEWS[v][:2]
                pg.set_viewport_size({'width': round(w / DPR), 'height': round(h / DPR)})
        if c.get('src') and f % 30 == 0:   # THE END's clip (13 in the first reels, 22 in the all-features one): its state (not TALK's: __test.talk would draw a random number)
            events.setdefault('log', []).append([f, pg.evaluate(
                '(function(){ var e = __test.end(); return e.open ? e.view + (e.saved ? " saved" : "") + " strokes " + e.strokes + " hall " + e.hall : "shut"; })()')])
    b.close()
srv.shutdown()
if DPR != 1:
    events['fingers'] = [[f, v, x * DPR, y * DPR, kind] if kind != 'tab' else [f, v, x, y, kind] for f, v, x, y, kind in events['fingers']]
json.dump(events, open(os.path.join(out, 'events.json'), 'w'))
if c.get('plan'):
    json.dump(pins, open(os.path.join(W, k, 'pin.json'), 'w'))
    was = None
    for f, s in enumerate(pins):
        if s != was:
            print('%s %3d pin %s' % (k, f, s))
        was = s
print('%s: panel frames done, open changes %s, page errors %d' % (k, events['open'], len(errors)))
if events.get('log'):
    print('   THE END:', ' | '.join('%d %s' % (f, s) for f, s in events['log']))
if missed:
    print('   RAM read outside the dumps:', ' '.join('%08X' % a for a in sorted(missed)))
for e in errors[:5]:
    print('  ', e)
