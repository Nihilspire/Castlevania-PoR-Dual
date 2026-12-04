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

Writes outprefix_<tab>.png; with --card, outprefix_card.png (DROPS with that enemy's card picked);
with --flip, outprefix_flip.png (DROPS mid-turn to another place's cards) and outprefix_flipped.png.
Fails on any page error."""
import base64
import http.server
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
    ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return true; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, panel: function(o){ window.__panel = o; },
    minScale: function(){ return %d; }, fixed: function(){ return %s; }, tabSize: function(){ return %d; }
  };
})();
""" % (port, int(opts.get('minscale', '0')), 'true' if opts.get('fixed') == '1' else 'false', int(opts.get('tabsize', '0')))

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
                    r = pg.evaluate(TEXTCHECK)
                    for f in r['bad']:
                        if f not in faults:
                            print('   quest %d: %s' % (k, f)); faults.append('quest %d: %s' % (k, f))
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
print('ok', ', '.join('%s_%s.png' % (out, t) for t in tabs))
