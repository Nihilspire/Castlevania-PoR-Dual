#!/usr/bin/env python3
"""dominusmock.py GAME.ppm MAP.ppm PANEL.png OUT.png [--swap] [--drawer=T] [--size=WxH]: the one-display
layouts as MainActivity lays them out (default the Duo's top display, 1920 x 1080).
  DOMINUS (dominusRects, 0.61's): the game (DS lower screen) on the left at 4:3, as large as fits in 60% of the
  width, the map (DS upper screen) at the top right, the panel at the bottom right, half the height each;
  --swap (R2): the game and the map trade rectangles.
  WIDE SINGLE SCREEN (--drawer=T, T from 0 shut to 1 open; GAME is then the 16:9 wide shot): the game
  fills the display (with --swap, R2, the map does), the panel alone slides in from the right,
  DOMINUS's column wide and the display's height (PANEL should be that size).
  --off: SETTINGS > LINK PANEL: OFF (0.60): DOMINUS (dominusThree, 0.61) is the game on two thirds of the width, the map
  and the status page beside it (PANEL is that page's picture, 256 x 192, or `none`: the map halfway down), and the
  drawer (PANEL isn't read) is the DS screen that isn't filling the display (MainActivity.sideRect, the edge as ScreenView draws it).
Nearest-neighbour scaling as ScreenView draws without SMOOTH PICTURE. The pull tab isn't drawn.
Game art: scratchpad or Renders only."""
import sys
from PIL import Image, ImageDraw

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))
game_p, map_p, panel_p, out = args[:4]
W, H = [int(v) for v in opts.get('size', '1920x1080').split('x')]
swap = 'swap' in opts
drawer = float(opts['drawer']) if 'drawer' in opts else None
off = 'off' in opts

def rects(w, h):          # MainActivity.dominusRects
    gw = min(h * 4 // 3, w * 3 // 5)
    return (0, 0, gw, h), (gw, h // 2, w, h), (gw, 0, w, h // 2)

def three(w, h, page):    # MainActivity.dominusThree
    bh = min(h, w // 2)
    bw, half = bh * 2, bh // 2
    x, y, gw = (w - bw) // 2, (h - bh) // 2, bh * 4 // 3
    my = y if page else y + (bh - half) // 2
    return (x, y, x + gw, y + bh), (x + gw, y + half, x + bw, y + bh), (x + gw, my, x + bw, my + half)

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
panel = None if off else Image.open(panel_p).convert('RGB')
if off and drawer is not None:
    full, side = (mp, game) if swap else (game, mp)
    fit(full, (0, 0, W, H), c)
    scale = max(1, min(4, H // 320))                     # MainActivity.panelScale, sideFrame, sideRect
    f, pw = scale + 1, min(W, max(W - g[2], 256 * scale))
    pw = min(pw, W - 2 * f, (H - 2 * f) * 4 // 3)
    bw, bh = pw + 2 * f, pw * 3 // 4 + 2 * f
    x, y = int(W - bw * drawer), (H - bh) // 2
    if drawer > 0:
        a = round(f * 0.6)
        d = ImageDraw.Draw(c)
        d.rectangle((x, y, x + bw - 1, y + bh - 1), fill=(0xE2, 0xB9, 0x5A))
        d.rectangle((x + a, y + a, x + bw - 1 - a, y + bh - 1 - a), fill=(0x3A, 0x1E, 0x0E))
        fit(side, (x + f, y + f, x + bw - f, y + bh - f), c)
    print('drawer', drawer, 'screen', (x, y, x + bw, y + bh), 'swap' if swap else '')
elif off:
    g, p, m = three(W, H, panel_p != 'none')
    fit(mp if swap else game, g, c)
    fit(game if swap else mp, m, c)
    if panel_p != 'none':
        fit(Image.open(panel_p).convert('RGB'), p, c)
    print('left', g, 'right', m, 'status', p if panel_p != 'none' else '-', 'swap' if swap else '')
elif drawer is not None:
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
