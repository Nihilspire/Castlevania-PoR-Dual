#!/usr/bin/env python3
"""menu.py K [WORK]: films clip K's launcher or pause menu: the real page (app/assets/menu, with the night
castle of scene.js) in headless Chromium at the top display's 1920 x 1080, frame by frame on Playwright's
stepped clock, its keys sent as MainActivity sends them (window.pad), its window.Host a stand-in for
MainActivity.Host:
  info()    the app's state: 0.19, a ROM, CONTINUE possible, two displays, the clip's save slots; started in
            the pause menu, not in the launcher; SCREENS / BORDERS / SMOOTH PICTURE as the menu sets them
  thumb(n)  a slot's picture: the game's screen (the DS's lower, the game) as Native.stateShot gives it, from the
            clip named in the clip's `slots`; a SAVE in the clip takes the paused game's screen
  start, resume  recorded with their frame: the clip's launch / pause end must follow them
Writes WORK/K/menu/m%04d.png for each frame the menu covers the top display, and calls.json."""
import base64
import datetime
import io
import json
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

k = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel')
c = clips.by_key(k)
if 'launch' not in c and 'pause' not in c:
    print('%s: no menu in this clip' % k)
    sys.exit(0)
out = os.path.join(W, k, 'menu')
os.makedirs(out, exist_ok=True)
for name in os.listdir(out):
    os.remove(os.path.join(out, name))
P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
NF = clips.n_of(c)


def shot_url(clip, g):
    """a game screen (s%04d_bot.ppm, 256 x 192; or a named shot game.py took as it saved a state) as the PNG data
    URL MainActivity.thumb returns"""
    p = os.path.join(W, clip, 'raw', (g + '_bot.ppm') if isinstance(g, str) else 's%04d_bot.ppm' % g)
    if not os.path.exists(p):
        return ''
    b = io.BytesIO()
    Image.open(p).convert('RGB').save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


slots, thumbs = [], {}
for n in range(1, 5):
    s = c.get('slots', {}).get(n)
    slots.append({'n': n, 'used': bool(s), 'date': s[0] if s else 'EMPTY'})
    if s:
        thumbs[n] = shot_url(*s[1])
started = 'pause' in c
info = {'version': clips.VERSION, 'rom': True, 'romExact': True, 'started': started, 'canContinue': True, 'slots': slots,
        'screenMode': 2, 'borderMode': 0, 'smooth': False, 'second': True, 'dominus': False, 'wideSingle': False,
        'swap': False}
paused = shot_url(k, clips.gframe(c, c['pause'][0])) if started else ''
now = datetime.datetime.now()
save_date = now.strftime('%b ') + str(now.day) + now.strftime(' %H:%M')

MOCK = """
(function(){
  window.__info = %s; window.__thumbs = %s; window.__shot = %s; window.__saveDate = %s; window.__calls = [];
  function I(){ var i = window.__info; i.dominus = i.screenMode === 3; i.wideSingle = i.screenMode === 4; }
  window.Host = {
    info: function(){ return JSON.stringify(window.__info); },
    pickRom: function(){ __calls.push(['pickRom']); },
    start: function(cont){ __calls.push(['start', cont]); },
    resume: function(){ __calls.push(['resume']); },
    save: function(n){ __calls.push(['save', n]); var s = __info.slots[n - 1]; s.used = true;
                       s.date = __saveDate.toUpperCase(); __thumbs[n] = __shot; },
    load: function(n){ __calls.push(['load', n]); },
    busy: function(){ return false; },
    thumb: function(n){ return __thumbs[n] || ''; },
    set: function(key, v){ __info[key] = v; },
    setInt: function(key, v){ __info[key] = v; if (key === 'screenMode') __info.swap = false; I(); },
    panel: function(){ __calls.push(['panel']); }, quit: function(){ __calls.push(['quit']); },
    exitApp: function(){ __calls.push(['exit']); }
  };
})();
""" % (json.dumps(info), json.dumps({str(n): u for n, u in thumbs.items()}), json.dumps(paused), json.dumps(save_date))

calls, errors = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(MOCK)
    pg.clock.install()
    pg.goto('file://' + os.path.join(P, 'app', 'assets', 'menu', 'index.html'))
    pg.wait_for_timeout(800)
    pg.clock.pause_at(datetime.datetime.fromtimestamp(pg.evaluate('Date.now()') / 1000 + 0.05))   # a number is seconds
    if started:   # in play the menu is hidden (MainActivity.closeMenu) until the pause
        pg.evaluate('window.sleep && sleep()')
    pads = dict(c.get('pad', []))
    t_prev = 0
    for f in range(NF):
        if started and f == c['pause'][0]:
            pg.evaluate('window.show && show(true)')        # MainActivity.openMenu
        if f in pads and clips.menu_shown(c, f):
            pg.evaluate("window.pad('%s')" % pads[f])
        t_now = round((f + 1) * 1000 / 30)
        pg.clock.run_for(t_now - t_prev)
        t_prev = t_now
        for cl in pg.evaluate('var c = window.__calls; window.__calls = []; c'):
            calls.append([f] + cl)
        if clips.menu_shown(c, f):
            pg.screenshot(path=os.path.join(out, 'm%04d.png' % f))
    b.close()
json.dump(calls, open(os.path.join(out, 'calls.json'), 'w'))
end = c['launch'] - 1 if 'launch' in c else c['pause'][1] - 1
want = 'load' if c.get('saveto') or c.get('pause_load') else 'start' if 'launch' in c else 'resume'
ok = any(cl[0] == end and cl[1] == want for cl in calls)
print('%s: menu frames done, calls %s, page errors %d, %s at %d: %s' % (k, calls, len(errors), want, end, 'yes' if ok else 'NO'))
for e in errors[:5]:
    print('  ', e)
