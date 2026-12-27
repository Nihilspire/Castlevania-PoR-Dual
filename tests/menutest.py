#!/usr/bin/env python3
"""The launcher's SETTINGS page in headless Chromium with a stand-in for the app's Host bridge:
SCREENS cycles WIDE -> DOMINUS -> WIDE SINGLE SCREEN -> ORIGINAL -> SWAPPED -> WIDE, BORDERS shows only in
the two WIDE modes, the pref the app reads is written, and picking a mode clears R2's swap (as
Host.setInt does); with the swap on, WIDE reads "WIDE, GAME BELOW" and DOMINUS "DOMINUS, MAP LEFT". The
pause menu has LINK PANEL except in DOMINUS (the panel is always shown there). 0.21: SETTINGS > CONTROLLER
BUTTONS: the functions in order with their keys, pad moves over two columns, a pick asks the app (Host.rebind)
and the row waits, onRebind shows the new keys or NOT CHANGED, a pad move or show() stops a wait, BACK TO
DEFAULTS, back to SETTINGS on its row; the page fits and nothing meets or is cut off at four window sizes.
0.23: FAST FORWARD (NONE at first) and a third column, COMBOS: the COMBO KEY and the three combos as "L3 & L1",
pad moves into and out of it, a combo row's wait message, a refused key (onRebind(-2)), a new COMBO KEY shown on
every combo; the layout while a combo waits at five sizes (the Konkr's 960x640 too). 0.24: REWIND, a fourth
combo (L3 & X) and a function with no key at first (19 functions: 10 and 9 in the first two columns), and
SETTINGS > REWIND: ON / OFF. 0.28: SETTINGS > RETROACHIEVEMENTS (above CONTROLLER BUTTONS): its page's rows
(ON / OFF, LOG IN or LOG OUT, BACK), what each asks the app, LOG IN off while a login is under way, the lines under
it (who, the set, the USA ROM, a failed login, what's sent), the layout at five sizes, back to SETTINGS on its row.
0.29: ACHIEVEMENTS (the launcher's and pause menu's row and SETTINGS > RETROACHIEVEMENTS', only with a set loaded):
88 made-up achievements in rc_client's groups, each row's points, description and status line (date, progress and
its bar, missable / progression / win, rarity (0.31: only once unlocked), unsupported), text shown as text, pad moves by row and group with each
row in view, BACK and wrapping, a finger's scroll and tap, a refresh reading the list again, back where it was
opened, no list, the layout at five sizes; RA's pictures (made-up PNGs here): a badge per row, grey while locked, a
plain square for none or for one that isn't the app's own file, the game's icon, rows kept through pad moves.
0.34: SETTINGS > HIGHLIGHT LAST KILL and HELD DROPS IN GREEN (ON at first, between TAB SIZE and REWIND), each
turning off and on and writing its pref; the SETTINGS layout with them at five sizes. 0.36: the SCREENS row with
WIDE's fitted shape. 0.37: SAVE FILE (the launcher only, above CHANGE ROM): IMPORT, EXPORT (off with no save), PUT
BACK (only with a save kept, asking first, saying what it holds), what each asks the app, the app's answer and the
lines (when the save in use changed, its slots with a game), BACK on its row; CONTINUE and a LOAD of a state made
before the save changed ask first (a move or 5 s takes the question away), the others don't; the main menu at its
fullest and the page at five sizes. 0.38: SETTINGS > LINK PANEL, a page of its own for TAB SIZE, HIGHLIGHT LAST KILL
and HELD DROPS IN GREEN (BACK and the pad's back to SETTINGS on its row), and SETTINGS > BOSS HELP (HP BAR AND HINTS,
HP BAR ONLY, OFF; the pref written); SETTINGS 9 rows in the WIDE modes, 8 in the others; both pages at five sizes.
0.54: SIGNED CARDS (no row until a card is signed; both menus), a card at a time by pad and finger, the signature drawn
in its own proportions inside its box, BACK on its row, five sizes.
0.58: the launcher's six rows whatever is loaded or signed, the
pause menu's as they were, SETTINGS in pages (PICTURE: SCREEN LAYOUT, SCREENS until then, BORDERS, SMOOTH PICTURE; GAMEPLAY: BOSS
HELP, REWIND; LINK PANEL; CONTROLLER BUTTONS; RETROACHIEVEMENTS; the launcher's SAVE FILE and SIGNED CARDS), B and BACK one page up
on the row that opened it, the line under the title; SIGNED CARDS' DELETE by pad and finger: asked twice, a double tap no answer,
the question gone after 3 s or a move, the right card gone, the last one too, an app that couldn't.
0.60: SETTINGS > LINK PANEL > LINK PANEL: ON / OFF (its first row; OFF greys the other three, which then do nothing, and a line
under them says what there is instead in each SCREEN LAYOUT), the pause menu's LINK PANEL row then SECOND SCREEN in WIDE SINGLE
SCREEN and gone elsewhere, BOSS HELP HP BAR ONLY or OFF, the button's name on CONTROLLER BUTTONS; GAMEPLAY > SISTERS ON
CONTROLLER: ON / OFF.
Fails on any page error.
  python3 tests/menutest.py"""
import json, os, struct, sys, tempfile, zlib
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENU = 'file://' + os.path.join(ROOT, 'app', 'assets', 'menu', 'index.html')


def make_png(path, rgb):
    """A made-up 64 x 64 picture (a lit corner on a colour), standing in for an RA badge."""
    raw = b''.join(b'\x00' + b''.join(bytes((min(255, c + (x + y) * 2) for c in rgb)) for x in range(64))
                   for y in range(64))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 64, 64, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


PICS = tempfile.mkdtemp(prefix='menutest-pics-')
for n, rgb in (('b_1.png', (150, 40, 60)), ('b_2.png', (40, 90, 150)), ('g_1.png', (60, 40, 120))):
    make_png(os.path.join(PICS, n), rgb)
PICS_JS = 'window.__pics = %s;' % json.dumps(['file://' + os.path.join(PICS, n) for n in ('b_1.png', 'b_2.png', 'g_1.png')])

STUB = """
window.__prefs = {screenMode: 2, borderMode: 0, smooth: false, swap: false, rewind: true, tabSize: 0,
                  followKills: true, markHeld: true, bossHelp: 0, linkOn: true, sisterPad: true,
                  gfxSharp: false, gfxLight: false, screen: 'off'};
window.__started = false;
window.__rom = true; window.__region = 'USA';   // 0.27: the release in (USA or EUROPE)
window.Host = {
  info: function(){ var p = window.__prefs, m = p.screenMode;
        return JSON.stringify({version: '0.11', rom: window.__rom, romRegion: window.__region, started: window.__started,
        // 0.37: CONTINUE and the slots (with `old`: made before SAVE FILE changed the save), the save itself
        canContinue: !!window.__canContinue, continueOld: !!window.__continueOld, slots: window.__slots || [], saveFile: window.__saveFile,
        screenMode: m, borderMode: p.borderMode, smooth: p.smooth, rewind: p.rewind, tabSize: p.tabSize, second: true,
        followKills: p.followKills, markHeld: p.markHeld, bossHelp: p.bossHelp,   // 0.38: BOSS HELP
        linkOn: p.linkOn, sisterPad: p.sisterPad,   // 0.60
        gfxCan: window.__gfxCan, gfxSharp: p.gfxSharp, gfxLight: p.gfxLight, screen: p.screen, lookCan: window.__lookCan,
        // 0.36: the WIDE modes' fitted shape (MainActivity.wideShape), only when the test sets one
        wideShape: (m === 2 || m === 4) ? window.__wideShape : undefined,
        dominus: m === 3, wideSingle: m === 4, swap: (m === 2 || m === 3 || m === 4) && p.swap, ra: window.__ra,
        cards: (window.__cards || []).length}); },
  // RETROACHIEVEMENTS (0.28): the app answers with refresh() once it has acted (the test calls it)
  raOn: function(v){ window.__calls.push('raOn ' + v); window.__ra.on = v; },
  raLogin: function(){ window.__calls.push('raLogin'); },
  raLogout: function(){ window.__calls.push('raLogout'); },
  // ACHIEVEMENTS (0.29): the list as Ra.achievementsJson gives it
  raList: function(){ return JSON.stringify(window.__list); },
  cards: function(){ return JSON.stringify(window.__cards || []); },   // 0.54: SIGNED CARDS (app.js cardView)
  // 0.58: its DELETE (MainActivity.dropCard: the card signed at that time; false if it isn't there or couldn't be written)
  dropCard: function(at){ window.__calls.push('dropCard ' + at); if (window.__cantDrop) return false; var n = (window.__cards || []).length;
    window.__cards = (window.__cards || []).filter(function(c){ return String(c.at) !== at; }); return window.__cards.length < n; },
  setInt: function(k, v){ window.__prefs[k] = v; if (k === 'screenMode') window.__prefs.swap = false; },
  set: function(k, v){ window.__prefs[k] = v; },
  setScreen: function(k){ window.__prefs.screen = k; },
  start: function(c){ window.__calls.push('start ' + c); }, pickRom: function(){}, resume: function(){}, save: function(){},
  load: function(n){ window.__calls.push('load ' + n); },
  // SAVE FILE (0.37): the app answers with say() and refresh() once it has acted (the test calls them)
  importSave: function(){ window.__calls.push('importSave'); }, exportSave: function(){ window.__calls.push('exportSave'); },
  putBackSave: function(){ window.__calls.push('putBackSave'); },
  busy: function(){ return false; }, thumb: function(){ return ''; }, panel: function(){ window.__calls.push('panel'); }, quit: function(){}, exitApp: function(){},
  // CONTROLLER BUTTONS (0.21): the app's list, as Keymap.describe gives it; calls kept for the checks
  binds: function(){ return JSON.stringify(window.__binds); },
  rebind: function(i){ window.__calls.push('rebind ' + i); },
  cancelRebind: function(){ window.__calls.push('cancel'); },
  resetBinds: function(){ window.__calls.push('reset'); window.__binds = JSON.parse(JSON.stringify(window.__defaults)); }
};
window.__calls = [];
window.__ra = {on: false, user: '', points: '', saved: '', state: 'none', err: '', loading: false, noSet: false, gameErr: ''};
window.__defaults =[['UP', ['D-PAD UP']], ['DOWN', ['D-PAD DOWN']], ['LEFT', ['D-PAD LEFT']], ['RIGHT', ['D-PAD RIGHT']],
  ['A', ['A']], ['B', ['B']], ['X', ['X']], ['Y', ['Y']], ['L', ['L1']], ['R', ['R1']], ['START', ['START', 'ENTER']],
  ['SELECT', ['SELECT']], ['PAUSE MENU', ['MODE', 'ESC']], ['LINK PANEL', ['L2']], ['SWAP SCREENS', ['R2']],
  ['QUICK SAVE', ['L3']], ['QUICK LOAD', ['R3']], ['FAST FORWARD', []], ['REWIND', []]].map(function(r){ return {name: r[0], keys: r[1]}; })
  // 0.23: the COMBOS column, as Keymap.describe gives it
  .concat([{name: 'COMBO KEY', head: 'COMBOS', keys: ['L3']}, {name: 'SAVE SLOT 1', keys: ['L3 & L1']},
           {name: 'LOAD SLOT 1', keys: ['L3 & L2']}, {name: 'FAST FORWARD', keys: ['L3 & R1']},
           {name: 'REWIND', keys: ['L3 & X']}]);
window.__binds = JSON.parse(JSON.stringify(window.__defaults));
// 0.29: a made-up set of 88 (not RA's) in rc_client's groups: 2 recently unlocked, 1 almost there, 70 locked,
// 2 unsupported, 13 unlocked; the oddities on known rows
window.__T0 = 1764849600;   // 4 Dec 2025, noon UTC
window.__mklist = function(){
  var L = [], a = function(b, title, o){ var x = {b: b, id: 900000 + L.length, pts: 5, title: title, desc: 'Do thing ' + L.length,
    prog: '', pct: 0, time: 0, type: 0, rarity: 0}; for (var k in o || {}) x[k] = o[k]; L.push(x); };
  a(5, 'Recent One', {pts: 10, time: window.__T0, rarity: 12.4});
  a(5, 'Recent <b>Two</b> & "Co"', {pts: 1, time: window.__T0 + 60, desc: '<i>not markup</i>'});
  a(7, 'Nearly', {prog: '520/600', pct: 86.7});
  for (var i = 0; i < 70; i++) a(1, 'Locked ' + i, i === 0 ? {type: 1} : i === 1 ? {type: 2} : i === 2 ? {type: 3}
    : i === 3 ? {prog: '3/10', pct: 30} : i === 4 ? {rarity: 3.4} : i === 5 ? {desc: new Array(41).join('A long description. ')}
    : i === 6 ? {title: 'An_extremely_long_title_with_no_spaces_at_all_that_has_to_wrap_somewhere_inside_its_row', desc: ''} : {});
  a(3, 'Unsupported A'); a(3, 'Unsupported B');
  for (var j = 0; j < 13; j++) a(2, 'Unlocked ' + j, {time: window.__T0 - 86400 * 30});
  // 0.29, RA's pictures as Ra.achievementsJson gives them (kept files as file:// URLs; here two made-up PNGs): none
  // on row 10 (not fetched yet), one from elsewhere on row 8 (the page must not use it)
  var pics = window.__pics || ['', '', ''];
  L.forEach(function(x, i){ x.badge = i === 8 ? 'http://example.invalid/x.png' : i === 10 ? '' : pics[i % 2]; });
  return {title: 'Mock Set', icon: pics[2], unlocked: 15, total: 88, points: 120, pointsTotal: 1000, unsupported: 2, list: L};
};
window.__list = window.__mklist();
// 0.54: made-up signed cards as app.js cardView makes them, newest first: a full one signed across the pad, a bad ending
// with a dot for a signature (and a DEV mark), another mode's with the longest words and nothing signed
window.__mkcards = function(){
  var t = function(v, f){ return [['TIME', '24:07:40', -1], ['MAP', v, f], ['QUESTS', '37/37', f], ['BOSSES', '16/16', f], ['MASTERED', '23/23', f],
    ['ENEMIES', '155/155', f], ['LEVEL', '50', -1], ['KILLS', '12,548', -1], ['EXP', '396,855', -1], ['GOLD', '99,999,999', -1]]; };
  var m = function(f){ return ["Dracula's Castle", 'City of Haze', '13th Street', 'Sandy Grave', 'Forgotten City', 'Nation of Fools', 'Burnt Paradise',
    'Forest of Doom', 'Dark Academy', 'Nest of Evil'].map(function(n){ return [n, (f * 100).toFixed(2) + '%', f]; }); };
  var z = [], i; for (i = 0; i < 40; i++) z.push([0.1 + i * 0.02, 0.3 + 0.1 * Math.sin(i / 2)]);
  return [{at: 1797653018271, v: '0.54', head: 'DRACULA DEFEATED', party: 'JONATHAN & CHARLOTTE   HARD', dev: false, tiles: t('1000.00%', 1), maps: m(1), s: [z]},
          {at: 1797000000000, v: '0.54', head: 'THE BAD ENDING', party: 'JONATHAN & CHARLOTTE   NORMAL', dev: true, tiles: t('512.30%', 0.5123), maps: m(0.512), s: [[[0.5, 0.5]]]},
          {at: 1796000000000, v: '0.50', head: 'OLD AXE ARMOR MODE CLEARED', party: '<b>STELLA & LORETTA</b>   NORMAL', dev: false, tiles: t('3.10%', 0.0031), maps: [], s: []}];
};
"""
# the SIGNED CARDS page: every part inside the window and its box, none meeting, no text cut, clear of the footer
CARD_LAYOUT = """() => {
  const W = innerWidth, H = innerHeight, bad = [], q = s => [...document.querySelectorAll(s)];
  const els = q('.ahead, .sh, .sp, .sg, .sc canvas, .sd, .it, #msg'), r = els.map(e => e.getBoundingClientRect());
  els.forEach((e, i) => {
    const b = r[i], n = (e.className || e.id || e.tagName);
    if (b.left < 0 || b.top < 0 || b.right > W + 0.5 || b.bottom > H + 0.5) bad.push('outside: ' + n);
    if (e.scrollWidth > e.clientWidth + 1) bad.push('cut off: ' + n);
    for (let j = i + 1; j < els.length; j++) { const c = r[j];
      if (b.left < c.right - 0.5 && c.left < b.right - 0.5 && b.top < c.bottom - 0.5 && c.top < b.bottom - 0.5) bad.push('overlap: ' + n + ' / ' + (els[j].className || els[j].id || els[j].tagName)); }
  });
  q('.st span, .st b').forEach(e => { if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow === 'hidden') bad.push('text cut: ' + e.textContent); });
  q('.st').forEach(e => { if (e.scrollWidth > e.clientWidth + 1) bad.push('cell over: ' + e.textContent); });
  if (Math.max(...r.map(b => b.bottom)) > document.getElementById('foot').getBoundingClientRect().top + 0.5) bad.push('over the footer');
  return bad;
}"""
# the ink in the signature's box: how many lit pixels, the box they fill (in shares of it), the canvas' shape
CARD_INK = """() => { const c = document.getElementById('ink'); if (!c) return null;
  const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0, x0 = 1e9, x1 = -1, y0 = 1e9, y1 = -1;
  for (let i = 3; i < d.length; i += 4) if (d[i] > 128) { n++; const k = (i - 3) / 4, x = k % c.width, y = Math.floor(k / c.width);
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  return n ? {n: n, w: (x1 - x0 + 1) / c.width, h: (y1 - y0 + 1) / c.height, cx: (x0 + x1 + 1) / 2 / c.width, cy: (y0 + y1 + 1) / 2 / c.height,
              shape: (x1 - x0 + 1) / (y1 - y0 + 1)} : {n: 0}; }"""

# the ACHIEVEMENTS page (0.29): its parts inside the window and apart, the footer clear, nothing cut off sideways
ACH_LAYOUT = """() => {
  const W = innerWidth, H = innerHeight, bad = [];
  const els = [...document.querySelectorAll('.ahead, .alist, .it, #msg')];
  const r = els.map(e => e.getBoundingClientRect());
  els.forEach((e, i) => {
    const b = r[i];
    if (b.left < 0 || b.top < 0 || b.right > W + 0.5 || b.bottom > H + 0.5) bad.push('outside: ' + e.className + e.id);
    if (e.scrollWidth > e.clientWidth + 1) bad.push('cut off: ' + e.className + e.id);
    for (let j = i + 1; j < els.length; j++) {
      const c = r[j];
      if (b.left < c.right - 0.5 && c.left < b.right - 0.5 && b.top < c.bottom - 0.5 && c.top < b.bottom - 0.5)
        bad.push('overlap: ' + (e.className || e.id) + ' / ' + (els[j].className || els[j].id));
    }
  });
  document.querySelectorAll('.ac, .ac .at, .ac .ad, .ac .as, .ah').forEach(e => {
    if (e.scrollWidth > e.clientWidth + 1) bad.push('row cut off: ' + e.textContent.slice(0, 40));
  });
  const foot = document.getElementById('foot').getBoundingClientRect();
  if (Math.max(...r.map(b => b.bottom)) > foot.top + 0.5) bad.push('over the footer');
  const al = document.getElementById('alist');
  if (al && al.clientHeight < 3 * (al.querySelector('.ac') || {offsetHeight: 0}).offsetHeight) bad.push('list under 3 rows tall');
  return bad;
}"""

# the selected row whole inside the list's box
ACH_SEEN = """() => { const al = document.getElementById('alist'), s = al && al.querySelector('.ac.sel');
  if (!s) return null; const a = al.getBoundingClientRect(), r = s.getBoundingClientRect();
  return r.top >= a.top - 1 && r.bottom <= a.bottom + 1; }"""

NAMES = ['UP', 'DOWN', 'LEFT', 'RIGHT', 'A', 'B', 'X', 'Y', 'L', 'R', 'START', 'SELECT',
         'PAUSE MENU', 'LINK PANEL', 'SWAP SCREENS', 'QUICK SAVE', 'QUICK LOAD', 'FAST FORWARD', 'REWIND',
         'COMBO KEY', 'SAVE SLOT 1', 'LOAD SLOT 1', 'FAST FORWARD', 'REWIND']

# every row and the message inside the window, no two boxes meeting, no text cut off in its box
LAYOUT = """() => {
  const W = innerWidth, H = innerHeight, bad = [];
  const els = [...document.querySelectorAll('.bd, .bh, .it, #msg, h1, h2')];
  const r = els.map(e => e.getBoundingClientRect());
  els.forEach((e, i) => {
    const b = r[i];
    if (b.left < 0 || b.top < 0 || b.right > W + 0.5 || b.bottom > H + 0.5) bad.push('outside: ' + e.textContent.trim());
    if (e.scrollWidth > e.clientWidth + 1) bad.push('cut off: ' + e.textContent.trim());
    for (let j = i + 1; j < els.length; j++) {
      const c = r[j];
      if (b.left < c.right - 0.5 && c.left < b.right - 0.5 && b.top < c.bottom - 0.5 && c.top < b.bottom - 0.5)
        bad.push('overlap: ' + e.textContent.trim() + ' / ' + els[j].textContent.trim());
    }
  });
  const foot = document.getElementById('foot').getBoundingClientRect();
  const last = Math.max(...r.map(b => b.bottom));
  if (last > foot.top + 0.5) bad.push('over the footer');
  return bad;
}"""

def bd_rows(page):
    return page.eval_on_selector_all('.bd', 'els => els.map(e => [e.children[0].textContent, e.children[1].textContent, e.className])')

def sel_text(page):
    """The selected row's name (a function's, or the button's)."""
    return page.evaluate("(document.querySelector('.bd.sel span') || document.querySelector('.it.sel') || {textContent: ''}).textContent.trim()")

def rows(page):
    return page.eval_on_selector_all('.it', 'els => els.map(e => e.textContent.trim())')

def to_settings(page):
    main = rows(page)
    k = [i for i, r in enumerate(main) if r.startswith('SETTINGS')][0]
    for _ in range(k):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    return main

def open_row(page, row):
    """Down to the row that starts so, and A; the page's rows as they were."""
    s = rows(page)
    k = [i for i, r in enumerate(s) if r.startswith(row)]
    if not k:
        errors.append('no row %s in %s' % (row, s)); return s
    for _ in range(k[0]):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    return s

def to_page(page, row):
    """SETTINGS, then one of its pages (0.58); SETTINGS' rows."""
    to_settings(page)
    return open_row(page, row)

def to_panel(page):
    """SETTINGS > LINK PANEL (0.38: TAB SIZE, HIGHLIGHT LAST KILL and HELD DROPS IN GREEN moved there)."""
    return to_page(page, 'LINK PANEL')

errors = []
pause = {}
swapped = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 960, 'height': 540})
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(PICS_JS)
    page.add_init_script(STUB)
    page.goto(MENU)
    page.evaluate("window.show && show(false)")
    print('main:', to_settings(page))
    print('SETTINGS:', open_row(page, 'PICTURE'))
    seen = []
    for _ in range(6):
        r = rows(page)
        prefs = page.evaluate("window.__prefs")
        seen.append((r, prefs['screenMode']))
        print('settings (screenMode %d):' % prefs['screenMode'], r)
        page.evaluate("pad('ok')")          # the first row is SCREEN LAYOUT: cycle it
    # R2's swap as the app keeps it, seen in SETTINGS, then cleared by picking the next mode
    for mode in (2, 3, 4, 0):
        page.evaluate("window.__prefs.screenMode = %d; window.__prefs.swap = true; show(false)" % mode)
        to_page(page, 'PICTURE')
        swapped[mode] = rows(page)[0]
        page.evaluate("pad('ok')")
        swapped[mode] = (swapped[mode], page.evaluate("window.__prefs.swap"))
        print('swapped (screenMode %d):' % mode, swapped[mode])
    # the pause menu (a game running), in WIDE, DOMINUS and WIDE SINGLE SCREEN
    for mode in (2, 3, 4):
        page.evaluate("window.__prefs.screenMode = %d; window.__started = true; show(true)" % mode)
        pause[mode] = rows(page)
        print('pause (screenMode %d):' % mode, pause[mode])

    # REWIND (0.24): SETTINGS > REWIND: ON / OFF, the pref the app reads
    rw = {}
    page.evaluate("window.__prefs.screenMode = 2; window.__prefs.rewind = true; window.__started = false; show(false)")
    rw['settings'] = to_page(page, 'GAMEPLAY')
    rw['rows'] = rows(page)
    k = [i for i, r in enumerate(rw['rows']) if r.startswith('REWIND')]
    if k:
        for _ in range(k[0]):
            page.evaluate("pad('down')")
        page.evaluate("pad('ok')")
        rw['off'] = (rows(page)[k[0]], page.evaluate("window.__prefs.rewind"))
        page.evaluate("pad('ok')")
        rw['on'] = (rows(page)[k[0]], page.evaluate("window.__prefs.rewind"))
    print('rewind:', rw)

    # TAB SIZE (0.26): NORMAL -> LARGE -> LARGER -> NORMAL, the pref (0-2) written; the SETTINGS page fits
    # (0.38: on SETTINGS > LINK PANEL)
    ts = {'seen': []}
    page.evaluate("window.__prefs.screenMode = 2; window.__prefs.tabSize = 0; window.__started = false; show(false)")
    ts['settings'] = to_panel(page)
    ts['rows'] = rows(page)
    k = [i for i, r in enumerate(ts['rows']) if r.startswith('TAB SIZE')]
    if k:
        for _ in range(k[0]):
            page.evaluate("pad('down')")
        for _ in range(3):
            page.evaluate("pad('ok')")
            ts['seen'].append((rows(page)[k[0]], page.evaluate("window.__prefs.tabSize")))
    ts['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
        page.set_viewport_size({'width': w, 'height': h})
        page.evaluate("window.__prefs.screenMode = 2; show(false)")
        to_settings(page)
        ts['layout']['%dx%d' % (w, h)] = page.evaluate(LAYOUT)
        for name in ('PICTURE', 'GAMEPLAY', 'LINK PANEL'):
            page.evaluate("show(false)")
            to_page(page, name)
            ts['layout']['%s %dx%d' % (name, w, h)] = page.evaluate(LAYOUT)
    page.set_viewport_size({'width': 960, 'height': 540})
    print('tab size:', ts['seen'])

    # 0.38: SETTINGS > LINK PANEL (TAB SIZE, HIGHLIGHT LAST KILL, HELD DROPS IN GREEN, BACK) and BACK (or the pad's back)
    # to SETTINGS on its row; SETTINGS > GAMEPLAY > BOSS HELP: HP BAR AND HINTS -> HP BAR ONLY -> OFF -> HP BAR AND HINTS, the
    # pref (0-2) written, the mark kept on it; PICTURE 4 rows in WIDE (3 elsewhere: no BORDERS)
    lp = {}
    page.evaluate("window.__prefs.screenMode = 2; window.__prefs.bossHelp = 0; window.__started = false; show(false)")
    lp['settings'] = to_panel(page)
    lp['rows'] = rows(page)
    for _ in range(len(lp['rows']) - 1):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    lp['back'] = (rows(page) == lp['settings'], sel_text(page))
    page.evaluate("pad('ok')")
    page.evaluate("pad('back')")
    lp['pad_back'] = (rows(page) == lp['settings'], sel_text(page))
    page.evaluate("show(false)")
    to_page(page, 'GAMEPLAY')
    lp['play'] = rows(page)
    k = [i for i, r in enumerate(lp['play']) if r.startswith('BOSS HELP')]
    lp['boss_seen'] = []
    if k:
        for _ in range(k[0]):
            page.evaluate("pad('down')")
        for _ in range(3):
            page.evaluate("pad('ok')")
            lp['boss_seen'].append((rows(page)[k[0]], page.evaluate("window.__prefs.bossHelp"), sel_text(page)))
    lp['counts'] = {}
    for mode in (2, 4, 3, 0, 1):
        page.evaluate("window.__prefs.screenMode = %d; window.__started = false; show(false)" % mode)
        lp['counts'][mode] = (len(to_page(page, 'PICTURE')), len(rows(page)))
    page.evaluate("window.__prefs.screenMode = 2; window.__started = true; show(true)")
    to_settings(page)
    lp['pause_settings'] = rows(page)
    # 0.58: every page under SETTINGS says where it is, and B and its BACK row go one page up, onto the row that opened it
    lp['nest'] = []
    for started in ('false', 'true'):
        page.evaluate("window.__started = %s; window.__saveFile = {has: true, date: 'DEC 9 09:01'}; show(%s)" % (started, started))
        to_settings(page)
        lp['nest'].append((started, 'SETTINGS', page.evaluate("document.querySelector('h2').textContent"), None, None))
        for r in rows(page):
            if r == 'BACK':
                continue
            page.evaluate("show(%s)" % started)
            to_page(page, r)
            title = page.evaluate("document.querySelector('h2').textContent")
            page.evaluate("pad('back')")
            by_b = sel_text(page)
            page.evaluate("pad('ok')")
            page.evaluate("[...document.querySelectorAll('.it')].filter(e => e.textContent === 'BACK')[0].click()")
            lp['nest'].append((started, r, title, by_b, sel_text(page)))
        page.evaluate("pad('back')")
        lp['nest'].append((started, 'up', page.evaluate("document.querySelector('h2').textContent"), None, sel_text(page)))
    page.evaluate("window.__saveFile = undefined; window.__started = true; show(true)")
    page.evaluate("window.__started = false; show(false)")
    print('link panel:', lp['rows'], lp['back'], lp['pad_back'], 'boss help:', lp['boss_seen'], lp['counts'])
    print('pages:', lp['nest'])

    # 0.66: PICTURE > GRAPHICS, from the launcher and in a game: each row's switch and its pref, B back
    # onto GRAPHICS, the layout at four sizes; greyed and dead where the device can't
    # 0.69: there for all again (0.67, 0.68: only after a code), SMOOTH ART gone; the old code on the launcher's first page only
    # moves and picks, and a pref saved then changes nothing
    page.evaluate("window.__started = false; window.__prefs.devUnlock = false; show(false)")
    for q in 'up up down down left right left right back'.split(): page.evaluate("pad('%s')" % q)
    dv = [page.evaluate("window.__prefs.devUnlock"), page.evaluate("document.querySelector('h2').textContent"), page.evaluate("document.getElementById('msg').textContent")]
    page.evaluate("delete window.__prefs.devUnlock; show(false)"); to_page(page, 'PICTURE'); dv.append(rows(page)[-2:])
    print('no code:', dv)
    gx = {}
    for started in ('false', 'true'):
        page.evaluate("window.__started = %s; show(%s)" % (started, started))
        to_page(page, 'PICTURE'); open_row(page, 'GRAPHICS')
        g = [(page.evaluate("document.querySelector('h2').textContent"), rows(page))]
        for k in range(2):
            for _ in range(2):
                page.evaluate("pad('ok')")
                g.append((rows(page)[k], page.evaluate("[window.__prefs.gfxSharp, window.__prefs.gfxLight]")))
            page.evaluate("pad('down')")
        page.evaluate("pad('back')")
        g.append(sel_text(page)); gx[started] = g
    gx['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480)):
        page.set_viewport_size({'width': w, 'height': h})
        page.evaluate("show(true)"); to_page(page, 'PICTURE'); open_row(page, 'GRAPHICS')
        gx['layout']['%dx%d' % (w, h)] = page.evaluate(LAYOUT)
    page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("window.__gfxCan = false; show(true)"); to_page(page, 'PICTURE'); open_row(page, 'GRAPHICS')
    page.evaluate("pad('ok')")
    gx['cant'] = (page.evaluate("document.querySelectorAll('.it.off').length"), page.evaluate("window.__prefs.gfxSharp"))
    page.evaluate("window.__gfxCan = undefined; window.__started = false; show(false)")
    print('graphics:', gx)

    # 0.66: SCREEN LOOK's four steps, the pref's words and the pattern over the pages; greyed and dead where it can't
    looks = []
    page.evaluate("window.__started = false; show(false)"); to_page(page, 'PICTURE')
    LKROW = "[...document.querySelectorAll('.it')].map(e => e.textContent).find(s => /^SCREEN LOOK/.test(s))"
    LKNOW = "[window.__prefs.screen, document.body.className, (document.getElementById('screen') || {style: {display: 'none'}}).style.display]"
    k = [r.startswith('SCREEN LOOK') for r in rows(page)].index(True)
    for _ in range(k): page.evaluate("pad('down')")
    for _ in range(4):
        page.evaluate("pad('ok')"); looks.append([page.evaluate(LKROW)] + page.evaluate(LKNOW))
    page.evaluate("window.__lookCan = false; show(false)"); to_page(page, 'PICTURE')
    for _ in range(k): page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    lkcant = page.evaluate("[document.querySelectorAll('.it.off').length, window.__prefs.screen]")
    page.evaluate("window.__lookCan = undefined; show(false)")
    print('screen look:', looks, lkcant)

    # 0.36: WIDE fitted to its screen; SCREENS says the shape in WIDE and WIDE SINGLE SCREEN (with R2's swap too),
    # not in the others; refresh() (the app's call when the game's view changes size) reads it again; the page fits
    # with the longest label at five window sizes (the Konkr's 960 x 640 among them)
    ws = {'rows': {}, 'refresh': None, 'layout': {}}
    for shape in ('16:9', '3:2', '4:3', '16:10', '5:3'):
        for mode in (2, 4, 3, 0, 1):
            for sw in (False, True):
                page.evaluate("window.__wideShape = %s; window.__prefs.screenMode = %d; window.__prefs.swap = %s; "
                              "window.__started = false; show(false)" % (json.dumps(shape), mode, 'true' if sw else 'false'))
                to_page(page, 'PICTURE')
                ws['rows'][(shape, mode, sw)] = rows(page)[0]
    page.evaluate("window.__wideShape = '16:9'; window.__prefs.screenMode = 4; window.__prefs.swap = false; show(false)")
    to_page(page, 'PICTURE')
    before = rows(page)[0]
    page.evaluate("window.__wideShape = '3:2'; refresh()")
    ws['refresh'] = (before, rows(page)[0], sel_text(page))
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
        page.set_viewport_size({'width': w, 'height': h})
        page.evaluate("window.__wideShape = '16:10'; window.__prefs.screenMode = 4; window.__prefs.swap = true; show(false)")
        to_page(page, 'PICTURE')
        ws['layout']['%dx%d' % (w, h)] = (rows(page)[0], page.evaluate(LAYOUT))
    page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("window.__wideShape = undefined; window.__prefs.screenMode = 2; window.__prefs.swap = false")
    print('wide shape: %d rows; refresh %s; layout %s' % (len(ws['rows']), ws['refresh'], ws['layout']['960x640']))

    # 0.34: SETTINGS > HIGHLIGHT LAST KILL and HELD DROPS IN GREEN, both ON at first, after TAB SIZE (0.38: on the LINK
    # PANEL page); each turns off and on and writes its pref (the panel asks Native.followKills / markHeld)
    dk = {}
    for name, pref in (('HIGHLIGHT LAST KILL', 'followKills'), ('HELD DROPS IN GREEN', 'markHeld')):
        page.evaluate("window.__prefs.screenMode = 2; window.__prefs.%s = true; window.__started = false; show(false)" % pref)
        to_panel(page)
        r = rows(page)
        k = [i for i, x in enumerate(r) if x.startswith(name)]
        dk[pref] = {'at': k[0] if k else -1, 'rows': r}
        if k:
            for _ in range(k[0]):
                page.evaluate("pad('down')")
            page.evaluate("pad('ok')")
            dk[pref]['off'] = (rows(page)[k[0]], page.evaluate("window.__prefs.%s" % pref), sel_text(page))
            page.evaluate("pad('ok')")
            dk[pref]['on'] = (rows(page)[k[0]], page.evaluate("window.__prefs.%s" % pref), sel_text(page))
    print('drops settings:', {p: (v['at'], v.get('off'), v.get('on')) for p, v in dk.items()})

    # 0.60: LINK PANEL > LINK PANEL: ON / OFF, and what goes with it
    lk = {'off': {}, 'layout': {}}
    page.evaluate("window.__prefs.screenMode = 4; window.__started = true; show(true)")
    to_panel(page)
    lk['on'] = (rows(page), page.evaluate("document.getElementById('msg').textContent"))
    page.evaluate("pad('ok')")
    lk['turned'] = (rows(page), page.evaluate("window.__prefs.linkOn"), sel_text(page))
    was = page.evaluate("JSON.stringify(window.__prefs)")
    for _ in range(3):                        # the greyed rows: A does nothing
        page.evaluate("pad('down')"); page.evaluate("pad('ok')")
    lk['grey'] = (page.eval_on_selector_all('.it.off', 'els => els.map(e => e.textContent.trim())'),
                  page.evaluate("JSON.stringify(window.__prefs)") == was)
    for mode in (0, 1, 2, 3, 4):
        page.evaluate("window.__prefs.screenMode = %d; show(true)" % mode)
        pm = rows(page)
        to_panel(page)
        lk['off'][mode] = (pm, page.evaluate("document.getElementById('msg').textContent"))
        for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
            page.set_viewport_size({'width': w, 'height': h})
            lk['layout']['mode %d, %dx%d' % (mode, w, h)] = page.evaluate(LAYOUT)
        page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("window.__calls = []; show(true)")
    open_row(page, 'SECOND SCREEN')
    lk['calls'] = page.evaluate("window.__calls")
    page.evaluate("show(true)")
    to_page(page, 'GAMEPLAY')
    lk['boss'] = [rows(page)[0]]
    for _ in range(3):
        page.evaluate("pad('ok')"); lk['boss'].append((rows(page)[0], page.evaluate("window.__prefs.bossHelp")))
    page.evaluate("window.__prefs.bossHelp = 1; show(true)")
    to_page(page, 'GAMEPLAY')
    lk['boss1'] = rows(page)[0]
    page.evaluate("window.__prefs.bossHelp = 0; show(true)")
    to_page(page, 'CONTROLLER BUTTONS')
    lk['bind'] = [r[0] for r in bd_rows(page)][12:15]
    page.evaluate("show(true)")
    to_panel(page)
    page.evaluate("pad('ok')")
    lk['back_on'] = (rows(page), page.evaluate("window.__prefs.linkOn"), page.evaluate("document.getElementById('msg').textContent"))
    # SISTERS ON CONTROLLER
    page.evaluate("window.__prefs.screenMode = 2; window.__started = false; show(false)")
    to_page(page, 'GAMEPLAY')
    lk['sis'] = []
    page.evaluate("pad('down')"); page.evaluate("pad('down')")
    for _ in range(2):
        page.evaluate("pad('ok')"); lk['sis'].append((sel_text(page), page.evaluate("window.__prefs.sisterPad")))
    page.evaluate("window.__calls = []; show(false)")
    print('link off:', {k: v for k, v in lk.items() if k != 'layout'})

    # CONTROLLER BUTTONS (0.21), from the launcher's SETTINGS
    cb = {}
    page.evaluate("window.__prefs.screenMode = 2; window.__started = false; window.__calls = []; show(false)")
    to_settings(page)
    srows = rows(page)
    cb['settings'] = srows
    k = srows.index('CONTROLLER BUTTONS') if 'CONTROLLER BUTTONS' in srows else -1
    for _ in range(k):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    cb['rows'] = bd_rows(page)
    cb['extra'] = rows(page)
    print('buttons:', [(r[0], r[1]) for r in cb['rows']], cb['extra'])
    # pad: 19 functions (0.24), 10 in the first column (UP..R), 9 in the second (START..REWIND), then the
    # COMBOS column (COMBO KEY and the four); right jumps a column, left comes back, down runs on from a
    # column's foot into the next one's head
    page.evaluate("pad('right')"); cb['right'] = sel_text(page)
    page.evaluate("pad('left')"); cb['left'] = sel_text(page)
    for _ in range(10):
        page.evaluate("pad('down')")
    cb['down10'] = sel_text(page)                                               # START, the second column's head
    page.evaluate("pad('right')"); cb['right_combo'] = sel_text(page)            # START -> COMBO KEY
    page.evaluate("pad('right')"); cb['right_end'] = sel_text(page)              # nothing past COMBOS
    page.evaluate("pad('left')"); cb['left_combo'] = sel_text(page)              # back to START
    for _ in range(8):
        page.evaluate("pad('down')")
    cb['rw_row'] = sel_text(page)                                                # REWIND (row 18)
    page.evaluate("pad('right')"); cb['rw_right'] = sel_text(page)               # the last combo (row 23)
    cb['rw_right_sel'] = page.evaluate("[...document.querySelectorAll('.bd')].findIndex(e => e.classList.contains('sel'))")
    cb['combo_idle_msg'] = page.evaluate("document.getElementById('msg').textContent")
    page.evaluate("pad('down')"); cb['after_combos'] = sel_text(page)           # BACK TO DEFAULTS
    page.evaluate("pad('up'); pad('up'); pad('up'); pad('up')")                 # SAVE SLOT 1 (row 20)
    cb['combo_picked'] = sel_text(page)
    page.evaluate("window.__calls = []; pad('ok')")
    cb['combo_calls'] = page.evaluate("window.__calls.slice()")
    cb['combo_wait_msg'] = page.evaluate("document.getElementById('msg').textContent")
    cb['combo_layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
        page.set_viewport_size({'width': w, 'height': h})
        cb['combo_layout']['%dx%d' % (w, h)] = page.evaluate(LAYOUT)
    page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("onRebind(-2)")
    cb['refused_msg'] = page.evaluate("document.getElementById('msg').textContent")
    page.evaluate("window.__binds[19].keys = ['SELECT']; window.__binds[20].keys = ['SELECT & L1']; onRebind(19)")
    cb['combo_key_msg'] = page.evaluate("document.getElementById('msg').textContent")
    cb['combo_rows_after'] = [(r[0], r[1]) for r in bd_rows(page)[19:21]]
    cb['heading'] = page.evaluate("[...document.querySelectorAll('.bh')].map(e => e.textContent)")
    page.evaluate("window.__binds = JSON.parse(JSON.stringify(window.__defaults)); window.__calls = []; " +
                  "while (document.querySelector('.bd.sel span') && document.querySelector('.bd.sel span').textContent !== 'UP' " +
                  "|| !document.querySelector('.bd.sel')) pad('down')")
    page.evaluate("onRebind(-1)")
    # pick A (row 4): the app is asked, the row waits
    page.evaluate("pad('left'); pad('down'); pad('down'); pad('down'); pad('down')")
    cb['picked'] = sel_text(page)
    page.evaluate("pad('ok')")
    cb['calls_ok'] = page.evaluate("window.__calls.slice()")
    cb['waiting'] = bd_rows(page)[4]
    cb['msg_wait'] = page.evaluate("document.getElementById('msg').textContent")
    # the app bound it: A and B swapped
    page.evaluate("window.__binds[4].keys = ['B']; window.__binds[5].keys = ['A']; onRebind(4)")
    cb['after'] = bd_rows(page)[4:6]
    cb['msg_after'] = page.evaluate("document.getElementById('msg').textContent")
    # BACK cancels a wait
    page.evaluate("pad('ok')")
    page.evaluate("onRebind(-1)")
    cb['cancel_msg'] = page.evaluate("document.getElementById('msg').textContent")
    cb['cancel_rows'] = [r[2] for r in bd_rows(page)]
    # a tap on a row asks too
    page.evaluate("window.__calls = []")
    page.click('.bd:nth-child(14)')
    cb['tap'] = page.evaluate("window.__calls.slice()")
    # the layout while waiting, at 16:9 (the Duo's top display), 4:3 and a small window
    cb['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480)):
        page.set_viewport_size({'width': w, 'height': h})
        cb['layout']['%dx%d' % (w, h)] = page.evaluate(LAYOUT)
    page.set_viewport_size({'width': 960, 'height': 540})
    # a pad move stops the wait; BACK TO DEFAULTS
    page.evaluate("window.__calls = []; pad('down')")
    cb['move_cancels'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__calls = []")
    n = len(cb['rows'])
    for _ in range(n + 2):
        if sel_text(page) == 'BACK TO DEFAULTS':
            break
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    cb['reset'] = page.evaluate("window.__calls.slice()")
    cb['after_reset'] = bd_rows(page)[4:6]
    cb['msg_reset'] = page.evaluate("document.getElementById('msg').textContent")
    # back: to SETTINGS on its CONTROLLER BUTTONS row
    page.evaluate("pad('back')")
    cb['back_rows'] = rows(page)
    cb['back_sel'] = sel_text(page)
    # waiting when the menu is shown again (the app closed and opened it): the wait is dropped
    page.evaluate("pad('ok')")
    page.evaluate("pad('ok'); window.__calls = []; show(false)")
    cb['show_cancels'] = page.evaluate("window.__calls.slice()")
    # in the pause menu's SETTINGS too
    page.evaluate("window.__started = true; show(true)")
    to_settings(page)
    cb['pause_settings'] = rows(page)
    # 0.27: the launcher says which release is in (USA, EUROPE); none picked: what to pick; in play: nothing
    reg = {}
    for rom, region, started in ((True, 'USA', False), (True, 'EUROPE', False), (False, '', False), (True, 'EUROPE', True)):
        page.evaluate("window.__rom = %s; window.__region = '%s'; window.__started = %s; show(%s)"
                      % (str(rom).lower(), region, str(started).lower(), str(started).lower()))
        key = (rom, region, started)
        reg[key] = {'msg': page.evaluate("document.getElementById('msg').textContent"), 'layout': {}}
        for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480)):
            page.set_viewport_size({'width': w, 'height': h})
            reg[key]['layout']['%dx%d' % (w, h)] = page.evaluate(LAYOUT)
        page.set_viewport_size({'width': 960, 'height': 540})

    # RETROACHIEVEMENTS (0.28): SETTINGS' row above CONTROLLER BUTTONS, its page: ON / OFF, LOG IN (the app's own
    # box), LOG OUT, the lines under it; back to SETTINGS on its row
    ra = {}
    msg = "document.getElementById('msg').innerText"
    page.evaluate("window.__rom = true; window.__region = 'EUROPE'; window.__started = false; window.__calls = []; show(false)")
    to_settings(page)
    ra['settings'] = rows(page)
    k = [i for i, r in enumerate(ra['settings']) if r.startswith('RETROACHIEVEMENTS')]
    if k:
        for _ in range(k[0]):
            page.evaluate("pad('down')")
        page.evaluate("pad('ok')")
    ra['off_rows'] = rows(page)
    ra['off_msg'] = page.evaluate(msg)
    page.evaluate("pad('ok'); refresh()")                       # ON (the app answers with refresh())
    ra['on_rows'] = rows(page)
    ra['on_msg'] = page.evaluate(msg)
    page.evaluate("pad('down'); pad('ok')")                     # LOG IN: the app's box
    ra['login_calls'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__ra.state = 'busy'; window.__ra.saved = 'TestUser'; say('LOGGING IN...')")
    ra['busy'] = (rows(page), page.evaluate("[...document.querySelectorAll('.it')].map(e => e.className)"), page.evaluate(msg))
    page.evaluate("window.__calls = []; pad('ok')")             # LOG IN is off while one is under way
    ra['busy_calls'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__ra.state = 'in'; window.__ra.user = 'TestUser'; window.__ra.points = '5'; " +
                  "window.__ra.game = 'Castlevania: Portrait of Ruin'; window.__ra.unlocked = '2'; window.__ra.total = '88'; " +
                  "say('LOGGED IN AS TESTUSER')")
    ra['in'] = (rows(page), page.evaluate(msg))
    ra['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
        page.set_viewport_size({'width': w, 'height': h})
        ra['layout']['%dx%d' % (w, h)] = page.evaluate(LAYOUT)
    page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("window.__calls = []; pad('ok')")             # LOG OUT (the row is still the second)
    ra['logout_calls'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__ra.state = 'none'; window.__ra.user = ''; window.__ra.game = ''; window.__region = 'USA'; refresh()")
    ra['usa_msg'] = page.evaluate(msg)
    page.evaluate("window.__ra.state = 'failed'; window.__ra.err = 'No response'; refresh()")
    ra['failed_msg'] = page.evaluate(msg)
    page.evaluate("pad('back')")
    ra['back'] = (rows(page)[0], sel_text(page))
    page.evaluate("window.__started = true; show(true)")
    to_settings(page)
    ra['pause_settings'] = rows(page)
    print('retroachievements:', ra['on_rows'], ra['in'])

    # ACHIEVEMENTS (0.29): the main menus' row while a set is loaded, the page, pad and finger, back
    ac = {}
    sel_a = "(document.querySelector('.ac.sel') || {dataset: {a: -1}}).dataset.a | 0"
    RA_IN = ("window.__ra = {on: true, user: 'TestUser', points: '120', saved: 'TestUser', state: 'in', err: '', "
             "game: 'Mock Set', unlocked: '15', total: '88', loading: false, noSet: false, gameErr: ''}; ")
    page.evaluate(RA_IN + "window.__region = 'EUROPE'; window.__started = false; show()")
    ac['launcher'] = rows(page)
    page.evaluate("window.__ra.game = ''; refresh()")
    ac['launcher_noset'] = rows(page)
    page.evaluate("window.__ra.game = 'Mock Set'; window.__ra.on = false; refresh()")
    ac['launcher_off'] = rows(page)
    page.evaluate(RA_IN + "window.__started = true; show()")
    ac['pause'] = rows(page)
    if 'ACHIEVEMENTS' in ac['pause']:
        for _ in range(ac['pause'].index('ACHIEVEMENTS')):
            page.evaluate("pad('down')")
        page.evaluate("pad('ok')")
    ac['head'] = page.evaluate("[...document.querySelectorAll('.ahead div')].map(e => e.textContent)")
    ac['groups'] = page.evaluate("[...document.querySelectorAll('.ah')].map(e => e.textContent)")
    ac['n'] = page.evaluate("document.querySelectorAll('.ac').length")
    ac['sel0'] = page.evaluate(sel_a)
    rowinfo = lambda i: page.evaluate("""i => { const e = document.querySelector('.ac[data-a="' + i + '"]');
      return {cls: e.className, title: e.querySelector('.at span').textContent, pts: e.querySelector('.at b').textContent,
              desc: (e.querySelector('.ad') || {textContent: null}).textContent, st: e.querySelector('.as').textContent,
              bar: (e.querySelector('.bar i') || {style: {width: null}}).style.width,
              tags: e.querySelectorAll('.at span *, .ad *').length}; }""", i)
    ac['rows'] = {i: rowinfo(i) for i in (0, 1, 2, 3, 4, 5, 6, 7, 9, 73, 75)}
    ac['msg'] = page.evaluate("document.getElementById('msg').textContent")
    # 0.29: RA's pictures: a badge on each row (grey while locked), a plain square where there is none or it isn't
    # the app's own file, the game's icon in the heading
    page.wait_for_function("[...document.querySelectorAll('#wrap img')].every(i => i.complete)", timeout=5000)
    ac['pics'] = page.evaluate("""() => { const q = s => [...document.querySelectorAll(s)];
      const f = i => getComputedStyle(document.querySelector('.ac[data-a="' + i + '"] .ai')).filter;
      return {imgs: q('.ac img.ai').length, loaded: q('.ac img.ai').filter(i => i.naturalWidth === 64).length,
              blank: q('.ac div.ai').map(e => +e.parentNode.dataset.a),
              foreign: document.getElementById('alist').innerHTML.includes('example.invalid'),
              icon: (document.querySelector('.ahead .t1 img') || {naturalWidth: 0}).naturalWidth,
              locked: f(3), won: f(0), recent: f(1), size: document.querySelector('.ac[data-a="3"] .ai').getBoundingClientRect().width}; }""")
    page.screenshot(path=os.path.join(PICS, 'achievements.png'))
    ac['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
        page.set_viewport_size({'width': w, 'height': h})
        ac['layout']['%dx%d' % (w, h)] = page.evaluate(ACH_LAYOUT)
    page.set_viewport_size({'width': 960, 'height': 540})
    # right / left: a group at a time, BACK after the last
    page.evaluate("document.querySelector('.ac[data-a=\"0\"] img').__kept = 7")
    ac['right'] = []
    for _ in range(5):
        page.evaluate("pad('right')")
        ac['right'].append(page.evaluate(sel_a) if page.evaluate("!!document.querySelector('.ac.sel')") else 'BACK')
    # 0.29: pad moves only move the mark: the rows (and their pictures) are the same elements
    ac['pics_kept'] = page.evaluate("(document.querySelector('.ac[data-a=\"0\"] img') || {}).__kept")
    ac['left'] = []
    for _ in range(3):
        page.evaluate("pad('left')")
        ac['left'].append(page.evaluate(sel_a))
    # down through every row from the top: each one in view when picked, then BACK, then the top again
    page.evaluate("pad('left'); pad('left')")
    ac['top'] = page.evaluate(sel_a)
    ac['unseen'] = []
    for i in range(1, 88):
        page.evaluate("pad('down')")
        if page.evaluate(sel_a) != i or not page.evaluate(ACH_SEEN):
            ac['unseen'].append(i)
    page.evaluate("pad('down')")
    ac['to_back'] = sel_text(page)
    page.evaluate("pad('down')")
    ac['wrap'] = (page.evaluate(sel_a), page.evaluate(ACH_SEEN),
                  page.evaluate("document.getElementById('alist').scrollTop"))
    page.evaluate("pad('up'); pad('up')")
    ac['up_wrap'] = (page.evaluate(sel_a), page.evaluate(ACH_SEEN))
    # a finger: the list scrolls by itself (a refresh keeps it there), a tap picks a row and stays on the page
    page.evaluate("document.getElementById('alist').scrollTop = 600; refresh()")
    ac['kept'] = page.evaluate("document.getElementById('alist').scrollTop")
    page.click('.ac[data-a="40"]')
    ac['tap'] = (page.evaluate(sel_a), page.evaluate("!!document.getElementById('alist')"))
    # an unlock while the page is open (the app's refresh): the list read again
    page.evaluate("var x = window.__list.list.splice(10, 1)[0]; x.b = 5; x.time = window.__T0 + 120; "
                  "window.__list.list.splice(2, 0, x); window.__list.unlocked = 16; refresh()")
    ac['after_unlock'] = (page.evaluate("[...document.querySelectorAll('.ah')].map(e => e.textContent)"),
                          page.evaluate("document.querySelector('.ahead .t2').textContent"))
    page.evaluate("pad('back')")
    ac['back'] = (rows(page), sel_text(page))
    # from SETTINGS > RETROACHIEVEMENTS, and back there
    page.evaluate("show()")
    to_settings(page)
    k = [i for i, r in enumerate(rows(page)) if r.startswith('RETROACHIEVEMENTS')][0]
    for _ in range(k):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    ac['ra_rows'] = rows(page)
    for _ in range(ac['ra_rows'].index('ACHIEVEMENTS') if 'ACHIEVEMENTS' in ac['ra_rows'] else 0):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    ac['ra_open'] = page.evaluate("!!document.getElementById('alist')")
    page.evaluate("pad('back')")
    ac['ra_back'] = (rows(page), sel_text(page))
    # no list from the app: the page says so, BACK only
    page.evaluate("window.__list = null; show()")
    k = rows(page).index('ACHIEVEMENTS')
    for _ in range(k):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    ac['empty'] = (page.evaluate("document.querySelectorAll('.ac').length"), rows(page),
                   page.evaluate("document.getElementById('msg').textContent"), page.evaluate(ACH_LAYOUT))
    page.evaluate("pad('ok')")
    ac['empty_back'] = sel_text(page)
    page.evaluate("window.__list = window.__mklist()")
    print('achievements:', ac['groups'], ac['right'], ac['left'])
    print('pictures:', ac['pics'], 'the page with them:', os.path.join(PICS, 'achievements.png'))

    # 0.54: SIGNED CARDS, which the launcher shows (the panel has no tab for them)
    sc = {}
    MSG0 = "document.getElementById('msg').textContent"
    card = lambda: page.evaluate("""() => ({head: document.querySelector('.sh').textContent, party: document.querySelector('.sp').textContent,
      tags: document.querySelectorAll('.sp b').length, of: document.querySelector('.ahead .t2').textContent, date: document.querySelector('.sd').textContent,
      cells: [...document.querySelectorAll('.st')].map(e => e.querySelector('span').textContent + '=' + e.querySelector('b').textContent),
      full: document.querySelectorAll('.st.full').length, bars: document.querySelectorAll('.st .bar').length,
      off: [...document.querySelectorAll('.it.off')].map(e => e.textContent)})""")
    page.evaluate("window.__started = false; window.__cards = []; show()")
    to_settings(page)
    sc['none'] = rows(page)
    page.evaluate("window.__cards = __mkcards(); show()")
    sc['main'] = rows(page)
    sc['launcher'] = to_page(page, 'SIGNED CARDS')
    sc['first'] = (card(), rows(page), page.evaluate(MSG0), page.evaluate(CARD_INK))
    page.evaluate("pad('left')"); sc['left_end'] = card()['of']
    page.evaluate("pad('right')"); sc['second'] = (card(), page.evaluate(CARD_INK))
    page.click('.list.row .it:last-child'); sc['third'] = (card(), page.evaluate(CARD_INK))
    page.evaluate("pad('right')"); sc['right_end'] = card()['of']
    page.click('.list.row .it:first-child'); sc['tap_newer'] = card()['of']
    sc['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640), (2560, 1440)):
        page.set_viewport_size({'width': w, 'height': h})
        bad = []
        for i in range(3):
            page.evaluate("show()"); to_page(page, 'SIGNED CARDS')
            page.evaluate("for (var i = 0; i < %d; i++) pad('right')" % i)
            bad += ['card %d: %s' % (i + 1, x) for x in page.evaluate(CARD_LAYOUT)]
            page.evaluate("pad('up'); pad('ok')")   # DELETE asking
            bad += ['card %d, SURE?: %s' % (i + 1, x) for x in page.evaluate(CARD_LAYOUT)]
            if page.evaluate("document.querySelector('.it.del').textContent") != 'SURE?':
                bad.append('card %d: DELETE did not ask' % (i + 1))
            page.evaluate("pad('back'); pad('down')")
        sc['layout']['%dx%d' % (w, h)] = bad
        if (w, h) == (1920, 1080):
            page.evaluate("pad('left'); pad('left')"); page.screenshot(path=os.path.join(PICS, 'cards.png'))
    page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("pad('back')"); sc['back'] = sel_text(page)
    page.evaluate("pad('ok'); pad('ok')"); sc['ok_back'] = sel_text(page)
    page.evaluate("pad('ok')"); page.click('.it.sel'); sc['tap_back'] = sel_text(page)
    page.evaluate("pad('ok'); window.__cards = [__mkcards()[0]]; refresh()"); sc['one'] = (rows(page), page.evaluate(MSG0), card()['of'])
    # 0.58, DELETE: up picks it, A asks (red, SURE?), a second press within 350 ms is a double tap, a later one deletes
    DEL = "(function(){ var e = document.querySelector('.it.del'); return e ? [e.textContent, e.classList.contains('sel'), e.classList.contains('arm')] : null; })()"
    look = lambda: {'del': page.evaluate(DEL), 'sel': sel_text(page), 'msg': page.evaluate(MSG0), 'calls': page.evaluate("window.__calls.slice()"),
                    'heads': page.evaluate("window.__cards.map(c => c.head)"), 'of': page.evaluate("(document.querySelector('.ahead .t2') || {textContent: ''}).textContent"),
                    'card': page.evaluate("!!document.querySelector('.sc')")}
    dl = {}
    page.evaluate("window.__cards = __mkcards(); window.__calls = []; show()")
    to_page(page, 'SIGNED CARDS')
    page.evaluate("pad('right')")                                            # the second card
    dl['idle'] = look()
    page.evaluate("pad('up')"); dl['picked'] = look()
    page.evaluate("pad('ok')"); dl['asked'] = look()
    page.evaluate("pad('ok')"); dl['double'] = look()                         # at once: not an answer
    page.evaluate("pad('back')"); dl['b'] = look()                            # B: not deleting, still on the page
    page.evaluate("pad('ok'); pad('left')"); dl['moved'] = look()             # another card: the question gone
    page.evaluate("pad('right'); pad('up'); pad('ok'); pad('down')"); dl['down'] = look()
    page.evaluate("pad('up'); pad('ok')"); page.wait_for_timeout(3300); dl['late'] = look()   # 3 s: gone
    page.evaluate("pad('ok'); window.__cards = window.__cards.slice(); refresh()"); dl['refresh'] = look()
    page.evaluate("pad('ok')"); page.wait_for_timeout(450)
    page.evaluate("window.__cantDrop = true; pad('ok')"); dl['cant'] = look()
    page.evaluate("window.__cantDrop = false; window.__calls = []; pad('up'); pad('ok')"); page.wait_for_timeout(450)
    page.evaluate("pad('ok')"); dl['gone'] = look()                           # the second card of three
    page.click('.it.del'); dl['tap'] = look()                                 # by finger: the old axe armor's, now the last
    page.wait_for_timeout(450)
    page.click('.it.del'); dl['tap_gone'] = look()
    page.evaluate("pad('up'); pad('ok')"); page.wait_for_timeout(450)
    page.evaluate("pad('ok')"); dl['last'] = look()
    page.evaluate("pad('up')"); dl['last_up'] = look()
    dl['last_layout'] = page.evaluate(CARD_LAYOUT)
    page.evaluate("pad('ok')"); dl['after'] = (rows(page), sel_text(page))
    page.evaluate("window.__cards = __mkcards(); var d = Host.dropCard; window.__d = d; delete Host.dropCard; show()")
    to_page(page, 'SIGNED CARDS'); page.evaluate("pad('up')"); dl['old_app'] = look()
    page.evaluate("Host.dropCard = window.__d")
    # from the pause menu: back there on its row, and on the row in its place once the last is gone
    page.evaluate("window.__cards = [__mkcards()[0]]; window.__started = true; show(true)")
    dl['pause_rows'] = open_row(page, 'SIGNED CARDS')
    page.evaluate("pad('back')"); dl['pause_back'] = sel_text(page)
    page.evaluate("pad('ok'); pad('up'); pad('ok')"); page.wait_for_timeout(450)
    page.evaluate("pad('ok'); pad('back')"); dl['pause_gone'] = (rows(page), sel_text(page))
    page.evaluate("window.__started = false")
    page.evaluate("window.__cards = __mkcards(); window.__started = true; show(true)"); sc['pause'] = rows(page)
    page.evaluate("window.__prefs.screenMode = 3; show(true)"); sc['pause_dominus'] = rows(page)
    page.evaluate("window.__prefs.screenMode = 2; show(true)"); to_settings(page); sc['pause_settings'] = rows(page)
    page.evaluate("window.__started = false; window.__cards = []; show()")
    print('signed cards:', sc['first'][0]['cells'][:3], 'the page:', os.path.join(PICS, 'cards.png'))

    # 0.37: SAVE FILE: the launcher's SETTINGS (not the pause menu's), its
    # page's rows and lines, what each asks the app, the app's answer shown, EXPORT off with no save, PUT BACK only
    # with one kept and asking first, B back on its row; CONTINUE and a LOAD of a state made before the save changed
    # ask first, the others don't; the main menu, SETTINGS and the page fit at five sizes with their longest lines
    MSG = "document.getElementById('msg').textContent"
    sv = {}
    page.evaluate("window.__started = false; window.__calls = []; window.__saveFile = {has: true, date: 'DEC 9 09:01'}; "
                  "window.__ra.on = false; window.__region = 'USA'; window.__rom = true; "
                  "window.__canContinue = true; window.__continueOld = false; show(false)")
    sv['main'] = rows(page)
    page.evaluate("window.__started = true; show(true)")
    sv['pause'] = rows(page)
    to_settings(page)
    sv['pause_settings'] = rows(page)
    page.evaluate("window.__started = false; show(false); pad('ok')")
    sv['cont_plain'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__calls = []; window.__continueOld = true; show(false); pad('ok')")
    sv['cont_warn'] = (page.evaluate("window.__calls.slice()"), page.evaluate(MSG), sel_text(page))
    page.evaluate("pad('down'); pad('up')")
    sv['cont_moved'] = (page.evaluate(MSG), page.evaluate("window.__calls.slice()"))
    page.evaluate("pad('ok'); pad('ok')")
    sv['cont_twice'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__calls = []; show(false); pad('ok')")
    page.wait_for_timeout(5400)
    page.evaluate("pad('ok')")
    sv['cont_late'] = (page.evaluate("window.__calls.slice()"), page.evaluate(MSG))   # the warning ran out: warns again
    # the page
    page.evaluate("window.__calls = []; window.__continueOld = false; show(false)")
    sv['settings'] = to_page(page, 'SAVE FILE')
    sv['page'] = (rows(page), page.evaluate(MSG), sel_text(page))
    page.evaluate("pad('ok')")
    sv['import_call'] = page.evaluate("window.__calls.slice()")
    page.evaluate("say('SAVE FILE IMPORTED (RAW .SAV). CHOOSE START GAME TO PLAY IT · THE ONE IT REPLACED IS KEPT'); "
                  "window.__saveFile = {has: true, date: 'DEC 9 10:00', games: 'GAMES IN SLOTS 1, 2, 3, 4 AND 5', "
                  "back: 'DEC 9 09:01', backGames: 'A GAME IN SLOT 1'}; refresh()")
    sv['after_import'] = (rows(page), page.evaluate(MSG))
    page.evaluate("pad('down'); pad('down')")
    sv['pb_sel'] = sel_text(page)
    page.evaluate("pad('ok')")
    sv['pb_warn'] = (page.evaluate("window.__calls.slice()"), page.evaluate(MSG))
    page.evaluate("pad('ok')")
    sv['pb_calls'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__calls = []; pad('up'); pad('ok')")
    sv['export_call'] = (sel_text(page), page.evaluate("window.__calls.slice()"))
    page.evaluate("window.__calls = []; window.__saveFile = {has: false}; refresh()")
    sv['none'] = (rows(page), page.evaluate(MSG), page.eval_on_selector_all('.it', 'els => els.map(e => e.classList.contains("off"))'))
    page.evaluate("pad('ok')")   # EXPORT, off
    sv['none_calls'] = page.evaluate("window.__calls.slice()")
    page.evaluate("pad('back')")
    sv['back'] = (sel_text(page), rows(page)[:2])
    # LOAD in SAVE STATES: slot 1 made before the change asks with the reason, slot 2 (after) without
    page.evaluate("window.__saveFile = {has: true, date: 'DEC 9 10:00', back: 'DEC 9 09:01'}; window.__calls = []; "
                  "window.__slots = [{n: 1, used: true, date: 'DEC 8 10:00', old: true}, {n: 2, used: true, date: 'DEC 9 11:00', old: false}, "
                  "{n: 3, used: false, date: 'EMPTY', old: false}, {n: 4, used: false, date: 'EMPTY', old: false}]; show(false)")
    for _ in range(sv['main'].index('SAVE STATES')):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok'); pad('ok')")
    sv['load_old'] = (page.evaluate(MSG), page.evaluate("window.__calls.slice()"))
    page.evaluate("pad('ok')")
    sv['load_old_calls'] = page.evaluate("window.__calls.slice()")
    page.evaluate("window.__calls = []; show(false)")
    for _ in range(sv['main'].index('SAVE STATES')):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok'); pad('right'); pad('right'); pad('ok')")
    sv['load_new'] = page.evaluate(MSG)
    # the layout: the main menu at its fullest with CONTINUE's warning, the page with an answer, at five sizes
    sv['layout'] = {}
    for w, h in ((1920, 1080), (960, 540), (1024, 768), (640, 480), (960, 640)):
        page.set_viewport_size({'width': w, 'height': h})
        page.evaluate("window.__cards = __mkcards(); window.__ra.on = true; window.__ra.game = 'Mock Set'; window.__continueOld = true; show(false); pad('ok')")
        full = (rows(page), page.evaluate(LAYOUT))
        page.evaluate("show(false)")
        to_settings(page)
        sett = (rows(page), page.evaluate(LAYOUT))
        open_row(page, 'SAVE FILE')
        page.evaluate("say('THAT FILE IS BIGGER THAN A PORTRAIT OF RUIN SAVE: NOTHING CHANGED'); pad('down'); pad('down'); pad('ok')")
        sv['layout']['%dx%d' % (w, h)] = (full, sett, rows(page), page.evaluate(LAYOUT))
    page.set_viewport_size({'width': 960, 'height': 540})
    page.evaluate("window.__cards = []; window.__ra.on = false; window.__ra.game = undefined; window.__continueOld = false; window.__canContinue = false; "
                  "window.__slots = []; window.__saveFile = undefined; show(false)")
    print('save file:', sv['main'], sv['page'][0], sv['after_import'][0])
    b.close()

ok = True
want = {2: 'WIDE', 3: 'DOMINUS', 4: 'WIDE SINGLE SCREEN', 0: 'ORIGINAL', 1: 'SWAPPED'}
for r, mode in seen:
    if r[0] != 'SCREEN LAYOUT: ' + want[mode]:
        print('FAIL: first row', r[0], 'for mode', mode); ok = False
    has_borders = any(x.startswith('BORDERS') for x in r)
    if has_borders != (mode in (2, 4)):
        print('FAIL: BORDERS row', 'shown' if has_borders else 'missing', 'in mode', mode); ok = False
if [m for _, m in seen] != [2, 3, 4, 0, 1, 2]:
    print('FAIL: cycle', [m for _, m in seen]); ok = False
want_sw = {2: 'SCREEN LAYOUT: WIDE, GAME BELOW', 3: 'SCREEN LAYOUT: DOMINUS, MAP LEFT', 4: 'SCREEN LAYOUT: WIDE SINGLE SCREEN, MAP SHOWN',
           0: 'SCREEN LAYOUT: ORIGINAL'}
for mode, (label, after) in swapped.items():
    if label != want_sw[mode] or after:
        print('FAIL: swapped label/clear', mode, label, after); ok = False
if 'LINK PANEL' not in pause.get(2, []) or 'LINK PANEL' in pause.get(3, ['LINK PANEL']) \
        or 'LINK PANEL' not in pause.get(4, []):
    print('FAIL: LINK PANEL in the pause menu', pause); ok = False
def need(cond, what):
    global ok
    if not cond:
        print('FAIL:', what); ok = False

need(cb['settings'] == ['PICTURE', 'GAMEPLAY', 'LINK PANEL', 'CONTROLLER BUTTONS', 'RETROACHIEVEMENTS: OFF', 'SAVE FILE', 'BACK'],
     'SETTINGS in pages (0.58), no card signed: %s' % cb['settings'])
need([r[0] for r in cb['rows']] == NAMES, 'the functions in order: %s' % [r[0] for r in cb['rows']])
need(cb['rows'][10][1] == 'START · ENTER' and cb['rows'][12][1] == 'MODE · ESC', 'keys shown: %s' % cb['rows'][10:13])
need(cb['extra'] == ['BACK TO DEFAULTS', 'BACK'], 'the two buttons under the list: %s' % cb['extra'])
need(cb['right'] == 'START', 'right from UP goes to the second column (START): %s' % cb['right'])
need(cb['left'] == 'UP', 'left comes back to UP: %s' % cb['left'])
need(cb['down10'] == 'START', 'down 10 from UP is START: %s' % cb['down10'])
need(cb['right_combo'] == 'COMBO KEY' and cb['right_end'] == 'COMBO KEY' and cb['left_combo'] == 'START',
     'right from START to COMBO KEY, no further, back to START: %s %s %s' % (cb['right_combo'], cb['right_end'], cb['left_combo']))
need(cb['rw_row'] == 'REWIND' and cb['rw_right'] == 'REWIND' and cb['rw_right_sel'] == 23,
     'REWIND (18), right to the REWIND combo (23): %s %s %s' % (cb['rw_row'], cb['rw_right'], cb['rw_right_sel']))
need(cb['rows'][17][1] == 'NONE' and cb['rows'][18][1] == 'NONE', 'FAST FORWARD and REWIND show NONE: %s' % (cb['rows'][17:19],))
need([(r[0], r[1]) for r in cb['rows'][19:]] == [('COMBO KEY', 'L3'), ('SAVE SLOT 1', 'L3 & L1'), ('LOAD SLOT 1', 'L3 & L2'),
                                               ('FAST FORWARD', 'L3 & R1'), ('REWIND', 'L3 & X')], 'the combo rows: %s' % cb['rows'][19:])
need(rw['rows'] == ['BOSS HELP: HP BAR AND HINTS', 'REWIND: ON', 'SISTERS ON CONTROLLER: ON', 'BACK'], 'GAMEPLAY\'s rows: %s' % rw['rows'])
need(rw.get('off') == ('REWIND: OFF', False) and rw.get('on') == ('REWIND: ON', True),
     'REWIND turns off and on, the pref written: %s %s' % (rw.get('off'), rw.get('on')))
need(ts['rows'][:2] == ['LINK PANEL: ON', 'TAB SIZE: NORMAL'], 'LINK PANEL starts with its own row (0.60), then TAB SIZE: NORMAL: %s' % ts['rows'])
need('LINK PANEL' in ts['settings'] and not any(r.startswith(('TAB SIZE', 'HIGHLIGHT', 'HELD')) for r in ts['settings']),
     'SETTINGS has LINK PANEL, not its rows: %s' % ts['settings'])
# 0.38: LINK PANEL and BOSS HELP
need(lp['rows'] == ['LINK PANEL: ON', 'TAB SIZE: NORMAL', 'HIGHLIGHT LAST KILL: ON', 'HELD DROPS IN GREEN: ON', 'BACK'], 'LINK PANEL rows: %s' % lp['rows'])
# 0.60: LINK PANEL: OFF
PR = ['TAB SIZE: NORMAL', 'HIGHLIGHT LAST KILL: ON', 'HELD DROPS IN GREEN: ON', 'BACK']
need(lk['on'] == (['LINK PANEL: ON'] + PR, ''), 'LINK PANEL: ON, nothing under it: %s' % (lk['on'],))
need(lk['turned'] == (['LINK PANEL: OFF'] + PR, False, 'LINK PANEL: OFF'), 'it turns off, the pref written: %s' % (lk['turned'],))
need(lk['grey'] == (PR[:3], True), 'the other three greyed, A on them does nothing: %s' % (lk['grey'],))
PM = ['RESUME', 'SAVE STATES', 'SETTINGS', 'QUIT TO TITLE']
for mode, said in {0: 'NO PANEL AND NO TAB: BOTH SCREENS ARE ALWAYS SHOWN', 1: 'NO PANEL AND NO TAB: BOTH SCREENS ARE ALWAYS SHOWN',
                   2: 'NO PANEL AND NO TAB: BOTH SCREENS ARE ALWAYS SHOWN', 3: 'THE GAME\'S STATUS PAGE IS SHOWN IN ITS PLACE',
                   4: 'THE TAB SLIDES IN THE SECOND SCREEN INSTEAD'}.items():
    need(lk['off'][mode] == (PM[:1] + (['SECOND SCREEN'] if mode == 4 else []) + PM[1:], said), 'off in mode %d: %s' % (mode, lk['off'][mode]))
for size, bad in lk['layout'].items():
    need(not bad, 'LINK PANEL: OFF layout, %s: %s' % (size, bad[:6]))
need(lk['calls'] == ['panel'], 'SECOND SCREEN opens the drawer: %s' % lk['calls'])
need(lk['boss'] == ['BOSS HELP: HP BAR ONLY', ('BOSS HELP: OFF', 2), ('BOSS HELP: HP BAR ONLY', 0), ('BOSS HELP: OFF', 2)]
     and lk['boss1'] == 'BOSS HELP: HP BAR ONLY', 'BOSS HELP without the hints: %s %s' % (lk['boss'], lk['boss1']))
need(lk['bind'] == ['PAUSE MENU', 'SECOND SCREEN', 'SWAP SCREENS'], 'the button\'s name: %s' % lk['bind'])
need(lk['back_on'] == (['LINK PANEL: ON'] + PR, True, ''), 'on again: %s' % (lk['back_on'],))
need(lk['sis'] == [('SISTERS ON CONTROLLER: OFF', False), ('SISTERS ON CONTROLLER: ON', True)], 'SISTERS ON CONTROLLER turns off and on: %s' % lk['sis'])
need(lp['back'] == (True, 'LINK PANEL') and lp['pad_back'] == (True, 'LINK PANEL'),
     'BACK and the pad\'s back return to SETTINGS on LINK PANEL: %s %s' % (lp['back'], lp['pad_back']))
need(lp['play'][0] == 'BOSS HELP: HP BAR AND HINTS', 'BOSS HELP starts HP BAR AND HINTS: %s' % lp['play'])
need(lp['boss_seen'] == [('BOSS HELP: HP BAR ONLY', 1, 'BOSS HELP: HP BAR ONLY'), ('BOSS HELP: OFF', 2, 'BOSS HELP: OFF'),
                         ('BOSS HELP: HP BAR AND HINTS', 0, 'BOSS HELP: HP BAR AND HINTS')],
     'BOSS HELP cycles, the pref written, the mark kept: %s' % lp['boss_seen'])
need(lp['counts'] == {2: (7, 6), 4: (7, 6), 3: (7, 5), 0: (7, 5), 1: (7, 5)}, 'SETTINGS rows, PICTURE rows per mode (WIDE 6, others 5): %s' % lp['counts'])
PAUSE_SETTINGS = ['PICTURE', 'GAMEPLAY', 'LINK PANEL', 'CONTROLLER BUTTONS', 'RETROACHIEVEMENTS: OFF', 'BACK']
need(lp['pause_settings'] == PAUSE_SETTINGS, 'the pause menu\'s SETTINGS: the same pages but the launcher\'s: %s' % lp['pause_settings'])
want_nest = []
for st in ('false', 'true'):
    want_nest.append((st, 'SETTINGS', 'SETTINGS', None, None))
    want_nest += [(st, r, 'SETTINGS · ' + r.split(':')[0], r, r) for r in PAUSE_SETTINGS[:-1] + (['SAVE FILE'] if st == 'false' else [])]
    want_nest.append((st, 'up', 'DUAL', None, 'START GAME' if st == 'false' else 'RESUME'))
need(lp['nest'] == want_nest, 'each page\'s title, B and BACK to its row: %s' % [x for x in lp['nest'] if x not in want_nest])
need(ts['seen'] == [('TAB SIZE: LARGE', 1), ('TAB SIZE: LARGER', 2), ('TAB SIZE: NORMAL', 0)],
     'TAB SIZE cycles, the pref written: %s' % ts['seen'])
for size, bad in ts['layout'].items():
    need(not bad, 'SETTINGS layout at %s: %s' % (size, bad[:6]))
# 0.69: GRAPHICS without a code
need(dv == [False, 'DUAL', 'ROM: USA', ['GRAPHICS', 'BACK']], 'GRAPHICS for all, no code: %s' % (dv,))
# 0.66: GRAPHICS
for started in ('false', 'true'):
    F = False; T = True
    need(gx[started] == [('PICTURE · GRAPHICS', ['SHARP 3D: OFF', 'HD-2D LIGHT: OFF', 'BACK']),
        ('SHARP 3D: ON', [T, F]), ('SHARP 3D: OFF', [F, F]),
        ('HD-2D LIGHT: ON', [F, T]), ('HD-2D LIGHT: OFF', [F, F]), 'GRAPHICS'], 'GRAPHICS page: %s' % (gx[started],))
for size, bad in gx['layout'].items():
    need(not bad, 'GRAPHICS layout at %s: %s' % (size, bad[:6]))
need(gx['cant'] == (2, False), 'GRAPHICS greyed where it can\'t: %s' % (gx['cant'],))
need(looks == [['SCREEN LOOK: LCD GRID', 'lcd', 'look', 'block'], ['SCREEN LOOK: CRT CURVED', 'crt', 'look', 'block'],
            ['SCREEN LOOK: CRT FLAT', 'crtflat', 'look', 'block'], ['SCREEN LOOK: OFF', 'off', '', 'none']], 'SCREEN LOOK steps: %s' % looks)
need(lkcant == [1, 'off'], 'SCREEN LOOK greyed where it can\'t: %s' % lkcant)
# 0.36: the SCREEN LAYOUT row with the fitted shape
for (shape, mode, sw), label in ws['rows'].items():
    base = {2: 'WIDE', 3: 'DOMINUS', 4: 'WIDE SINGLE SCREEN', 0: 'ORIGINAL', 1: 'SWAPPED'}[mode]
    if mode in (2, 4): base += ' ' + shape
    if sw and mode in (2, 3, 4): base += {2: ', GAME BELOW', 3: ', MAP LEFT', 4: ', MAP SHOWN'}[mode]
    need(label == 'SCREEN LAYOUT: ' + base, 'SCREEN LAYOUT row for %s mode %d swap %s: %r' % (shape, mode, sw, label))
need(ws['refresh'] == ('SCREEN LAYOUT: WIDE SINGLE SCREEN 16:9', 'SCREEN LAYOUT: WIDE SINGLE SCREEN 3:2', 'SCREEN LAYOUT: WIDE SINGLE SCREEN 3:2'),
     'refresh() reads the new shape, the row kept selected: %s' % (ws['refresh'],))
for size, (label, bad) in ws['layout'].items():
    need(label == 'SCREEN LAYOUT: WIDE SINGLE SCREEN 16:10, MAP SHOWN' and not bad,
         'PICTURE layout with the longest SCREEN LAYOUT label at %s: %s %s' % (size, label, bad[:6]))
for name, pref in (('HIGHLIGHT LAST KILL', 'followKills'), ('HELD DROPS IN GREEN', 'markHeld')):
    d = dk[pref]
    r = d['rows']
    need(name + ': ON' in r and r.index('TAB SIZE: NORMAL') < r.index(name + ': ON') < r.index('BACK'),
         'LINK PANEL has %s: ON between TAB SIZE and BACK: %s' % (name, r))
    need(d.get('off') == (name + ': OFF', False, name + ': OFF') and d.get('on') == (name + ': ON', True, name + ': ON'),
         '%s turns off and on, the pref written, the mark kept on it: %s %s' % (name, d.get('off'), d.get('on')))
need(dk['followKills']['rows'].index('HIGHLIGHT LAST KILL: ON') + 1 == dk['followKills']['rows'].index('HELD DROPS IN GREEN: ON'),
     'the two DROPS rows together: %s' % dk['followKills']['rows'])
need(cb['heading'] == ['COMBOS'], 'the COMBOS heading: %s' % cb['heading'])
need('HOLD THE COMBO KEY' in cb['combo_idle_msg'], 'the message on a combo row: %s' % cb['combo_idle_msg'])
need(cb['after_combos'] == 'BACK TO DEFAULTS', 'down from the last combo: %s' % cb['after_combos'])
need(cb['combo_picked'] == 'SAVE SLOT 1' and cb['combo_calls'] == ['rebind 20'], 'a combo row asks for row 20: %s %s'
     % (cb['combo_picked'], cb['combo_calls']))
need(cb['combo_wait_msg'] == 'PRESS THE BUTTON TO USE WITH L3 FOR SAVE SLOT 1 · BACK CANCELS', 'the combo wait message: %s' % cb['combo_wait_msg'])
for size, bad in cb['combo_layout'].items():
    need(not bad, 'layout waiting on a combo at %s: %s' % (size, bad[:6]))
need(cb['refused_msg'] == 'NOT CHANGED: THAT IS THE COMBO KEY', 'a refused combo key: %s' % cb['refused_msg'])
need(cb['combo_key_msg'] == 'COMBO KEY: SELECT' and cb['combo_rows_after'] == [('COMBO KEY', 'SELECT'), ('SAVE SLOT 1', 'SELECT & L1')],
     'a new COMBO KEY shown: %s %s' % (cb['combo_key_msg'], cb['combo_rows_after']))
need(cb['picked'] == 'A', 'A picked: %s' % cb['picked'])
need(cb['calls_ok'] == ['rebind 4'], 'ok asks the app for row 4: %s' % cb['calls_ok'])
need(cb['waiting'][1] == 'PRESS A BUTTON' and 'wait' in cb['waiting'][2], 'the row waits: %s' % cb['waiting'])
need('PRESS THE BUTTON FOR A' in cb['msg_wait'] and 'BACK CANCELS' in cb['msg_wait'], 'the message while waiting: %s' % cb['msg_wait'])
need(cb['after'][0][1] == 'B' and cb['after'][1][1] == 'A', 'the swap shown: %s' % cb['after'])
need(cb['msg_after'] == 'A: B', 'the message after: %s' % cb['msg_after'])
need(cb['cancel_msg'] == 'NOT CHANGED' and not any('wait' in c for c in cb['cancel_rows']), 'BACK cancels: %s' % cb['cancel_msg'])
need(cb['tap'] == ['rebind 13'], 'a tap on LINK PANEL asks for row 13: %s' % cb['tap'])
for size, bad in cb['layout'].items():
    need(not bad, 'layout at %s: %s' % (size, bad[:6]))
need(cb['move_cancels'] == ['cancel'], 'a pad move stops the wait: %s' % cb['move_cancels'])
need(cb['reset'] == ['reset'] and cb['after_reset'][0][1] == 'A' and cb['after_reset'][1][1] == 'B'
     and cb['msg_reset'] == 'DEFAULT BUTTONS BACK', 'BACK TO DEFAULTS: %s %s %s' % (cb['reset'], cb['after_reset'], cb['msg_reset']))
need(cb['back_sel'] == 'CONTROLLER BUTTONS' and cb['back_rows'][0] == 'PICTURE',
     'back to SETTINGS on CONTROLLER BUTTONS: %s / %s' % (cb['back_sel'], cb['back_rows']))
need(cb['show_cancels'] == ['cancel'], 'show() drops a wait: %s' % cb['show_cancels'])
need('CONTROLLER BUTTONS' in cb['pause_settings'], 'in the pause menu SETTINGS too: %s' % cb['pause_settings'])
print('layout:', {k: len(v) for k, v in cb['layout'].items()})
want_reg = {(True, 'USA', False): 'ROM: USA', (True, 'EUROPE', False): 'ROM: EUROPE',
            (False, '', False): 'PICK YOUR OWN PORTRAIT OF RUIN (USA OR EUROPE) .NDS FILE', (True, 'EUROPE', True): ''}
for key, r in reg.items():
    need(r['msg'] == want_reg[key], 'the launcher line for %s: %r' % (key, r['msg']))
    for size, bad in r['layout'].items():
        need(not bad, 'launcher layout with %s at %s: %s' % (key, size, bad[:6]))
print('release line:', {'%s %s%s' % (k[1] or 'none', 'started' if k[2] else '', ''): v['msg'] for k, v in reg.items()})
s = ra['settings']
need('RETROACHIEVEMENTS: OFF' in s and s.index('RETROACHIEVEMENTS: OFF') == s.index('CONTROLLER BUTTONS') + 1,
     'SETTINGS has RETROACHIEVEMENTS: OFF just under CONTROLLER BUTTONS: %s' % s)
need(ra['off_rows'] == ['RETROACHIEVEMENTS: OFF', 'LOG IN', 'BACK'], 'the page off: %s' % ra['off_rows'])
need(ra['off_msg'].split('\n') == ['NOT LOGGED IN', 'OFF: NOTHING IS SENT TO RETROACHIEVEMENTS.ORG'], 'its lines off: %r' % ra['off_msg'])
need(ra['on_rows'][0] == 'RETROACHIEVEMENTS: ON', 'ON after a pick: %s' % ra['on_rows'])
need('SOFTCORE ONLY' in ra['on_msg'], 'on: SOFTCORE ONLY and what is sent: %r' % ra['on_msg'])
need(ra['login_calls'] == ['raOn true', 'raLogin'], 'ON, then LOG IN asks the app: %s' % ra['login_calls'])
need(ra['busy'][0][1] == 'LOG IN' and 'off' in ra['busy'][1][1] and ra['busy'][2].startswith('LOGGING IN...\nLOGGING IN AS TESTUSER...'),
     'while logging in: LOG IN off, the lines: %s' % (ra['busy'],))
need(ra['busy_calls'] == [], 'LOG IN does nothing while one is under way: %s' % ra['busy_calls'])
need(ra['in'][0] == ['RETROACHIEVEMENTS: ON', 'LOG OUT', 'ACHIEVEMENTS', 'BACK'], 'logged in with a set: LOG OUT, ACHIEVEMENTS: %s' % ra['in'][0])
need(ra['in'][1].split('\n')[:3] == ['LOGGED IN AS TESTUSER', 'LOGGED IN AS TESTUSER · 5 POINTS',
                                     'CASTLEVANIA: PORTRAIT OF RUIN: 2 OF 88 UNLOCKED'], 'logged in, the lines: %r' % ra['in'][1])
for size, bad in ra['layout'].items():
    need(not bad, 'RETROACHIEVEMENTS page layout at %s: %s' % (size, bad[:6]))
need(ra['logout_calls'] == ['raLogout'], 'LOG OUT asks the app: %s' % ra['logout_calls'])
need('THE SET IS FOR THE EUROPE ROM: YOUR ROM IS USA' in ra['usa_msg'], 'the USA ROM says so: %r' % ra['usa_msg'])
need('COULD NOT LOG IN: NO RESPONSE' in ra['failed_msg'], 'a failed login says why: %r' % ra['failed_msg'])
need(ra['back'][1].startswith('RETROACHIEVEMENTS') and ra['back'][0] == 'PICTURE', 'back to SETTINGS on its row: %s' % (ra['back'],))
need(any(r.startswith('RETROACHIEVEMENTS') for r in ra['pause_settings']), 'in the pause menu SETTINGS too: %s' % ra['pause_settings'])
SIX = ['CONTINUE', 'START GAME', 'SAVE STATES',   # the launcher's six rows since 0.58; ACHIEVEMENTS (0.29) adds none
       'CHANGE ROM', 'SETTINGS', 'EXIT']
need(ac['launcher'] == ac['launcher_noset'] == ac['launcher_off'] == SIX[1:],
     'the launcher\'s rows with a set loaded, without, RA off: the same: %s %s %s' % (ac['launcher'], ac['launcher_noset'], ac['launcher_off']))
p = ac['pause']
need('ACHIEVEMENTS' in p and p.index('ACHIEVEMENTS') == p.index('SAVE STATES') + 1, 'the pause menu too: %s' % p)
need(ac['head'] == ['ACHIEVEMENTS', 'MOCK SET · 15 OF 88 UNLOCKED · 120 OF 1000 POINTS · SOFTCORE'], 'the heading: %s' % ac['head'])
need(ac['groups'] == ['RECENTLY UNLOCKED · 2', 'ALMOST THERE · 1', 'LOCKED · 70', 'NOT CHECKED BY THIS APP · 2', 'UNLOCKED · 13'],
     'the groups in rc_client order with counts: %s' % ac['groups'])
need(ac['n'] == 88 and ac['sel0'] == 0, 'all 88, the first picked: %s %s' % (ac['n'], ac['sel0']))
R = ac['rows']
want_rows = {
    0: ('Recent One', '10 POINTS', 'Do thing 0', 'UNLOCKED 4 DEC 2025 · 12% OF PLAYERS HAVE IT', None),
    1: ('Recent <b>Two</b> & "Co"', '1 POINT', '<i>not markup</i>', 'UNLOCKED 4 DEC 2025', None),
    2: ('Nearly', '5 POINTS', 'Do thing 2', 'PROGRESS 520/600', '86.7%'),
    3: ('Locked 0', '5 POINTS', 'Do thing 3', 'LOCKED · MISSABLE', None),
    4: ('Locked 1', '5 POINTS', 'Do thing 4', 'LOCKED · PROGRESSION', None),
    5: ('Locked 2', '5 POINTS', 'Do thing 5', 'LOCKED · WIN CONDITION', None),
    6: ('Locked 3', '5 POINTS', 'Do thing 6', 'PROGRESS 3/10', '30%'),
    7: ('Locked 4', '5 POINTS', 'Do thing 7', 'LOCKED', None),   # 0.31: rarity only once unlocked (row 0)
    73: ('Unsupported A', '5 POINTS', 'Do thing 73', "THIS APP CAN'T CHECK IT", None),
    75: ('Unlocked 0', '5 POINTS', 'Do thing 75', 'UNLOCKED 4 NOV 2025', None),
}
for i, w in want_rows.items():
    g = R[i]
    need((g['title'], g['pts'], g['desc'], g['st'], g['bar'] or None) == w and g['tags'] == 0, 'row %d: %s' % (i, g))
need('won' in R[0]['cls'] and 'sel' in R[0]['cls'] and 'won' in R[75]['cls'] and 'won' not in R[3]['cls'], 'unlocked rows marked: %s %s %s'
     % (R[0]['cls'], R[75]['cls'], R[3]['cls']))
need('unsup' in R[73]['cls'], 'unsupported rows dimmed: %s' % R[73]['cls'])
need(R[9]['desc'] is None and R[9]['title'].startswith('An_extremely_long'), 'a row with no description: %s' % R[9])
need(ac['msg'] == 'UP / DOWN: MOVE · LEFT / RIGHT: NEXT GROUP · B: BACK', 'the hint: %s' % ac['msg'])
P = ac['pics']
need(P['imgs'] == 86 and P['loaded'] == 86 and P['blank'] == [8, 10] and not P['foreign'] and P['icon'] == 64,
     'pictures: 86 badges shown, none on row 10, row 8 elsewhere\'s not used, the game icon: %s' % P)
need('grayscale' in P['locked'] and P['won'] == 'none' and P['recent'] == 'none' and P['size'] > 30,
     'locked badges grey, unlocked in colour: %s' % P)
need(ac['pics_kept'] == 7, 'pad moves keep the rows and their pictures: %s' % ac['pics_kept'])
for size, bad in ac['layout'].items():
    need(not bad, 'ACHIEVEMENTS layout at %s: %s' % (size, bad[:6]))
need(ac['right'] == [2, 3, 73, 75, 'BACK'] and ac['left'] == [75, 73, 3], 'right / left by group: %s %s' % (ac['right'], ac['left']))
need(ac['top'] == 0 and ac['unseen'] == [], 'down through all 88, each in view: %s' % ac['unseen'][:10])
need(ac['to_back'] == 'BACK' and ac['wrap'] == (0, True, 0), 'then BACK, then the top again: %s %s' % (ac['to_back'], ac['wrap']))
need(ac['up_wrap'] == (87, True), 'up from the top: BACK, then the last row in view: %s' % (ac['up_wrap'],))
need(ac['kept'] == 600, 'a finger scroll kept through a refresh: %s' % ac['kept'])
need(ac['tap'] == (40, True), 'a tap picks a row and stays: %s' % (ac['tap'],))
need(ac['after_unlock'][0][:3] == ['RECENTLY UNLOCKED · 3', 'ALMOST THERE · 1', 'LOCKED · 69'] and '16 OF 88' in ac['after_unlock'][1],
     'an unlock while open, read again: %s' % (ac['after_unlock'],))
need(ac['back'][1] == 'ACHIEVEMENTS' and ac['back'][0][0] == 'RESUME', 'B back to the pause menu on its row: %s' % (ac['back'],))
need(ac['ra_rows'] == ['RETROACHIEVEMENTS: ON', 'LOG OUT', 'ACHIEVEMENTS', 'BACK'] and ac['ra_open'],
     'SETTINGS > RETROACHIEVEMENTS opens it: %s %s' % (ac['ra_rows'], ac['ra_open']))
need(ac['ra_back'] == (['RETROACHIEVEMENTS: ON', 'LOG OUT', 'ACHIEVEMENTS', 'BACK'], 'ACHIEVEMENTS'), 'back there on its row: %s' % (ac['ra_back'],))
need(ac['empty'][:3] == (0, ['BACK'], 'NO ACHIEVEMENTS LOADED: START A GAME WITH RETROACHIEVEMENTS ON') and not ac['empty'][3],
     'no list: says so, BACK only: %s' % (ac['empty'],))
need(ac['empty_back'] == 'ACHIEVEMENTS', 'its BACK: %s' % ac['empty_back'])
if errors:
    print('FAIL: page errors', errors); ok = False
# 0.37: SAVE FILE
need(sv['main'] == SIX, 'the launcher\'s six rows: %s' % sv['main'])
need(sv['settings'] == ['PICTURE', 'GAMEPLAY', 'LINK PANEL', 'CONTROLLER BUTTONS', 'RETROACHIEVEMENTS: OFF', 'SAVE FILE', 'BACK'], 'SAVE FILE in the launcher\'s SETTINGS: %s' % sv['settings'])
need('SAVE FILE' not in sv['pause'] + sv['pause_settings'], 'no SAVE FILE in the pause menu or its SETTINGS: %s %s' % (sv['pause'], sv['pause_settings']))
need(sv['cont_plain'] == ['start true'], 'CONTINUE made after the save changed: one press: %s' % sv['cont_plain'])
need(sv['cont_warn'][0] == [] and 'BEFORE THE SAVE FILE CHANGED' in sv['cont_warn'][1] and 'PRESS AGAIN' in sv['cont_warn'][1]
     and sv['cont_warn'][2] == 'CONTINUE', 'an old CONTINUE asks first: %s' % (sv['cont_warn'],))
need(sv['cont_moved'] == ('ROM: USA', []), 'a move takes the question away: %s' % (sv['cont_moved'],))
need(sv['cont_twice'] == ['start true'], 'two presses continue: %s' % sv['cont_twice'])
need(sv['cont_late'][0] == [] and 'PRESS AGAIN' in sv['cont_late'][1], 'after 5 s it asks again: %s' % (sv['cont_late'],))
need(sv['page'][0] == ['IMPORT SAVE FILE', 'EXPORT SAVE FILE', 'BACK'] and 'IN USE: CHANGED DEC 9 09:01' in sv['page'][1]
     and '.SAV, .DSV OR .DUC' in sv['page'][1] and sv['page'][2] == 'IMPORT SAVE FILE',
     'the SAVE FILE page: %s' % (sv['page'],))
need(sv['import_call'] == ['importSave'], 'IMPORT asks the app: %s' % sv['import_call'])
need(sv['after_import'][0] == ['IMPORT SAVE FILE', 'EXPORT SAVE FILE', 'PUT BACK THE SAVE CHANGED DEC 9 09:01', 'BACK']
     and sv['after_import'][1].startswith('SAVE FILE IMPORTED')
     and 'IN USE: CHANGED DEC 9 10:00 · GAMES IN SLOTS 1, 2, 3, 4 AND 5' in sv['after_import'][1],
     'after an import: PUT BACK, the app\'s answer, the slots with a game: %s' % (sv['after_import'],))
need(sv['pb_sel'] == 'PUT BACK THE SAVE CHANGED DEC 9 09:01' and sv['pb_warn'][0] == ['importSave']
     and 'PRESS AGAIN TO PUT BACK THE SAVE CHANGED DEC 9 09:01 (A GAME IN SLOT 1)' in sv['pb_warn'][1],
     'PUT BACK asks first, saying what it holds: %s %s' % (sv['pb_sel'], sv['pb_warn']))
need(sv['pb_calls'] == ['importSave', 'putBackSave'], 'PUT BACK on the second press: %s' % sv['pb_calls'])
need(sv['export_call'] == ('EXPORT SAVE FILE', ['exportSave']), 'EXPORT asks the app: %s' % (sv['export_call'],))
need(sv['none'][0] == ['IMPORT SAVE FILE', 'EXPORT SAVE FILE', 'BACK'] and sv['none'][2] == [False, True, False]
     and 'NO SAVE FILE YET' in sv['none'][1], 'no save: EXPORT off, no PUT BACK: %s' % (sv['none'],))
need(sv['none_calls'] == [], 'EXPORT off does nothing: %s' % sv['none_calls'])
need(sv['back'] == ('SAVE FILE', ['PICTURE', 'GAMEPLAY']), 'B goes back to SETTINGS on SAVE FILE: %s' % (sv['back'],))
need('PRESS AGAIN TO LOAD SLOT 1' in sv['load_old'][0] and 'BEFORE THE SAVE FILE CHANGED' in sv['load_old'][0]
     and sv['load_old'][1] == [], 'LOAD of a state made before says why: %s' % (sv['load_old'],))
need(sv['load_old_calls'] == ['load 1'], 'and loads on the second press: %s' % sv['load_old_calls'])
need(sv['load_new'] == 'PRESS AGAIN TO LOAD SLOT 2', 'LOAD of a state made after: the plain question: %r' % sv['load_new'])
for size, (full, sett, srows, bad) in sv['layout'].items():
    need(full[0] == SIX and not full[1], 'the main menu (a set loaded, cards signed, CONTINUE\'s question) at %s: %s %s' % (size, full[0], full[1][:6]))
    need(sett[0] == ['PICTURE', 'GAMEPLAY', 'LINK PANEL', 'CONTROLLER BUTTONS', 'RETROACHIEVEMENTS: ON', 'SAVE FILE', 'SIGNED CARDS', 'BACK'] and not sett[1],
         'SETTINGS at its fullest at %s: %s %s' % (size, sett[0], sett[1][:6]))
    need(srows[2].startswith('PUT BACK') and not bad, 'the SAVE FILE page (PUT BACK asking) at %s: %s' % (size, bad[:6]))
# 0.54: SIGNED CARDS
need('SIGNED CARDS' not in sc['none'], 'no row with no card signed: %s' % sc['none'])
need(sc['main'] == SIX[1:], 'none on the launcher\'s first page: %s' % sc['main'])
need(sc['launcher'][-3:] == ['SAVE FILE', 'SIGNED CARDS', 'BACK'], 'the launcher\'s row, in SETTINGS: %s' % sc['launcher'])
# the pause menu as 0.57 had it : 0.58 changed the launcher's only
need(sc['pause'] == ['RESUME', 'LINK PANEL', 'SAVE STATES', 'ACHIEVEMENTS', 'SIGNED CARDS', 'SETTINGS', 'QUIT TO TITLE'], 'the pause menu: %s' % sc['pause'])
need(sc['pause_dominus'] == ['RESUME', 'SAVE STATES', 'ACHIEVEMENTS', 'SIGNED CARDS', 'SETTINGS', 'QUIT TO TITLE'], 'the pause menu in DOMINUS: %s' % sc['pause_dominus'])
need('SIGNED CARDS' not in sc['pause_settings'], 'not twice there: %s' % sc['pause_settings'])
c1, names1, msg1, ink1 = sc['first']
need(c1['head'] == 'DRACULA DEFEATED' and c1['party'] == 'JONATHAN & CHARLOTTE · HARD' and c1['of'] == '1 OF 3 · THE NEWEST' and len(c1['cells']) == 20
     and c1['cells'][0] == 'TIME=24:07:40' and c1['cells'][10] == "Dracula's Castle=100.00%" and c1['full'] == 15 and c1['bars'] == 15, 'the newest card: %s' % c1)
need(names1 == ['DELETE', '< NEWER', 'BACK', 'OLDER >'] and c1['off'] == ['< NEWER'] and 'LEFT / RIGHT' in msg1, 'its buttons: %s %s %s' % (names1, c1['off'], msg1))
need(abs(ink1['shape'] / (0.78 / 0.2) - 1) < 0.12 and abs(ink1['cx'] - .5) < .02 and abs(ink1['cy'] - .5) < .04 and ink1['h'] > .7 and ink1['h'] < .95,
     'its signature in its own proportions, filling its box: %s' % ink1)
c2, ink2 = sc['second']
need(c2['head'] == 'THE BAD ENDING' and 'DEV GOD MODE / PHASE USED' in c2['party'] and c2['of'] == '2 OF 3' and c2['off'] == [], 'the second: %s' % c2)
need(0 < ink2['n'] and ink2['h'] < .1, 'a dot stays a dot: %s' % ink2)
c3, ink3 = sc['third']
need(c3['head'] == 'OLD AXE ARMOR MODE CLEARED' and c3['tags'] == 0 and len(c3['cells']) == 10 and ink3 == {'n': 0} and c3['off'] == ['OLDER >'], 'the third, by a tap, no maps, unsigned: %s %s' % (c3, ink3))
need(sc['left_end'].startswith('1 OF') and sc['right_end'] == '3 OF 3' and sc['tap_newer'] == '2 OF 3', 'the ends hold, NEWER by a tap: %s %s %s' % (sc['left_end'], sc['right_end'], sc['tap_newer']))
need(sc['back'] == sc['ok_back'] == sc['tap_back'] == 'SIGNED CARDS', 'B, A and a tap go back to its row: %s %s %s' % (sc['back'], sc['ok_back'], sc['tap_back']))
need(sc['one'] == (['DELETE', 'BACK'], 'UP: DELETE · B: BACK', '1 OF 1'), 'one card: DELETE and BACK: %s' % (sc['one'],))
# 0.58: DELETE
H3 = ['DRACULA DEFEATED', 'THE BAD ENDING', 'OLD AXE ARMOR MODE CLEARED']
ASK = 'PRESS AGAIN TO DELETE THIS CARD FOR GOOD'
def dl_is(k, dele, sel, msg, calls, heads, of):
    g = dl[k]
    need((g['del'], g['sel'], g['msg'], g['calls'], g['heads'], g['of']) == (dele, sel, msg, calls, heads, of), 'DELETE, %s: %s' % (k, g))
REST, PICK, ARMED = ['DELETE', False, False], ['DELETE', True, False], ['SURE?', True, True]
M2, MD = 'LEFT / RIGHT: ANOTHER CARD · UP: DELETE · B: BACK', 'LEFT / RIGHT: ANOTHER CARD · A: DELETE THIS CARD · B: BACK'
dl_is('idle', REST, 'BACK', M2, [], H3, '2 OF 3')
dl_is('picked', PICK, 'DELETE', MD, [], H3, '2 OF 3')
dl_is('asked', ARMED, 'SURE?', ASK, [], H3, '2 OF 3')
dl_is('double', ARMED, 'SURE?', ASK, [], H3, '2 OF 3')
dl_is('b', PICK, 'DELETE', MD, [], H3, '2 OF 3')
dl_is('moved', PICK, 'DELETE', MD, [], H3, '1 OF 3 · THE NEWEST')
dl_is('down', REST, 'BACK', M2, [], H3, '2 OF 3')
dl_is('late', PICK, 'DELETE', MD, [], H3, '2 OF 3')
dl_is('refresh', PICK, 'DELETE', MD, [], H3, '2 OF 3')
dl_is('cant', REST, 'BACK', 'COULD NOT DELETE IT', ['dropCard 1797000000000'], H3, '2 OF 3')
dl_is('gone', REST, 'BACK', 'CARD DELETED', ['dropCard 1797000000000'], [H3[0], H3[2]], '2 OF 2')
dl_is('tap', ARMED, 'SURE?', ASK, ['dropCard 1797000000000'], [H3[0], H3[2]], '2 OF 2')
dl_is('tap_gone', REST, 'BACK', 'CARD DELETED', ['dropCard 1797000000000', 'dropCard 1796000000000'], H3[:1], '1 OF 1')
dl_is('last', None, 'BACK', 'CARD DELETED', ['dropCard 1797000000000', 'dropCard 1796000000000', 'dropCard 1797653018271'], [], '')
need(not dl['last']['card'] and dl['last_up']['sel'] == 'BACK' and not dl['last_layout'], 'no card left: BACK only: %s %s' % (dl['last_up'], dl['last_layout']))
need('SIGNED CARDS' not in dl['after'][0] and dl['after'][1] == 'BACK', 'then SETTINGS without its row: %s' % (dl['after'],))
need(dl['old_app']['del'] is None and dl['old_app']['sel'] == 'BACK' and 'DELETE' not in dl['old_app']['msg'], 'an app without it: no DELETE: %s' % dl['old_app'])
need(dl['pause_back'] == 'SIGNED CARDS' and 'SIGNED CARDS' not in dl['pause_gone'][0] and dl['pause_gone'][1] == 'SETTINGS',
     'from the pause menu, back on its row, or the one in its place: %s %s' % (dl['pause_back'], dl['pause_gone']))
for size, bad in sc['layout'].items():
    need(not bad, 'SIGNED CARDS at %s: %s' % (size, bad[:6]))
print('PASS' if ok else 'FAILED')
sys.exit(0 if ok else 1)
