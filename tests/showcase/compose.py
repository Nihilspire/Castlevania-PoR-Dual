#!/usr/bin/env python3
"""compose.py OUTDIR: the 0.7 showcase, each shot laid out as the Retroid Pocket Duo shows it: the top
display (1920x1080) above the lower display (1280x960), from the desktop driver's captures (cap/) and
the real panel and menu pages (pages/). Placement follows MainActivity: a DS screen fitted to its
display, no stretch; the panel 86% of its display's width from the right; the tab on the panel's edge
(1/7 of the display's height, 2/5 of that wide); the menu covering the top display."""
import os, sys
from PIL import Image

S = os.path.expanduser('~/por-work/show')
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
TW, TH, LW, LH, GAP = 1920, 1080, 1280, 960, 24


def ppm(name):
    return Image.open('%s/cap/%s.ppm' % (S, name)).convert('RGB')


def page(name):
    return Image.open('%s/pages/%s.png' % (S, name)).convert('RGBA')


def fit(img, W, H):
    """A DS picture as large as fits, its own shape, centred on black (nearest)."""
    s = min(W / img.width, H / img.height)
    w, h = round(img.width * s), round(img.height * s)
    c = Image.new('RGB', (W, H))
    c.paste(img.resize((w, h), Image.NEAREST), ((W - w) // 2, (H - h) // 2))
    return c


def with_panel(base, panel=None, tab=True, tab_open=False, top=False):
    """The panel (86% wide, from the right) and its tab over a display."""
    W, H = base.size
    out = base.convert('RGBA')
    pw = int(W * 0.86)
    x = W - pw if panel is not None else W
    if panel is not None:
        out.alpha_composite(panel.resize((pw, H)) if panel.size != (pw, H) else panel, (x, 0))
    if tab:
        t = page('tab_%s_%d' % ('top' if top else 'low', 1 if panel is not None else 0))
        out.alpha_composite(t, (x - t.width, (H - t.height) // 2))
    return out.convert('RGB')


def duo(top, low, name):
    c = Image.new('RGB', (TW, TH + GAP + LH), (34, 34, 38))
    c.paste(top, (0, 0))
    c.paste(low, ((TW - LW) // 2, TH + GAP))
    c.save('%s/%s.png' % (OUT, name))
    print(name)


black_low = Image.new('RGB', (LW, LH))
# ---- WIDE: the game at 16:9 on top, the map and the closed panel's tab below
duo(fit(ppm('hall_wide'), TW, TH), with_panel(fit(ppm('hall_top'), LW, LH)), '01 WIDE - dining hall')
duo(fit(ppm('hall_end_wide'), TW, TH), with_panel(fit(ppm('hall_end_top'), LW, LH)), '02 WIDE - the view stops at the room end')
duo(fit(ppm('gallery_wide'), TW, TH), with_panel(fit(ppm('gallery_top'), LW, LH)), '03 WIDE - gallery of paintings')
duo(fit(ppm('saveroom_wide'), TW, TH), with_panel(fit(ppm('saveroom_top'), LW, LH)), '04 WIDE - one-screen room with the gilded border')
duo(fit(ppm('title2_wide'), TW, TH), fit(ppm('title2_top'), LW, LH), '05 WIDE - title screen with the border')
duo(fit(ppm('pause_wide'), TW, TH), fit(ppm('pause_top'), LW, LH), '06 WIDE - the game\'s pause menu with the border')
duo(fit(ppm('pause_enemies_wide'), TW, TH), fit(ppm('pause_enemies_top'), LW, LH), '07 WIDE - the game\'s enemy guide with the border')
# ---- the panel open on the lower display
hall_top = fit(ppm('hall_wide'), TW, TH)
for k, (pg, label) in enumerate([('low_mastery', 'MASTERY'), ('low_quests', 'QUESTS'), ('low_drops', 'DROPS'),
                                 ('low_card', 'DROPS, a card tapped for its description'),
                                 ('low_flip', 'DROPS turning over to a new area')]):
    duo(hall_top, with_panel(fit(ppm('hall_top'), LW, LH), page(pg)), '%02d Panel - %s' % (8 + k, label))
# ---- SCREENS: SWAPPED and ORIGINAL
duo(fit(ppm('hall_bot'), TW, TH), with_panel(fit(ppm('hall_top'), LW, LH)), '13 SCREENS SWAPPED - the game on top at 4x3')
duo(with_panel(fit(ppm('hall_top'), TW, TH), top=True), fit(ppm('hall_bot'), LW, LH), '14 SCREENS ORIGINAL - map on top, the game below as on the DS')
duo(with_panel(fit(ppm('hall_top'), TW, TH), page('top_mastery'), top=True), fit(ppm('hall_bot'), LW, LH), '15 SCREENS ORIGINAL - the panel on the top display (MASTERY)')
duo(with_panel(fit(ppm('hall_top'), TW, TH), page('top_drops'), top=True), fit(ppm('hall_bot'), LW, LH), '16 SCREENS ORIGINAL - the panel on the top display (DROPS)')
# ---- the app's own menus (top display); before a game the lower display is dark
duo(page('menu_launcher').convert('RGB'), black_low, '17 Menu - launcher')
duo(page('menu_settings_wide').convert('RGB'), black_low, '18 Menu - settings (WIDE, with BORDERS)')
duo(page('menu_settings_original').convert('RGB'), black_low, '19 Menu - settings (ORIGINAL)')
duo(page('menu_pause').convert('RGB'), fit(ppm('hall_top'), LW, LH), '20 Menu - pause menu in a game')
duo(page('menu_states').convert('RGB'), fit(ppm('hall_top'), LW, LH), '21 Menu - save states')
