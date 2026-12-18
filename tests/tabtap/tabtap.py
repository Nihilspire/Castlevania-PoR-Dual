#!/usr/bin/env python3
"""The panel's tabs under a finger (0.26, the user: "The navigation tabs on top (MASTERY, QUESTS, DROPS, and TALK) are too
hard to click when in a tab. For example scrolling down in DROPS tab makes hitting the others hard, and instead it scrolls
up in drop."). The page in headless Chromium with the real ROM and a RAM dump (tests/linktest.py's mock), at the Duo's
pixel densities, every layout's panel size and every TAB SIZE, tapped with real pointer events (the mouse's: down, a
move, up), as a finger would.

Checks, with DROPS scrolled to its end:
- the tab plates are TAB SIZE's height, and each tab's tap band is at least 48 dp tall;
- a 5 x 5 grid of taps over every tab's band switches to that tab, and changes neither DROPS' scroll nor its card;
- a tap that wobbles 6 dp still switches; a drag that starts on a tab doesn't scroll the list;
- a drag that starts on the cards still scrolls them and leaves the tab alone;
- a tap on a card that wobbles 5 dp still picks it (until 0.25 it was dropped as a drag past 3 page pixels, ~4.5 dp);
  since 0.50 anywhere on it, opening its enemy page (0.47-0.49: its picture, the right held its drops' taps);
- (0.50) the enemy page: every tap area below the bands, each drop's area 48 dp or more, the two meeting, BACK 48 dp
  or more, a drag from a drop scrolling the page and tracking nothing; (0.52, TRACK on the page: the planner view of
  0.47-0.51 is gone) a 5 dp wobble on a drop tracks it, the page staying, every tap area still below the bands and
  RESET and STOP beside BACK, each 48 dp or more; STOP; the DROPS tab and the enemy page's BACK go back to the cards;
- a tap between the tabs' band and the list does nothing, with a card half scrolled out above the list (until 0.25
  that card's hidden part took it, and on the tabs it took theirs); the same on QUESTS with a row half out;
- no tab's band reaches into any list on any tab.

  python3 tests/tabtap/tabtap.py rom.nds ram.bin [OUTDIR]   (OUTDIR: a screenshot per case, game art: local only)
Exit 1 on any failure or page error."""
import base64
import http.server
import os
import sys
import threading
import urllib.parse

from playwright.sync_api import sync_playwright

rom = open(sys.argv[1], 'rb').read()
ram = open(sys.argv[2], 'rb').read()
outdir = sys.argv[3] if len(sys.argv) > 3 else None
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app', 'assets', 'link', 'index.html')

# the panel's size in device pixels as the app lays it out, the display's density, and Native's answers:
# WIDE / SWAPPED's lower display (1280 x 960, 2.0), ORIGINAL's top display (1920 x 1080, 2.31), DOMINUS's column,
# the WIDE SINGLE SCREEN drawer (both 3x on the top display); 0.50 (docs/touch-targets.md): the one-screen devices,
# the Konkr's 960 x 640 at 1.5 (the drawer 512 px and DOMINUS 384 x 448, both 2x) and the Pocket S's 2560 x 1440 at
# 3.0 (the drawer 1024 px and DOMINUS 1024 x 1056, both 4x since 0.50's panelScale cap)
LAYOUTS = [('lower display', 1100, 960, 2.0, 0, False), ('top display', 1651, 1080, 2.30625, 0, False),
           ('DOMINUS', 768, 696, 2.30625, 3, True), ('drawer', 768, 1080, 2.30625, 3, False),
           ('Konkr drawer', 512, 640, 1.5, 2, False), ('Konkr DOMINUS', 384, 448, 1.5, 2, True),
           ('Pocket S drawer', 1024, 1440, 3.0, 4, False), ('Pocket S DOMINUS', 1024, 1056, 3.0, 4, True)]
LAYOUTS = [l for l in LAYOUTS if not os.environ.get('LAYOUTS') or l[0] in os.environ['LAYOUTS'].split(';')]
TAB_H = [20, 26, 32]


class Srv(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        off, n = int(q['off'][0]), int(q['len'][0])
        if self.path.startswith('/rom'):
            body = base64.b64encode(rom[off:off + n]) if 0 <= off and off + n <= len(rom) else b''
        else:
            o = off - 0x02000000
            body = ram[o:o + n].hex().encode() if 0 <= o and o + n <= len(ram) else b''
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(body)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Srv)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

MOCK = """
(function(){
  function get(kind, off, len) {
    var x = new XMLHttpRequest();
    x.open('GET', 'http://127.0.0.1:%d/' + kind + '?off=' + off + '&len=' + len, false);
    x.send();
    return x.responseText;
  }
  window.Native = {
    rom: function(off, len){ return get('rom', off, len); }, ram: function(a, len){ return get('ram', a, len); },
    romReady: function(){ return true; }, playing: function(){ return true; }, dual: function(){ return true; },
    version: function(){ return 'test'; }, panel: function(o){ window.__panel = o; },
    minScale: function(){ return %d; }, fixed: function(){ return %s; }, tabSize: function(){ return %d; }
  };
})();
"""

fails = []
checks = 0
errors = []


def need(ok, what):
    global checks
    checks += 1
    if not ok:
        fails.append(what)
        if len(fails) <= 30:
            print('FAIL', what)


def tap(pg, x, y, dx=0.0, dy=0.0):
    pg.mouse.move(x, y)
    pg.mouse.down()
    if dx or dy:
        pg.mouse.move(x + dx / 2, y + dy / 2)
        pg.mouse.move(x + dx, y + dy)
    pg.mouse.up()


def drag(pg, x, y, dy, steps=8):
    pg.mouse.move(x, y)
    pg.mouse.down()
    for k in range(1, steps + 1):
        pg.mouse.move(x, y + dy * k / steps)
    pg.mouse.up()


def st(pg):
    return pg.evaluate('__test.state()')


def hits(pg):
    return pg.evaluate('__test.hits()')


def bands(pg):
    return [h for h in hits(pg) if h['top']]


def goto_tab(pg, name):
    b = [h for h in bands(pg) if h['name'] == 'tab:' + name][0]['r']
    tap(pg, b[0] + b[2] / 2, b[1] + b[3] / 2)


with sync_playwright() as p:
    br = p.chromium.launch()
    for lname, pw, ph, dens, ms, fixed in LAYOUTS:
        for ts in range(3):
            case = '%s %s' % (lname, ['NORMAL', 'LARGE', 'LARGER'][ts])
            ctx = br.new_context(viewport={'width': round(pw / dens), 'height': round(ph / dens)}, device_scale_factor=dens)
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.add_init_script(MOCK % (port, ms, 'true' if fixed else 'false', ts))
            pg.add_init_script("localStorage.setItem('pd.tab', 'drops')")
            pg.goto('file://' + os.path.abspath(PAGE))
            pg.wait_for_timeout(3500)
            pg.evaluate('window.__stopPoll = true')
            s = st(pg)
            need(s['TH'] == TAB_H[ts], '%s: plates %s tall, not %d' % (case, s['TH'], TAB_H[ts]))
            # DROPS scrolled to its end, the card picked none
            mx = pg.evaluate("__test.scroll('drops', 99999)")
            s = st(pg)
            print('%-22s page %dx%d at %dx, slop %.1f page px, DROPS scrolls %d' % (case, s['W'], s['H'], s['S'], s['slop'], mx))
            if outdir:
                pg.screenshot(path=os.path.join(outdir, '%s.png' % case.replace(' ', '_')))
            bs = bands(pg)
            need(len(bs) >= 4, '%s: %d tab bands' % (case, len(bs)))
            for b in bs:
                need(b['r'][3] / 1.0 >= 48 - 0.01, '%s: %s band %.1f dp tall' % (case, b['name'], b['r'][3]))
            print('   bands: %s' % ', '.join('%s %.0f x %.0f dp' % (b['name'][4:], b['r'][2], b['r'][3]) for b in bs))
            # every page's lists start below the bands
            low = max(b['r'][1] + b['r'][3] for b in bs)
            for t in ('mastery', 'quests', 'drops', 'talk'):
                goto_tab(pg, t)
                for h in hits(pg):
                    if not h['top'] and (h['scroll'] or h['act']):
                        need(h['r'][1] >= low - 0.5, '%s: on %s a %s area at y %.1f, above the bands\' foot %.1f'
                             % (case, t, h['scroll'] or h['name'] or 'tap', h['r'][1], low))
            goto_tab(pg, 'drops')
            pg.evaluate("__test.scroll('drops', 99999)")
            # a 5 x 5 grid over each band, back to DROPS between
            for b in bs:
                r = b['r']
                for i in range(5):
                    for j in range(5):
                        x = r[0] + 1.5 + (r[2] - 3) * i / 4
                        y = r[1] + 1.5 + (r[3] - 3) * j / 4
                        before = st(pg)
                        tap(pg, x, y)
                        after = st(pg)
                        want = b['name'][4:]
                        if want == 'end':
                            continue
                        need(after['tab'] == want, '%s: a tap at %.0f,%.0f in %s went to %s' % (case, x, y, b['name'], after['tab']))
                        need(after['scroll']['drops'] == before['scroll']['drops'] and after['dropSel'] == before['dropSel'],
                             '%s: a tap on %s moved DROPS (%s -> %s) or picked a card' % (case, b['name'], before['scroll']['drops'], after['scroll']['drops']))
                        if want != 'drops':
                            goto_tab(pg, 'drops')
            # a tap that wobbles 6 dp down still switches, a drag from a tab scrolls nothing
            for b in bs:
                if b['name'] in ('tab:drops', 'tab:end'):
                    continue
                goto_tab(pg, 'drops')
                r = b['r']
                tap(pg, r[0] + r[2] / 2, r[1] + r[3] / 2, 0, 6)
                need(st(pg)['tab'] == b['name'][4:], '%s: a 6 dp wobble on %s missed' % (case, b['name']))
            goto_tab(pg, 'drops')
            sd = st(pg)['scroll']['drops']
            q = [h for h in bs if h['name'] == 'tab:quests'][0]['r']
            drag(pg, q[0] + q[2] / 2, q[1] + q[3] / 2, 80)
            need(st(pg)['scroll']['drops'] == sd, '%s: a drag from QUESTS\' tab scrolled DROPS' % case)
            goto_tab(pg, 'drops')
            # the cards: a drag scrolls them and keeps the tab; a 5 dp wobble still picks a card
            lst = [h for h in hits(pg) if h['scroll'] == 'drops']
            if lst and mx > 0:
                L = lst[0]['r']
                pg.evaluate("__test.scroll('drops', 99999)")
                drag(pg, L[0] + L[2] / 2, L[1] + L[3] * 0.4, L[3] * 0.3)
                s2 = st(pg)
                need(s2['tab'] == 'drops' and s2['scroll']['drops'] < mx, '%s: a drag on the cards: tab %s, scroll %s of %s'
                     % (case, s2['tab'], s2['scroll']['drops'], mx))
            cards = [h for h in hits(pg) if not h['top'] and not h['scroll'] and h['act'] and not h['name']]
            if cards:
                c = max(cards, key=lambda h: h['r'][3])
                sel0 = st(pg)['dropSel']
                # 0.50: anywhere on a card opens its enemy page (0.47-0.49: its picture, the right held its drops' taps)
                r = c['r']
                tap(pg, r[0] + r[2] * 0.7, r[1] + r[3] / 2, 0, 5)
                s2 = st(pg)
                need(s2['dropSel'] == c['card'] != sel0 and s2['enemyView'] == c['card'],
                     '%s: a card tapped with a 5 dp wobble: card %s -> %s, enemy page %s'
                     % (case, sel0, s2['dropSel'], s2['enemyView']))
                goto_tab(pg, 'drops')
            # 0.50, the enemy page: a card with both drops if one is in view (some places' cards have one each), tapped;
            # there every tap is below the bands, each drop's area 48 dp tall or more and the two meeting, BACK 48 dp or
            # more; a drag on it scrolls it and tracks nothing; a 5 dp wobble on a drop tracks it (0.52), RESET and
            # STOP beside BACK 48 dp or more; STOP; the DROPS tab from the enemy page goes back to the cards, and its
            # BACK too
            pg.evaluate("__test.scroll('drops', 0)")
            in_view = [h for h in hits(pg) if not h['top'] and not h['scroll'] and h['act'] and not h['name'] and h['card'] >= 0
                       and h['r'][3] > 20]
            nd = {h['card']: pg.evaluate('[POR.enemies[%d].drop1, POR.enemies[%d].drop2].filter(function(g){return g >= 0 && POR.itemName(g);}).length'
                                         % (h['card'], h['card'])) for h in in_view}
            pick = [h for h in in_view if nd[h['card']] == 2] or [h for h in in_view if nd[h['card']] == 1]
            if pick:
                eid, r = pick[0]['card'], pick[0]['r']

                def open_page():
                    if st(pg)['enemyView'] != eid:
                        goto_tab(pg, 'drops')
                        pg.evaluate("__test.scroll('drops', 0)")
                        tap(pg, r[0] + r[2] / 2, r[1] + r[3] / 2)
                    pg.evaluate("__test.scroll('enemy', 0)")
                    return st(pg)['enemyView'] == eid

                need(open_page(), '%s: card %d tapped: no enemy page' % (case, eid))
                hs = hits(pg)
                for hh in hs:
                    if not hh['top'] and (hh['scroll'] or hh['act']):
                        need(hh['r'][1] >= low - 0.5, '%s: on the enemy page a %s area at y %.1f, above the bands\' foot %.1f'
                             % (case, hh['scroll'] or hh['name'] or 'tap', hh['r'][1], low))
                ds = sorted([hh for hh in hs if hh['name'].startswith('drop:')], key=lambda hh: (hh['r'][1], hh['r'][0]))
                eb = [hh for hh in hs if hh['name'] == 'enemy:back']
                print('   enemy page %d: drops %s, BACK %s' % (eid, ' and '.join('%.0f x %.0f dp' % (hh['r'][2], hh['r'][3]) for hh in ds),
                      ' '.join('%.0f x %.0f dp' % (hh['r'][2], hh['r'][3]) for hh in eb)))
                need(len(ds) == nd[eid], '%s: enemy page %d shows %d drop areas in view at its top, not %d' % (case, eid, len(ds), nd[eid]))
                for hh in ds + eb:
                    need(hh['r'][3] >= 48 - 0.01, '%s: %s %.1f dp tall' % (case, hh['name'], hh['r'][3]))
                need(len(eb) == 1, '%s: no BACK on the enemy page' % case)
                if len(ds) == 2:
                    a, c = ds[0]['r'], ds[1]['r']
                    if abs(a[1] - c[1]) < 0.6:   # side by side (a page too short to stack them): meeting across
                        a, c = sorted((a, c), key=lambda q: q[0])
                        need(abs(a[0] + a[2] - c[0]) < 0.6 and abs(a[3] - c[3]) < 0.6, '%s: the two drops\' areas side by side don\'t meet' % case)
                    else:
                        need(abs(a[1] + a[3] - c[1]) < 0.6, '%s: the two drops\' areas don\'t meet' % case)
                emx = pg.evaluate("__test.scroll('enemy', 99999)")
                pg.evaluate("__test.scroll('enemy', 0)")
                if emx > 0 and ds:
                    d = ds[0]['r']
                    g0 = pg.evaluate('__test.plan()')['g']
                    drag(pg, d[0] + d[2] / 2, d[1] + d[3] / 2, -min(d[3] * 1.5, 60))
                    s2, g1 = st(pg), pg.evaluate('__test.plan()')['g']
                    need(s2['scroll']['enemy'] > 0 and g1 == g0 and s2['enemyView'] == eid,
                         '%s: a drag from a drop on the enemy page: scroll %s, target %s -> %s' % (case, s2['scroll']['enemy'], g0, g1))
                for di in range(len(ds)):
                    if not open_page():
                        need(False, '%s: the enemy page lost' % case)
                        break
                    h = [hh for hh in hits(pg) if hh['name'] == ds[di]['name']][0]['r']
                    want = pg.evaluate('[POR.enemies[%d].drop1, POR.enemies[%d].drop2][%s]' % (eid, eid, ds[di]['name'].split(':')[2]))
                    tap(pg, h[0] + h[2] / 2, h[1] + h[3] / 2, 0, 5)
                    pv, s2 = pg.evaluate('__test.plan()'), st(pg)
                    need(pv['g'] == want and s2['enemyView'] == eid and s2['tab'] == 'drops',
                         '%s: %s tapped (5 dp wobble): target %s (want %s), enemy page %s' % (case, ds[di]['name'], pv['g'], want, s2['enemyView']))
                    for hh in hits(pg):
                        if not hh['top'] and (hh['scroll'] or hh['act']):
                            need(hh['r'][1] >= low - 0.5, '%s: tracked, a %s area at y %.1f, above the bands\' foot %.1f'
                                 % (case, hh['scroll'] or hh['name'] or 'tap', hh['r'][1], low))
                    pl = [hh for hh in hits(pg) if hh['name'] in ('enemy:back', 'plan:reset', 'plan:stop')]
                    need(sorted(hh['name'] for hh in pl) == ['enemy:back', 'plan:reset', 'plan:stop'],
                         '%s: tracked, the plates %s' % (case, [hh['name'] for hh in pl]))
                    for hh in pl:
                        need(hh['r'][3] >= 48 - 0.01, '%s: %s %.1f dp tall' % (case, hh['name'], hh['r'][3]))
                    if di == 0:
                        print('   tracked: %s' % ', '.join('%s %.0f x %.0f dp' % (hh['name'].split(':')[1], hh['r'][2], hh['r'][3]) for hh in pl))
                    sp = [hh for hh in pl if hh['name'] == 'plan:stop']
                    if sp:
                        rb = sp[0]['r']
                        tap(pg, rb[0] + rb[2] / 2, rb[1] + rb[3] / 2, 0, 5)
                        s2, pv = st(pg), pg.evaluate('__test.plan()')
                        need(pv['g'] == -1 and s2['enemyView'] == eid and 'plan:stop' not in [hh['name'] for hh in hits(pg)],
                             '%s: STOP: target %s, enemy page %s' % (case, pv['g'], s2['enemyView']))
                open_page()
                goto_tab(pg, 'drops')
                need(st(pg)['enemyView'] == -1, '%s: DROPS tapped on the enemy page: %s' % (case, st(pg)['enemyView']))
                open_page()
                b = [hh for hh in hits(pg) if hh['name'] == 'enemy:back']
                if b:
                    rb = b[0]['r']
                    tap(pg, rb[0] + rb[2] / 2, rb[1] + rb[3] / 2, 0, 5)
                need(st(pg)['enemyView'] == -1 and st(pg)['tab'] == 'drops', '%s: the enemy page\'s BACK: %s' % (case, st(pg)['enemyView']))
                need(not [hh for hh in hits(pg) if hh['name'].startswith('drop:')], '%s: drop areas on the cards' % case)
            else:
                need(False, '%s: no card with a drop in view' % case)
            # between the bands and the list, with a card half above the list's top: nothing
            if lst:
                L = lst[0]['r']
                pg.evaluate("__test.scroll('drops', 0)")
                cards0 = [h for h in hits(pg) if not h['top'] and not h['scroll'] and h['act'] and not h['name']]
                ch = cards0[0]['r'][3] if cards0 else 40
                # half a card, in page pixels from the card's CSS height
                k = s['W'] / (pg.evaluate('innerWidth'))
                pg.evaluate("__test.scroll('drops', %d)" % min(mx, int(ch * k / 2)))
                before = st(pg)
                for y in (low + 1, (low + L[1]) / 2, L[1] - 1):
                    for x in (L[0] + 4, L[0] + L[2] / 2, L[0] + L[2] - 4):
                        if y >= L[1] or y < low:
                            continue
                        tap(pg, x, y)
                after = st(pg)
                need(after['tab'] == 'drops' and after['dropSel'] == before['dropSel'],
                     '%s: a tap above DROPS\' list did something (tab %s, card %s -> %s)' % (case, after['tab'], before['dropSel'], after['dropSel']))
            goto_tab(pg, 'quests')
            ql = [h for h in hits(pg) if h['scroll'] == 'quests']
            if ql:
                Q = ql[0]['r']
                pg.evaluate("__test.scroll('quests', 7)")   # a row 7 of 15 page pixels above the list's top (0.50; 5 of 11 before)
                before = st(pg)
                for x in (Q[0] + 4, Q[0] + Q[2] / 2):
                    for y in (low + 1, Q[1] - 1):
                        if low <= y < Q[1]:
                            tap(pg, x, y)
                need(st(pg)['quest'] == before['quest'], '%s: a tap above QUESTS\' list picked quest %s' % (case, st(pg)['quest']))
            ctx.close()
    br.close()
srv.shutdown()
if errors:
    print('PAGE ERRORS:')
    for e in errors[:10]:
        print(' ', e)
print('%d checks, %d failed' % (checks, len(fails)))
sys.exit(1 if fails or errors else 0)
