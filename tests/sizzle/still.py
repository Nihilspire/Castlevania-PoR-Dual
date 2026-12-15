#!/usr/bin/env python3
"""still.py PPM W H OUT: one picture of WIDE SINGLE SCREEN on a single W x H display, from a take's wide frame
(game.py's w%04d.ppm), laid out as MainActivity lays it out there with the drawer shut, in play:
  - the width a side: wideFit(W, H), e = (192 W / H - 256) / 2, the first of WIDE_FITS (43 32 26 16 0) not past e + 2;
    the take must have been filmed at that width (game.py's clip key `wide`, 43 when not given)
  - the game view fills the display ({0, 0, W, H}); ScreenView draws the picture as large as fits, its own shape,
    no smoothing (SMOOTH PICTURE OFF, the default)
  - the pull tab on the display's right edge (the drawer's x = W while shut), the size TabBox.drawnSize(H) gives,
    drawn by tests/tabpreview.html
The app's OSD, cards and boss bars aren't drawn (none in the picture asked for so far). Prints what it used.
Game art: OUT stays on the PC (..\\Renders)."""
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

ppm, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
WIDE_FITS = (43, 32, 26, 16, 0)


def wide_fit(w, h):
    e = (192.0 * w / h - 256) / 2
    for f in WIDE_FITS:
        if f <= e + 2:
            return f
    return 0


g = Image.open(ppm).convert('RGB')
f = wide_fit(W, H)
if g.size != (256 + 2 * f, 192):
    sys.exit('the take is %d x %d; a %d x %d display wants WIDE %d (%d x 192)' % (g.width, g.height, W, H, f, 256 + 2 * f))
s = min(W / g.width, H / g.height)
iw, ih = round(g.width * s), round(g.height * s)
screen = Image.new('RGBA', (W, H), (0, 0, 0, 255))
screen.paste(g.resize((iw, ih), Image.NEAREST), ((W - iw) // 2, (H - ih) // 2))

th = max(44, H // 7)                 # TabBox.drawnSize
tw = max(22, th * 2 // 5)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': tw, 'height': th})
    pg.goto('file://' + os.path.join(P, 'tests', 'tabpreview.html') + '?w=%d&h=%d&open=0' % (tw, th))
    pg.wait_for_timeout(100)
    tab = pg.screenshot(omit_background=True)
    b.close()
import io  # noqa: E402
screen.alpha_composite(Image.open(io.BytesIO(tab)).convert('RGBA'), (W - tw, (H - th) // 2))
screen.convert('RGB').save(out, optimize=True)
print('display %d x %d: WIDE %d a side (%d x 192), picture %d x %d at %.4fx from (%d, %d), tab %d x %d at (%d, %d)' % (
    W, H, f, g.width, iw, ih, s, (W - iw) // 2, (H - ih) // 2, tw, th, W - tw, (H - th) // 2))
