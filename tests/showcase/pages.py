#!/usr/bin/env python3
"""pages.py: the menu pages (1920x1080, the top display) with a stand-in Host, and the pull tab at
the two displays' sizes, for the 0.7 showcase. Writes ~/por-work/show/pages/*.png."""
import base64, io, json, os
from PIL import Image
from playwright.sync_api import sync_playwright

P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))   # por-dual
OUT = os.path.expanduser('~/por-work/show/pages')
CAP = os.path.expanduser('~/por-work/show/cap')
os.makedirs(OUT, exist_ok=True)

def thumb(name):
    im = Image.open('%s/%s_bot.ppm' % (CAP, name)).convert('RGB')
    b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

THUMBS = {1: thumb('saveroom'), 2: thumb('hall'), 3: thumb('gallery')}
SLOTS = [{'n': 1, 'used': True, 'date': 'DEC 1 09:12'}, {'n': 2, 'used': True, 'date': 'DEC 1 09:40'},
         {'n': 3, 'used': True, 'date': 'DEC 1 10:05'}, {'n': 4, 'used': False, 'date': 'EMPTY'}]

def stub(started, mode):
    return """
window.__prefs = {screenMode: %d, borderMode: 0, smooth: true};
window.__thumbs = %s;
window.Host = {
  info: function(){ var p = window.__prefs; return JSON.stringify({version: '0.7', rom: true, romExact: true, started: %s,
        canContinue: true, slots: %s, screenMode: p.screenMode, borderMode: p.borderMode, smooth: p.smooth, second: true}); },
  setInt: function(k, v){ window.__prefs[k] = v; }, set: function(k, v){ window.__prefs[k] = v; },
  start: function(){}, pickRom: function(){}, resume: function(){}, save: function(){}, load: function(){},
  busy: function(){ return false; }, thumb: function(n){ return window.__thumbs[n] || ''; }, panel: function(){}, quit: function(){}, exitApp: function(){}
};
""" % (mode, json.dumps(THUMBS), 'true' if started else 'false', json.dumps(SLOTS))

def menu(pg, started, mode, path, nav):
    pg.add_init_script(stub(started, mode))
    pg.goto('file://' + P + '/app/assets/menu/index.html')
    pg.evaluate("window.show && show(%s)" % ('true' if started else 'false'))
    for k in nav:
        pg.evaluate("pad('%s')" % k)
    pg.wait_for_timeout(200)
    pg.screenshot(path=path)

with sync_playwright() as p:
    b = p.chromium.launch()
    def page(w, h):
        return b.new_page(viewport={'width': w, 'height': h})
    # the launcher, before a game (CONTINUE first)
    menu(page(1920, 1080), False, 2, OUT + '/menu_launcher.png', [])
    # SETTINGS (launcher: CONTINUE, START GAME, SAVE STATES, CHANGE ROM, SETTINGS; since 0.58 SETTINGS is a list of pages,
    # its SCREEN LAYOUT and BORDERS on the first: one more ok)
    menu(page(1920, 1080), False, 2, OUT + '/menu_settings_wide.png', ['down'] * 4 + ['ok'])
    menu(page(1920, 1080), False, 0, OUT + '/menu_settings_original.png', ['down'] * 4 + ['ok'])
    # in game: the pause menu (RESUME, LINK PANEL, SAVE STATES, SETTINGS, QUIT TO TITLE) and SAVE STATES
    menu(page(1920, 1080), True, 2, OUT + '/menu_pause.png', [])
    menu(page(1920, 1080), True, 2, OUT + '/menu_states.png', ['down', 'down', 'ok'])
    # the pull tab at the lower display's size (960 tall: 137 x 54) and the top display's (1080: 154 x 61)
    for (w, h, name) in ((54, 137, 'low'), (61, 154, 'top')):
        for o in (0, 1):
            pg = b.new_page(viewport={'width': w, 'height': h})
            pg.goto('file://' + P + '/tests/tabpreview.html?w=%d&h=%d&open=%d' % (w, h, o))
            pg.wait_for_timeout(100)
            pg.screenshot(path='%s/tab_%s_%d.png' % (OUT, name, o), omit_background=True)
    b.close()
print(sorted(os.listdir(OUT)))
