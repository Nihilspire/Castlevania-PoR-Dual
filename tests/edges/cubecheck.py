#!/usr/bin/env python3
"""cubecheck.py LOG: for each wide shot in a driver log made with POR_WIDE_OAM=all and the game's own
screen after it (NAME_bot.ppm, from `run 1` + `shot`), each sprite of priority 1-3 on the play screen
(a pickup lying in the room): where its 16x16 block from the game's screen best matches in the wide
picture, against where the room puts it (DS x + extra - shift). Prints per shot and a total."""
import re, sys
from PIL import Image

log = sys.argv[1]
oam = []          # the latest dump's room sprites: (x, y, w, h)
cur = None
rows = []
for ln in open(log, errors='replace'):
    if ln.startswith('oam: shift'):
        cur = []
        continue
    m = re.match(r'oam +(\d+) y +(\d+) x +(-?\d+) sh (\d) sz (\d) rs (\d) mode (\d) tile +(\d+) prio (\d) pal +(\d+)', ln)
    if m and cur is not None:
        i, y, x, sh, sz, rs, mode, tile, prio, pal = (int(g) for g in m.groups())
        if prio and y < 192:
            cur.append((x, y))
        oam = cur
        continue
    m = re.match(r'wshot (\S+)\.ppm shift (-?\d+)', ln)
    if m:
        rows.append((m.group(1), int(m.group(2)), list(oam)))
ok = bad = 0
for base, shift, sprites in rows:
    try:
        wide = Image.open(base + '.ppm').convert('RGB')
        game = Image.open(base + '_bot.ppm').convert('RGB')
    except FileNotFoundError:
        continue
    W, H = wide.size
    extra = (W - 256) // 2
    wp, gp = wide.load(), game.load()
    for (x9, y) in sprites:
        # the DS position: 9-bit x as on the hardware; also try x9+512 (right of the screen)
        for x in (x9, x9 + 512):
            if not (0 <= x <= 240):
                continue
            want = x + extra - shift
            best, bt = -1, None
            for X in range(max(0, want - 64), min(W - 16, want + 64) + 1):
                s = 0
                for j in range(16):
                    if y + j >= H:
                        break
                    for i in range(16):
                        if wp[X + i, y + j] == gp[x + i, y + j]:
                            s += 1
                if s > best:
                    best, bt = s, X
            good = bt == want
            ok += good
            bad += not good
            print('%-10s shift %4d  sprite DS x %4d y %3d  room puts it at %4d, found at %4d (%d/256 px)  %s' % (
                base.split('/')[-1], shift, x, y, want, bt, best, 'ok' if good else 'OFF BY %d' % (bt - want)))
print('sprites checked %d: in place %d, off %d' % (ok + bad, ok, bad))
