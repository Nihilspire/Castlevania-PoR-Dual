#!/usr/bin/env python3
"""The app's status page (app/assets/link/status.js, 0.61) against the game's own, pixel for pixel: the page draws each of
mkstates.py's states from its memory and the ROM in headless Chromium, and the picture must be the upper screen's.

python3 statustest.py [usa|eu] [SHEET.png]     SHEET: the states that differ, game | app | where (game art: local only)"""
import base64, glob, os, re, sys
from urllib.parse import urlparse, parse_qs
import numpy as np
from playwright.sync_api import sync_playwright
W = os.path.expanduser('~/por-work'); LINK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app', 'assets', 'link')
eu = len(sys.argv) > 1 and sys.argv[1] == 'eu'; sheet = sys.argv[2] if len(sys.argv) > 2 else None
DIR = os.path.join(W, 'status', 'eu' if eu else 'usa'); D = 0x3520 if eu else 0
ROM = open(os.path.join(W, 'eu/eu.nds') if eu else os.path.join(W, 'rom.nds'), 'rb').read()
def serve(route):
    q = parse_qs(urlparse(route.request.url).query); o, l = int(q['o'][0]), int(q['l'][0])
    route.fulfill(status=200, body=base64.b64encode(ROM[o:o + l]).decode(), headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/plain'})
def ppm(p):
    d = open(p, 'rb').read(); m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', d); w, h = int(m[1]), int(m[2])
    return np.frombuffer(d, np.uint8, w * h * 3, m.end()).reshape(h, w, 3)
PAGE = """<!DOCTYPE html><meta charset="utf-8"><script>window.Native = { rom: function (o, l) { var q = new XMLHttpRequest();
q.open('GET', 'http://por.test/rom?o=' + o + '&l=' + l, false); q.send(); return q.responseText; } };</script>"""
bad = []; diffs = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('http://por.test/**', serve); pg.set_content(PAGE)
    for f in ('por.js', 'status.js'): pg.add_script_tag(path=os.path.join(LINK, f))
    assert pg.evaluate('POR.load() && STATUS.load()'), ('the page did not load', errs)
    at, n = pg.evaluate('STATUS.want()')
    names = sorted((int(os.path.basename(f)[:-4]) for f in glob.glob(DIR + '/*.bin')))
    for i in names:
        ram = open('%s/%d.bin' % (DIR, i), 'rb').read(); o = at + D - 0x02000000
        pic = pg.evaluate("""h => { var m = Uint8Array.from(atob(h), c => c.charCodeAt(0)), d = STATUS.image(m), s = '';
            for (var i = 0; i < d.length; i += 4096) s += String.fromCharCode.apply(null, d.subarray(i, i + 4096)); return btoa(s); }""",
            base64.b64encode(ram[o:o + n]).decode())
        mine = np.frombuffer(base64.b64decode(pic), np.uint8).reshape(192, 256, 4)[:, :, :3]; game = ppm('%s/%d_top.ppm' % (DIR, i))
        d = (mine != game).any(axis=2)
        if d.any():
            ys, xs = np.nonzero(d); bad.append(i); diffs.append((game, mine, d))
            if len(bad) <= 12: print('state %d (enemy %d): %d pixels, x %d-%d y %d-%d, e.g. %s game %s app %s' % (i, ram[0x02111F4D + D - 0x02000000], d.sum(), xs.min(), xs.max(), ys.min(), ys.max(), (xs[0], ys[0]), game[ys[0], xs[0]], mine[ys[0], xs[0]]))
    b.close()
print('errors:', errs) if errs else None
print('%s: %d of %d states the same as the game to the pixel' % ('EUROPE' if eu else 'USA', len(names) - len(bad), len(names)))
if sheet and diffs:
    from PIL import Image
    s = Image.new('RGB', (3 * 260, min(8, len(diffs)) * 196), (200, 0, 200))
    for r, (g, m, d) in enumerate(diffs[:8]):
        for c, a in enumerate((g, m, np.repeat((d * 255).astype(np.uint8)[:, :, None], 3, 2))): s.paste(Image.fromarray(a.copy()), (c * 260, r * 196))
    s.save(sheet)
sys.exit(1 if bad or errs or not names else 0)
