#!/usr/bin/env python3
"""compose.py K [WORK]: clip K's frames as the Retroid Pocket Duo shows them, placed as MainActivity
places them (arrangeViews, Pane.onLayout, dominusRects, ScreenView: a DS picture as large as fits, its
own shape, no smoothing, the app's default):
  wide      top: the 16:9 game; lower: the map, the panel sliding in from the right (86% wide), the tab
  swapped   top: the game 4:3; lower: as wide
  original  top: the map (the tab on its edge); lower: the game 4:3
  dominus   top: game 4:3 left (1152 wide), the panel top right, the map 2x below it; lower: black
  wideswap  R2 in WIDE: top: the map (the tab on its edge); lower: the 16:9 game
  domswap   R2 in DOMINUS: as dominus with the game and the map in each other's places
  single    top: the 16:9 game, the drawer (DOMINUS's column) sliding in with its tab; lower: black
The panel slides as setPanel does (260 ms, decelerating). Fingers are white discs that fade over a third
of a second. Writes WORK/frames/K/g%04d.png (1920 x 1080), l%04d.png (1280 x 960) and meta.json for
duo_reel.py (the band and the title are added there)."""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

k = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel')
c = clips.by_key(k)
raw, pan = os.path.join(W, k, 'raw'), os.path.join(W, k, 'panel')
out = os.path.join(W, 'frames', k)
os.makedirs(out, exist_ok=True)
for name in os.listdir(out):
    os.remove(os.path.join(out, name))
TW, TH, LW, LH = 1920, 1080, 1280, 960
P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ev = json.load(open(os.path.join(pan, 'events.json')))


def tab_image(w, h, open_):
    """MainActivity.TabView, from tests/tabpreview.html (its drawing ported line for line)"""
    p = os.path.join(W, 'tabs', 'tab_%dx%d_%d.png' % (w, h, open_))
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={'width': w, 'height': h})
            pg.goto('file://' + os.path.join(P, 'tests', 'tabpreview.html') + '?w=%d&h=%d&open=%d' % (w, h, open_))
            pg.wait_for_timeout(100)
            pg.screenshot(path=p, omit_background=True)
            b.close()
    return Image.open(p).convert('RGBA')


def tab_size(h):
    th = max(44, h // 7)
    return max(22, th * 2 // 5), th


def fit(img, w, h):
    s = min(w / img.width, h / img.height)
    iw, ih = round(img.width * s), round(img.height * s)
    cv = Image.new('RGB', (w, h))
    cv.paste(img.resize((iw, ih), Image.NEAREST), ((w - iw) // 2, (h - ih) // 2))
    return cv


def ppm(name):
    return Image.open(os.path.join(raw, name)).convert('RGB')


def panel_png(view, f):
    p = os.path.join(pan, '%s_%04d.png' % (view, f))
    while not os.path.exists(p) and f > 0:
        f -= 1
        p = os.path.join(pan, '%s_%04d.png' % (view, f))
    return Image.open(p).convert('RGB') if os.path.exists(p) else None


NF = clips.n_of(c)


# the panel's slide (setPanel: 260 ms, DecelerateInterpolator) and open state, per view
def slide(view):
    T, opn = [0.0] * NF, [False] * NF
    chg = sorted((e[0], e[2]) for e in ev['open'] if e[1] == view)
    t, target, t0, f0, o = 0.0, 0.0, 0.0, 0, False
    for f in range(NF):
        for fe, o2 in chg:
            if fe == f:
                if f == 0 and c['open'] and view == 'low':
                    t = target = t0 = 1.0
                else:
                    t0, target, f0 = t, 1.0 if o2 else 0.0, f
                o = o2
        x = min(1.0, (f - f0) * (1000 / 30) / 260)
        t = t0 + (target - t0) * (1 - (1 - x) ** 2)
        T[f], opn[f] = t, o
    return T, opn


SL = {v: slide(v) for v in ('low', 'dom', 'drawer')}


def with_panel(base, view, f, top):
    """the panel over a display from the right, the tab on its edge (Pane.onLayout); no tab while the menu is
    up (MainActivity: the tab shows only when started and the menu shut)"""
    w, h = base.size
    T, opn = SL[view]
    pw = int(w * 0.86)
    x = int(w - pw * T[f])
    out = base.convert('RGBA')
    if T[f] > 0:
        p = panel_png(view, f)
        if p is not None:
            out.paste(p.resize((pw, h)) if p.size != (pw, h) else p, (x, 0))
    if not clips.menu_shown(c, f):
        tw, th = tab_size(h)
        out.alpha_composite(tab_image(tw, th, 1 if opn[f] else 0), (x - tw, (h - th) // 2))
    return out.convert('RGB'), x


# the reel's caption (clip 'caption'): the SCREENS mode or BORDERS style on screen, at the top display's upper
# left in the game's 8 px font (font.py), gold on a dark plate. Kept left of x 255: in WIDE the HUD starts
# about 264 px in; in SWAPPED and ORIGINAL that strip is the black beside the 4:3 picture, in DOMINUS the black
# above the game. Not drawn by the app: the README says so.
_font = []


def text_mask(s):
    if not _font:
        _font.append(Image.open(os.path.join(W, 'font', 'font.png')).convert('RGBA'))
        _font.append(json.load(open(os.path.join(W, 'font', 'glyphs.json'))))
    src, gl = _font
    x, parts = 0, []
    for ch in s:
        g = gl.get(ch)
        if ch == ' ' or not g:
            x += 4
            continue
        parts.append((x, g, min(8, g[2] + 1)))
        x += g[2] + 1
    im = Image.new('RGBA', (max(1, x - 1), 8), (0, 0, 0, 0))
    for px, g, cw in parts:
        im.alpha_composite(src.crop((g[0], g[1], g[0] + cw, g[1] + 8)), (px, 0))
    return im.split()[3]


def caption_plate(text, maxw=212):
    """lines at 4x (3x if a word won't fit), wrapped at spaces to maxw"""
    for sc in (4, 3):
        lines, cur = [], ''
        for word in text.split(' '):
            t = (cur + ' ' + word).strip()
            if cur and text_mask(t).width * sc > maxw:
                lines.append(cur)
                cur = word
            else:
                cur = t
        lines.append(cur)
        if all(text_mask(t).width * sc <= maxw for t in lines):
            break
    pad, gap = 12, 8
    masks = [text_mask(t).resize((text_mask(t).width * sc, 8 * sc), Image.NEAREST) for t in lines]
    w = max(m.width for m in masks) + 2 * pad + sc
    h = len(masks) * 8 * sc + (len(masks) - 1) * gap + 2 * pad + sc
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=(10, 8, 20, 200), outline=(74, 64, 110, 255), width=2)
    y = pad
    for m in masks:
        for off, rgb in ((sc - 1, (20, 10, 4)), (0, (245, 200, 74))):
            ink = Image.new('RGBA', m.size, rgb + (255,))
            ink.putalpha(m)
            im.alpha_composite(ink, (pad + off, y + off))
        y += 8 * sc + gap
    return im


_plates = {}


def caption_at(f):
    if c.get('caption') == 'mode':
        name = lambda g: clips.MODE_NAME[clips.layout_at(c, g)]
    elif c.get('caption') == 'border':
        name = lambda g: clips.BORDER_NAME[clips.border_at(c, g)]
    else:
        return None, 1
    t, f0 = name(f), f
    while f0 > 0 and name(f0 - 1) == t:
        f0 -= 1
    if t not in _plates:
        _plates[t] = caption_plate(t)
    return _plates[t], 1.0 if f0 == 0 else min(1.0, (f - f0 + 1) / 6)   # a new name fades in over 6 frames


def with_caption(top, f):
    p, a = caption_at(f)
    if p is None:
        return top
    if a < 1:
        p = p.copy()
        p.putalpha(p.split()[3].point(lambda v: int(v * a)))
    t = top.convert('RGBA')
    t.alpha_composite(p, (18, 18))
    return t.convert('RGB')


def finger(img, x, y, age, drag=False):
    t = 0 if drag else age / 11
    if t >= 1:
        return img
    o = Image.new('RGBA', img.size, (0, 0, 0, 0))
    r, a = 26 + 30 * t, int(210 * (1 - t))
    ImageDraw.Draw(o).ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a // 2), outline=(255, 255, 255, a), width=5)
    return Image.alpha_composite(img.convert('RGBA'), o).convert('RGB')


menu_dir = os.path.join(W, k, 'menu')
for f in range(NF):
    mode = clips.layout_at(c, f)
    g = clips.gframe(c, f)
    if g is None:   # the launcher: the menu over the top display, nothing on the lower one yet
        Image.open(os.path.join(menu_dir, 'm%04d.png' % f)).convert('RGB').save(os.path.join(out, 'g%04d.png' % f), compress_level=1)
        Image.new('RGB', (LW, LH)).save(os.path.join(out, 'l%04d.png' % f), compress_level=1)
        continue
    wide = ppm('w%04d.ppm' % g)
    game43 = ppm('s%04d_bot.ppm' % g)
    mp = ppm('s%04d_top.ppm' % g)
    px = None          # the panel's left edge on the display that holds it, for fingers
    pdisp = 'low'
    if mode in ('wide', 'swapped'):
        top = fit(wide if mode == 'wide' else game43, TW, TH)
        low, px = with_panel(fit(mp, LW, LH), 'low', f, False)
    elif mode == 'original':
        top, px = with_panel(fit(mp, TW, TH), 'low', f, True)
        low, pdisp = fit(game43, LW, LH), 'top'
    elif mode == 'wideswap':   # R2 in WIDE: the map and the panel's tab up top, the game below at 16:9
        top, px = with_panel(fit(mp, TW, TH), 'low', f, True)
        low, pdisp = fit(wide, LW, LH), 'top'
    elif mode in ('dominus', 'domswap'):   # domswap: R2 in DOMINUS, game and map trade rectangles
        sw = mode == 'domswap'
        top = Image.new('RGB', (TW, TH))
        top.paste(fit(mp if sw else game43, 1152, TH), (0, 0))
        p = panel_png('dom', f)
        if p is not None:
            top.paste(p, (1152, 0))
        top.paste(fit(game43 if sw else mp, 768, 384), (1152, 696))
        low, px, pdisp = Image.new('RGB', (LW, LH)), 1152, 'top'
    else:  # single: the drawer, DOMINUS's column wide, over the 16:9 game
        T, opn = SL['drawer']
        top = fit(wide, TW, TH).convert('RGBA')
        x = int(TW - 768 * T[f])
        if T[f] > 0:
            p = panel_png('drawer', f)
            if p is not None:
                top.paste(p, (x, 0))
        tw, th = tab_size(TH)
        top.alpha_composite(tab_image(tw, th, 1 if opn[f] else 0), (x - tw, (TH - th) // 2))
        top = top.convert('RGB')
        low, px, pdisp = Image.new('RGB', (LW, LH)), x, 'top'
    # fingers on the panel (and on the tab)
    for fe, view, fx, fy, kind in ev['fingers']:
        age = f - fe
        if age < 0 or age >= 11 or (kind == 'drag' and age != 0):
            continue
        if kind == 'tab':
            disp_h = LH if pdisp == 'low' else TH
            tw, th = tab_size(disp_h)
            T, _ = SL[view]
            pw = int((LW if pdisp == 'low' else TW) * 0.86)
            xx = int((LW if pdisp == 'low' else TW) - pw * T[fe]) - tw // 2
            fx, fy = xx, disp_h // 2
        else:
            fx, fy = fx + (px or 0), fy
        if pdisp == 'low':
            low = finger(low, fx, fy, age, kind == 'drag')
        else:
            top = finger(top, fx, fy, age, kind == 'drag')
    top = with_caption(top, f)
    if clips.menu_shown(c, f):   # the pause menu covers the top display (the game paused under it)
        top = Image.open(os.path.join(menu_dir, 'm%04d.png' % f)).convert('RGB')
    top.save(os.path.join(out, 'g%04d.png' % f), compress_level=1)
    low.save(os.path.join(out, 'l%04d.png' % f), compress_level=1)
json.dump({'frames': NF, 'still': c['still'], 'aspect': [1.778] * NF}, open(os.path.join(out, 'meta.json'), 'w'))
print('%s: composed %d frames' % (k, NF))
