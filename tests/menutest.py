#!/usr/bin/env python3
"""The launcher's SETTINGS page in headless Chromium with a stand-in for the app's Host bridge:
SCREENS cycles WIDE -> DOMINUS -> WIDE SINGLE SCREEN -> ORIGINAL -> SWAPPED -> WIDE, BORDERS shows only in
the two WIDE modes, the pref the app reads is written, and picking a mode clears R2's swap (as
Host.setInt does); with the swap on, WIDE reads "WIDE, GAME BELOW" and DOMINUS "DOMINUS, MAP LEFT". The
pause menu has LINK PANEL except in DOMINUS (the panel is always shown there). 0.21: SETTINGS > CONTROLLER
BUTTONS: the functions in order with their keys, pad moves over two columns, a pick asks the app (Host.rebind)
and the row waits, onRebind shows the new keys or NOT CHANGED, a pad move or show() stops a wait, BACK TO
DEFAULTS, back to SETTINGS on its row; the page fits and nothing meets or is cut off at four window sizes.
Fails on any page error.
  python3 tests/menutest.py"""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENU = 'file://' + os.path.join(ROOT, 'app', 'assets', 'menu', 'index.html')

STUB = """
window.__prefs = {screenMode: 2, borderMode: 0, smooth: false, swap: false};
window.__started = false;
window.Host = {
  info: function(){ var p = window.__prefs, m = p.screenMode;
        return JSON.stringify({version: '0.11', rom: true, started: window.__started,
        canContinue: false, slots: [], screenMode: m, borderMode: p.borderMode, smooth: p.smooth, second: true,
        dominus: m === 3, wideSingle: m === 4, swap: (m === 2 || m === 3 || m === 4) && p.swap}); },
  setInt: function(k, v){ window.__prefs[k] = v; if (k === 'screenMode') window.__prefs.swap = false; },
  set: function(k, v){ window.__prefs[k] = v; },
  start: function(){}, pickRom: function(){}, resume: function(){}, save: function(){}, load: function(){},
  busy: function(){ return false; }, thumb: function(){ return ''; }, panel: function(){}, quit: function(){}, exitApp: function(){},
  // CONTROLLER BUTTONS (0.21): the app's list, as Keymap.describe gives it; calls kept for the checks
  binds: function(){ return JSON.stringify(window.__binds); },
  rebind: function(i){ window.__calls.push('rebind ' + i); },
  cancelRebind: function(){ window.__calls.push('cancel'); },
  resetBinds: function(){ window.__calls.push('reset'); window.__binds = JSON.parse(JSON.stringify(window.__defaults)); }
};
window.__calls = [];
window.__defaults = [['UP', ['D-PAD UP']], ['DOWN', ['D-PAD DOWN']], ['LEFT', ['D-PAD LEFT']], ['RIGHT', ['D-PAD RIGHT']],
  ['A', ['A']], ['B', ['B']], ['X', ['X']], ['Y', ['Y']], ['L', ['L1']], ['R', ['R1']], ['START', ['START', 'ENTER']],
  ['SELECT', ['SELECT']], ['PAUSE MENU', ['MODE', 'ESC']], ['LINK PANEL', ['L2']], ['SWAP SCREENS', ['R2']],
  ['QUICK SAVE', ['L3']], ['QUICK LOAD', ['R3']]].map(function(r){ return {name: r[0], keys: r[1]}; });
window.__binds = JSON.parse(JSON.stringify(window.__defaults));
"""

NAMES = ['UP', 'DOWN', 'LEFT', 'RIGHT', 'A', 'B', 'X', 'Y', 'L', 'R', 'START', 'SELECT',
         'PAUSE MENU', 'LINK PANEL', 'SWAP SCREENS', 'QUICK SAVE', 'QUICK LOAD']

# every row and the message inside the window, no two boxes meeting, no text cut off in its box
LAYOUT = """() => {
  const W = innerWidth, H = innerHeight, bad = [];
  const els = [...document.querySelectorAll('.bd, .it, #msg, h1, h2')];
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

errors = []
pause = {}
swapped = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 960, 'height': 540})
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(STUB)
    page.goto(MENU)
    page.evaluate("window.show && show(false)")
    print('main:', to_settings(page))
    seen = []
    for _ in range(6):
        r = rows(page)
        prefs = page.evaluate("window.__prefs")
        seen.append((r, prefs['screenMode']))
        print('settings (screenMode %d):' % prefs['screenMode'], r)
        page.evaluate("pad('ok')")          # the first row is SCREENS: cycle it
    # R2's swap as the app keeps it, seen in SETTINGS, then cleared by picking the next mode
    for mode in (2, 3, 4, 0):
        page.evaluate("window.__prefs.screenMode = %d; window.__prefs.swap = true; show(false)" % mode)
        to_settings(page)
        swapped[mode] = rows(page)[0]
        page.evaluate("pad('ok')")
        swapped[mode] = (swapped[mode], page.evaluate("window.__prefs.swap"))
        print('swapped (screenMode %d):' % mode, swapped[mode])
    # the pause menu (a game running), in WIDE, DOMINUS and WIDE SINGLE SCREEN
    for mode in (2, 3, 4):
        page.evaluate("window.__prefs.screenMode = %d; window.__started = true; show(true)" % mode)
        pause[mode] = rows(page)
        print('pause (screenMode %d):' % mode, pause[mode])

    # CONTROLLER BUTTONS (0.21), from the launcher's SETTINGS
    cb = {}
    page.evaluate("window.__prefs.screenMode = 2; window.__started = false; window.__calls = []; show(false)")
    to_settings(page)
    srows = rows(page)
    cb['settings'] = srows
    k = srows.index('CONTROLLER BUTTONS') if 'CONTROLLER BUTTONS' in srows else -1
    cb['before_back'] = k >= 0 and srows[k + 1] == 'BACK'
    for _ in range(k):
        page.evaluate("pad('down')")
    page.evaluate("pad('ok')")
    cb['rows'] = bd_rows(page)
    cb['extra'] = rows(page)
    print('buttons:', [(r[0], r[1]) for r in cb['rows']], cb['extra'])
    # pad: 17 rows, 9 in the first column (UP..L), 8 in the second (R..QUICK LOAD); right jumps a column,
    # left comes back, down runs on from the first column's foot into the second's head
    page.evaluate("pad('right')"); cb['right'] = sel_text(page)
    page.evaluate("pad('left')"); cb['left'] = sel_text(page)
    for _ in range(9):
        page.evaluate("pad('down')")
    cb['down9'] = sel_text(page)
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
    b.close()

ok = True
want = {2: 'WIDE', 3: 'DOMINUS', 4: 'WIDE SINGLE SCREEN', 0: 'ORIGINAL', 1: 'SWAPPED'}
for r, mode in seen:
    if r[0] != 'SCREENS: ' + want[mode]:
        print('FAIL: first row', r[0], 'for mode', mode); ok = False
    has_borders = any(x.startswith('BORDERS') for x in r)
    if has_borders != (mode in (2, 4)):
        print('FAIL: BORDERS row', 'shown' if has_borders else 'missing', 'in mode', mode); ok = False
if [m for _, m in seen] != [2, 3, 4, 0, 1, 2]:
    print('FAIL: cycle', [m for _, m in seen]); ok = False
want_sw = {2: 'SCREENS: WIDE, GAME BELOW', 3: 'SCREENS: DOMINUS, MAP LEFT', 4: 'SCREENS: WIDE SINGLE SCREEN, MAP SHOWN',
           0: 'SCREENS: ORIGINAL'}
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

need(cb['before_back'], 'CONTROLLER BUTTONS just above BACK in SETTINGS: %s' % cb['settings'])
need([r[0] for r in cb['rows']] == NAMES, 'the functions in order: %s' % [r[0] for r in cb['rows']])
need(cb['rows'][10][1] == 'START · ENTER' and cb['rows'][12][1] == 'MODE · ESC', 'keys shown: %s' % cb['rows'][10:13])
need(cb['extra'] == ['BACK TO DEFAULTS', 'BACK'], 'the two buttons under the list: %s' % cb['extra'])
need(cb['right'] == 'R', 'right from UP goes to the second column (R): %s' % cb['right'])
need(cb['left'] == 'UP', 'left comes back to UP: %s' % cb['left'])
need(cb['down9'] == 'R', 'down 9 from UP is R: %s' % cb['down9'])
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
need(cb['back_sel'] == 'CONTROLLER BUTTONS' and cb['back_rows'][0].startswith('SCREENS'),
     'back to SETTINGS on CONTROLLER BUTTONS: %s / %s' % (cb['back_sel'], cb['back_rows']))
need(cb['show_cancels'] == ['cancel'], 'show() drops a wait: %s' % cb['show_cancels'])
need('CONTROLLER BUTTONS' in cb['pause_settings'], 'in the pause menu SETTINGS too: %s' % cb['pause_settings'])
print('layout:', {k: len(v) for k, v in cb['layout'].items()})
if errors:
    print('FAIL: page errors', errors); ok = False
print('PASS' if ok else 'FAILED')
sys.exit(0 if ok else 1)
