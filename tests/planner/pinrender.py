#!/usr/bin/env python3
"""PLANNER's pin with the boss bars (0.47; the user: "Check to see interaction when a boss HP bar is also up"), drawn
as ScreenView draws them (drawBosses, drawPin, drawOsd) at moments of a made-up fight that the app's own BossBars plays
(TargetWatchTest --pinframes), at WIDE's 4:3, 3:2 and 16:9 widths. The game picture is a plain stand-in (the DS
screen's middle 256 px lighter), so the sheet holds no game art.

  python3 tests/planner/pinrender.py CLASSDIR OUT.png [FONTDIR]

CLASSDIR: TargetWatch, BossBars and TargetWatchTest compiled (planner.sh's). FONTDIR: Roboto-Regular.ttf, the Duo's
system font (default ~/por-work/reel-new/fonts)."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

CLS, OUT = sys.argv[1], sys.argv[2]
FONTS = sys.argv[3] if len(sys.argv) > 3 else os.path.expanduser('~/por-work/reel-new/fonts')
PX = 2                      # screen pixels a DS pixel
CROP = 112                  # DS rows shown from the top (the bars, the pin, the OSD)
WIDTHS = [(256, '4:3'), (288, '3:2'), (342, '16:9')]
PIN = ['Rose Stem Whip', 'HELD 4', 'KILLED 12', '10.36%  AVG 10']
OSD = 'BOSS HINT IN THE LINK PANEL'

frames = json.loads(subprocess.run(['java', '-cp', CLS, 'com.jack.pordual.TargetWatchTest', '--pinframes'],
                                   capture_output=True, text=True, check=True).stdout)
_rf = {}


def roboto(size, bold):
    key = (round(size, 2), bold)
    if key not in _rf:
        f = ImageFont.truetype(os.path.join(FONTS, 'Roboto-Regular.ttf'), size)
        try:
            f.set_variation_by_axes([(700 if bold else 400) if a.get('name', b'') in (b'Weight', 'Weight') else a['default']
                                     for a in f.get_variation_axes()])
        except Exception:
            pass
        _rf[key] = f
    return _rf[key]


def text_w(s, f, sp):
    return f.getlength(s) + (sp * len(s) if sp else 0)


def draw_text(d, x, base, s, f, sp, fill, right=False):
    if right:
        x -= text_w(s, f, sp)
    if not sp:
        d.text((x, base), s, font=f, fill=fill, anchor='ls')
        return
    x += sp / 2
    for ch in s:
        d.text((x, base), ch, font=f, fill=fill, anchor='ls')
        x += f.getlength(ch) + sp


def fit(s, f, sp, w):
    if text_w(s, f, sp) <= w:
        return s
    while len(s) > 1 and text_w(s + '..', f, sp) > w:
        s = s[:-1]
    return s + '..'


def across(w):
    ex = max(0.0, round((w - 256) / 2))
    right, left = w - 4.0, max(ex + 184.0, w - 4.0 - 124.0)
    if right - left < 48:
        left = right - 48
    return left, right


def frame(fr, w, osd):
    px = PX
    img = Image.new('RGBA', (w * px, CROP * px), (24, 26, 38, 255))
    d = ImageDraw.Draw(img)
    ex = round((w - 256) / 2)
    d.rectangle([ex * px, 0, (ex + 256) * px - 1, CROP * px], fill=(40, 44, 62, 255))   # the DS screen's middle
    d.line([(184 + ex) * px, 0, (184 + ex) * px, 6 * px], fill=(90, 96, 120, 255))      # DS x 184
    o = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    l, r = across(w)
    left, right, pad = l * px, r * px, 3 * px
    sw = max(1, round(px * 0.75))
    fn, fh = roboto(7 * px, True), roboto(7 * px, False)
    # the bars (drawBosses)
    for row, (name, label, hs, ts, a) in enumerate(fr['bars']):
        top = 4 * px + row * 19 * px
        bottom = top + 17 * px
        if a <= 0:
            continue
        al = int(a * 255)
        d.rectangle([left, top, right, bottom], fill=(0x0A, 0x09, 0x20, int(a * 0xC0)))
        d.rectangle([left - sw / 2, top - sw / 2, right + sw / 2, bottom + sw / 2], outline=(0xE8, 0xC1, 0x5A, al), width=sw)
        sp = 0.06 * 7 * px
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
    # the pin (drawPin)
    top = fr['pin'] * px
    bottom = top + 21 * px
    d.rectangle([left, top, right, bottom], fill=(0x0A, 0x09, 0x20, 0xC0))
    d.rectangle([left - sw / 2, top - sw / 2, right + sw / 2, bottom + sw / 2], outline=(0xB4, 0xA6, 0xFF, 255), width=sw)
    inner = right - left - 2 * pad
    hw = text_w(PIN[1], fh, 0)
    draw_text(d, left + pad, top + 8 * px, fit(PIN[0], fn, 0.04 * 7 * px, inner - hw - 4 * px), fn, 0.04 * 7 * px, (0xE8, 0xC1, 0x5A, 255))
    draw_text(d, right - pad, top + 8 * px, PIN[1], fh, 0, (0x78, 0xD8, 0x88, 255), right=True)
    kw, ow = text_w(PIN[2], fh, 0), text_w(PIN[3], fh, 0)
    draw_text(d, left + pad, top + 17 * px, fit(PIN[2], fh, 0, inner), fh, 0, (0xF2, 0xF0, 0xFF, 255))
    if kw + 6 * px + ow <= inner:
        draw_text(d, right - pad, top + 17 * px, PIN[3], fh, 0, (0xB8, 0xC4, 0xE0, 255), right=True)
    # the OSD (drawOsd), as a fight starts in WIDE SINGLE SCREEN
    if osd:
        fo, sp = roboto(11 * px, True), 0.08 * 11 * px
        tw = text_w(OSD, fo, sp)
        cx, t = w * px / 2, fr['osd'] * px
        d.rectangle([cx - tw / 2 - 6 * px, t, cx + tw / 2 + 6 * px, t + 19 * px], fill=(0x0A, 0x09, 0x20, 0xC0))
        draw_text(d, cx - tw / 2, t + 14 * px, OSD, fo, sp, (0xE8, 0xC1, 0x5A, 255))
    img.alpha_composite(o)
    return img


GAP, HEAD, LEFTW = 16, 26, 170
cw = [w * PX for w, _ in WIDTHS]
sheet = Image.new('RGB', (LEFTW + sum(cw) + GAP * len(cw), HEAD + len(frames) * (CROP * PX + GAP)), (14, 14, 20))
d = ImageDraw.Draw(sheet)
lab = roboto(15, True)
x = LEFTW
for (w, name), c in zip(WIDTHS, cw):
    d.text((x, 6), '%s  (%d DS px wide)' % (name, w), font=lab, fill=(220, 220, 230))
    x += c + GAP
for i, fr in enumerate(frames):
    y = HEAD + i * (CROP * PX + GAP)
    osd = fr['name'] in ('a boss appears', 'one boss')
    d.text((8, y + 6), fr['name'], font=roboto(14, True), fill=(232, 200, 104))
    d.text((8, y + 26), 'pin top %.1f DS px' % fr['pin'], font=roboto(12, False), fill=(170, 170, 185))
    if osd:
        d.text((8, y + 44), 'with the fight\'s OSD', font=roboto(12, False), fill=(170, 170, 185))
    x = LEFTW
    for (w, _), c in zip(WIDTHS, cw):
        sheet.paste(frame(fr, w, osd).convert('RGB'), (x, y))
        x += c + GAP
sheet.save(OUT)
print('wrote', OUT, sheet.size, [(f['name'], round(f['pin'], 1), len(f['bars'])) for f in frames])
