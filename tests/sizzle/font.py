#!/usr/bin/env python3
"""font.py [WORK]: the game's 8 px font (/font/LD_font_u8.DAT, read by the panel's own por.js from the ROM)
as a sheet for duo_reel.py's band titles: WORK/font/font.png (a glyph every 16 px, ink grey 170, which
duo_reel's tint turns into the title's gold exactly) and glyphs.json {char: [x, y, advance - 1, 0]}, each x
already moved to the glyph's first lit column, as ART.text draws it. Game art: it stays in WORK (WSL)."""
import base64
import http.server
import json
import os
import sys
import threading
import urllib.parse

from PIL import Image
from playwright.sync_api import sync_playwright

W = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/por-work/reel')
P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rom = open(os.path.expanduser('~/por-work/rom.nds'), 'rb').read()


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        off, n = int(q['off'][0]), int(q['len'][0])
        body = base64.b64encode(rom[off:off + n]) if self.path.startswith('/rom') and off + n <= len(rom) else b''
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
MOCK = """window.Native = { rom: function(o, n){ var x = new XMLHttpRequest();
  x.open('GET', 'http://127.0.0.1:%d/rom?off=' + o + '&len=' + n, false); x.send(); return x.responseText; },
  romReady: function(){ return false; } };""" % srv.server_address[1]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.set_content('<html><body></body></html>')
    pg.evaluate(MOCK)
    pg.add_script_tag(path=os.path.join(P, 'app', 'assets', 'link', 'por.js'))
    g = pg.evaluate("""(function(){ POR.load(); var f = POR.font8(), o = {};
      for (var c in f) o[c] = { rows: Array.from(f[c].rows), left: f[c].left, w: f[c].w }; return o; })()""")
    b.close()
srv.shutdown()

os.makedirs(os.path.join(W, 'font'), exist_ok=True)
codes = sorted(int(c) for c in g if 0x21 <= int(c) < 0x7F)
sheet = Image.new('RGBA', (16 * 16, 16 * ((len(codes) + 15) // 16)), (0, 0, 0, 0))
out = {}
for i, c in enumerate(codes):
    e, x0, y0 = g[str(c)], (i % 16) * 16, (i // 16) * 16
    for r in range(8):
        for col in range(8):
            if (e['rows'][r] >> (7 - col)) & 1:
                sheet.putpixel((x0 + col, y0 + r), (170, 170, 170, 255))
    out[chr(c)] = [x0 + e['left'], y0, e['w'] - 1, 0]
sheet.save(os.path.join(W, 'font', 'font.png'))
json.dump(out, open(os.path.join(W, 'font', 'glyphs.json'), 'w'))
print('font: %d glyphs, %s' % (len(out), os.path.join(W, 'font')))
