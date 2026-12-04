#!/usr/bin/env python3
"""The launcher (app/assets/menu/index.html) with its night-castle backdrop (scene.js, 0.14) in headless
Chromium with a stand-in Host: 16:9 and 4:3, two moments each (the scene moves), sleep() stops it; fails on
any page error. The pictures are the app's own drawing (no game art).
  python3 tests/launcher/launchertest.py OUTDIR"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MENU = 'file://' + os.path.join(ROOT, 'app', 'assets', 'menu', 'index.html')
STUB = """window.Host = { info: function(){ return JSON.stringify({version: 'test', rom: true, started: false, canContinue: true,
  slots: [], screenMode: 2, borderMode: 0, smooth: false, second: true}); }, setInt: function(){}, set: function(){},
  start: function(){}, pickRom: function(){}, resume: function(){}, save: function(){}, load: function(){},
  busy: function(){ return false; }, thumb: function(){ return ''; }, panel: function(){}, quit: function(){}, exitApp: function(){} };"""
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
errors, moved = [], {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h) in (('wide', (960, 540)), ('four3', (640, 480))):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.add_init_script(STUB)
        pg.goto(MENU)
        pg.wait_for_timeout(800)
        a = pg.screenshot(path='%s/launcher_%s_a.png' % (out, name))
        pg.wait_for_timeout(2600)
        c = pg.screenshot(path='%s/launcher_%s_b.png' % (out, name))
        moved[name] = a != c
        pg.evaluate("sleep()"); pg.wait_for_timeout(300)
        s1 = pg.screenshot(); pg.wait_for_timeout(600); s2 = pg.screenshot()
        moved[name + ' asleep'] = s1 != s2
    b.close()
ok = not errors and moved['wide'] and moved['four3'] and not moved['wide asleep'] and not moved['four3 asleep']
print('moves:', moved, 'errors:', errors or 'none')
print('PASS' if ok else 'FAILED')
sys.exit(0 if ok else 1)
