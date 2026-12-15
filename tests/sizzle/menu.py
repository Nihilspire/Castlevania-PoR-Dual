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


def shot_url(clip, g, how=None):
    """a game screen (s%04d_bot.ppm, 256 x 192; or a named shot game.py took as it saved a state) as the PNG data
    URL MainActivity.thumb returns. The 0.34 GIFs (SIZZLE_SET=v34) show it as the state keeps it, RGB565
    (Native.stateShot); how='rb' as 0.32 kept it: red and blue swapped (tests/colour/check33.sh)"""
    p = os.path.join(W, clip, 'raw', (g + '_bot.ppm') if isinstance(g, str) else 's%04d_bot.ppm' % g)
    if not os.path.exists(p):
        return ''
    im = Image.open(p).convert('RGB')
    if clips.VERSION >= '0.33' or how:
        r, gr, bl = im.split()
        q5, q6 = (lambda v: (v >> 3) * 255 // 31), (lambda v: (v >> 2) * 255 // 63)
        r, gr, bl = r.point(q5), gr.point(q6), bl.point(q5)
        im = Image.merge('RGB', (bl, gr, r) if how == 'rb' else (r, gr, bl))
    b = io.BytesIO()
    im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


slots, thumbs = [], {}
for n in range(1, 5):
    s = c.get('slots', {}).get(n)
    slots.append({'n': n, 'used': bool(s), 'date': s[0] if s else 'EMPTY'})
    if s:
        thumbs[n] = shot_url(*s[1])
started = 'pause' in c
PAUSES = clips.pauses(c)
info = {'version': clips.VERSION, 'rom': True, 'romExact': True, 'started': started, 'canContinue': True, 'slots': slots,
        'screenMode': 2, 'borderMode': 0, 'smooth': False, 'second': True, 'dominus': False, 'wideSingle': False,
        'swap': False, 'tabSize': 0, 'rewind': True, 'romRegion': 'EUROPE' if c.get('rom') == 'eu' else 'USA',
        'followKills': True, 'markHeld': True,   # 0.34's DROPS settings, both on as the app starts
        'bossHelp': clips.bosshelp_at(c, 0)}     # 0.38's BOSS HELP: the clip's own at its start (0.39's GIF)
if clips.VERSION >= '0.36':   # SCREENS: WIDE 16:9 (MainActivity.wideShape of the top display's fit)
    info['wideShape'] = '16:9'
if clips.VERSION >= '0.37':   # SAVE FILE (Host.info's saveFile, continueOld; the launcher's SAVE FILE row)
    info['saveFile'], info['continueOld'] = dict(clips.SAVE_FILE), False
ONE = c.get('device') == 'konkr'
if ONE:   # one 960 x 640 display: no second (the foot's ONE SCREEN), WIDE SINGLE SCREEN by default (0.40, no screenMode
    # pref), WIDE fitted at 3:2 (wideShape(wideFitNow()) for 960 x 640)
    info.update(second=False, screenMode=4, wideSingle=True, wideShape='3:2')
VW, VH = clips.ONE_SCREEN if ONE else (1920, 1080)
paused = shot_url(k, clips.gframe(c, PAUSES[0][0])) if started else ''
now = datetime.datetime.now()
save_date = now.strftime('%b ') + str(now.day) + now.strftime(' %H:%M')


def ra_list():
    """Ra.achievementsJson for RA's set 9407 (its public page's titles, descriptions, points, badges and rarity) with
    the made-up unlocks of clips.py, in rc_client's groups: RECENTLY UNLOCKED, LOCKED, UNLOCKED. The pictures as the
    app keeps them (b_<badge>.png, g_<icon>.png), here from the work folder as file:// URLs"""
    s = json.load(open(clips.RA_SET, encoding='utf-8'))
    A = s['achievements']
    pic = lambda n: 'file://' + os.path.join(clips.RA_BADGES, n) if os.path.exists(os.path.join(clips.RA_BADGES, n)) else ''
    t_recent = int(datetime.datetime(2026, 12, 4, 17, 52).timestamp())
    t0, t1 = int(datetime.datetime(2026, 11, 7, 20, 0).timestamp()), int(datetime.datetime(2026, 12, 3, 22, 0).timestamp())
    un = clips.RA_UNLOCKED

    def row(i, b, time):
        a = A[i]
        return {'b': b, 'id': a['id'], 'pts': a['points'], 'title': a['title'], 'desc': a['desc'], 'prog': '', 'pct': 0,
                'time': time, 'type': 0, 'rarity': a['rarity'], 'badge': pic('b_%s.png' % a['badge'])}
    rows = [row(clips.RA_RECENT, 5, t_recent)]
    rows += [row(i, 1, 0) for i in range(len(A)) if i not in un and i != clips.RA_RECENT]
    rows += [row(i, 2, t0 + (t1 - t0) * j // max(1, len(un) - 1)) for j, i in enumerate(un)]
    got = un + [clips.RA_RECENT]
    return {'title': s['title'], 'icon': pic('g_%s.png' % s['icon']), 'unlocked': len(got), 'total': len(A),
            'points': sum(A[i]['points'] for i in got), 'pointsTotal': sum(a['points'] for a in A), 'unsupported': 0,
            'list': rows}


ach = ra_list() if c.get('ra') else None
if ach:   # SETTINGS > RETROACHIEVEMENTS' state (Host.info().ra): on, a set loaded; no account shown in these clips
    info['ra'] = {'on': True, 'user': 'PLAYER', 'points': '', 'saved': '', 'state': 'in', 'err': '', 'loading': False,
                  'noSet': False, 'gameErr': '', 'game': ach['title'], 'unlocked': ach['unlocked'], 'total': ach['total']}
# CONTROLLER BUTTONS (0.21, 0.23): the rows as Keymap.describe gives them on the Duo (tests/menutest.py's defaults)
BINDS = [{'name': n, 'keys': ks} for n, ks in (
    ('UP', ['D-PAD UP']), ('DOWN', ['D-PAD DOWN']), ('LEFT', ['D-PAD LEFT']), ('RIGHT', ['D-PAD RIGHT']), ('A', ['A']),
    ('B', ['B']), ('X', ['X']), ('Y', ['Y']), ('L', ['L1']), ('R', ['R1']), ('START', ['START', 'ENTER']),
    ('SELECT', ['SELECT']), ('PAUSE MENU', ['MODE', 'ESC']), ('LINK PANEL', ['L2']), ('SWAP SCREENS', ['R2']),
    ('QUICK SAVE', ['L3']), ('QUICK LOAD', ['R3']), ('FAST FORWARD', []), ('REWIND', []))]
BINDS += [{'name': 'COMBO KEY', 'head': 'COMBOS', 'keys': ['L3']}, {'name': 'SAVE SLOT 1', 'keys': ['L3 & L1']},
          {'name': 'LOAD SLOT 1', 'keys': ['L3 & L2']}, {'name': 'FAST FORWARD', 'keys': ['L3 & R1']},
          {'name': 'REWIND', 'keys': ['L3 & X']}]
CAPTURE = dict(c.get('capture', []))

MOCK = """
(function(){
  window.__info = %s; window.__thumbs = %s; window.__shot = %s; window.__saveDate = %s; window.__calls = [];
  window.__ach = %s; window.__binds = %s; window.__wait = -1;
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
    setInt: function(key, v){ __info[key] = v; __calls.push(['setInt', key, v]); if (key === 'screenMode') __info.swap = false; I(); },
    panel: function(){ __calls.push(['panel']); }, quit: function(){ __calls.push(['quit']); },
    exitApp: function(){ __calls.push(['exit']); },
    binds: function(){ return JSON.stringify(window.__binds); },
    rebind: function(i){ __calls.push(['rebind', i]); window.__wait = i; },
    cancelRebind: function(){ __calls.push(['cancel']); window.__wait = -1; },
    resetBinds: function(){ __calls.push(['reset']); },
    raList: function(){ return JSON.stringify(window.__ach); }
  };
  if (window.__info.ra) Host.raOn = function(v){ __calls.push(['raOn', v]); };
  // SAVE FILE (0.37): the app opens Android's file picker; its answer comes later as say() (the clip's `says`)
  if (window.__info.saveFile) {
    Host.importSave = function(){ __calls.push(['importSave']); };
    Host.exportSave = function(){ __calls.push(['exportSave']); };
    Host.putBackSave = function(){ __calls.push(['putBackSave']); };
  }
  // the key pressed while a function's row waits (MainActivity.capture -> Keymap.assign, then onRebind): a key that
  // already does something swaps, the other function getting this one's old key (none, for FAST FORWARD at first)
  window.__capture = function(name){
    var r = window.__wait, B = window.__binds; if (r < 0) return 'no row waiting';
    for (var j = 0; j < 19; j++) if (j !== r && B[j].keys.indexOf(name) >= 0) {
      B[j].keys = B[j].keys.filter(function(x){ return x !== name; }).concat(B[r].keys.slice(0, 1)); }
    B[r].keys = [name]; window.__wait = -1; __calls.push(['captured', r, name]); onRebind(r); return 'ok';
  };
})();
""" % (json.dumps(info), json.dumps({str(n): u for n, u in thumbs.items()}), json.dumps(paused), json.dumps(save_date),
       json.dumps(ach), json.dumps(BINDS))

calls, errors = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(MOCK)
    pg.clock.install()
    pg.goto('file://' + os.path.join(P, 'app', 'assets', 'menu', 'index.html'))
    pg.wait_for_timeout(800)
    pg.clock.pause_at(datetime.datetime.fromtimestamp(pg.evaluate('Date.now()') / 1000 + 0.05))   # a number is seconds
    if started:   # in play the menu is hidden (MainActivity.closeMenu) until the pause
        pg.evaluate('window.sleep && sleep()')
    pads = dict(c.get('pad', []))
    says = {f: (m, patch) for f, m, patch in c.get('says', [])}
    t_prev = 0
    for f in range(NF):
        if started and f in [p[0] for p in PAUSES]:
            pg.evaluate('window.show && show(true)')        # MainActivity.openMenu
        if started and f in [p[1] for p in PAUSES]:
            pg.evaluate('window.sleep && sleep()')          # closeMenu: the menu hidden in play again
        if f in pads and clips.menu_shown(c, f):
            pg.evaluate("window.pad('%s')" % pads[f])
        if f in says and clips.menu_shown(c, f):   # MainActivity.sayMenu: say(m), then refresh() (Host.info again)
            m, patch = says[f]
            pg.evaluate('(function(p, m){ if (p) Object.assign(window.__info, p); __calls.push(["say", m]); '
                        'window.say && say(m); window.refresh && refresh(); })(%s, %s)' % (json.dumps(patch), json.dumps(m)))
        if f in CAPTURE and clips.menu_shown(c, f):
            r = pg.evaluate("__capture(%s)" % json.dumps(CAPTURE[f]))
            if r != 'ok':
                errors.append('%d: capture %s: %s' % (f, CAPTURE[f], r))
        t_now = round((f + 1) * 1000 / 30)
        pg.clock.run_for(t_now - t_prev)
        t_prev = t_now
        for cl in pg.evaluate('var c = window.__calls; window.__calls = []; c'):
            calls.append([f] + cl)
        if clips.menu_shown(c, f):
            pg.screenshot(path=os.path.join(out, 'm%04d.png' % f))
    b.close()
json.dump(calls, open(os.path.join(out, 'calls.json'), 'w'))
want = 'load' if c.get('saveto') or c.get('pause_load') else 'start' if 'launch' in c else 'resume'
for end in ([c['launch'] - 1] if 'launch' in c else [p[1] - 1 for p in PAUSES]):
    ok = any(cl[0] == end and cl[1] == want for cl in calls)
    print('%s: menu frames done, calls %s, page errors %d, %s at %d: %s' % (k, calls, len(errors), want, end, 'yes' if ok else 'NO'))
ts = [(cl[0], cl[3]) for cl in calls if cl[1] == 'setInt' and cl[2] == 'tabSize']
if ts != [tuple(x) for x in c.get('tabsize', [])]:   # panel.py lays the page out again at the clip's frames
    print('   TAB SIZE set at %s, but the clip tells the panel %s: NO' % (ts, c.get('tabsize', [])))
bh = [(cl[0], cl[3]) for cl in calls if cl[1] == 'setInt' and cl[2] == 'bossHelp']
if 'bosshelp' in c:   # BOSS HELP: the bars and the panel follow the clip's `bosshelp`, so the menu must set the same
    print('   BOSS HELP set at %s, the clip says %s: %s' % (bh, c['bosshelp'][1:],
          'yes' if bh == [tuple(x) for x in c['bosshelp'][1:]] else 'NO'))
for e in errors[:5]:
    print('  ', e)
