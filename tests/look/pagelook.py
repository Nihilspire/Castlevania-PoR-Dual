#!/usr/bin/env python3
"""SCREEN LOOK (0.66) on the Link page and the menus, in headless Chromium:  pagelook.py rom.nds ram.bin OUTDIR
Per look, on a wide page and a tall one: how bright against the page without it, in light (0.8 to 1.15); a dark line for
each of the page's pixel rows; the corners black on curved glass only; taps by this test's own sums (a tap where a
button's corner is seen finds that button); OFF again to the bit; a lost context and no WebGL leave the plain page with
its taps unbent; the game's own page (DOMINUS) has it on its rectangle. The menus: the pattern over them, their light, OFF.
Pictures (the page's game art: keep OUTDIR out of the project)."""
import io, os, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'app', 'assets')
rom, ram, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
part = sys.argv[4] if len(sys.argv) > 4 else 'link,menu'
sys.argv = ['linktest.py', rom, ram, OUT + '/x']
src = open(os.path.join(HERE, '..', 'linktest.py'), encoding='utf-8').read().split('# 0.38: the BOSS page')[0]
g = {'__file__': os.path.join(HERE, '..', 'linktest.py'), '__name__': 'linktest'}; exec(compile(src, 'linktest.py', 'exec'), g)
bad = []
def need(ok, what):
    print('ok  ' if ok else 'FAIL', what)
    if not ok: bad.append(what)
def shot(p, name=None):
    b = p.screenshot()
    if name: open(os.path.join(OUT, name + '.png'), 'wb').write(b)
    return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(float)
light = lambda a: float((a * a).mean())
def seen(x, y):         # where a point of the picture (0..1) is seen through the curve
    u = a = x * 2 - 1; v = b = y * 2 - 1
    for _ in range(12): a = u / (1 + .028 * b * b); b = v / (1 + .045 * a * a)
    return a / 2 + .5, b / 2 + .5
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    if 'link' in part:
        for size in ((1240, 1080), (780, 1080)):
            tag = '%dx%d' % size; p = b.new_page(viewport={'width': size[0], 'height': size[1]}); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
            p.add_init_script(g['mock'] + "; window.__stopPoll = true; window.Native.screen = function(){ return window.__screen || 'off'; };")
            p.goto('file://' + os.path.abspath(A + '/link/index.html')); p.wait_for_timeout(1500)
            hook = p.evaluate("Object.keys(window).find(k => window[k] && window[k].hits && window[k].layout)")
            p.evaluate("window.onScreen('off')"); off = shot(p, 'link_%s_off' % tag); st = p.evaluate("window[%r].state()" % hook); S = st['S']
            for k in ('lcd', 'crt', 'crtflat'):
                p.evaluate("window.onScreen('%s')" % k); a = shot(p, 'link_%s_%s' % (tag, k)); li = light(a) / light(off)
                need(.8 <= li <= 1.15, '%s %s light %.2f' % (tag, k, li))
                h = st['H'] * S; q0 = a.shape[1] // 4; rows = [(v[:h, q0:q0 * 3] ** 2).mean((1, 2)) + 9 for v in (a, off)]; mid = (rows[0] / rows[1])[h // 2 - 20 * S:h // 2 + 20 * S]
                f = np.abs(np.fft.rfft(mid - mid.mean())); need(S < 3 or int(f[10:].argmax()) + 10 in (40, 39, 41), '%s %s a line for each page row (from S 3; S %d): %d in 40' % (tag, k, S, int(f[10:].argmax()) + 10))
                c = max(a[2, 2].sum(), a[2, st['W'] * S - 3].sum()); c0 = off[2, 2].sum()
                if k == 'crt': need(c == 0, '%s crt corners black: %d' % (tag, c))
                elif k == 'crtflat': need(c > 0 or c0 < 30, '%s crtflat corners lit: %d (%d without)' % (tag, c, c0))
                # taps: the page's hits, each at a point near its corner, where it's seen
                hits = [q for q in p.evaluate("window[%r].hits()" % hook) if q['act']]; miss = 0; n = 0
                W, H = st['W'] * S, st['H'] * S
                p.evaluate("""() => { window.__tap = null; const f = document.elementFromPoint; }""")
                for q in hits:
                    x, y, w, h_ = q['r']
                    for u, v in ((x + 3, y + 3), (x + w - 3, y + h_ - 3)):
                        if not (4 < u < W - 4 and 4 < v < H - 4): continue
                        sx, sy = seen(u / W, v / H) if k == 'crt' else (u / W, v / H)
                        r = p.evaluate("([x, y]) => PorScreen.from(x, y)", [sx, sy]); n += 1
                        miss += abs(r[0] * W - u) > .05 or abs(r[1] * H - v) > .05
                need(n >= 4 and not miss, '%s %s taps land where they\'re seen: %d of %d' % (tag, k, n - miss, n))
            # a real tap through the page's own at(): the tab at the right end, tapped just inside its seen outer corner, where the bend is
            # more than the slack; the state it opens must be the one a tap on its middle opens
            tabs = [q for q in p.evaluate("window[%r].hits()" % hook) if q['top'] and q['act']]; q = max(tabs, key=lambda q: q['r'][0]); x, y, w, h_ = q['r']
            W, H = st['W'] * S, st['H'] * S; first = min(tabs, key=lambda q: q['r'][0])['r']
            now = lambda: p.evaluate("(() => { const s = window[%r].state(); return s.tab; })()" % hook)
            def tap(u, v, curve):
                sx, sy = seen(u / W, v / H) if curve else (u / W, v / H); p.mouse.click(sx * W, sy * H); p.wait_for_timeout(60); return now()
            p.evaluate("window.onScreen('off')"); one = tap(first[0] + first[2] / 2, first[1] + first[3] / 2, 0); two = tap(x + w / 2, y + h_ / 2, 0)
            p.evaluate("window.onScreen('crt')"); a1 = tap(first[0] + 2, first[1] + first[3] - 2, 1); a2 = tap(x + w - 2, y + h_ - 2, 1)
            need(one != two and (a1, a2) == (one, two), '%s taps on the curved page: %s' % (tag, (one, two, a1, a2)))
            tap(first[0] + first[2] / 2, first[1] + first[3] / 2, 1)
            # live, back to the bit; the context lost and back; without WebGL
            p.evaluate("window.onScreen('off')"); z = shot(p); p.evaluate("window.onScreen('crt'); window.onScreen('off')"); need((shot(p) == z).all() and p.evaluate("getComputedStyle(document.getElementById('screen')).display") == 'none', tag + ' OFF again to the bit')
            p.evaluate("window.onScreen('crt'); window.__x = document.getElementById('screen').getContext('webgl').getExtension('WEBGL_lose_context'); window.__x.loseContext()"); p.wait_for_timeout(300)
            need((shot(p) == z).all() and p.evaluate("PorScreen.from(.1, .1)") == [.1, .1], tag + ' lost context: the plain page, taps unbent')
            p.evaluate("window.__x.restoreContext()"); p.wait_for_timeout(300); p.evaluate("window.onScreen('crt')"); need(light(abs(shot(p) - z)) > 50 and p.evaluate("PorScreen.showing()"), tag + ' the context back: the look back')
            # DOMINUS with the LINK panel off: the game's own page
            p.evaluate("window.Native.statusPage = function(){ return 1; }; window.onScreen('lcd')"); p.wait_for_timeout(700)
            r = p.evaluate("(() => { const r = document.getElementById('screen').getBoundingClientRect(); return [r.left, r.top, r.width, r.height, PorScreen.showing()]; })()"); shot(p, 'status_%s_lcd' % tag)
            k_ = min(W / 256, H / 192); need(r[4] and abs(r[2] - 256 * k_) < 2 and abs(r[3] - 192 * k_) < 2, "%s the game's page: %s" % (tag, [round(v) for v in r[:4]]))
            need(not errs, tag + ' page errors: %s' % errs[:3]); p.close()
        p = b.new_page(viewport={'width': 1240, 'height': 1080}); p.add_init_script(g['mock'] + "; window.__stopPoll = true; HTMLCanvasElement.prototype.getContext = (f => function(k, o) { return /webgl/.test(k) ? null : f.call(this, k, o); })(HTMLCanvasElement.prototype.getContext);")
        p.goto('file://' + os.path.abspath(A + '/link/index.html')); p.wait_for_timeout(1200); z = shot(p); p.evaluate("window.onScreen('crt')")
        need((shot(p) == z).all() and p.evaluate("PorScreen.from(.1, .1)") == [.1, .1], 'no WebGL: the plain page, taps unbent'); p.close()
    if 'menu' in part:
        p = b.new_page(viewport={'width': 1920, 'height': 1080}); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.add_init_script("""window.__s = 'off'; window.Host = new Proxy({ info: () => JSON.stringify({ version: '0.66', rom: true, romRegion: 'USA', screenMode: 2, wideShape: '16:9', slots: [], ra: {}, screen: window.__s, second: true }),
            setScreen: k => { window.__s = k; }, binds: () => '[]' }, { get: (t, k) => t[k] || (() => '') });
            window.setInterval = f => 0;""")       # the scene stands still
        p.goto('file://' + os.path.abspath(A + '/menu/index.html')); p.evaluate("show(false)"); p.wait_for_timeout(300)
        def row(t): p.evaluate("t => [...document.querySelectorAll('.it')].find(e => e.textContent.startsWith(t)).click()", t)
        row('SETTINGS'); row('PICTURE')
        for _ in range(4): row('SCREEN LOOK')
        z = shot(p, 'menu_off')
        hide = "document.querySelectorAll('.it').forEach(e => { if (/^SCREEN LOOK/.test(e.textContent)) e.textContent = 'SCREEN LOOK'; })"
        for k in ('lcd', 'crt', 'crtflat'):
            row('SCREEN LOOK'); p.wait_for_timeout(100); a = shot(p, 'menu_' + k); li = light(a) / light(z)
            need(.8 <= li <= 1.15, 'menu %s light %.2f' % (k, li)); need((a[2, 2].sum() == 0) == (k == 'crt') or z[2, 2].sum() < 20, 'menu %s corner %d' % (k, a[2, 2].sum()))
        row('SCREEN LOOK'); q = shot(p, 'menu_off2'); need((q == z).all(), 'menu OFF again to the bit'); need(not errs, 'menu errors: %s' % errs[:3])
    b.close()
print('FAILED %d' % len(bad) if bad else 'all PASS'); sys.exit(bool(bad))
