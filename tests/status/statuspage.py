#!/usr/bin/env python3
"""The panel's page with the game's status page in its place (0.61: DOMINUS, LINK PANEL off), in headless Chromium with the
app stood in for: Native.statusPage 0 / 1 / 2, at the rectangles MainActivity.dominusThree gives it on the Duo, the Pocket
S and the Konkr. It fills its rectangle, is the game's page to the pixel, follows the memory, smooths when the DS screens
do, asks for nothing of the panel's meanwhile, and gives the panel back as it was.

python3 statuspage.py [OUTDIR]      OUTDIR: pictures (game art: local only). mkstates.py's USA states are its memory."""
import base64, os, re, sys
from urllib.parse import urlparse, parse_qs
import numpy as np
from playwright.sync_api import sync_playwright
import io
from PIL import Image
W = os.path.expanduser('~/por-work'); LINK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app', 'assets', 'link')
DIR = os.path.join(W, 'status/usa'); ROM = open(os.path.join(W, 'rom.nds'), 'rb').read()
OUT = sys.argv[1] if len(sys.argv) > 1 else None
TYPES = {'.html': 'text/html', '.js': 'application/javascript'}
MOCK = """(function(){ var calls = window.__calls = {};
function get(k, o, l) { var q = new XMLHttpRequest(); q.open('GET', '/' + k + '?o=' + o + '&l=' + l, false); q.send(); return q.responseText; }
var N = { rom: function(o, l){ return get('rom', o, l); }, ram: function(a, l){ return get('ram', a, l); }, romReady: function(){ return true; },
  playing: function(){ return !!window.__link; }, dual: function(){ return true; }, version: function(){ return 'test'; }, panel: function(){},
  minScale: function(){ return window.__min; }, fixed: function(){ return true; }, tabSize: function(){ return 0; }, boss: function(){ return '[]'; },
  bossOpens: function(){ return true; }, panelOpen: function(){ return false; }, plan: function(){ return 'null'; }, run: function(){ return 'null'; },
  statusPage: function(){ return window.__page | 0; } };
window.Native = {}; Object.keys(N).forEach(function(k){ window.Native[k] = function(){ calls[k] = (calls[k] || 0) + 1; return N[k].apply(null, arguments); }; }); })();"""
now = {'ram': b''}
def serve(route):
    u = urlparse(route.request.url); q = parse_qs(u.query)
    if u.path in ('/rom', '/ram'):
        o, l = int(q['o'][0]), int(q['l'][0])
        body = base64.b64encode(ROM[o:o + l]).decode() if u.path == '/rom' else now['ram'][o - 0x02000000:o - 0x02000000 + l].hex()
        return route.fulfill(status=200, body=body, content_type='text/plain')
    f = os.path.join(LINK, os.path.basename(u.path))
    if not os.path.isfile(f): return route.fulfill(status=404, body='')
    route.fulfill(status=200, body=open(f, 'rb').read(), content_type=TYPES.get(os.path.splitext(f)[1], 'text/plain'))
def ppm(p):
    d = open(p, 'rb').read(); m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', d); w, h = int(m[1]), int(m[2])
    return np.frombuffer(d, np.uint8, w * h * 3, m.end()).reshape(h, w, 3)
def state(i): return open('%s/%d.bin' % (DIR, i), 'rb').read(), ppm('%s/%d_top.ppm' % (DIR, i))
n = [0, 0]
def ok(c, what):
    n[0] += 1
    if not c: n[1] += 1; print('FAIL ' + what)
def shot(pg): return np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
def scaled(pic, w, h):
    """The picture as Chromium's nearest pixel puts it in w x h: each screen pixel's middle."""
    ys = np.floor((np.arange(h) + .5) * 192 / h - 1e-6).astype(int); xs = np.floor((np.arange(w) + .5) * 256 / w - 1e-6).astype(int)   # a tie: the one before
    return pic[ys][:, xs]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h, dpr, mn in (('Duo', 640, 480, 2.31, 3), ('Pocket S', 853, 640, 3.0, 4), ('Konkr', 320, 240, 1.5, 2), ('1x', 640, 480, 1, 3)):
        c = b.new_context(viewport={'width': round(w / dpr), 'height': round(h / dpr)}, device_scale_factor=dpr)
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/*', serve); pg.add_init_script(MOCK + 'window.__min = %d; window.__page = 1;' % mn)
        now['ram'], game = state(0)
        pg.goto('http://por.test/index.html'); pg.wait_for_timeout(900)
        a = shot(pg); cw, ch = pg.evaluate("[document.getElementById('c').width, document.getElementById('c').height]")
        ok(abs(cw - w) <= 3 and abs(ch - h) <= 3, '%s: the canvas is its rectangle: %s for %s' % (name, (cw, ch), (w, h)))
        k = min(cw / 256, ch / 192); dw, dh = round(256 * k), round(192 * k); x0, y0 = (cw - dw) // 2, (ch - dh) // 2
        ok(cw - dw <= 4 and ch - dh <= 4, '%s: the page fills it: %s of %s' % (name, (dw, dh), (cw, ch)))
        got = a[y0:y0 + dh, x0:x0 + dw]; want = scaled(game, dw, dh)[:got.shape[0], :got.shape[1]]
        off = (got != want).any(axis=2).mean()
        ok(off < (0.0001 if dpr == 1 else 0.06), "%s: the game's page, as the DS screens are drawn (%.2f%% of the pixels off)" % (name, off * 100))
        if OUT: os.makedirs(OUT, exist_ok=True); Image.fromarray(a).save('%s/%s.png' % (OUT, name))
        # nothing of the panel's: only the app's question and the page's own memory
        pg.evaluate('for (var k in __calls) delete __calls[k]'); pg.wait_for_timeout(600)
        calls = pg.evaluate('__calls'); ok(set(calls) <= {'statusPage', 'ram'}, '%s: it asks for the page alone: %s' % (name, calls))
        ok(2 <= calls.get('ram', 0) <= 8, '%s: ten times a second or fewer: %s' % (name, calls))
        draws = pg.evaluate("(function(){ var P = CanvasRenderingContext2D.prototype, o = P.drawImage; window.__d = 0; P.drawImage = function(){ __d++; return o.apply(this, arguments); }; return new Promise(r => setTimeout(() => r(__d), 500)); })()")
        ok(draws == 0, '%s: not drawn again while nothing changes: %d' % (name, draws))
        # the memory changes: so does the page
        now['ram'], game2 = state(12); pg.wait_for_timeout(350)
        a2 = shot(pg); off = (a2[y0:y0 + dh, x0:x0 + dw] != scaled(game2, dw, dh)[:got.shape[0], :got.shape[1]]).any(axis=2).mean()
        ok((a2 != a).any() and off < (0.0001 if dpr == 1 else 0.06), '%s: it follows the memory (%.2f%% off)' % (name, off * 100))
        # taps do nothing
        pg.mouse.click(w / dpr / 2, h / dpr / 2); pg.mouse.click(20, 8); pg.wait_for_timeout(120)
        ok((shot(pg) == a2).all(), '%s: a tap does nothing' % name)
        # smoothed with the DS screens
        pg.evaluate('window.__page = 2; relayout()'); pg.wait_for_timeout(300); a3 = shot(pg)
        ok((a3 != a2).any() and len(np.unique(a3.reshape(-1, 3), axis=0)) > 2 * len(np.unique(a2.reshape(-1, 3), axis=0)) or dpr == 1.5, '%s: smoothed when they are' % name)
        # and the panel comes back, at its own scale
        pg.evaluate('window.__page = 0; window.__link = true; relayout()'); pg.wait_for_timeout(500)
        s = pg.evaluate('__test.state()'); names = pg.evaluate('__test.names()')
        ok(s['S'] >= mn and any(x.startswith('tab:') for x in names), '%s: the panel again: %dx, %s' % (name, s['S'], names[:4]))
        pg.evaluate('window.__page = 1; window.__link = false'); pg.wait_for_timeout(350)
        ok((shot(pg) == a2).all(), '%s: and the page again, without a word from the app' % name)
        # another ROM picked: its page, not the last one's
        pg.evaluate('romChanged()'); pg.wait_for_timeout(700)
        ok((shot(pg) == a2).all(), '%s: CHANGE ROM reads it again' % name)
        ok(not errs, '%s: no page errors: %s' % (name, errs[:3])); c.close()
    b.close()
print('status page in the panel: %d checks, %d failed' % tuple(n)); sys.exit(1 if n[1] else 0)
