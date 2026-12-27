#!/usr/bin/env python3
"""compose.py K [WORK]: clip K's frames as the Retroid Pocket Duo shows them, placed as MainActivity
places them (arrangeViews, Pane.onLayout, dominusRects, ScreenView: a DS picture as large as fits, its
own shape, no smoothing, the app's default):
  wide      top: the 16:9 game; lower: the map, the panel sliding in from the right (86% wide), the tab
  swapped   top: the game 4:3; lower: as wide
  original  top: the map (the tab on its edge); lower: the game 4:3
  dominus   top: game 4:3 left (1152 wide), the map top right, the panel below it (0.61); lower: black
  wideswap  R2 in WIDE: top: the map (the tab on its edge); lower: the 16:9 game
  domswap   R2 in DOMINUS: as dominus with the game and the map in each other's places
  single    top: the 16:9 game, the drawer (DOMINUS's column) sliding in with its tab; lower: black
One display (the clip's device 'konkr', clips.ONE_SCREEN 960 x 640; 0.40's layout there, Pane.rectOf):
  konkr     WIDE SINGLE SCREEN: the 3:2 game filling the screen, the drawer (512 px, panelScale 2) sliding in
            over its right with the tab on its edge
  konkrswap R2 there: the map in the game's place, as large as fits; the drawer and tab as in konkr
The panel slides as setPanel does (260 ms, decelerating). Fingers are white discs that fade over a third
of a second. Writes WORK/frames/K/g%04d.png (1920 x 1080; one display: its own size), l%04d.png (1280 x 960;
none for one display) and meta.json for duo_reel.py (the band and the title are added there)."""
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
ONE = c.get('device') == 'konkr'
OW, OH = clips.ONE_SCREEN if ONE else (TW, TH)
KD = min(OW, max(OW - min(OH * 4 // 3, OW * 3 // 5), 256 * max(1, min(3, OH // 320))))   # Pane.rectOf's drawer width
P =os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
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


def full_at(f):
    """0.57's pad up: the panel as large as the display it's on (panel.py's events)"""
    o = False
    for fe, _, on in ev.get('full', []):
        if f >= fe:
            o = on
    return o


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


SL = {v: slide(v) for v in ('low', 'dom', 'drawer', 'konkr')}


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


def boss_plate(value):
    """0.39's GIF (a box at the upper left that says which option is on): BOSS HELP's value
    as the menu words it, 'BOSS HELP' over it at 3x in lilac and the value at 4x in gold, wrapped at spaces to 196
    px, so the plate stays in WIDE's left strip (its right edge at about 242, the HUD from about 264)"""
    def line(t, sc):
        m = text_mask(t)
        return m.resize((m.width * sc, 8 * sc), Image.NEAREST)
    words, rows, cur = value.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if cur and text_mask(t).width * 4 > 196:
            rows.append(cur)
            cur = w
        else:
            cur = t
    rows.append(cur)
    masks = [(line('BOSS HELP', 3), 3, (190, 176, 255))] + [(line(t, 4), 4, (245, 200, 74)) for t in rows]
    pad, gap = 12, 8
    w = max(m.width for m, _, _ in masks) + 2 * pad + 4
    h = sum(8 * sc for _, sc, _ in masks) + (len(masks) - 1) * gap + 2 * pad + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=(10, 8, 20, 215), outline=(74, 64, 110, 255), width=2)
    y = pad
    for m, sc, rgb in masks:
        for off, col in ((sc - 1, (20, 10, 4)), (0, rgb)):
            ink = Image.new('RGBA', m.size, col + (255,))
            ink.putalpha(m)
            im.alpha_composite(ink, (pad + off, y + off))
        y += 8 * sc + gap
    return im


_plates = {}


def caption_at(f):
    if c.get('caption') == 'bosshelp':
        t, f0 = clips.BOSS_HELP_NAME[clips.bosshelp_at(c, f)], f
        while f0 > 0 and clips.bosshelp_at(c, f0 - 1) == clips.bosshelp_at(c, f):
            f0 -= 1
        if t not in _plates:
            _plates[t] = boss_plate(t)
        return _plates[t], 1.0 if f0 == 0 else min(1.0, (f - f0 + 1) / 4)
    if c.get('caption') == 'mode':
        name = lambda g: clips.MODE_NAME[clips.layout_at(c, g)]
    elif c.get('caption') == 'border':
        name = lambda g: clips.BORDER_NAME[clips.border_at(c, g)]
    elif c.get('caption'):   # a fixed text (0.31's Europe clip: ROM: EUROPE), from the launcher's CONTINUE on
        name = lambda g: c['caption']
    else:
        return None, 1
    t, f0 = name(f), f
    while f0 > c.get('launch', 0) and name(f0 - 1) == t:
        f0 -= 1
    if t not in _plates:
        _plates[t] = caption_plate(t)
    return _plates[t], 1.0 if f0 == 0 else min(1.0, (f - f0 + 1) / 6)   # a new name fades in over 6 frames


# The app's own messages over the game picture (0.31's clips), drawn as ScreenView draws them, in the Duo's own
# Roboto (/system/fonts/Roboto-Regular.ttf, the variable font Android's DEFAULT and DEFAULT_BOLD come from; pulled
# from the Duo to WORK/fonts). One DS pixel px = the picture's height / 192.
#   OSD (showOsd, 1.5 s): gold DEFAULT_BOLD at 11 px, letter spacing 0.08, on night blue, 36 px under the picture's top
#   card (showCard, 4.5 s): lilac heading 7 px (spacing 0.08), gold bold title 10 px, text 8 px; the picture 32 px at
#   the left; up to 236 px wide, 8 px over the picture's foot, a gold edge
_rf = {}


def roboto(size, bold):
    key = (round(size, 2), bold)
    if key not in _rf:
        from PIL import ImageFont
        f = ImageFont.truetype(os.path.join(W, 'fonts', 'Roboto-Regular.ttf'), size)
        try:
            axes = f.get_variation_axes()
            f.set_variation_by_axes([(700 if bold else 400) if a.get('name', b'') in (b'Weight', 'Weight') else a['default']
                                     for a in axes])
        except Exception:
            pass
        _rf[key] = f
    return _rf[key]


def text_w(s, f, sp):
    """Paint.measureText with letter spacing sp (in pixels a glyph)"""
    return f.getlength(s) + (sp * len(s) if sp else 0)


def draw_text(d, x, base, s, f, sp, fill):
    if not sp:
        d.text((x, base), s, font=f, fill=fill, anchor='ls')
        return
    x += sp / 2
    for ch in s:
        d.text((x, base), ch, font=f, fill=fill, anchor='ls')
        x += f.getlength(ch) + sp


def wrap(s, f, sp, w, mx):
    """ScreenView.wrap: words to lines no wider than w, at most mx, the last ending in ..."""
    out, line = [], ''
    for word in s.split():
        t = word if not line else line + ' ' + word
        if text_w(t, f, sp) <= w:
            line = t
            continue
        if line:
            out.append(line)
        line = word
        while text_w(line, f, sp) > w and len(line) > 1:
            n = len(line)
            while n > 1 and text_w(line[:n], f, sp) > w:
                n -= 1
            out.append(line[:n])
            line = line[n:]
    if line:
        out.append(line)
    if len(out) > mx:
        out = out[:mx]
        last = out[-1]
        while last and text_w(last + '...', f, sp) > w:
            last = last[:-1]
        out[-1] = last.strip() + '...'
    return out


_pics = {}


def card_picture(name):
    if name == 'icon':
        s = json.load(open(clips.RA_SET, encoding='utf-8'))
        p = os.path.join(clips.RA_BADGES, 'g_%s.png' % s['icon'])
    else:
        p = os.path.join(clips.RA_BADGES, 'b_%s.png' % name.split(':', 1)[1])
    if p not in _pics:
        _pics[p] = Image.open(p).convert('RGBA') if os.path.exists(p) else None
    return _pics[p]


def with_messages(img, f, src_w):
    """the OSD and the card over a display's game picture (ScreenView.onDraw: drawOsd, then drawCard)"""
    text, (card, age) = clips.osd_at(c, f), clips.card_at(c, f)
    if not text and not card:
        return img
    w, h = img.size
    s = min(w / src_w, h / 192)
    L, T, R, B = (w - src_w * s) / 2, (h - 192 * s) / 2, (w + src_w * s) / 2, (h + 192 * s) / 2
    px = (B - T) / 192
    o = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    box = (0x0A, 0x09, 0x20, 0xC0)
    gold = (0xE8, 0xC1, 0x5A, 255)
    if text:
        fo = roboto(11 * px, True)
        sp = 0.08 * 11 * px
        tw, pad = text_w(text, fo, sp), 6 * px
        cx, top = (L + R) / 2, T + 36 * px
        d.rectangle([cx - tw / 2 - pad, top, cx + tw / 2 + pad, top + 19 * px], fill=box)
        draw_text(d, cx - tw / 2, top + 14 * px, text, fo, sp, gold)
    if card:
        head, title, desc, picname = card
        fh, ft, fd = roboto(7 * px, False), roboto(10 * px, True), roboto(8 * px, False)
        sph = 0.08 * 7 * px
        pad, cw = 6 * px, min((R - L) - 16 * px, 236 * px)
        pic = card_picture(picname) if picname else None
        im = 32 * px if pic is not None else 0
        gap = pad if pic is not None else 0
        inner = cw - 2 * pad - im - gap
        hl, tl, dl = wrap(head, fh, sph, inner, 1), wrap(title, ft, 0, inner, 2), wrap(desc, fd, 0, inner, 3)
        th = len(hl) * 9 * px + len(tl) * 12 * px + len(dl) * 10 * px
        ch = pad * 2 + max(th, im)
        left, bottom = (L + R) / 2 - cw / 2, B - 8 * px
        top = bottom - ch
        d.rectangle([left, top, left + cw, bottom], fill=box)
        sw = max(1, round(px * 0.75))
        d.rectangle([left - sw / 2, top - sw / 2, left + cw + sw / 2, bottom + sw / 2], outline=gold, width=sw)
        if pic is not None:
            n = round(im)
            o.alpha_composite(pic.resize((n, n), Image.BILINEAR), (round(left + pad), round(top + pad)))
        x, y = left + pad + im + gap, top + pad
        for t in hl:
            draw_text(d, x, y + 7 * px, t, fh, sph, (0xB4, 0xA6, 0xFF, 255))
            y += 9 * px
        for t in tl:
            draw_text(d, x, y + 10 * px, t, ft, 0, gold)
            y += 12 * px
        for t in dl:
            draw_text(d, x, y + 8 * px, t, fd, 0, (0xF2, 0xF0, 0xFF, 255))
            y += 10 * px
    out = img.convert('RGBA')
    out.alpha_composite(o)
    return out.convert('RGB')


# BOSS HP (0.38): the bars ScreenView.drawBosses draws at the top right of the game picture, from BossBars' state
# a film frame (bossfilm.py: the app's own BossWatch and BossBars over the take's RAM). One DS pixel px = the
# picture's height / 192; BossBars.across: right of the partner's portrait (DS x 184 in the middle 256) to 4 px
# short of the edge, at most 124 wide; each bar 17 px tall, 2 apart, from 4 down. The name in gold DEFAULT_BOLD 7 px
# (letter spacing 0.06), the HP (or DEFEATED) at the right in white 7 px, then the track, the pale stretch, the red
BOSS = json.load(open(os.path.join(W, k, 'boss.json'))) if c.get('boss') else None


def with_bosses(img, f, src_w):
    bars = BOSS[f]['b'] if BOSS else []
    if not bars:
        return img
    w, h = img.size
    s = min(w / src_w, h / 192)
    L, T = (w - src_w * s) / 2, (h - 192 * s) / 2
    px = s
    ex = max(0.0, round((src_w - 256) / 2))
    right, left = src_w - 4.0, max(ex + 184.0, src_w - 4.0 - 124.0)
    if right - left < 48:
        left = right - 48
    left, right = L + left * px, L + right * px
    rowH, gap, pad = 17 * px, 2 * px, 3 * px
    fn, fh = roboto(7 * px, True), roboto(7 * px, False)
    sp = 0.06 * 7 * px
    o = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    sw = max(1, round(px * 0.75))
    for row, (name, label, hs, ts, a) in enumerate(bars):
        top = T + 4 * px + row * (rowH + gap)
        bottom = top + rowH
        if a <= 0:
            continue
        al = int(a * 255)
        d.rectangle([left, top, right, bottom], fill=(0x0A, 0x09, 0x20, int(a * 0xC0)))
        d.rectangle([left - sw / 2, top - sw / 2, right + sw / 2, bottom + sw / 2], outline=(0xE8, 0xC1, 0x5A, al), width=sw)
        numw, inner = text_w(label, fh, 0), right - left - 2 * pad
        tight = text_w(name, fn, sp) + 4 * px + numw > inner
        room = inner if tight else inner - numw - 4 * px
        nm = name
        while len(nm) > 1 and text_w(nm, fn, sp) > room:
            nm = nm[:-1]
        draw_text(d, left + pad, top + 8 * px, nm, fn, sp, (0xE8, 0xC1, 0x5A, al))
        draw_text(d, right - pad - numw, top + (15 if tight else 8) * px, label, fh, 0, (0xF2, 0xF0, 0xFF, al))
        bl, br = left + pad, right - pad - (numw + 3 * px if tight else 0)
        bt, bb = top + 11 * px, top + 14 * px
        hpx, trx = bl + (br - bl) * hs, bl + (br - bl) * ts
        d.rectangle([bl, bt, br, bb], fill=(0x2A, 0x0A, 0x12, al))
        if trx > hpx:
            d.rectangle([hpx, bt, trx, bb], fill=(0xF0, 0xD8, 0xA0, al))
        if hpx > bl:
            d.rectangle([bl, bt, hpx, bb], fill=(0xD8, 0x3C, 0x3C, al))
            d.rectangle([bl, bt, hpx, bt + px], fill=(0xF4, 0x7A, 0x6A, al))
    out = img.convert('RGBA')
    out.alpha_composite(o)
    return out.convert('RGB')


# TRACK's box (0.47; ScreenView.drawPin) from what the app's TargetWatch counted (panel.py's pin.json): in the bars' column,
# 4 DS px down with no fight, 21 tall, lilac edge; the name in gold bold 7 px (letter spacing 0.04), what you hold at the
# right; under it the kills (green once a copy came) and the odds where they fit
PIN = json.load(open(os.path.join(W, k, 'pin.json'))) if c.get('plan') else None


def with_pin(img, f, src_w):
    p = PIN[f] if PIN else None
    if not p:
        return img
    w, h = img.size
    px = min(w / src_w, h / 192)
    L, T = (w - src_w * px) / 2, (h - 192 * px) / 2
    ex = max(0.0, round((src_w - 256) / 2))
    right, left = src_w - 4.0, max(ex + 184.0, src_w - 4.0 - 124.0)
    if right - left < 48:
        left = right - 48
    left, right, pad, top = L + left * px, L + right * px, 3 * px, T + 4 * px
    bottom = top + 21 * px
    o = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    sw = max(1, round(px * 0.75))
    d.rectangle([left, top, right, bottom], fill=(0x0A, 0x09, 0x20, 0xC0))
    d.rectangle([left - sw / 2, top - sw / 2, right + sw / 2, bottom + sw / 2], outline=(0xB4, 0xA6, 0xFF, 255), width=sw)
    fn, fh, sp, inner = roboto(7 * px, True), roboto(7 * px, False), 0.04 * 7 * px, right - left - 2 * pad
    name, held, kills, odds, has, got = p

    def cut(s, fo, s0, room):
        if text_w(s, fo, s0) <= room:
            return s
        while len(s) > 1 and text_w(s + '..', fo, s0) > room:
            s = s[:-1]
        return s + '..'
    hw = text_w(held, fh, 0)
    draw_text(d, left + pad, top + 8 * px, cut(name, fn, sp, inner - hw - 4 * px), fn, sp, (0xE8, 0xC1, 0x5A, 255))
    draw_text(d, right - pad - hw, top + 8 * px, held, fh, 0, (0x78, 0xD8, 0x88, 255) if has else (0x78, 0x80, 0xA0, 255))
    kw, ow = text_w(kills, fh, 0), text_w(odds, fh, 0)
    draw_text(d, left + pad, top + 17 * px, cut(kills, fh, 0, inner), fh, 0, (0x78, 0xD8, 0x88, 255) if got else (0xF2, 0xF0, 0xFF, 255))
    if not got and odds and kw + 6 * px + ow <= inner:
        draw_text(d, right - pad - ow, top + 17 * px, odds, fh, 0, (0xB8, 0xC4, 0xE0, 255))
    out = img.convert('RGBA')
    out.alpha_composite(o)
    return out.convert('RGB')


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


# The Sisters by pad (0.59's 28): the ring as ScreenView.drawCursor draws it, from the app's own SisterCursor (sister.json,
# a game frame each), and the reel's own cue under the HUD at the upper left: the right stick as it is pushed, R lit while
# held (the app draws no such thing; the README says so)
SIS = json.load(open(os.path.join(W, k, 'sister.json'))) if c.get('aim') else None
SHIFT = []   # the wide picture's shift at each filmed frame (the driver's wshot lines)
if SIS:
    for line in open(os.path.join(W, k, 'game.log'), errors='replace'):
        if line.startswith('wshot '):
            SHIFT.append(int(line.split()[-1]))
LEAD_RGB = {2: (0xE8, 0xC1, 0x5A), 3: (0x8C, 0xD8, 0xFF)}   # gold for Stella, ice blue for Loretta


def with_cursor(img, f, src_w):
    s = SIS[2 * f]
    if s['a'] <= 0:
        return img
    w, h = img.size
    px = min(w / src_w, h / 192)
    L, T = (w - src_w * px) / 2, (h - 192 * px) / 2
    cx = L + (s['x'] + (src_w - 256) / 2 - (SHIFT[f] if f < len(SHIFT) else 0) + 0.5) * px
    cy = T + (s['y'] + 0.5) * px
    r, q, m = (4 if s['down'] else 6) * px, 4, int(14 * px)       # drawn 4 times as large, then down (anti-aliased)
    x0, y0 = int(cx) - m, int(cy) - m
    o = Image.new('RGBA', (2 * m * q, 2 * m * q), (0, 0, 0, 0))
    X, Y = (cx - x0) * q, (cy - y0) * q
    for p in range(2):                                            # the dark edge, then the colour on it
        lay = Image.new('RGBA', o.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        col = (0x0A, 0x09, 0x20, int(s['a'] * 200)) if p == 0 else LEAD_RGB[s['lead']] + (int(s['a'] * 255),)
        sw = (2.6 if p == 0 else 1.2) * px * q
        e = 0.7 * px if p == 0 else 0
        ro = r * q + sw / 2
        d.ellipse([X - ro, Y - ro, X + ro, Y + ro], outline=col, width=round(sw))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = (r + px - e) * q, (r + 4 * px + e) * q
            d.line([X + dx * a, Y + dy * a, X + dx * b, Y + dy * b], fill=col, width=round(sw))
        rd = ((1.8 if s['down'] else 1) + (0.7 if p == 0 else 0)) * px * q
        d.ellipse([X - rd, Y - rd, X + rd, Y + rd], fill=col)
        o.alpha_composite(lay)
    out = img.convert('RGBA')
    out.alpha_composite(o.resize((2 * m, 2 * m), Image.LANCZOS), (x0, y0))
    return out.convert('RGB')


def with_pad_cue(img, f):
    s = SIS[2 * f]
    gold, dim, ink = (245, 200, 74), (74, 64, 110), LEAD_RGB[s['lead']]
    q, w, h = 3, 330, 206
    o = Image.new('RGBA', (w * q, h * q), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    B = lambda *v: [n * q for n in v]
    d.rounded_rectangle(B(1, 1, w - 2, h - 2), 12 * q, fill=(10, 8, 20, 225), outline=dim + (255,), width=3 * q)
    x, y, R = 70, 66, 50                                          # the stick: its well, and the cap pushed over
    d.ellipse(B(x - R, y - R, x + R, y + R), fill=(24, 20, 44, 255), outline=(150, 140, 200, 255), width=4 * q)
    kx, ky = x + s['sx'] * 24, y + s['sy'] * 24
    on = abs(s['sx']) + abs(s['sy']) > 0.1
    d.ellipse(B(kx - 29, ky - 29, kx + 29, ky + 29), fill=(ink if on else (112, 104, 150)) + (255,), outline=(10, 8, 20, 255), width=4 * q)
    d.ellipse(B(kx - 17, ky - 17, kx + 17, ky + 17), outline=(10, 8, 20, 130), width=3 * q)
    d.rounded_rectangle(B(x - R, 134, x + R, 188), 14 * q, fill=(ink if s['r'] else (24, 20, 44)) + (255,),   # R, lit while held
                        outline=(ink if s['r'] else (150, 140, 200)) + (255,), width=4 * q)
    o = o.resize((w, h), Image.LANCZOS)

    def put(t, sc, tx, ty, rgb, mid=False):
        m = text_mask(t)
        m = m.resize((m.width * sc, 8 * sc), Image.NEAREST)
        t0 = Image.new('RGBA', m.size, rgb + (255,))
        t0.putalpha(m)
        o.alpha_composite(t0, (tx - m.width // 2 if mid else tx, ty))
    put('R', 5, x + 2, 142, (10, 8, 20) if s['r'] else (230, 226, 250), True)
    put('RIGHT', 4, 140, 30, gold)
    put('STICK', 4, 140, 70, gold)
    put('TOUCH', 4, 140, 146, gold if not s['r'] else ink)
    out = img.convert('RGBA')
    out.alpha_composite(o, (22, 112))
    return out.convert('RGB')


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
        if not ONE:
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
    elif mode == 'wideswap':   # R2 in WIDE: the map and the panel's tab up top, the game below at 16:9; since 0.36
        # (wideFit) WIDE fits the view the game is in, the Duo's 4:3 lower display: the game's own 4:3 picture, filling it
        top, px = with_panel(fit(mp, TW, TH), 'low', f, True)
        low, pdisp = fit(game43 if clips.VERSION >= '0.36' else wide, LW, LH), 'top'
    elif mode in ('dominus', 'domswap'):   # domswap: R2 in DOMINUS, game and map trade rectangles
        sw = mode == 'domswap'
        top = Image.new('RGB', (TW, TH))
        top.paste(fit(mp if sw else game43, 1152, TH), (0, 0))
        p = panel_png('dom', f)
        if p is not None:
            top.paste(p, (1152, 540))   # 0.61: the panel under the map, half the column each
        top.paste(fit(game43 if sw else mp, 768, 540), (1152, 0))
        low, px, pdisp = Image.new('RGB', (LW, LH)), 1152, 'top'
        if p is not None and full_at(f):   # 0.57: the signing pad over the whole display
            top, px = p.resize((TW, TH)) if p.size != (TW, TH) else p, 0
    elif mode in ('konkr', 'konkrswap'):   # one display: the game (or R2's map) filling it, the drawer over its right
        T, opn = SL['konkr']
        if mode == 'konkr':   # the game view's own OSD and cards first: the drawer is a view over it
            top = with_messages(with_bosses(fit(wide, OW, OH), f, wide.width), f, wide.width).convert('RGBA')
        else:
            top = fit(mp, OW, OH).convert('RGBA')
        x = int(OW - KD * T[f])
        if T[f] > 0:
            p = panel_png('konkr', f)
            if p is not None:
                top.paste(p, (x, 0))
        if not clips.menu_shown(c, f):   # the tab only while started and the menu shut
            tw, th = tab_size(OH)
            top.alpha_composite(tab_image(tw, th, 1 if opn[f] else 0), (x - tw, (OH - th) // 2))
        top = top.convert('RGB')
        low, px, pdisp = None, x, 'top'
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
        if kind == 'tab' and view == 'konkr':   # the tab's middle on the drawer's edge as it was when tapped
            tw, th = tab_size(OH)
            fx, fy = int(OW - KD * SL['konkr'][0][fe]) - tw // 2, OH // 2
        elif kind == 'tab':
            disp_h = LH if pdisp == 'low' else TH
            tw, th = tab_size(disp_h)
            T, _ = SL[view]
            pw = int((LW if pdisp == 'low' else TW) * 0.86)
            xx = int((LW if pdisp == 'low' else TW) - pw * T[fe]) - tw // 2
            fx, fy = xx, disp_h // 2
        else:
            fx, fy = fx + (px or 0), fy
            if ev.get('full') and full_at(fe) != full_at(f):   # a finger from before the pad opened or folded stays where it was
                fx = fx + (1152 if not full_at(fe) else 0) - (px or 0)
        if pdisp == 'low':
            low = finger(low, fx, fy, age, kind == 'drag')
        else:
            top = finger(top, fx, fy, age, kind == 'drag')
    # the boss bars (0.38), then the app's OSD and RetroAchievements cards (0.31's clips), on whichever display has
    # the game, as ScreenView.onDraw: drawBosses, drawOsd, drawCard
    if SIS and mode == 'wide':   # the ring under the bars and the OSD, as ScreenView.onDraw
        top = with_cursor(top, f, wide.width)
    if mode in ('wide', 'swapped'):
        sw_ = wide.width if mode == 'wide' else 256
        top = with_messages(with_pin(with_bosses(top, f, sw_), f, sw_), f, sw_)
    elif mode in ('original', 'wideswap'):
        lw = wide.width if mode == 'wideswap' and clips.VERSION < '0.36' else 256
        low = with_messages(with_bosses(low, f, lw), f, lw)
    top = with_caption(top, f)
    if SIS:
        top = with_pad_cue(top, f)
    if clips.menu_shown(c, f):   # the pause menu covers the top display (the game paused under it)
        top = Image.open(os.path.join(menu_dir, 'm%04d.png' % f)).convert('RGB')
        if c.get('caption') == 'bosshelp':   # 0.39's GIF: the box stays over the menu, where BOSS HELP is changed
            top = with_caption(top, f)
    top.save(os.path.join(out, 'g%04d.png' % f), compress_level=1)
    if low is not None:
        low.save(os.path.join(out, 'l%04d.png' % f), compress_level=1)
meta = {'frames': NF, 'still': c['still'], 'aspect': [round(OW / OH, 3)] * NF}
if ONE:
    meta['one'] = [OW, OH]   # duo_reel.py: one screen in the frame, no lower display
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'))
print('%s: composed %d frames' % (k, NF))
