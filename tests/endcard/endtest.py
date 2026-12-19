#!/usr/bin/env python3
"""THE END card (0.16) against the real ending, the panel page in headless Chromium fed RAM dumps the desktop
driver took through the ending (WSL python3; tests/endcard/README.md).

  python3 tests/endcard/endtest.py ROM DUMPDIR [states] [link] [live] [shapes] [pads]     (default: all)
  python3 tests/endcard/endtest.py ROM BADDUMPDIR bad                        (mkbadending.py's run)

DUMPDIR holds the dumps mkending.py made: play_*.bin (Master's Keep after the fight, before the ending),
epi_*.bin (the epilogue), cred_*.bin (the credits), after_*.bin (after them), and seq/NNNN_FFFFFF.bin, every
dump of the run in order. Pictures (game art) go to ../Renders/endcard-0.57 beside the project folder (OUT= elsewhere).

states: the card opens in the epilogue with the game's own numbers; CLOSE holds through the credits; a new
        ending opens it again; SAVE unsigned asks for a signature; signed and saved it's kept and goes when
        the credits end; signed and not saved it stays; left blank it goes; MAP: the ten maps; the DEV mark when the
        app says a DEV option was used. 0.54: a touch on the field opens the pad (the whole page), SAVE there keeps
        the card and collapses it, BACK keeps the ink; a palm and a double tap draw nothing; signed again it's the
        same card; CLOSEd by mistake, opening the panel brings it back; no THE END tab, and the signed cards handed
        to the app (Native.saveCards), the launcher's SIGNED CARDS page drawing exactly them.
link:   the Link over RetroArch (no Native.saveCards): the THE END tab and CARDS as before 0.54, its numbers a poll late.
live:   every dump of the run in order, a poll each: opens once at the epilogue, up through the credits,
        gone after them.
shapes: the four panel sizes (the lower display, ORIGINAL's top display, DOMINUS's column at 3x, the WIDE
        SINGLE SCREEN drawer at 3x): the field, the date beside it and the buttons in view, no two texts
        meeting, the field big enough for a finger.
pads:   0.57, the signing pad over the whole display the panel is on (Native.panelFull): in every SCREENS mode of the Duo,
        the Konkr and the Pocket S at its real size and density, the pad's room against 0.54-0.56's (the panel), its
        plates 48 dp or more, the same handwriting filling the card's field, and every way off the pad."""
import base64, glob, http.server, os, re, struct, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.environ.get('PAGE') or os.path.join(HERE, '..', '..', 'app', 'assets', 'link')   # PAGE=: another copy of it
OUT =os.environ.get('OUT') or os.path.join(HERE, '..', '..', '..', 'Renders', 'endcard-0.57')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
rom = open(args[0], 'rb').read()
D = args[1]
which = args[2:] or ['states', 'link', 'live', 'shapes', 'pads']
os.makedirs(OUT, exist_ok=True)
fails = []


def check(name, ok, info=''):
    print('%s %s%s' % ('PASS' if ok else 'FAIL', name, ('  (%s)' % (info,))[:160 if ok else 2000] if info != '' else ''), flush=True)
    if not ok:
        fails.append(name)


def one(pat):
    f = sorted(glob.glob(os.path.join(D, pat)))
    if not f:
        sys.exit('endtest: no %s in %s (run mkending.py)' % (pat, D))
    return open(f[len(f) // 2], 'rb').read()


RAM = {'cur': one('play_*.bin')}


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
  window.__panel = null; window.__dev = false;
  window.__stopPoll = true;   // the test polls (__test.poll) after each new dump
  // __late: as the Link (linkapp/ra.js over RetroArch): poll()'s blocks are in hand, any other block answers
  // empty until the poll after the one that first asked for it (the transport fetches it in between)
  window.__late = false;
  var POLLED = __POLLED__, asked = {}, polls = 0;
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); },
    ram: function(a, len){
      var k = a + ':' + len;
      if (window.__late && !POLLED[k]) {
        if (!(k in asked)) asked[k] = polls;
        if (asked[k] === polls) return '';
      }
      return get('ram', a, len);
    },
    romReady: function(){ return true; }, playing: function(){ polls++; return true; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, panel: function(o){ window.__panel = o; },
    minScale: function(){ return %%d; }, fixed: function(){ return %%s; }, devUsed: function(){ return window.__dev; }
  };
  window.__cards = null;   // 0.54: what the app was handed for the launcher
  if (%%s) { window.Native.saveCards = function(j){ window.__cards = JSON.parse(j); };   // __had: what the app has already
    window.Native.signedCards = function(){ return JSON.stringify(window.__had || window.__cards || []); };
    // 0.58: SIGNED CARDS' DELETE as MainActivity.dropCard does it: out of the app's list, its time kept, the page told
    window.__gone = []; window.Native.goneCards = function(){ return JSON.stringify(window.__gone); };
    window.__drop = function(at, missed){ window.__cards = window.__cards.filter(function(c){ return c.at !== at; }); __gone.push(at);
      if (!missed) window.dropCard(at); };
    // 0.57: MainActivity.setPanelFull; the test gives the page the display's size (Page.fit)
    window.__full = false; window.__calls = [];
    window.Native.panelFull = function(o){ window.__full = o; __calls.push('full ' + o); }; }
})();
""" % srv.server_address[1]
_ra = open(os.path.join(HERE, '..', '..', 'linkapp', 'ra.js')).read()
_ra = _ra[_ra.index('var BLOCKS'):_ra.index('var CSV')]
MOCK = MOCK.replace('__POLLED__', '{%s}' % ','.join('"%d:%d": 1' % (int(a, 16), eval(n, {'__builtins__': {}}))
                                                    for a, n in re.findall(r'\[(0x[0-9A-Fa-f]+),\s*([^\]]+)\]', _ra)))
# the same text check as tests/linktest.py: every text drawn as a box, cut to the clip in force
CLIPTRACK = open(os.path.join(HERE, '..', 'linktest.py')).read().split('CLIPTRACK = """')[1].split('"""')[0]
TEXTCHECK = open(os.path.join(HERE, '..', 'linktest.py')).read().split('TEXTCHECK = """')[1].split('"""')[0]


class Page:
    def __init__(self, b, size=(1100, 960), minscale=0, fixed=False, dual=True, full=(1280, 960), dpr=1):
        # size: the panel; full: the display it's on (0.57), both in the device's px
        self.errors, self.dpr, self.size, self.full = [], dpr, size, full
        self.pg = b.new_page(viewport=self.css(size), device_scale_factor=dpr)
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)))
        self.pg.on('console', lambda m: self.errors.append('console: ' + m.text) if m.type == 'error' else None)
        self.pg.add_init_script(CLIPTRACK)
        self.pg.add_init_script(MOCK % (minscale, 'true' if fixed else 'false', 'true' if dual else 'false'))
        self.pg.goto('file://' + os.path.abspath(os.path.join(PAGE, 'index.html')))
        self.pg.wait_for_timeout(2500)
        self.ev('localStorage.clear()')
        self.pg.reload(); self.pg.wait_for_timeout(2500)

    def css(self, s): return {'width': round(s[0] / self.dpr), 'height': round(s[1] / self.dpr)}
    def fit(self):
        """The panel's size as the app would have it now: the whole display with the pad up (0.57)."""
        v = self.css(self.full if self.ev('window.__full === true') else self.size)
        if self.pg.viewport_size != v:
            self.pg.set_viewport_size(v); self.pg.wait_for_timeout(250)
    def ev(self, js): return self.pg.evaluate(js)
    def feed(self, ram): RAM['cur'] = ram; self.ev('__test.poll()')
    def end(self): return self.ev('__test.end()')
    def tap(self, name):
        ok = self.ev('__test.tap(%r)' % name)
        if not ok:
            print('   (no button %s: %s)' % (name, self.ev('__test.names()')))
        self.fit()
        return ok
    def double(self, name, at=.5):
        """A finger's double tap on a button, the page resized only after it (the app takes a frame or two to)."""
        x, y, w, h = [b['r'] for b in self.ev('__test.layout()')['btns'] if b['name'] == name][0]
        self.pg.mouse.dblclick(x + w * at, y + h / 2, delay=20); self.fit()
    def shot(self, name): self.pg.screenshot(path=os.path.join(OUT, name))
    def pad(self):
        """A finger on the card's field: the pad opens (0.54)."""
        x, y, w, h = self.ev('__test.layout()')['sig']
        self.pg.mouse.click(x + w * .5, y + h * .5); self.pg.wait_for_timeout(300); self.fit()
    def write(self, x0=.12, y0=.6):
        x, y, w, h = self.ev('__test.layout()')['sig']
        m = self.pg.mouse; m.move(x + w * x0, y + h * y0); m.down()
        for i in range(1, 30): m.move(x + w * (x0 + i * .025), y + h * (y0 - .3 * ((i % 7) / 7.0)))
        m.up(); self.ev('__test.poll()')
    def sign(self):
        """The pad opened by a touch on the field, a signature written there; still on the pad."""
        self.pad(); self.write()
    def ink(self):
        """White pixels in the field, and the box they fill in CSS px."""
        return self.ev(INK)
    def close(self): self.pg.close()


INK = """(function(){ var l = __test.layout(), c = document.getElementById('c'), k = c.width / l.vw, s = l.sig, b = 2 * __test.state().S,   // inside the field's border, a page pixel wide
  X = Math.round(s[0]*k)+b, Y = Math.round(s[1]*k)+b, W = Math.round(s[2]*k)-2*b, H = Math.round(s[3]*k)-2*b,
  d = c.getContext('2d').getImageData(X, Y, W, H).data, n = 0, x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
  for (var i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i+1] > 200 && d[i+2] > 200) { n++;
    var x = (i / 4) % W, y = Math.floor(i / 4 / W); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  return {n: n, w: (x1 - x0 + 1) / k, h: (y1 - y0 + 1) / k, cx: (x0 + x1 + 1) / 2 / W, cy: (y0 + y1 + 1) / 2 / H, fw: W / k, fh: H / k}; })()"""


def game_numbers(ram):
    """The card's numbers worked out here from the dump, independently of the page."""
    u8 = lambda a: ram[a - 0x02000000]
    u16 = lambda a: struct.unpack_from('<H', ram, a - 0x02000000)[0]
    u32 = lambda a: struct.unpack_from('<I', ram, a - 0x02000000)[0]
    tiles = [struct.unpack_from('<H', rom, 0x4000 + 0x020BF914 - 0x02000000 + 2 * a)[0] for a in range(10)]
    lists = [0x02111794, 0x021118AC, 0x021118D6, 0x021118F8, 0x02111922, 0x02111812, 0x02111844, 0x0211186C, 0x02111890, 0x0211194E]
    maps = []
    for a, base in enumerate(lists):
        n = sum(1 for i in range(tiles[a]) if (u16(base + (i // 8) * 2) >> ((i % 8) * 2)) & 3)
        maps.append(n * 1000 // tiles[a])
    kills = [u16(0x02111D76 + 2 * e) for e in range(155)]
    return {'time': u32(0x021119E0), 'bosses': bin((u32(0x021119DC) >> 1) & 0xFFFF).count('1'),
            'quests': sum(1 for q in range(37) if u8(0x02111EAC + q) & 8), 'kills': sum(kills), 'kinds': sum(1 for k in kills if k),
            'lv': u8(0x02112168), 'exp': u32(0x021121C0), 'gold': u32(0x021121C4), 'maps': maps, 'map': sum(maps),
            'mode': u8(0x02111F51), 'hard': u8(0x02111F55) == 1}


def states(b):
    play, epi, cred, after = one('play_*.bin'), one('epi_*.bin'), one('cred_*.bin'), one('after_*.bin')
    pg = Page(b)
    try:
        pg.feed(play); e = pg.end()
        check('in play: no card, no THE END tab before an ending', not e['open'] and not e['ended'] and 'tab:end' not in pg.ev('__test.names()'), e)
        pg.feed(epi); e = pg.end()
        check('the epilogue: the card opens itself, and the panel', e['open'] and not e['manual'] and pg.ev('window.__panel') is True, e)
        want, got = game_numbers(epi), e['snap']
        for k in ('time', 'bosses', 'quests', 'kills', 'kinds', 'lv', 'exp', 'gold', 'maps', 'map', 'mode', 'hard'):
            check('its %s is the game\'s (%s)' % (k, str(want[k])[:60]), got.get(k) == want[k], got.get(k))
        check('the ending: Dracula defeated', got['ending'] == 'good', got['ending'])
        check('no DEV mark in the release', got['dev'] is False, got['dev'])
        pg.shot('card 1100x960.png')
        pg.tap('map'); e = pg.end()
        check('MAP: the ten maps', e['view'] == 'areas', e['view']); pg.shot('maps 1100x960.png')
        pg.tap('back'); check('BACK: the card again', pg.end()['view'] == 'card')
        pg.tap('close'); e = pg.end()
        check('CLOSE in the ending: closed and held, the panel shut', not e['open'] and e['shut'] and pg.ev('window.__panel') is False, e)
        pg.feed(cred); e = pg.end()
        check('the credits after a CLOSE: it stays closed', not e['open'], e)
        pg.feed(after); e = pg.end()
        check('after the credits: no card, the hold let go', not e['open'] and not e['shut'] and not e['inEnd'], e)
        tabs = [n for n in pg.ev('__test.names()') if n.startswith('tab:')]
        check('0.54: an ending seen and still no THE END tab (%s)' % ' '.join(tabs), e['ended'] and len(tabs) == 4 and 'tab:end' not in tabs, tabs)
        pg.feed(cred); e = pg.end()
        check('another ending (its credits): the card opens again', e['open'] and not e['manual'], e)
        check('... the credits alone (no epilogue seen): still the game\'s area 12, Dracula defeated', e['snap']['ending'] == 'good', e['snap']['ending'])
        names = pg.ev('__test.names()')
        check('unsigned: SIGN and CLOSE, no SAVE, no CARDS', 'again' in names and 'close' in names and not {'save', 'cards', 'clear'} & set(names), names)
        # 0.54: the pad
        l0 = pg.ev('__test.layout()')['sig']; pg.pad(); e = pg.end(); l = pg.ev('__test.layout()')
        check('a tap on the field opens the pad: %d x %d of the page\'s %d x %d (the field %d x %d)' % (l['sig'][2], l['sig'][3], l['vw'], l['vh'], l0[2], l0[3]),
              e['view'] == 'pad' and e['strokes'] == 0 and l['sig'][2] > .95 * l['vw'] and l['sig'][3] > .8 * l['vh'], e['view'])
        pg.shot('pad empty.png')
        check('... nothing to SAVE or CLEAR yet, BACK there', not pg.ev("__test.tap('save')") and not pg.ev("__test.tap('clear')") and pg.end()['view'] == 'pad')
        pg.write(); e = pg.end()
        check('a finger signs it: one stroke, still on the pad', e['strokes'] == 1 and e['view'] == 'pad', e['strokes'])
        # a palm resting while the finger writes, and after: another pointer, no ink of its own, no button under it pressed
        palm = pg.ev("""(function(){ var c = document.getElementById('c'), l = __test.layout(), s = l.sig, b = l.btns.filter(function(b){ return b.name === 'save'; })[0].r;
          function f(t, id, x, y){ c.dispatchEvent(new PointerEvent(t, {pointerId: id, clientX: x, clientY: y, bubbles: true})); }
          var n = __test.end().strokes; f('pointerdown', 11, s[0]+100, s[1]+400); f('pointermove', 11, s[0]+160, s[1]+380);
          f('pointerdown', 12, b[0]+20, b[1]+10); f('pointermove', 12, b[0]+30, b[1]+12); f('pointermove', 11, s[0]+220, s[1]+400); f('pointerup', 12, b[0]+30, b[1]+12);
          f('pointermove', 11, s[0]+260, s[1]+380); f('pointerup', 11, s[0]+260, s[1]+380);
          var e = __test.end(), st = e.ink[e.ink.length - 1];
          return [e.strokes - n, st.length, Math.max.apply(null, st.map(function(p){ return p[1]; })) * Math.min(s[2], s[3]) < 420, e.view, e.saved]; })()""")
        check('a palm down while writing: the finger\'s stroke alone, no button pressed', palm == [1, 4, True, 'pad', False], palm)
        pg.shot('pad signed.png'); wrote = pg.ink()
        pg.tap('back'); e = pg.end(); names = pg.ev('__test.names()')
        check('BACK: the card again, the ink kept, SAVE there', e['view'] == 'card' and e['strokes'] == 2 and not e['saved'] and 'save' in names, names)
        k = pg.ink()
        check('... the signature fitted into the field in its own proportions (%.2f wide for 1 high on the pad, %.2f here), centred'
              % (wrote['w'] / wrote['h'], k['w'] / k['h']), abs(k['w'] / k['h'] / (wrote['w'] / wrote['h']) - 1) < .08 and abs(k['cx'] - .5) < .03 and abs(k['cy'] - .5) < .05
              and (k['h'] > .75 * k['fh'] or k['w'] > .75 * k['fw']), k)
        pg.pad(); pg.tap('clear'); check('CLEAR on the pad: blank, still there', pg.end()['strokes'] == 0 and pg.end()['view'] == 'pad')
        pg.write(); pg.tap('save'); e = pg.end()
        check('SAVE on the pad: kept (1 signed card), the card again', e['saved'] and e['hall'] == 1 and e['view'] == 'card', e['view'])
        pg.shot('card signed.png')
        kept = pg.ev('window.__cards')
        check('... and handed to the app for the launcher', kept and len(kept) == 1 and kept[0]['head'] == 'DRACULA DEFEATED' and len(kept[0]['tiles']) == 10 and len(kept[0]['maps']) == 10 and len(kept[0]['s']) == 1, kept and kept[0]['head'])
        t = e['snap']['time']
        check('... its time as the card has it', kept[0]['tiles'][0] == ['TIME', '%d:%02d:%02d' % (t // 216000, t // 3600 % 60, t // 60 % 60), -1], kept[0]['tiles'][0])
        # 0.59: a double tap on a button that swaps the card and the pad: the second tap does nothing (it was on CLEAR, then CLOSE)
        n = e['strokes']; pg.double('again', .2); e = pg.end()
        check('a double tap on SIGN AGAIN: the pad, the ink kept, still saved', e['view'] == 'pad' and e['strokes'] == n and e['saved'], (e['view'], e['strokes'], e['saved']))
        pg.pg.wait_for_timeout(300); pg.double('back', .9); e = pg.end()
        check('... on BACK: the card', e['open'] and e['view'] == 'card' and e['strokes'] == n, (e['open'], e['view']))
        pg.pg.wait_for_timeout(300)
        pg.tap('again'); pg.pg.wait_for_timeout(300); pg.write(.3, .4); e = pg.end()
        check('SIGN AGAIN: the pad with the ink, a stroke more, unsaved', e['view'] == 'pad' and e['strokes'] == 2 and not e['saved'], e)
        pg.double('save'); e = pg.end(); kept = pg.ev('window.__cards')
        check('... a double tap on SAVE: saved, the card still up', e['open'] and e['view'] == 'card' and e['saved'], (e['open'], e['view']))
        check('... SAVE: the same card, not a second', e['hall'] == 1 and len(kept) == 1 and len(kept[0]['s']) == 2, e['hall'])
        # a double tap on the field opens the pad and leaves no dot; a stroke begun on the field opens it too
        pg.feed(after); pg.feed(epi); x, y, w, h = pg.ev('__test.layout()')['sig']
        pg.pg.mouse.dblclick(x + w / 2, y + h / 2); pg.fit(); e = pg.end()
        check('a double tap: the pad, no dot', e['view'] == 'pad' and e['strokes'] == 0, (e['view'], e['strokes']))
        pg.tap('back'); m = pg.pg.mouse; m.move(x + 20, y + 20); m.down(); m.move(x + 150, y + 60, steps=5); m.up(); pg.fit(); e = pg.end()
        check('a stroke begun on the field: the pad', e['view'] == 'pad' and e['strokes'] == 0, (e['view'], e['strokes']))
        pg.feed(cred); pg.feed(after); e = pg.end()
        check('the ending over with the pad up: it stays', e['open'] and e['view'] == 'pad', e['view'])
        pg.tap('back'); pg.tap('close')
        # CLOSEd by mistake: the panel opened again while the ending plays
        pg.feed(epi); pg.sign(); pg.tap('back'); pg.tap('close'); pg.feed(cred); e1 = pg.end()
        pg.ev('onPanel(false)'); pg.ev('window.__panel = true; onPanel(true)'); e = pg.end()
        check('CLOSEd, then the panel opened in the credits: the card back with its ink', not e1['open'] and e['open'] and e['strokes'] == 1 and e['view'] == 'card', e)
        pg.pad(); pg.ev('window.__full = false; onPanel(false)'); pg.ev('onPanel(true)'); pg.fit(); e = pg.end()
        check('the panel shut from the pad and opened: the card, the ink kept', e['open'] and e['view'] == 'card' and e['strokes'] == 1, e['view'])
        pg.tap('save'); pg.feed(after); e = pg.end()
        check('SAVE on the card; credits over: a saved card goes', not e['open'] and e['hall'] == 2, e)
        pg.ev('onPanel(true)'); check('the panel opened after the ending: no card', not pg.end()['open'])
        pg.pg.wait_for_timeout(300); pg.feed(epi); pg.sign(); pg.tap('back'); pg.feed(after); e = pg.end()
        check('signed but not saved when the ending is over: it stays', e['open'] and e['strokes'] >= 1, e)
        pg.tap('close')
        pg.feed(epi); pg.feed(cred); pg.feed(after); e = pg.end()
        check('opened and left blank: it goes with the ending', not e['open'], e)
        # the page started again hands the kept cards over (those signed before 0.54 too), in the launcher's order
        pg.ev("""(function(){ var h = JSON.parse(localStorage.getItem('pd.hall')); h.push({c: Object.assign({}, h[0].c, {at: 1000}), s: [[[0.1, 0.5], [0.9, 0.5]], [[0.5, 0.1], [0.5, 0.9]]]}); localStorage.setItem('pd.hall', JSON.stringify(h)); })()""")
        # Headless Chromium drops a file:// page's whole localStorage over about 1 reload in 5 when the page touches it as it
        # loads (a 10-line page does it too, 0.54): put back and reloaded then; storage the page itself lost would stay lost.
        was = pg.ev('JSON.stringify(Object.entries(localStorage))')
        for _ in range(8):
            pg.pg.reload(); pg.pg.wait_for_timeout(2500)
            if pg.ev("localStorage.getItem('pd.hall')"): break
            pg.pg.evaluate('j => JSON.parse(j).forEach(e => localStorage.setItem(e[0], e[1]))', was)
        kept = pg.ev('window.__cards')
        check('the page started again: the cards handed over, one from before 0.54 too', kept and len(kept) == 3 and kept[2]['s'] == [[[0.1, 0.125], [0.9, 0.125]], [[0.5, 0.025], [0.5, 0.225]]], kept and kept[-1]['s'])
        # the app's cards only grow: one this page doesn't have stays, one it has is this page's, and a page that lost its
        # storage (the headless browser's own drops it now and then over a reload; a WebView's data cleared) empties nothing
        pg.ev("window.__had = [Object.assign({}, __cards[0], {head: 'OLD COPY'}), {at: 5000, head: 'ONLY THE APP HAS IT', tiles: [], maps: [], s: []}]")
        pg.feed(play); pg.feed(epi); pg.pad(); pg.write(); pg.tap('save'); m = pg.ev('window.__cards')
        check('SAVE: the app\'s own card stays in the list, in its place by date, this page\'s copy of a shared one wins',
              [c['head'] for c in m] == ['DRACULA DEFEATED'] * 3 + ['ONLY THE APP HAS IT', 'DRACULA DEFEATED'] and len(set(c['at'] for c in m)) == 5, [(c['at'], c['head']) for c in m])
        pg.ev("window.__had = window.__cards; window.__hall = localStorage.getItem('pd.hall'); localStorage.removeItem('pd.hall'); romChanged()")
        check('the page with its storage lost: the app\'s cards all kept', pg.ev('window.__cards') == m, len(pg.ev('window.__cards')))
        pg.ev("localStorage.setItem('pd.hall', window.__hall); window.__had = null"); pg.tap('close'); pg.feed(after); pg.feed(play)
        # the launcher's SIGNED CARDS page given them as the app would: the same words and numbers as the card drew
        mp = b.new_page(viewport={'width': 1920, 'height': 1080}); errs = []
        mp.on('pageerror', lambda x: errs.append(str(x)))
        mp.add_init_script("window.Host = {info: function(){ return JSON.stringify({version: 'test', rom: true, cards: 3, slots: []}); }, cards: function(){ return JSON.stringify(window.__c = window.__c || JSON.parse(%s)); }, dropCard: function(at){ window.__at = at; __c = __c.filter(function(c){ return String(c.at) !== at; }); return true; }};" % __import__('json').dumps(__import__('json').dumps(kept)))
        mp.goto('file://' + os.path.abspath(os.path.join(PAGE, '..', 'menu', 'index.html')))
        for row in ('SETTINGS', 'SIGNED CARDS'):   # 0.58: in the launcher's SETTINGS
            mp.evaluate("r => [...document.querySelectorAll('.it')].filter(e => e.textContent === r)[0].click()", row)
        got2 = mp.evaluate("[document.querySelector('.sh').textContent, ...[...document.querySelectorAll('.st')].map(e => [e.querySelector('span').textContent, e.querySelector('b').textContent]).flat()]")
        c0 = kept[0]; want2 = [c0['head']] + [x for t in c0['tiles'] + c0['maps'] for x in t[:2]]
        check('the launcher shows the card the panel kept (%d words)' % len(want2), got2 == want2 and not errs, (got2[:4], errs))
        mp.screenshot(path=os.path.join(OUT, 'launcher signed cards.png'))
        # 0.58, its DELETE: the launcher asks for this very card, and the panel's copy of it never brings it back
        mp.click('.it.del'); mp.wait_for_timeout(450); mp.click('.it.del')
        at = kept[0]['at']
        check('DELETE in the launcher: the card asked for, the next one shown', mp.evaluate('[window.__at, __c.length]') == [str(at), 2]
              and mp.evaluate("document.querySelector('.ahead .t2').textContent") == '1 OF 2 · THE NEWEST' and not errs, (mp.evaluate('[window.__at, __c.length]'), errs))
        mp.close()
        ats = lambda: pg.ev('window.__cards.map(c => c.at)')
        hall = lambda: pg.ev("JSON.parse(localStorage.getItem('pd.hall')).map(e => e.c.at)")
        pg.ev('romChanged()'); n0 = ats()
        check('(the page has the card, and hands it over as it starts)', at in n0 and at in hall(), (at, n0, hall()))
        pg.ev('__drop(%d)' % at)
        check('deleted: out of the page\'s own list at once, the others kept', hall() == [a for a in n0 if a != at and a != 5000], (hall(), n0))
        pg.ev('romChanged()')
        check('the page started again: it stays deleted', ats() == [a for a in n0 if a != at], (ats(), n0))
        a2 = [a for a in hall() if a != 1000][0]
        pg.ev('__drop(%d, true)' % a2)
        check('(deleted with the page not told: still in its list)', a2 in hall())
        pg.ev('romChanged()')
        check('... gone too once the page starts, its copy dropped', a2 not in ats() and a2 not in hall() and len(ats()) == len(n0) - 2, (ats(), hall()))
        # a delete between the page's two reads put one back in the app's own list: gone at the next start
        pg.ev("window.__had = window.__cards.concat([{at: %d, head: 'DELETED', tiles: [], maps: [], s: []}]); romChanged(); window.__had = null" % at)
        check('... a deleted card in the app\'s own list too', at not in ats() and len(ats()) == len(n0) - 2, (at, ats()))
        # deleted from the pause menu while its ending still shows it: the card stays up as it was; signed again, it's a new one
        pg.feed(play); pg.feed(epi); pg.sign(); pg.tap('save'); s0 = pg.end(); a3 = ats()[0]; n1 = len(ats())
        pg.ev('__drop(%d)' % a3); pg.feed(epi); e = pg.end()
        check('deleted while it is up: the card stays, saved, its ink kept', e['open'] and e['saved'] and e['strokes'] == s0['strokes'] and a3 not in ats(), (e['open'], e['saved'], e['strokes']))
        pg.pad(); pg.write(); pg.tap('save')
        check('... signed again: a new card, kept', len(ats()) == n1 and a3 not in ats() and ats()[0] == a3 + 1, (ats(), a3))
        pg.ev('romChanged()'); check('... over a restart too', ats()[0] == a3 + 1 and a3 not in ats(), ats())
        pg.tap('close'); pg.feed(after); pg.feed(play)
        pg.ev('window.__dev = true'); pg.feed(play); pg.feed(epi); e = pg.end()
        check('a DEV option used: the card says so', e['snap']['dev'] is True, e['snap']['dev'])
        pg.shot('card dev mark.png'); pg.tap('close')
        check('no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()


def link(b):
    play, epi, cred, after = one('play_*.bin'), one('epi_*.bin'), one('cred_*.bin'), one('after_*.bin')
    pg = Page(b, dual=False)
    try:
        pg.feed(play); pg.feed(epi); pg.sign(); pg.tap('save'); pg.feed(after)
        check('the Link: THE END tab after an ending', 'tab:end' in pg.ev('__test.names()') and pg.end()['hall'] == 1)
        pg.feed(play)
        check('THE END tab in play', pg.tap('tab:end') and pg.end()['open'] and pg.end()['manual'])
        e = pg.end()
        check('... the file\'s numbers as they stand, "the run so far"', e['snap']['ending'] == '' and e['snap']['time'] == game_numbers(play)['time'], e['snap']['ending'])
        pg.feed(play); pg.feed(play)
        check('... only CLOSE ends it', pg.end()['open'])
        pg.tap('cards'); e = pg.end()
        drawn = pg.ink()['n']
        check('CARDS: the kept card, read-only, its signature drawn (%d white px)' % drawn, e['view'] == 'hall' and drawn > 50, e['view'])
        pg.shot('signed card.png')
        pg.pad(); e = pg.end(); check('... a finger can\'t change it', e['strokes'] == 0 and e['view'] == 'hall', e['view'])
        pg.tap('back'); pg.tap('close')
        check('the Link: no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()
    # the Link: the card's own blocks come a round late, so the first look is short and the next poll fills it
    pg = Page(b, dual=False)
    try:
        pg.ev('window.__late = true')
        pg.feed(play); pg.feed(epi); e = pg.end()
        check('the Link: the card opens with its numbers still coming', e['open'] and e['snap']['partial'], e['snap'].get('partial'))
        pg.feed(epi); e = pg.end()
        want = game_numbers(epi)
        bad = [k for k in ('time', 'bosses', 'lv', 'exp', 'gold', 'maps', 'map', 'mode', 'hard', 'quests', 'kills')
               if e['snap'].get(k) != want[k]]
        check('... the next poll fills them in, the game\'s own', not e['snap']['partial'] and not bad and e['snap']['ending'] == 'good', bad)
        check('the Link: no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()


def live(b):
    seq = sorted(glob.glob(os.path.join(D, 'seq', '*.bin')))
    pg = Page(b)
    try:
        opened, was, seen = 0, False, []
        for f in seq:
            ram = open(f, 'rb').read()
            pg.feed(ram); e = pg.end()
            st, area = ram[0x020F6284 - 0x02000000], ram[0x02111785 - 0x02000000]
            ending = (st == 2 and area == 12) or st == 0x0C
            seen.append((os.path.basename(f), st, area, ending, e['open']))
            if e['open'] and not was:
                opened += 1
            was = e['open']
        check('live: %d dumps, opened once' % len(seq), opened == 1, opened)
        check('live: up through the epilogue and the credits', all(o for _, _, _, en, o in seen if en), [s for s in seen if s[3] and not s[4]][:3])
        check('live: not up before the ending', not any(o for n, _, _, en, o in seen[:3] if not en), seen[:3])
        check('live: gone after the ending (unsigned)', not seen[-1][4] and not seen[-1][3], seen[-1])
        check('live: no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()


# every text the page draws, in order (ART.text hooked through one relayout)
DRAWN = """
(function(){
  var log = [], orig = ART.text;
  ART.text = function(cx, s) { if (String(s).trim()) log.push(String(s)); return orig.apply(this, arguments); };
  try { window.relayout(); } finally { ART.text = orig; }
  return log;
})()
"""


def bad(b):
    """mkbadending.py's dumps (DUMPDIR from it), in order, a poll each: the timeline of game state, area and the
    card, then the checks: the card opens in the bad ending and says so (0.22: its story bit 15), in the heading
    drawn too; no two texts meet on it; it isn't up before it; it's gone after"""
    seq = sorted(glob.glob(os.path.join(D, 'seq', '*.bin')))
    out = os.path.join(OUT, 'bad')
    os.makedirs(out, exist_ok=True)
    pg = Page(b)
    try:
        rows, last, shot, drawn, tc = [], None, False, None, None
        for f in seq:
            ram = open(f, 'rb').read()
            pg.feed(ram); e = pg.end()
            st, area = ram[0x020F6284 - 0x02000000], ram[0x02111785 - 0x02000000]
            snap = e.get('snap') or {}
            row = (os.path.basename(f), st, area, bool(e['open']), snap.get('ending', '') if e['open'] else '')
            rows.append(row)
            if row[1:] != (last[1:] if last else None):
                print('   %s state %02x area %2d card %s %s' % row, flush=True)
            last = row
            if e['open'] and not shot:
                pg.shot(os.path.join(out, 'card at %s.png' % row[0][:-4])); shot = True
                drawn = pg.ev(DRAWN)
                tc = pg.ev(TEXTCHECK)
        opened = [r for r in rows if r[3]]
        check('bad: the card opens in the bad ending', bool(opened), len(opened))
        check('bad: it calls it the bad ending', bool(opened) and all(r[4] == 'bad' for r in opened),
              sorted(set(r[4] for r in opened)))
        check('bad: the heading drawn says THE BAD ENDING, not DRACULA DEFEATED',
              bool(drawn) and 'THE BAD ENDING' in drawn and 'DRACULA DEFEATED' not in drawn, (drawn or [])[:4])
        check('bad: no two texts meeting on the card (%d pieces)' % (tc['n'] if tc else 0), bool(tc) and not tc['bad'],
              tc['bad'][:3] if tc else 'no card')
        check('bad: not up before the ending (the first dumps, in play)', not any(r[3] for r in rows[:3]), rows[:3])
        check('bad: gone at the end of the run', not rows[-1][3], rows[-1])
        check('bad: no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()
    # 0.22: the flag a poll after the card opened (the area and the flag not on the same poll): the first bad-ending
    # dump with story bit 15 cleared opens the card as the good ending; the real dump next turns it to the bad one.
    # A saved card isn't changed
    first = next((f for f in seq if open(f, 'rb').read()[0x02111785 - 0x02000000] == 12), None)
    if not first:
        check('bad: a dump in area 12 for the late-flag case', False, 'none')
        return
    real = open(first, 'rb').read()
    o = 0x02111BB0 - 0x02000000
    early = bytearray(real)
    struct.pack_into('<I', early, o, struct.unpack_from('<I', real, o)[0] & ~0x8000)
    for saved in (False, True):
        pg = Page(b)
        try:
            pg.feed(bytes(early)); e1 = pg.end()
            if saved:
                pg.sign(); pg.tap('save')
            pg.feed(real); e2 = pg.end()
            want = 'good' if saved else 'bad'
            check('bad, the flag a poll late%s: opens as %s, then %s' % (' (signed and saved first)' if saved else '',
                                                                        (e1.get('snap') or {}).get('ending'), want),
                  e1['open'] and e1['snap']['ending'] == 'good' and e2['open'] and e2['snap']['ending'] == want
                  and e2['saved'] == saved, (e1['snap']['ending'] if e1['open'] else '-', e2['snap']['ending'] if e2['open'] else '-', e2['saved']))
            check('bad, the flag a poll late: no page errors', not pg.errors, pg.errors[:3])
        finally:
            pg.close()


SHAPES = [((1100, 960), 0, False, 'lower display'), ((1651, 1080), 0, False, 'ORIGINAL top display'),
          ((768, 696), 3, True, 'DOMINUS column'), ((768, 1080), 3, False, 'WIDE SINGLE SCREEN drawer'),
          ((512, 640), 2, False, 'Konkr drawer'), ((1024, 1440), 4, False, '1440p drawer')]


def shapes(b):
    epi = one('epi_*.bin')
    for size, ms, fx, name in SHAPES:
        pg = Page(b, size, ms, fx, full=FULL[name])
        try:
            pg.feed(epi)
            for view in ('card', 'areas', 'pad'):
                if view == 'areas':
                    pg.tap('map')
                if view == 'pad':
                    pg.tap('back'); small = pg.ev('__test.layout()')['sig']; pg.pad()
                    l = pg.ev('__test.layout()'); s = l['sig']; nm = '%s %dx%d pad' % (name, FULL[name][0], FULL[name][1])
                    check('%s: %d x %d px to write on, %.1f times the field\'s area' % (nm, s[2], s[3], s[2] * s[3] / (small[2] * small[3])),
                          s[2] > .95 * l['vw'] and s[3] > .78 * l['vh'] and s[2] * s[3] > 3 * small[2] * small[3], s)
                    bs = l['btns']
                    check('%s: CLEAR, BACK and SAVE below it, in view, %d px tall' % (nm, min(x['r'][3] for x in bs)), [x['name'] for x in bs] == ['clear', 'back', 'save']
                          and all(x['r'][1] >= s[1] + s[3] - 1 and x['r'][1] + x['r'][3] <= l['vh'] + .5 and x['r'][3] >= 48 for x in bs), bs)
                    r = pg.ev(TEXTCHECK); check('%s: no two texts meeting (%d pieces)' % (nm, r['n']), not r['bad'], r['bad'][:3])
                    pg.shot('pad empty %s %dx%d.png' % (name, size[0], size[1])); pg.write()
                    pg.shot('pad %s %dx%d.png' % (name, size[0], size[1])); pg.tap('back'); pg.shot('card signed %s %dx%d.png' % (name, size[0], size[1]))
                    continue
                l = pg.ev('__test.layout()'); s, d = l['sig'], l['date']
                nm = '%s %dx%d %s' % (name, size[0], size[1], view)
                inview = lambda r: r[0] >= 0 and r[1] >= 0 and r[0] + r[2] <= l['vw'] + 0.5 and r[1] + r[3] <= l['vh'] + 0.5
                check('%s: a field big enough for a finger (%dx%d px)' % (nm, s[2], s[3]), s[2] >= 200 and s[3] >= 110, s)
                beside = d[0] >= s[0] + s[2] - 1 and abs((d[1] + d[3] / 2) - (s[1] + s[3] / 2)) < s[3] / 2
                check('%s: the date and time right beside the field' % nm, beside, (s, d))
                check('%s: the field, the date and the buttons in view' % nm, inview(s) and inview(d) and all(inview(x['r']) for x in l['btns']) and [x['name'] for x in l['btns']] == ['again'] + (['back'] if view == 'areas' else []) + ['close'], l['btns'])
                r = pg.ev(TEXTCHECK)
                check('%s: no two texts meeting (%d pieces)' % (nm, r['n']), not r['bad'], r['bad'][:3])
                pg.shot('%s %s %dx%d.png' % (view, name, size[0], size[1]))
            check('%s: no page errors' % name, not pg.errors, pg.errors[:3])
        finally:
            pg.close()


# the display the panel is on (0.57), for each shape above
FULL = {'lower display': (1280, 960), 'ORIGINAL top display': (1920, 1080), 'DOMINUS column': (1920, 1080),
        'WIDE SINGLE SCREEN drawer': (1920, 1080), 'Konkr drawer': (960, 640), '1440p drawer': (2560, 1440)}

# MainActivity's layouts: name, the panel, the display, minScale, fixed, density (px per dp)
PADS = [('Duo WIDE, lower display', (1100, 960), (1280, 960), 0, False, 2.0),
        ('Duo ORIGINAL, top display', (1651, 1080), (1920, 1080), 0, False, 2.31),
        ('Duo DOMINUS', (768, 696), (1920, 1080), 3, True, 2.31),
        ('Duo WIDE SINGLE SCREEN', (768, 1080), (1920, 1080), 3, False, 2.31),
        ('Konkr WIDE SINGLE SCREEN', (512, 640), (960, 640), 2, False, 1.5),
        ('Konkr DOMINUS', (384, 448), (960, 640), 2, True, 1.5),
        ('Konkr WIDE, the panel beside the game', (275, 640), (960, 640), 0, False, 1.5),
        ('Pocket S WIDE SINGLE SCREEN', (1024, 1440), (2560, 1440), 4, False, 3.0),
        ('Pocket S DOMINUS', (1024, 1056), (2560, 1440), 4, True, 3.0)]


def pads(b):
    play, epi = one('play_*.bin'), one('epi_*.bin')
    for name, size, full, ms, fx, dpr in PADS:
        pg = Page(b, size, ms, fx, full=full, dpr=dpr)
        try:
            pg.feed(play); pg.feed(epi); x, y, w, h = pg.ev('__test.layout()')['sig']
            pg.pg.mouse.click(x + w * .5, y + h * .5); pg.pg.wait_for_timeout(300)
            old = pg.ev('__test.layout()')['sig']          # the pad in the panel, as 0.54-0.56 had it
            e = pg.end(); asked = pg.ev('__calls')
            pg.fit(); l = pg.ev('__test.layout()'); s = l['sig']; px = lambda v: round(v * dpr)
            check('%s: the field tapped: the app asked for the whole display' % name, e['view'] == 'pad' and e['full'] and asked == ['full true'], asked)
            check('%s: %d x %d px to write on, of %d x %d (%d x %d before 0.57, %.1f times the room)' % (name, px(s[2]), px(s[3]), full[0], full[1],
                  px(old[2]), px(old[3]), s[2] * s[3] / (old[2] * old[3])), s[2] > .95 * l['vw'] and s[3] > .78 * l['vh'] and s[2] * s[3] > 1.1 * old[2] * old[3], s)
            bs = l['btns']
            check('%s: CLEAR, BACK, SAVE under it, %d dp tall' % (name, min(v['r'][3] for v in bs)), [v['name'] for v in bs] == ['clear', 'back', 'save']
                  and all(v['r'][1] >= s[1] + s[3] - 1 and v['r'][1] + v['r'][3] <= l['vh'] + .5 and v['r'][3] >= 48 for v in bs), bs)
            r = pg.ev(TEXTCHECK); check('%s: no two texts meeting on the pad (%d pieces)' % (name, r['n']), not r['bad'], r['bad'][:3])
            pg.shot('whole display, empty, %s.png' % name)
            # the same handwriting everywhere: 200 x 45 dp
            m = pg.pg.mouse; cx, cy = s[0] + s[2] * .5, s[1] + s[3] * .5; m.move(cx - 100, cy); m.down()
            for i in range(1, 41): m.move(cx - 100 + i * 5, cy + (22 if i % 4 < 2 else -22))
            m.up(); pg.ev('__test.poll()'); wrote = pg.ink()
            check('%s: the ink where the finger went (%d x %d dp for 200 x 45)' % (name, wrote['w'], wrote['h']), 196 < wrote['w'] < 212 and 42 < wrote['h'] < 56, wrote)
            pg.shot('whole display, signed, %s.png' % name)
            pg.tap('back'); e = pg.end(); k = pg.ink()
            check('%s: BACK: the card in the panel\'s own size, the ink kept' % name, e['view'] == 'card' and not e['full'] and e['strokes'] == 1 and pg.ev('__full') is False
                  and pg.pg.viewport_size == pg.css(size), e['view'])
            check('%s: the signature fills the card\'s field (%d%% of its width, %d%% of its height), same proportions' % (name, 100 * k['w'] / k['fw'], 100 * k['h'] / k['fh']),
                  (k['w'] > .72 * k['fw'] or k['h'] > .72 * k['fh']) and abs(k['w'] / k['h'] / (wrote['w'] / wrote['h']) - 1) < .12, k)
            pg.shot('card signed, %s.png' % name)
            # the app folding it: BACK or PAUSE MENU (onPadShut), the panel shut (onPanel)
            pg.pad(); pg.ev('window.__full = false; onPadShut()'); pg.fit(); e = pg.end()
            check('%s: BACK on the controller: the card, the ink kept' % name, e['open'] and e['view'] == 'card' and not e['full'] and e['strokes'] == 1, e['view'])
            pg.pad(); pg.ev('window.__full = false; onPanel(false)'); pg.fit(); pg.ev('onPanel(true)'); e = pg.end()
            check('%s: the panel shut from the pad, opened again: the card, the ink kept' % name, e['open'] and e['view'] == 'card' and not e['full'] and e['strokes'] == 1, e['view'])
            pg.pad(); pg.tap('save'); e = pg.end()
            check('%s: SAVE on the pad: kept, the panel its own size' % name, e['saved'] and e['view'] == 'card' and not e['full'] and pg.ev('__calls')[-1] == 'full false', pg.ev('__calls')[-2:])
            check('%s: no page errors' % name, not pg.errors, pg.errors[:3])
        finally:
            pg.close()


with sync_playwright() as p:
    br = p.chromium.launch()
    for w in which:
        print('--', w, flush=True)
        globals()[w](br)
    br.close()
srv.shutdown()
print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
