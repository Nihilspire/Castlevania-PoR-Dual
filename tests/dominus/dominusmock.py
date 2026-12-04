#!/usr/bin/env python3
"""dominusmock.py GAME.ppm MAP.ppm PANEL.png OUT.png [--swap] [--drawer=T] [--size=WxH]: the one-display
layouts as MainActivity lays them out (default the Duo's top display, 1920 x 1080).
  DOMINUS (dominusRects): the game (DS lower screen) on the left at 4:3, as large as fits in 60% of the
  width, the panel at the top right, the map (DS upper screen) below it at a whole multiple of 192 rows;
  --swap (R2): the game and the map trade rectangles.
  WIDE SINGLE SCREEN (--drawer=T, T from 0 shut to 1 open; GAME is then the 16:9 wide shot): the game
  fills the display (with --swap, R2, the map does), the panel alone slides in from the right,
  DOMINUS's column wide and the display's height (PANEL should be that size).
Nearest-neighbour scaling as ScreenView draws without SMOOTH PICTURE. The pull tab isn't drawn.
Game art: scratchpad or Renders only."""
import sys
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))
game_p, map_p, panel_p, out = args[:4]
W, H = [int(v) for v in opts.get('size', '1920x1080').split('x')]
swap = 'swap' in opts
drawer = float(opts['drawer']) if 'drawer' in opts else None

def rects(w, h):          # MainActivity.dominusRects
    gw = min(h * 4 // 3, w * 3 // 5)
    cw = w - gw
    fit = min(cw * 3 // 4, h * 36 // 100)
    mh = (fit // 192) * 192 if fit >= 192 else fit
    return (0, 0, gw, h), (gw, 0, w, h - mh), (gw, h - mh, w, h)

def fit(im, box, canvas):  # ScreenView.place: as large as fits, centred, on black
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    canvas.paste((0, 0, 0), (x0, y0, x1, y1))
    s = min(bw / im.width, bh / im.height)
    w, h = round(im.width * s), round(im.height * s)
    canvas.paste(im.resize((w, h), Image.NEAREST), (x0 + (bw - w) // 2, y0 + (bh - h) // 2))

g, p, m = rects(W, H)
c = Image.new('RGB', (W, H), (0, 0, 0))
game, mp = Image.open(game_p).convert('RGB'), Image.open(map_p).convert('RGB')
panel = Image.open(panel_p).convert('RGB')
if drawer is not None:
    # 0.12: the drawer holds the panel alone, the display's height; --swap (R2) shows the map instead
    # of the game
    fit(mp if swap else game, (0, 0, W, H), c)
    dw = p[2] - p[0]
    x = int(W - dw * drawer)
    p = (x, 0, x + dw, H)
    if drawer > 0:
        c.paste(panel.crop((0, 0, dw, H)), (x, 0))
    print('drawer', drawer, 'panel', p, 'swap' if swap else '')
else:
    if swap:
        g, m = m, g
    fit(game, g, c)
    c.paste(panel.crop((0, 0, p[2] - p[0], p[3] - p[1])), (p[0], p[1]))
    fit(mp, m, c)
    print('game', g, 'panel', p, 'map', m, 'swap' if swap else '')
c.save(out)
