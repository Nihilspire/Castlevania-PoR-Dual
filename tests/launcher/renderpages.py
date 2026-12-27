#!/usr/bin/env python3
"""renderpages.py OUTDIR [--apk APK | --menu DIR] [--version X.Y]: a PNG of each page of the launcher and the pause
menu (app/assets/menu: index.html over scene.js's night castle) at the Duo's top display, 1920 x 1080, where the app
shows them.

The real page in headless Chromium, moved from page to page with its own keys (window.pad, as MainActivity sends
them), its window.Host a stand-in for MainActivity.Host (as tests/sizzle/menu.py's). With --apk the page is the one
inside that APK (assets/menu, unpacked to WORK/menu-X.Y), else the source tree's; the footer's version is the APK
name's, or MainActivity's VERSION.

Stand-ins, never a player's own: the Europe ROM in, three save states with made-up dates (their pictures are frames of
the 0.34 showcase GIFs, ~/por-work/reel-34, cut to RGB565 as Native.stateShot keeps them), RetroAchievements logged in
as PLAYER with RA's public set 9407 and the showcase reels' made-up unlocks (tests/sizzle/clips.py; the set and its
badges in ~/por-work/reel-new/ra). The text in Roboto, the Duo's sans-serif (pulled from the Duo for the reels into
~/por-work/reel-new/fonts): the page names Trebuchet MS and DejaVu Sans, which Android doesn't have.

Playwright's clock is stepped and Math.random seeded, so the night castle is drawn the same each run. Fails on a page
error, a picture that didn't load, a page that doesn't show what it should, or a picked achievement out of view.
Writes OUTDIR/README.md listing the pictures. The save state pictures and RA's badges are game art and RA's: OUTDIR
belongs under Renders, never in chat, on a page or in a repo.
  python3 tests/launcher/renderpages.py "<project>/Renders/launcher-0.35" --apk "<project>/Portrait of Ruin Dual 0.35.apk"
"""
import argparse
import base64
import datetime
import io
import json
import math
import os
import re
import sys
import zipfile

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))   # por-dual
sys.path.insert(0, os.path.join(ROOT, 'tests', 'sizzle'))
import clips  # noqa: E402  (RA_SET, RA_BADGES, RA_UNLOCKED, RA_RECENT: the reels' made-up unlocks)

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--apk', help='take assets/menu from this APK')
ap.add_argument('--menu', default=os.path.join(ROOT, 'app', 'assets', 'menu'), help='or from this folder')
ap.add_argument('--version', help='the footer\'s version (default: the APK name\'s, or MainActivity\'s VERSION)')
ap.add_argument('--work', default=os.path.expanduser('~/por-work/launcher'))
ap.add_argument('--font', default=os.path.expanduser('~/por-work/reel-new/fonts/Roboto-Regular.ttf'))
ap.add_argument('--shots', default=os.path.expanduser('~/por-work/reel-34'), help='the save states\' pictures')
ap.add_argument('--only', help='only the pages whose name holds this')
A = ap.parse_args()
W, H = 1920, 1080

# ------------------------------------------------------------------ the page
menu, version = A.menu, A.version
if A.apk:
    version = version or re.search(r'(\d+\.\d+)\.apk$', A.apk).group(1)
    at = os.path.join(A.work, 'menu-' + version); menu = os.path.join(at, 'menu')   # link/screen.js beside it (0.66: SCREEN LOOK)
    with zipfile.ZipFile(A.apk) as z:
        for n in z.namelist():
            if n.startswith(('assets/menu/', 'assets/link/')) and not n.endswith('/'):
                p = os.path.join(at, n[len('assets/'):])
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, 'wb') as f:
                    f.write(z.read(n))
if not version:
    src = open(os.path.join(ROOT, 'app', 'src', 'com', 'jack', 'pordual', 'MainActivity.java'), encoding='utf-8').read()
    version = re.search(r'VERSION = "([^"]+)"', src).group(1)
same = {}
for n in ('index.html', 'scene.js'):
    a, b = os.path.join(menu, n), os.path.join(ROOT, 'app', 'assets', 'menu', n)
    same[n] = os.path.exists(b) and open(a, 'rb').read() == open(b, 'rb').read()
os.makedirs(A.out, exist_ok=True)


# ------------------------------------------------------------------ the stand-ins
def shot(clip, frame):
    """a frame of the game's screen (the DS's lower, the game) as the PNG data URL MainActivity.thumb returns: cut to
    RGB565, as the state keeps it (Native.stateShot)"""
    im = Image.open(os.path.join(A.shots, clip, 'raw', frame + '_bot.ppm')).convert('RGB')
    q5, q6 = (lambda v: (v >> 3) * 255 // 31), (lambda v: (v >> 2) * 255 // 63)
    r, g, b = im.split()
    im = Image.merge('RGB', (r.point(q5), g.point(q6), b.point(q5)))
    o = io.BytesIO()
    im.save(o, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(o.getvalue()).decode()


# slots 1-3 used (made-up times, as MainActivity.slotsJson writes them: "MMM d HH:mm", upper case), 4 empty
SLOT_SHOTS = {1: ('21', 's0062'), 2: ('22', 's0165'), 3: ('23', 's0168')}
SLOT_DATES = {1: 'DEC 6 21:14', 2: 'DEC 7 19:02', 3: 'DEC 8 22:47'}
SLOTS = [{'n': n, 'used': n in SLOT_DATES, 'date': SLOT_DATES.get(n, 'EMPTY')} for n in range(1, 5)]
THUMBS = {str(n): shot(*s) for n, s in SLOT_SHOTS.items()}


def ra_list():
    """Ra.achievementsJson for RA's set 9407 (its public page's titles, descriptions, points, badges and rarity) with
    the reels' made-up unlocks, in rc_client's groups: RECENTLY UNLOCKED, LOCKED, UNLOCKED (tests/sizzle/menu.py's).
    The pictures as the app keeps them (b_<badge>.png, g_<icon>.png), as file:// URLs"""
    s = json.load(open(clips.RA_SET, encoding='utf-8'))
    acs = s['achievements']
    pic = lambda n: 'file://' + os.path.join(clips.RA_BADGES, n) if os.path.exists(os.path.join(clips.RA_BADGES, n)) else ''
    t_recent = int(datetime.datetime(2026, 12, 8, 21, 52).timestamp())
    t0, t1 = int(datetime.datetime(2026, 11, 7, 20, 0).timestamp()), int(datetime.datetime(2026, 12, 6, 22, 0).timestamp())
    un = clips.RA_UNLOCKED

    def row(i, b, time):
        a = acs[i]
        return {'b': b, 'id': a['id'], 'pts': a['points'], 'title': a['title'], 'desc': a['desc'], 'prog': '', 'pct': 0,
                'time': time, 'type': 0, 'rarity': a['rarity'], 'badge': pic('b_%s.png' % a['badge'])}
    rows = [row(clips.RA_RECENT, 5, t_recent)]
    rows += [row(i, 1, 0) for i in range(len(acs)) if i not in un and i != clips.RA_RECENT]
    rows += [row(i, 2, t0 + (t1 - t0) * j // max(1, len(un) - 1)) for j, i in enumerate(un)]
    got = un + [clips.RA_RECENT]
    return {'title': s['title'], 'icon': pic('g_%s.png' % s['icon']), 'unlocked': len(got), 'total': len(acs),
            'points': sum(acs[i]['points'] for i in got), 'pointsTotal': sum(a['points'] for a in acs), 'unsupported': 0,
            'list': rows}


ACH = ra_list()
# Host.info().ra (MainActivity.raJson): off and never logged in, as the app starts; on, logged in, the set loaded
RA_OFF = {'on': False, 'user': '', 'points': '', 'saved': '', 'state': 'none', 'err': '', 'loading': False,
          'noSet': False, 'gameErr': ''}
RA_ON = {'on': True, 'user': 'PLAYER', 'points': str(ACH['points']), 'saved': 'PLAYER', 'state': 'in', 'err': '',
         'game': ACH['title'], 'unlocked': str(ACH['unlocked']), 'total': str(ACH['total']), 'loading': False,
         'noSet': False, 'gameErr': ''}
# Host.info() (MainActivity.Host.info): the Europe ROM in, CONTINUE there, WIDE, the settings as the app starts
BASE = {'version': version, 'rom': True, 'romExact': True, 'romRegion': 'EUROPE', 'started': False, 'canContinue': True,
        'slots': SLOTS, 'screenMode': 2, 'borderMode': 0, 'smooth': False, 'rewind': True, 'tabSize': 0,
        'followKills': True, 'markHeld': True, 'linkOn': True, 'sisterPad': True, 'second': True, 'dominus': False, 'wideSingle': False, 'swap': False,
        'ra': RA_OFF}
FIRST = dict(BASE, rom=False, romExact=False, romRegion='', canContinue=False,
             slots=[{'n': n, 'used': False, 'date': 'EMPTY'} for n in range(1, 5)])
PAUSE = dict(BASE, started=True, ra=RA_ON)
# SIGNED CARDS (0.54): two made-up cards as app.js cardView hands them over (numbers, maps, the signature's strokes)
MAPS = ["Dracula's Castle", 'City of Haze', '13th Street', 'Sandy Grave', 'Forgotten City', 'Nation of Fools', 'Burnt Paradise',
        'Forest of Doom', 'Dark Academy', 'Nest of Evil']
def a_card(at, head, hard, share, nums, waves):
    t = [['TIME', nums[0], -1], ['MAP', '%.2f%%' % (share * 1000), share], ['QUESTS', '%d/37' % round(37 * share), share],
         ['BOSSES', '%d/16' % round(16 * share), share], ['MASTERED', '%d/23' % round(23 * share), share],
         ['ENEMIES', '%d/155' % round(155 * share), share], ['LEVEL', nums[1], -1], ['KILLS', nums[2], -1], ['EXP', nums[3], -1],
         ['GOLD', nums[4], -1]]
    line = [[0.12 + i * 0.0076, 0.4 + 0.13 * math.sin(i / waves) * math.exp(-i / 90.0) - i * 0.0006] for i in range(100)]
    return {'at': at, 'v': version, 'head': head, 'party': 'JONATHAN & CHARLOTTE   ' + hard, 'dev': False, 'tiles': t,
            'maps': [[m, '%.2f%%' % (share * 100), share] for m in MAPS], 's': [line, [[0.1, 0.62], [0.88, 0.56]]]}
CARDS = [a_card(1797653018271, 'DRACULA DEFEATED', 'HARD', 1.0, ('24:07:40', '50', '12,548', '396,855', '10,253'), 4.0),
         a_card(1795300000000, 'DRACULA DEFEATED', 'NORMAL', 0.81, ('13:22:05', '41', '5,310', '182,440', '61,020'), 6.0)]
SIGNED = dict(BASE, ra=RA_ON, cards=len(CARDS))
# CONTROLLER BUTTONS: the rows as Keymap.describe gives them on the Duo, the defaults (tests/menutest.py's)
BINDS = [{'name': n, 'keys': ks} for n, ks in (
    ('UP', ['D-PAD UP']), ('DOWN', ['D-PAD DOWN']), ('LEFT', ['D-PAD LEFT']), ('RIGHT', ['D-PAD RIGHT']), ('A', ['A']),
    ('B', ['B']), ('X', ['X']), ('Y', ['Y']), ('L', ['L1']), ('R', ['R1']), ('START', ['START', 'ENTER']),
    ('SELECT', ['SELECT']), ('PAUSE MENU', ['MODE', 'ESC']), ('LINK PANEL', ['L2']), ('SWAP SCREENS', ['R2']),
    ('QUICK SAVE', ['L3']), ('QUICK LOAD', ['R3']), ('FAST FORWARD', []), ('REWIND', []))]
BINDS += [{'name': 'COMBO KEY', 'head': 'COMBOS', 'keys': ['L3']}, {'name': 'SAVE SLOT 1', 'keys': ['L3 & L1']},
          {'name': 'LOAD SLOT 1', 'keys': ['L3 & L2']}, {'name': 'FAST FORWARD', 'keys': ['L3 & R1']},
          {'name': 'REWIND', 'keys': ['L3 & X']}]

HOST = """
(function(){
  var s = 20261209; Math.random = function(){ s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff; };
  window.__info = %s; window.__thumbs = %s; window.__ach = %s; window.__binds = %s; window.__calls = [];
  window.__cards = %s;
  function I(){ var i = window.__info; i.dominus = i.screenMode === 3; i.wideSingle = i.screenMode === 4; }
  window.Host = {
    info: function(){ return JSON.stringify(window.__info); },
    pickRom: function(){ __calls.push('pickRom'); }, start: function(c){ __calls.push('start ' + c); },
    resume: function(){ __calls.push('resume'); }, save: function(n){ __calls.push('save ' + n); },
    load: function(n){ __calls.push('load ' + n); }, busy: function(){ return false; },
    thumb: function(n){ return window.__thumbs[n] || ''; },
    set: function(k, v){ __info[k] = v; }, setInt: function(k, v){ __info[k] = v; if (k === 'screenMode') __info.swap = false; I(); },
    panel: function(){ __calls.push('panel'); }, quit: function(){ __calls.push('quit'); }, exitApp: function(){ __calls.push('exit'); },
    binds: function(){ return JSON.stringify(window.__binds); },
    rebind: function(i){ __calls.push('rebind ' + i); }, cancelRebind: function(){ __calls.push('cancel'); },
    resetBinds: function(){ __calls.push('reset'); },
    raOn: function(v){ __calls.push('raOn ' + v); }, raLogin: function(){ __calls.push('raLogin'); },
    raLogout: function(){ __calls.push('raLogout'); },
    raList: function(){ return JSON.stringify(window.__ach); },
    importSave: function(){ __calls.push('importSave'); }, exportSave: function(){ __calls.push('exportSave'); },
    putBackSave: function(){ __calls.push('putBackSave'); },
    cards: function(){ return JSON.stringify(window.__cards); },
    dropCard: function(at){ var n = __cards.length; __cards = __cards.filter(function(c){ return String(c.at) !== at; }); return __cards.length < n; }
  };
})();
"""

# the row picked by pressing down until it's the one named (a SETTINGS row by its start, a button row by its name)
GOTO = """label => {
  for (let i = 0; i < 60; i++) {
    const el = document.querySelector('#wrap .it.sel, #wrap .bd.sel');
    if (el) {
      const t = el.classList.contains('bd') ? el.querySelector('span').textContent : el.textContent;
      if (el.classList.contains('bd') ? t === label : t.indexOf(label) === 0) return true;
    }
    window.pad('down');
  }
  return false;
}"""

# what's wrong on screen: a picture that didn't load, a picked achievement out of the list's view
CHECK = """() => {
  const bad = [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => 'picture not loaded: ' + i.src.slice(0, 40));
  const al = document.getElementById('alist'), row = al && al.querySelector('.ac.sel');
  if (row) {
    const a = al.getBoundingClientRect(), r = row.getBoundingClientRect();
    if (r.top < a.top - 0.5 || r.bottom > a.bottom + 0.5) bad.push('the picked achievement is out of view');
  }
  return bad;
}"""

SETTINGS = [('to', 'SETTINGS'), ('pad', 'ok')]
# (file name, what it shows, Host.info, the keys from the page's first view, text it must show)
PAGES = [
    ('01 launcher, first run (no ROM yet)', 'The launcher before a ROM is picked: START GAME greyed, PICK ROM.',
     FIRST, [('to', 'PICK ROM')], 'PICK YOUR OWN PORTRAIT OF RUIN'),
    ('02 launcher', 'The launcher with the Europe ROM in and a game to CONTINUE.',
     BASE, [], 'ROM: EUROPE'),
    ('03 launcher, SAVE STATES', 'SAVE STATES from the launcher: three slots used, one empty; SAVE greyed (no game '
     'running), LOAD picked.', BASE, [('to', 'SAVE STATES'), ('pad', 'ok')], 'SLOT 4 · EMPTY'),
    ('04 launcher, SAVE STATES, LOAD asks again', 'LOAD pressed once on slot 1: SURE?, press again to load.',
     BASE, [('to', 'SAVE STATES'), ('pad', 'ok'), ('pad', 'ok')], 'PRESS AGAIN TO LOAD SLOT 1'),
    ('05 SETTINGS', 'SETTINGS as the app starts (0.58: in pages), no card signed yet.',
     BASE, SETTINGS, 'CONTROLLER BUTTONS'),
    ('05a SETTINGS, PICTURE', 'PICTURE: SCREEN LAYOUT at WIDE, with its BORDERS row, SMOOTH PICTURE, SCREEN LOOK, GRAPHICS.',
     dict(BASE, wideShape='16:9'), SETTINGS + [('to', 'PICTURE'), ('pad', 'ok')], 'BORDERS: GILDED FRAME'),
    ('05a2 SETTINGS, PICTURE, SCREEN LOOK', 'PICTURE with SCREEN LOOK at CRT CURVED: the look over the page (0.66).',
     dict(BASE, wideShape='16:9', screen='crt'), SETTINGS + [('to', 'PICTURE'), ('pad', 'ok'), ('to', 'SCREEN LOOK')], 'SCREEN LOOK: CRT CURVED'),
    ('05a3 SETTINGS, PICTURE, GRAPHICS', 'PICTURE > GRAPHICS: the two modes the GPU draws, HD-2D LIGHT on (0.66; SMOOTH ART gone since 0.69).',
     dict(BASE, gfxLight=True), SETTINGS + [('to', 'PICTURE'), ('pad', 'ok'), ('to', 'GRAPHICS'), ('pad', 'ok')], 'HD-2D LIGHT: ON'),
    ('05b SETTINGS, GAMEPLAY', 'GAMEPLAY: BOSS HELP, REWIND and SISTERS ON CONTROLLER.',
     BASE, SETTINGS + [('to', 'GAMEPLAY'), ('pad', 'ok')], 'BOSS HELP: HP BAR AND HINTS'),
    ('05c SETTINGS, LINK PANEL', 'LINK PANEL: the panel ON or OFF, TAB SIZE and the two DROPS settings.',
     BASE, SETTINGS + [('to', 'LINK PANEL'), ('pad', 'ok')], 'TAB SIZE: NORMAL'),
    ('05e SETTINGS, LINK PANEL, off', 'LINK PANEL: OFF in WIDE SINGLE SCREEN: the other rows greyed, the line saying what '
     'the tab brings in.', dict(BASE, linkOn=False, screenMode=4, wideSingle=True, second=False),
     SETTINGS + [('to', 'LINK PANEL'), ('pad', 'ok')], 'THE TAB SLIDES IN THE SECOND SCREEN INSTEAD'),
    ('05d SETTINGS, SAVE FILE', 'SAVE FILE, the launcher only: IMPORT and EXPORT.',
     dict(BASE, saveFile={'has': True, 'date': 'DEC 8 22:40', 'games': 'A GAME IN SLOT 1'}), SETTINGS + [('to', 'SAVE FILE'), ('pad', 'ok')], 'IN USE: CHANGED DEC 8 22:40'),
    ('06 SETTINGS, CONTROLLER BUTTONS', 'CONTROLLER BUTTONS: the functions in two columns, the COMBOS column, the '
     'default keys.', BASE, SETTINGS + [('to', 'CONTROLLER BUTTONS'), ('pad', 'ok')], 'BACK TO DEFAULTS'),
    ('07 SETTINGS, CONTROLLER BUTTONS, waiting for a key', 'QUICK SAVE picked: its row waits for the new button.',
     BASE, SETTINGS + [('to', 'CONTROLLER BUTTONS'), ('pad', 'ok'), ('to', 'QUICK SAVE'), ('pad', 'ok')],
     'PRESS THE BUTTON FOR QUICK SAVE'),
    ('08 SETTINGS, RETROACHIEVEMENTS, off', 'SETTINGS > RETROACHIEVEMENTS as the app starts: off, not logged in.',
     BASE, SETTINGS + [('to', 'RETROACHIEVEMENTS'), ('pad', 'ok')], 'OFF: NOTHING IS SENT'),
    ('09 pause menu', 'The pause menu in a game, RetroAchievements on with the set loaded (so ACHIEVEMENTS is there).',
     PAUSE, [], 'QUIT TO TITLE'),
    ('09b pause menu, LINK PANEL off', 'The pause menu with the LINK panel off in WIDE SINGLE SCREEN: SECOND SCREEN opens the drawer.',
     dict(PAUSE, linkOn=False, screenMode=4, wideSingle=True, second=False), [('to', 'SECOND SCREEN')], 'SECOND SCREEN'),
    ('10 pause menu, SAVE STATES', 'SAVE STATES in a game: SAVE and LOAD on each used slot, SAVE picked.',
     PAUSE, [('to', 'SAVE STATES'), ('pad', 'ok')], 'B: BACK'),
    ('11 pause menu, ACHIEVEMENTS', 'ACHIEVEMENTS: the set\'s list at its top (RECENTLY UNLOCKED, then LOCKED, '
     'badges grey while locked).', PAUSE, [('to', 'ACHIEVEMENTS'), ('pad', 'ok')], 'RECENTLY UNLOCKED · 1'),
    ('12 pause menu, ACHIEVEMENTS, UNLOCKED group', 'ACHIEVEMENTS moved to its last group (up to BACK, then left): '
     'the unlocked ones with their dates and how many players have each.',
     PAUSE, [('to', 'ACHIEVEMENTS'), ('pad', 'ok'), ('pad', 'up'), ('pad', 'left')], '% OF PLAYERS HAVE IT'),
    ('13 pause menu, SETTINGS, RETROACHIEVEMENTS, on', 'SETTINGS > RETROACHIEVEMENTS on: logged in (as the '
     'stand-in PLAYER), the set loaded, what is sent.',
     PAUSE, SETTINGS + [('to', 'RETROACHIEVEMENTS'), ('pad', 'ok')], 'LOGGED IN AS PLAYER'),
    ('14 SETTINGS, a card signed', 'The launcher\'s SETTINGS at its fullest: a THE END card signed and RetroAchievements on.',
     SIGNED, SETTINGS + [('to', 'SIGNED CARDS')], 'SIGNED CARDS'),
    ('15 SETTINGS, SIGNED CARDS', 'SIGNED CARDS: the newest card, the run\'s numbers, the ten maps, the signature (made up) and DELETE.',
     SIGNED, SETTINGS + [('to', 'SIGNED CARDS'), ('pad', 'ok')], '1 OF 2'),
    ('16 SETTINGS, SIGNED CARDS, DELETE asks again', 'DELETE pressed once: SURE?, press again to delete the card.',
     SIGNED, SETTINGS + [('to', 'SIGNED CARDS'), ('pad', 'ok'), ('pad', 'up'), ('pad', 'ok')], 'PRESS AGAIN TO DELETE THIS CARD'),
]
if A.only:
    PAGES = [p for p in PAGES if A.only.lower() in p[0].lower()]

font_css = ''
if os.path.exists(A.font):   # one family the page names, as Roboto: the page's CSS as it is
    font_css = ('@font-face{font-family:"Trebuchet MS";font-weight:100 900;src:url(data:font/ttf;base64,%s)}'
                % base64.b64encode(open(A.font, 'rb').read()).decode())

problems, done = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, what, info, steps, expect in PAGES:
        errors = []
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.on('pageerror', lambda e: errors.append('page error: ' + str(e)))
        pg.on('console', lambda m: m.type == 'error' and errors.append('console: ' + m.text))
        pg.add_init_script(HOST % (json.dumps(info), json.dumps(THUMBS), json.dumps(ACH), json.dumps(BINDS), json.dumps(CARDS)))
        t0 = datetime.datetime(2026, 12, 9, 20, 0)
        pg.clock.install(time=t0)
        pg.clock.pause_at(t0 + datetime.timedelta(seconds=1))   # paused before the page: no frame on real time
        pg.goto('file://' + os.path.join(menu, 'index.html'))
        if font_css:
            pg.add_style_tag(content=font_css)
            if not pg.evaluate('document.fonts.load(\'16px "Trebuchet MS"\').then(f => f.length)'):
                errors.append('Roboto did not load')
        pg.wait_for_timeout(300)
        pg.clock.run_for(1500)   # the night castle a few frames on
        for kind, arg in steps:
            if kind == 'to':
                if not pg.evaluate(GOTO, arg):
                    errors.append('no row ' + arg)
            else:
                pg.evaluate('k => window.pad(k)', arg)
            pg.clock.run_for(100)
        pg.clock.run_for(400)    # under 3 s since the last key: SURE? still shows
        for _ in range(50):      # RA's pictures and the slots' are files and data URLs: loaded off the page's clock
            if pg.evaluate('[...document.images].every(i => i.complete)'):
                break
            pg.wait_for_timeout(100)
        errors += pg.evaluate(CHECK)
        text = pg.evaluate('document.body.innerText')
        if expect not in text:
            errors.append('"%s" not on the page' % expect)
        if 'v' + version not in text:
            errors.append('the footer has no v' + version)
        pg.screenshot(path=os.path.join(A.out, name + '.png'))
        pg.close()
        print('%-55s %s' % (name, '; '.join(errors) if errors else 'ok'))
        problems += [name + ': ' + e for e in errors]
        done.append((name, what))
    b.close()

if not A.only:
    with open(os.path.join(A.out, 'README.md'), 'w', encoding='utf-8') as f:
        f.write('# The launcher and pause menu, %s\n\n' % version)
        f.write('Every page of the launcher (`app/assets/menu`) at the Duo\'s top display, 1920 x 1080, drawn by '
                '`por-dual/tests/launcher/renderpages.py` on %s from %s. The real page in headless Chromium, moved '
                'with its own keys; the app\'s side is a stand-in. Text in Roboto, as on the Duo.\n\n'
                % (datetime.date.today().isoformat(),
                   'the %s APK\'s own page' % version if A.apk else 'the source tree\'s page'))
        f.write('| Picture | What it shows |\n|---|---|\n')
        for name, what in done:
            link = (name + '.png').replace(' ', '%20').replace('(', '%28').replace(')', '%29')
            f.write('| [%s](%s) | %s |\n' % (name, link, what))
        f.write('\nStand-ins, not the user\'s: the Europe ROM, three save states with made-up dates (their pictures '
                'are frames of the 0.34 showcase GIFs), RetroAchievements logged in as PLAYER with RA\'s public set '
                '9407 and the showcase reels\' made-up unlocks. Not here: the app\'s own LOG IN box (an Android '
                'dialog, not the page), other SCREEN LAYOUTs\' PICTURE rows, a failed or running login. The signed '
                'cards\' numbers and signatures are made up.\n\n'
                'The save state pictures are game art and the badges are RetroAchievements\': local only, never in '
                'chat, on a page or in a repo.\n')

print('menu: %s (%s)' % (menu, ', '.join('%s %s' % (n, 'same as the source tree' if s else 'differs from the source tree')
                                         for n, s in same.items())))
print('font: %s' % ('Roboto' if font_css else 'NOT FOUND, the system\'s sans-serif'))
print('%d pages, %s' % (len(done), 'PASS' if not problems else 'FAILED: %d problems' % len(problems)))
sys.exit(1 if problems else 0)
