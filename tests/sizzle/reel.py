#!/usr/bin/env python3
"""reel.py STEP OUTDIR [k...] [--work WORK]: puts compose.py's frames together with duo_reel.py.
  sheet   a contact sheet per clip (check the takes)
  make    each clip's MP4, GIF and still
  gif     each clip's GIF alone (the second takes: SIZZLE_SET=more, --work ~/por-work/reel-more)
  reel    the title card, every clip cross-faded, 00 Overview.jpg
  all     make, then reel
Writes WORK/config.json from clips.py: the band titles are clips.TITLES (the user's; the 2026-12-03 untitled cut had
none, a blank band), the file names each clip's `name` (what it shows), the subtitle clips.SUBTITLE; the
game's 8 px font (font.py); the title card's
picture is the launcher's night castle (app/assets/menu/scene.js, drawn in code, not game art), taken
here at 1100 x 619 so duo_reel places it pixel for pixel."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

a = sys.argv[1:]
W = os.path.expanduser('~/por-work/reel')
if '--work' in a:
    i = a.index('--work'); W = os.path.expanduser(a[i + 1]); del a[i:i + 2]
step, out, ks = a[0], a[1], a[2:]
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.path.join(HERE, '..', '..'))

if not os.path.exists(os.path.join(W, 'font', 'glyphs.json')):
    subprocess.check_call([sys.executable, os.path.join(HERE, 'font.py'), W])

pic = os.path.join(W, 'titlepic.png')
if not os.path.exists(pic):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1100, 'height': 619}, device_scale_factor=1)
        pg.set_content('<html><body style="margin:0;background:#000"></body></html>')
        pg.add_style_tag(content='#scene{position:fixed;left:0;top:0;width:100vw;height:100vh;image-rendering:pixelated}')
        pg.add_script_tag(path=os.path.join(P, 'app', 'assets', 'menu', 'scene.js'))
        pg.wait_for_timeout(600)
        pg.evaluate('window.sceneSleep && sceneSleep()')
        pg.screenshot(path=pic)
        b.close()

cfg = {
    'frames': os.path.join(W, 'frames'),
    'title': 'Portrait of Ruin Dual',
    'subtitle': getattr(clips, 'SUBTITLE', ''),
    'title_picture': pic,
    'clips': [[c['k'], clips.TITLES.get(c['k'], ''), c['name']] for c in clips.CLIPS],
    'font': {'png': os.path.join(W, 'font', 'font.png'), 'glyphs': os.path.join(W, 'font', 'glyphs.json'),
             'cell': [8, 8], 'shape': 1, 'space': 4},
    'gold': [245, 200, 74],
    'back': [[40, 25, 74], [10, 9, 32]],      # the launcher's night sky (scene.js SKY), lighter at the top
    'overview': getattr(clips, 'OVERVIEW', 'jpg'),   # the all-features reel: 00 Overview.png (PNG and GIF only)
}
if any(c.get('keep') for c in clips.CLIPS):   # 0.59's: colours a clip's GIF must not lose
    cfg['keep'] = {c['k']: c['keep'] for c in clips.CLIPS if c.get('keep')}
if any(c.get('device') == 'konkr' for c in clips.CLIPS):   # the one-screen GIF: one 960 x 640 screen in the frame
    cfg['one'] = list(clips.ONE_SCREEN)
cp = os.path.join(W, 'config.json')
json.dump(cfg, open(cp, 'w'), indent=1)
dr = os.path.join(HERE, 'duo_reel.py')
for s in (['make', 'reel'] if step == 'all' else [step]):
    subprocess.check_call([sys.executable, dr, s, cp, out] + (ks if s != 'reel' else []))
