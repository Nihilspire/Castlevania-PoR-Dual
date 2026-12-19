#!/usr/bin/env python3
"""cardsmall.py ROM DUMPDIR [CREDITSDIR]: THE END card shrinking after SAVE in WIDE SINGLE SCREEN (0.44, the Dual
Playbook's "Single screen: the end card shrinks after it's signed", after Wario Land 2 Dual's tests/cardsmalltest.py).
WSL python3; about a minute.

The panel page in headless Chromium at the sizes MainActivity gives it on a single display in WIDE SINGLE SCREEN
(the drawer: DOMINUS's column or 256 page columns, whichever is wider, at panelScale; the small box: compactSize,
4:3 at 30% of the height), fed mkending.py's dumps (DUMPDIR, as endtest.py) through a stand-in Native that records
panel() and panelCompact() and answers panelOn(). For the Duo's top display (1920 x 1080), the Konkr (960 x 640)
and a 1440p handheld (2560 x 1440):
  - the ending opens the card in the drawer; signed and SAVEd, the page asks for the small box and is kept
  - in the box: no buttons, one tap over all of it; the time, the date and the signature; through the credits
  - a tap on the box asks for the drawer again: the whole card back, saved, with CLOSE
Then: the credits ending with the box up closes the card and the panel; the app shutting the panel (the tab, LINK
PANEL, BACK, the pause menu: onPanelShut) closes the card and holds it shut through the ending; with the panel not a
drawer over the game (panelOn false: a second display, DOMINUS) SAVE keeps the whole card. 0.54: signed on the pad (the
whole drawer), SAVE there collapses it and shrinks; the panel opened again during the ending brings the card back whole.

With CREDITSDIR (creditshot.py's pictures): a picture of the whole display per size, the credits as ScreenView draws
them (WIDE at the display's shape, as large as fits, no smoothing), the drawer before SAVE and the box after, with the
pull tab, and how much of the game's picture each covers. 0.57: the pad over the whole display (panelFull), SAVE there
straight to the small box. Pictures (game art) to ../Renders/endcard-small-0.57 (OUT= elsewhere)."""
import base64, glob, http.server, io, os, re, sys, threading, urllib.parse
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '..'))
PAGE = os.path.join(P, 'app', 'assets', 'link')
OUT = os.environ.get('OUT') or os.path.normpath(os.path.join(P, '..', 'Renders', 'endcard-small-0.57'))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
rom = open(args[0], 'rb').read()
D = args[1]
CRED = args[2] if len(args) > 2 else None
os.makedirs(OUT, exist_ok=True)
fails = []
WIDE_FITS = (43, 32, 26, 16, 0)


def check(name, ok, info=''):
    print('%s %s%s' % ('PASS' if ok else 'FAIL', name, '  (%s)' % (info,) if info != '' else ''), flush=True)
    if not ok:
        fails.append(name)


def one(pat):
    f = sorted(glob.glob(os.path.join(D, pat)))
    if not f:
        sys.exit('cardsmall: no %s in %s (run mkending.py)' % (pat, D))
    return open(f[len(f) // 2], 'rb').read()


def jround(x): return int(x + 0.5)   # Java's Math.round for these positive sizes


# MainActivity, as it lays out one display in WIDE SINGLE SCREEN
def panel_scale(h): return max(1, min(4, h // 320))   # 4 since 0.50
def drawer_w(w, h):
    gw = min(h * 4 // 3, w * 3 // 5)                       # dominusRects: the game, then the column
    return min(w, max(w - gw, 256 * panel_scale(h)))       # Pane.rectOf: at least PANEL_COLS of the panel's columns
def compact_size(w, h):
    ch = max(1, min(jround(h * 0.3), jround(w / 3 * 3 / 4)))
    return jround(ch * 4 / 3), ch
def wide_fit(w, h):
    e = (192.0 * w / h - 256) / 2
    return next((f for f in WIDE_FITS if f <= e + 2), 0)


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
  window.__panel = null; window.__calls = []; window.__over = %%s;
  window.__stopPoll = true;   // the test polls (__test.poll) after each new dump
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); }, ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return true; }, dual: function(){ return true; },
    version: function(){ return 'test'; },
    panel: function(o){ window.__panel = o; __calls.push('panel ' + o); },
    // MainActivity.LinkBridge (0.44): the panel a drawer over the game and open; the small box asked for
    panelOn: function(){ return window.__over && window.__panel !== false; },
    panelCompact: function(o){ if (o) window.__full = false; __calls.push('compact ' + o); },
    panelFull: function(o){ window.__full = o; __calls.push('full ' + o); },   // 0.57: the pad over the whole display
    saveCards: function(j){ window.__cards = JSON.parse(j); },   // 0.54: no THE END tab
    minScale: function(){ return %%d; }, fixed: function(){ return false; }, devUsed: function(){ return false; }
  };
})();
""" % srv.server_address[1]
# the page with the plain font instead of the ROM's (the picture for the chat: no game art in it)
NOART = """Object.defineProperty(window, 'ART', { configurable: true,
  get: function(){ return window.__art; }, set: function(v){ if (v) v.init = function(){ return false; }; window.__art = v; } });"""


class Page:
    def __init__(self, b, size, minscale, over=True, plain=False, full=None):
        self.errors, self.size, self.full = [], size, full or size   # full: the display (0.57)
        self.pg = b.new_page(viewport={'width': size[0], 'height': size[1]})
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)))
        self.pg.on('console', lambda m: self.errors.append('console: ' + m.text) if m.type == 'error' else None)
        self.pg.add_init_script(MOCK % ('true' if over else 'false', minscale))
        if plain:
            self.pg.add_init_script(NOART)
        self.pg.goto('file://' + os.path.join(PAGE, 'index.html'))
        self.pg.wait_for_timeout(2500)
        self.ev('localStorage.clear()')
        self.pg.reload(); self.pg.wait_for_timeout(2500)

    def ev(self, js): return self.pg.evaluate(js)
    def feed(self, ram): RAM['cur'] = ram; self.ev('__test.poll()')
    def end(self): return self.ev('__test.end()')
    def names(self): return self.ev('__test.names()')
    def calls(self): return self.ev('__calls')
    def resize(self, w, h): self.pg.set_viewport_size({'width': w, 'height': h}); self.pg.wait_for_timeout(300)
    def tap(self, name):
        ok = self.ev('__test.tap(%r)' % name)
        if not ok:
            print('   (no button %s: %s)' % (name, self.names()))
        self.fit()
        return ok
    def fit(self):
        """The app's answer to panelFull: the panel the whole display, or the drawer again."""
        w, h = self.full if self.ev('window.__full === true') else self.size
        if self.pg.viewport_size != {'width': w, 'height': h}: self.resize(w, h)
    def sign(self):
        x, y, w, h = self.ev('__test.layout()')['sig']         # 0.54: a touch on the field opens the pad
        self.pg.mouse.click(x + w / 2, y + h / 2); self.pg.wait_for_timeout(300); self.fit()
        l = self.ev('__test.layout()'); x, y, w, h = l['sig']
        m = self.pg.mouse; m.move(x + w * .12, y + h * .6); m.down()
        for i in range(1, 30): m.move(x + w * (.12 + i * .025), y + h * (.6 - .3 * ((i % 7) / 7.0)))
        m.up(); self.ev('__test.poll()')
    def shot(self, path=None):
        png = self.pg.screenshot()
        if path:
            open(path, 'wb').write(png)
        return Image.open(io.BytesIO(png)).convert('RGB')
    def close(self): self.pg.close()


def tab_picture(b, h, open_):
    th = max(44, h // 7); tw = max(22, th * 2 // 5)        # TabBox.drawnSize
    pg = b.new_page(viewport={'width': tw, 'height': th})
    pg.goto('file://' + os.path.join(P, 'tests', 'tabpreview.html') + '?w=%d&h=%d&open=%d' % (tw, th, 1 if open_ else 0))
    pg.wait_for_timeout(100)
    im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')
    pg.close()
    return im


def screen(b, W, Hh, game, panel_im, px, py, plain=False):
    """The whole display: the game view filling it (ScreenView: the picture as large as fits, no smoothing), the
    Link WebView at (px, py), the tab on its left edge. Returns the picture and the game picture's rectangle."""
    scr = Image.new('RGBA', (W, Hh), (0, 0, 0, 255))
    s = min(W / game.width, Hh / game.height)
    iw, ih = round(game.width * s), round(game.height * s)
    gx, gy = (W - iw) // 2, (Hh - ih) // 2
    scr.paste(game.resize((iw, ih), Image.NEAREST), (gx, gy))
    scr.paste(panel_im, (px, py))
    t = tab_picture(b, Hh, True)
    scr.alpha_composite(t, (px - t.width, (Hh - t.height) // 2))
    return scr.convert('RGB'), (gx, gy, iw, ih)


def covered(pic, x, y, w, h):
    gx, gy, gw, gh = pic
    ox = max(0, min(gx + gw, x + w) - max(gx, x)); oy = max(0, min(gy + gh, y + h) - max(gy, y))
    return ox * oy / float(gw * gh)


def placeholder(w):
    """No game art: the game's picture as a flat panel the credits' shape, with a label."""
    from PIL import ImageDraw
    im = Image.new('RGB', (256 + 2 * w, 192), (52, 58, 72))
    dr = ImageDraw.Draw(im)
    dr.rectangle([w, 0, w + 255, 191], fill=(70, 78, 96))
    for i, t in enumerate(('GAME PICTURE', '(THE CREDITS)')):
        tw_ = dr.textlength(t)
        dr.text(((im.width - tw_) / 2, 84 + 12 * i), t, fill=(200, 205, 215))
    return im


SIZES = (('duo', 1920, 1080), ('konkr', 960, 640), ('1440p', 2560, 1440))


def shrink(b):
    play, epi, cred, after = one('play_*.bin'), one('epi_*.bin'), one('cred_*.bin'), one('after_*.bin')
    for name, W, Hh in SIZES:
        sc, dw, (cw, ch) = panel_scale(Hh), drawer_w(W, Hh), compact_size(W, Hh)
        print('-- %s %d x %d: drawer %d x %d at %dx, small box %d x %d' % (name, W, Hh, dw, Hh, sc, cw, ch))
        pg = Page(b, (dw, Hh), sc, full=(W, Hh))
        try:
            pg.feed(play); pg.feed(epi); e = pg.end()
            check('%s: the epilogue opens the card and the drawer' % name, e['open'] and pg.ev('window.__panel') is True, e['open'])
            pg.sign(); pg.shot(os.path.join(OUT, '%s pad.png' % name)); s = pg.ev('__test.layout()')['sig']
            check('%s: signed on the pad, %d x %d of the display' % (name, s[2], s[3]), pg.end()['view'] == 'pad' and s[2] > .95 * W and s[3] > .78 * Hh, s)
            pg.tap('back'); full = pg.shot(os.path.join(OUT, '%s full signed.png' % name)); pg.ev("__test.tap('sign')")
            pg.tap('save'); e = pg.end(); c = pg.calls()
            check('%s: SAVE on the pad keeps it, collapses the pad and asks for the small box' % name, e['saved'] and e['hall'] == 1 and e['compact'] and e['view'] == 'card' and c[-1:] == ['compact true'], (e['saved'], e['hall'], e['compact'], e['view'], c))
            pg.resize(cw, ch)
            st = pg.ev('__test.state()'); nm = pg.names(); l = pg.ev('__test.layout()')
            check('%s: the box %d x %d is a %d x %d page at %dx' % (name, cw, ch, st['W'], st['H'], st['S']), st['S'] == sc, st)
            check('%s: in the box no buttons, one tap over all of it (%s)' % (name, nm),
                  nm == ['small'] and l['small'] and abs(l['small'][2] - cw) < 2 and abs(l['small'][3] - ch) < 2, l['small'])
            th = l['time'][3]
            check('%s: the time %d px tall on the display (%.1f%% of its height)' % (name, th, th * 100.0 / Hh), th >= 0.04 * Hh, th)
            small = pg.shot(os.path.join(OUT, '%s small.png' % name))
            ink = sum(1 for p in small.crop((8, ch // 2, cw - 8, ch - 8)).getdata() if min(p) > 200)
            check('%s: the signature is drawn in the box\'s lower half (%d white px)' % (name, ink), ink > 40, ink)
            pg.feed(cred); e = pg.end()
            check('%s: the credits roll: still the small box' % name, e['open'] and e['compact'] and pg.names() == ['small'], e['compact'])
            pg.pg.mouse.click(cw / 2, ch / 2); pg.pg.wait_for_timeout(200)
            e = pg.end(); c = pg.calls()
            check('%s: a tap on the box asks for the drawer again' % name, not e['compact'] and e['open'] and c[-1:] == ['compact false'], c)
            pg.resize(dw, Hh); nm = pg.names(); e = pg.end()
            check('%s: the whole card back, saved, with CLOSE (%s)' % (name, nm), e['saved'] and 'close' in nm and 'small' not in nm, e['saved'])
            pg.shot(os.path.join(OUT, '%s full again.png' % name))
            check('%s: no page errors' % name, not pg.errors, pg.errors[:3])
            if CRED:
                f = wide_fit(W, Hh)
                shots = sorted(glob.glob(os.path.join(CRED, 'cred_*_w%d.ppm' % f)))
                game = Image.open(shots[min(1, len(shots) - 1)]).convert('RGB')
                before, pic = screen(b, W, Hh, game, full, W - dw, 0)
                after_, _ = screen(b, W, Hh, game, small, W - cw, (Hh - ch) // 2)
                before.save(os.path.join(OUT, '%s screen 1 card.png' % name), optimize=True)
                after_.save(os.path.join(OUT, '%s screen 2 saved small.png' % name), optimize=True)
                cf, cs = covered(pic, W - dw, 0, dw, Hh), covered(pic, W - cw, (Hh - ch) // 2, cw, ch)
                check('%s: the drawer covers %.0f%% of the game\'s picture, the box %.1f%%' % (name, cf * 100, cs * 100), cs < 0.15, cs)
        finally:
            pg.close()


def closing(b):
    play, epi, cred, after = one('play_*.bin'), one('epi_*.bin'), one('cred_*.bin'), one('after_*.bin')
    W, Hh = 960, 640; sc, dw, (cw, ch) = panel_scale(Hh), drawer_w(W, Hh), compact_size(W, Hh)
    pg = Page(b, (dw, Hh), sc, full=(W, Hh))
    try:
        pg.feed(play); pg.feed(epi); pg.sign(); pg.tap('save'); pg.resize(cw, ch)
        pg.feed(after); e = pg.end(); c = pg.calls()
        check('the credits over with the box up: the card goes and the panel shuts', not e['open'] and not e['compact'] and c[-1:] == ['panel false'], c[-3:])
        # the app shuts the panel (the tab, LINK PANEL, BACK, the pause menu): MainActivity.dropCompact
        pg.resize(dw, Hh); pg.ev('window.__panel = true')
        pg.feed(epi); pg.sign(); pg.tap('save'); pg.resize(cw, ch)
        pg.ev('window.__panel = false; onPanelShut()'); e = pg.end()
        check('the panel shut by the app with the box up: the card shut, held through the ending', not e['open'] and not e['compact'] and e['shut'], e)
        pg.feed(cred); e = pg.end()
        check('... the credits go on: it stays shut', not e['open'], e['open'])
        pg.resize(dw, Hh); pg.ev('window.__panel = true; onPanel(true)'); e = pg.end()
        check('0.54: the drawer opened again in the credits: the saved card back, whole', e['open'] and e['saved'] and not e['compact'] and e['strokes'] == 1, e)
        pg.tap('again'); pg.pg.wait_for_timeout(300); pg.tap('back'); pg.tap('close'); e = pg.end()
        check('... CLOSEd: closed, the panel shut', not e['open'] and not e['compact'] and pg.calls()[-1:] == ['panel false'], pg.calls()[-3:])
        pg.feed(after); pg.feed(play); pg.resize(dw, Hh); pg.ev('window.__panel = true; onPanel(true)')
        check('in play after the ending: no card, no THE END tab', not pg.end()['open'] and 'tab:end' not in pg.names(), pg.names())
        check('closing: no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()
    # the panel not a drawer over the game: SAVE keeps the whole card
    pg = Page(b, (640, 480), 0, over=False, full=(744, 480))
    try:
        pg.feed(play); pg.feed(epi); pg.sign(); pg.tap('save'); e = pg.end()
        check('a second display: SAVE keeps the whole card', e['saved'] and not e['compact'] and not any(x.startswith('compact') for x in pg.calls()), pg.calls())
        check('a second display: no page errors', not pg.errors, pg.errors[:3])
    finally:
        pg.close()


def plain(b):
    """The Konkr's and the Duo's displays with no game art (the game's picture a flat panel, the page in its plain
    font), for the chat."""
    play, epi = one('play_*.bin'), one('epi_*.bin')
    for name, W, Hh in SIZES[:2]:
        sc, dw, (cw, ch) = panel_scale(Hh), drawer_w(W, Hh), compact_size(W, Hh)
        pg = Page(b, (dw, Hh), sc, plain=True, full=(W, Hh))
        try:
            pg.feed(play); pg.feed(epi); pg.sign(); pad = pg.shot(); pg.tap('back'); full = pg.shot(); pg.tap('save'); pg.resize(cw, ch); small = pg.shot()
            g = placeholder(wide_fit(W, Hh))
            a, _ = screen(b, W, Hh, g, full, W - dw, 0)
            z, _ = screen(b, W, Hh, g, small, W - cw, (Hh - ch) // 2)
            p_ = pad                                         # 0.57: the whole display
            both = Image.new('RGB', (W, Hh * 3 + 48), (255, 255, 255)); both.paste(p_, (0, 0)); both.paste(a, (0, Hh + 24)); both.paste(z, (0, Hh * 2 + 48))
            both.save(os.path.join(OUT, '%s no game art, pad, card, small.png' % name), optimize=True)
            check('%s no game art: drawn, no page errors' % name, not pg.errors, pg.errors[:3])
        finally:
            pg.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    shrink(b)
    closing(b)
    plain(b)
    b.close()
print('%s: %d failed; pictures in %s' % ('FAIL' if fails else 'ALL PASS', len(fails), OUT))
sys.exit(1 if fails else 0)
