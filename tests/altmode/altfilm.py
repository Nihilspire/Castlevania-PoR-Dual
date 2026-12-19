#!/usr/bin/env python3
"""The fights whose hints name Jonathan or Charlotte, played as Richter (state 3), the Sisters (2) and Old Axe Armor (4): GOD, the player kept
near the boss, HP cut to 60% then 25%; a picture every 20 frames: what app.js ALT_TIPS says comes from these (README.md). STATE:CASE ...
Contact sheets ../../../Renders/alt-modes/film-*.png (game art: local only). About 2 minutes."""
import os, shutil, struct, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'endcard')); sys.path.insert(0, os.path.join(HERE, '..', 'boss'))
from drivefifo import Drive
from mkdumps import CASES
from PIL import Image
W = os.path.expanduser('~/por-work/alt'); OUT = os.path.join(HERE, '..', '..', '..', 'Renders', 'alt-modes')
def film(job):
    st, n = job.split(':'); bits, story, a, s, r, px, py, walk = CASES[n]; name = '%s_%s' % ({'3': 'richter', '2': 'sisters', '4': 'axe'}[st], n)
    root = W + '/af_' + name; shutil.rmtree(root, ignore_errors=True); shutil.copytree(W + '/root', root, ignore=shutil.ignore_patterns(*['rom_%d.dss' % i for i in range(1, 10) if str(i) != st]))
    d = Drive(root); pics = []; out = []; lead = []
    try:
        d.cmd('load ' + st, 'run 30', 'god 1'); d.cmd('poke 021119dc 0x%x 4' % (d.u32(0x021119DC) & ~bits))
        if story: d.cmd('poke 02111bb0 0x%x 4' % (d.u32(0x02111BB0) & ~story))
        d.cmd('warp %d %d %d %d %d' % (a, s, r, px, py), 'settle')
        if walk: d.cmd('run 90 ' + walk)
        ids = {}; full = {}
        for t in range(120):
            fl = d.u32(0x0211174C)
            if fl & 0x80000000: d.cmd('tap T 4', 'run 16')
            raw = d.peek(0x020FC500 + 0x160 * 0x31, 0x160 * 0x50); bs = []
            for k in range(0x50):
                x = raw[k * 0x160:(k + 1) * 0x160]
                if struct.unpack_from('<I', x, 0)[0] >= 0x02200000 and 0x81 <= x[0x132] <= 0x9A and struct.unpack_from('<H', x, 0x120)[0] & 0x80:
                    h = struct.unpack_from('<H', x, 0x128)[0]; ids[x[0x132]] = max(h, ids.get(x[0x132], 0))
                    bs.append((0x020FC500 + 0x160 * (0x31 + k), x[0x132], h, struct.unpack_from('<i', x, 0x30)[0] >> 12, struct.unpack_from('<i', x, 0x34)[0] >> 12))
            for b in bs:
                cap = int(ids[b[1]] * (0.6 if 45 < t <= 80 else 0.25 if t > 80 else 1))
                if b[2] > cap: d.cmd('poke %08x 0x%x 2' % (b[0] + 0x128, cap))
            if t % 5 == 0 and bs:   # near it, then let go: the player moves as the game has it
                b = bs[(t // 10) % len(bs)]; d.cmd('hold %d %d' % (max(24, b[3] - 70), 160), 'run 2', 'hold off')
            d.cmd('run 10'); d.cmd('tap Y 4'); d.cmd('run 6')
            d.cmd('shot /tmp/af_' + name); pics.append(Image.open('/tmp/af_%s_bot.ppm' % name).convert('RGB'))
            lead.append(d.u8(0x02111F56))
        out.append('%s ids %s leads %s bits %08x room %d:%d:%d flags %08x' % (name, {hex(k): v for k, v in ids.items()}, sorted(set(lead)), d.u32(0x021119DC), a, s, r, d.u32(0x0211174C)))
    except Exception as e: out.append('%s FAILED %s' % (name, e))
    finally:
        try: d.close()
        except Exception: pass
    if pics:
        w = 15; im = Image.new('RGB', (172 * w, 130 * ((len(pics) + w - 1) // w)), (90, 0, 90))
        for i, p in enumerate(pics): im.paste(p.resize((171, 128)), (172 * (i % w), 130 * (i // w)))
        im.save(OUT + '/film-%s.png' % name)
    return '\n'.join(out)
with ThreadPoolExecutor(5) as ex:
    for o in ex.map(film, sys.argv[1:] or ['3:astarte', '2:astarte', '4:astarte', '3:doppel', '2:doppel', '4:doppel', '3:sisters', '4:sisters', '3:stella']): print(o, flush=True)
