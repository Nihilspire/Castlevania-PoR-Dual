#!/usr/bin/env python3
"""THE END card (0.16) against the real ending, the panel page in headless Chromium fed RAM dumps the desktop
driver took through the ending (WSL python3; tests/endcard/README.md).

  python3 tests/endcard/endtest.py ROM DUMPDIR [states] [live] [shapes]     (default: all three)
  python3 tests/endcard/endtest.py ROM BADDUMPDIR bad                        (mkbadending.py's run)

DUMPDIR holds the dumps mkending.py made: play_*.bin (Master's Keep after the fight, before the ending),
epi_*.bin (the epilogue), cred_*.bin (the credits), after_*.bin (after them), and seq/NNNN_FFFFFF.bin, every
dump of the run in order. Pictures (game art) go to ../Renders/endcard-0.16 beside the project folder.

states: the card opens in the epilogue with the game's own numbers; CLOSE holds through the credits; a new
        ending opens it again; SAVE unsigned asks for a signature; signed and saved it's kept and goes when
        the credits end; signed and not saved it stays; left blank it goes; THE END tab: the card any time,
        only CLOSE ends it; CARDS: the kept card, read-only, its signature drawn; MAP: the ten maps; the DEV
        mark when the app says a DEV option was used.
live:   every dump of the run in order, a poll each: opens once at the epilogue, up through the credits,
        gone after them.
shapes: the four panel sizes (the lower display, ORIGINAL's top display, DOMINUS's column at 3x, the WIDE
        SINGLE SCREEN drawer at 3x): the field, the date beside it and the buttons in view, no two texts
        meeting, the field big enough for a finger."""
import base64, glob, http.server, os, re, struct, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', '..', 'app', 'assets', 'link')
OUT = os.path.join(HERE, '..', '..', '..', 'Renders', 'endcard-0.16')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
rom = open(args[0], 'rb').read()
D = args[1]
which = args[2:] or ['states', 'live', 'shapes']
os.makedirs(OUT, exist_ok=True)
fails = []


def check(name, ok, info=''):
    print('%s %s%s' % ('PASS' if ok else 'FAIL', name, '  (%s)' % (info,) if info != '' else ''), flush=True)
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
    def __init__(self, b, size=(1100, 960), minscale=0, fixed=False):
        self.errors = []
        self.pg = b.new_page(viewport={'width': size[0], 'height': size[1]})
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)))
        self.pg.on('console', lambda m: self.errors.append('console: ' + m.text) if m.type == 'error' else None)
        self.pg.add_init_script(CLIPTRACK)
        self.pg.add_init_script(MOCK % (minscale, 'true' if fixed else 'false'))
        self.pg.goto('file://' + os.path.abspath(os.path.join(PAGE, 'index.html')))
        self.pg.wait_for_timeout(2500)
        self.ev('localStorage.clear()')
        self.pg.reload(); self.pg.wait_for_timeout(2500)

    def ev(self, js): return self.pg.evaluate(js)
    def feed(self, ram): RAM['cur'] = ram; self.ev('__test.poll()')
    def end(self): return self.ev('__test.end()')
    def tap(self, name):
        ok = self.ev('__test.tap(%r)' % name)
        if not ok:
            print('   (no button %s: %s)' % (name, self.ev('__test.names()')))
        return ok
    def shot(self, name): self.pg.screenshot(path=os.path.join(OUT, name))
    def sign(self):
        l = self.ev('__test.layout()'); x, y, w, h = l['sig']
        m = self.pg.mouse; m.move(x + w * .12, y + h * .6); m.down()
        for i in range(1, 30): m.move(x + w * (.12 + i * .025), y + h * (.6 - .3 * ((i % 7) / 7.0)))
        m.up(); self.ev('__test.poll()')
    def close(self): self.pg.close()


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
        check('... and THE END tab is there', 'tab:end' in pg.ev('__test.names()'))
        pg.feed(cred); e = pg.end()
        check('another ending (its credits): the card opens again', e['open'] and not e['manual'], e)
        check('... the credits alone (no epilogue seen): still the game\'s area 12, Dracula defeated', e['snap']['ending'] == 'good', e['snap']['ending'])
        pg.tap('save'); e = pg.end()
        check('SAVE unsigned: asks for a signature, keeps nothing', e['hall'] == 0 and not e['saved'] and e['msg'], e)
        pg.sign(); e = pg.end()
        check('a finger signs it', e['strokes'] >= 1, e)
        pg.shot('card signed.png')
        pg.tap('save'); e = pg.end()
        check('SAVE: kept (1 signed card)', e['saved'] and e['hall'] == 1, e)
        pg.feed(after); e = pg.end()
        check('credits over: a saved card goes', not e['open'], e)
        pg.feed(epi); pg.sign(); pg.feed(after); e = pg.end()
        check('signed but not saved when the ending is over: it stays', e['open'] and e['strokes'] >= 1, e)
        pg.tap('close')
        pg.feed(epi); pg.feed(cred); pg.feed(after); e = pg.end()
        check('opened and left blank: it goes with the ending', not e['open'], e)
        pg.feed(play)
        check('THE END tab in play', pg.tap('tab:end') and pg.end()['open'] and pg.end()['manual'])
        e = pg.end()
        check('... the file\'s numbers as they stand, "the run so far"', e['snap']['ending'] == '' and e['snap']['time'] == game_numbers(play)['time'], e['snap']['ending'])
        pg.feed(play); pg.feed(play)
        check('... only CLOSE ends it', pg.end()['open'])
        pg.tap('cards'); e = pg.end()
        drawn = pg.ev("""(function(){ var l = __test.layout(), c = document.getElementById('c'), k = c.width / l.vw,
            s = l.sig, d = c.getContext('2d').getImageData(Math.round(s[0]*k)+3, Math.round(s[1]*k)+3, Math.round(s[2]*k)-6, Math.round(s[3]*k)-6).data, n = 0;
            for (var i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i+1] > 200 && d[i+2] > 200) n++; return n; })()""")
        check('CARDS: the kept card, read-only, its signature drawn (%d white px)' % drawn, e['view'] == 'hall' and drawn > 50, e['view'])
        pg.shot('signed card.png')
        pg.sign(); check('... a finger can\'t change it', pg.end()['strokes'] == 0)
        pg.tap('back'); pg.tap('close')
        pg.ev('window.__dev = true'); pg.tap('tab:end'); e = pg.end()
        check('a DEV option used: the card says so', e['snap']['dev'] is True, e['snap']['dev'])
        pg.shot('card dev mark.png'); pg.tap('close')
        check('no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()
    # the Link: the card's own blocks come a round late, so the first look is short and the next poll fills it
    pg = Page(b)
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
    out = os.path.join(HERE, '..', '..', '..', 'Renders', 'badend-0.20')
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
          ((768, 696), 3, True, 'DOMINUS column'), ((768, 1080), 3, False, 'WIDE SINGLE SCREEN drawer')]


def shapes(b):
    epi = one('epi_*.bin')
    for size, ms, fx, name in SHAPES:
        pg = Page(b, size, ms, fx)
        try:
            pg.feed(epi)
            for view in ('card', 'areas'):
                if view == 'areas':
                    pg.tap('map')
                l = pg.ev('__test.layout()'); s, d = l['sig'], l['date']
                nm = '%s %dx%d %s' % (name, size[0], size[1], view)
                inview = lambda r: r[0] >= 0 and r[1] >= 0 and r[0] + r[2] <= l['vw'] + 0.5 and r[1] + r[3] <= l['vh'] + 0.5
                check('%s: a field big enough for a finger (%dx%d px)' % (nm, s[2], s[3]), s[2] >= 400 and s[3] >= 150, s)
                beside = d[0] >= s[0] + s[2] - 1 and abs((d[1] + d[3] / 2) - (s[1] + s[3] / 2)) < s[3] / 2
                check('%s: the date and time right beside the field' % nm, beside, (s, d))
                check('%s: the field, the date and the buttons in view' % nm, inview(s) and inview(d) and all(inview(x['r']) for x in l['btns']) and len(l['btns']) == 4, l['btns'])
                r = pg.ev(TEXTCHECK)
                check('%s: no two texts meeting (%d pieces)' % (nm, r['n']), not r['bad'], r['bad'][:3])
                pg.shot('%s %s %dx%d.png' % (view, name, size[0], size[1]))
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
