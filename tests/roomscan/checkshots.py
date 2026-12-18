#!/usr/bin/env python3
"""checkshots.py LOG OUT.json [--png DIR] [--keep-ppm]: checks every shot of a room-scan log (mkscan.py).

Per shot (the wide picture W x 192, sides e = (W-256)/2, and the game's own screen of the same frame):
  middle    at shift 0 the wide middle must equal the game's screen exactly (px differing), but for the HUD's
            corner (rows 0-33, DS columns 0-191) when the HUD has moved out of it (0.48, below)
  black    a side much blacker than the middle's 43 columns next to it (a backdrop or room that
            stops short: past a room's end, or a side pass not drawn); `blackcols`: side columns
            pure black over rows 32-191 while that edge of the middle is not
  wrap      a side that repeats the far edge of the DS screen (a layer wrapping round)
  seam      rows with a jump right at the side/middle seam where both neighbours are smooth
            (a layer moved by the wrong amount in a side, or drawn from another frame)
  stop      at a room's end (camera clamped, room wider than the picture) the shift must be +-extra:
            0 there means the wide view didn't stop and shows what's past the room's edge
  border    rooms one screen wide: both sides must be the border (not black, not the room)
  sprites   each room sprite (OAM priority 1-3) found where the room puts it (x + e - shift)
  hud       (0.48, Order of Ecclesia Dual 0.6's check) the HP and MP box (the run of sprites from the HP bar's first
            tile to the frame's last piece, as gpu2d/obj.c takes them) at the picture's left edge, or beside a
            border at a narrow room's left end: column `out` (the log's `oam: shift S out L/R`, the columns past
            the room's left end) whatever the shift. Through 0.47 the HUD stayed at its DS place (column e);
            --hudstill checks that (a scan of an older build, or POR_WIDE_HUDSTILL=1). hudcheck.py checks the
            same from the pixels alone, portrait included
Writes OUT.json (one entry per shot; `sheet` marks each room's left end, middle and right end for the
contact sheets); with --png, every shot's wide picture and game screen as PNG (game art: scratch only,
for sidetruth.py and the sheets); the PPMs are deleted unless --keep-ppm."""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

log, out = sys.argv[1], sys.argv[2]
pngdir = None
keep = '--keep-ppm' in sys.argv
hudstill = '--hudstill' in sys.argv
for i, a in enumerate(sys.argv):
    if a == '--png':
        pngdir = sys.argv[i + 1]


def load(p):
    try:
        return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)
    except Exception:
        return None


# ---- parse the log
shots, room, cur, oam = [], None, None, None
where = {}
for ln in open(log, errors='replace'):
    ln = ln.rstrip('\n')
    m = re.match(r'ROOM (\d+) (\d+) (\d+) (\w+) (\d+) (\d+)', ln)
    if m:
        a, s, r = int(m.group(1)), int(m.group(2)), int(m.group(3))
        room = {'key': '%d:%d:%d' % (a, s, r), 'meta': m.group(4), 'W': int(m.group(5)), 'H': int(m.group(6))}
        where[room['key']] = []
        continue
    m = re.match(r'where area (\d+) sector \d+ room \d+ meta (\w+) player (-?\d+) (-?\d+) state (\w+)', ln)
    if m and room:
        where[room['key']].append({'area': int(m.group(1)), 'meta': m.group(2), 'state': m.group(5)})
        continue
    m = re.match(r'SHOT (\d+) (\d+) (\d+) (\d+) (-?\d+) (-?\d+)', ln)
    if m:
        cur = dict(room, k=int(m.group(4)), x=int(m.group(5)), y=int(m.group(6)), oam=[])
        oam = None
        continue
    if ln.startswith('oam: shift'):
        oam = cur['oam'] if cur else None
        m = re.match(r'oam: shift -?\d+ out (\d+)/(\d+)', ln)
        if m and cur:
            cur['out'] = (int(m.group(1)), int(m.group(2)))
        continue
    m = re.match(r'oam +(\d+) y +(\d+) x +(-?\d+) sh (\d) sz (\d) rs (\d) mode (\d) tile +(\d+) prio (\d) pal +(\d+)', ln)
    if m and oam is not None:
        i, y, x, sh, sz, rs, mode, tile, prio, pal = (int(g) for g in m.groups())
        oam.append((x, y, sh, sz, rs, mode, prio, i))
        continue
    m = re.match(r'room \S+ state (\w+):(.*)', ln)
    if m and cur:
        L = re.findall(r'L(\d) x (-?[\d.]+) rate ([\d.]+) w (\d+) id (\d+) h (\d+) y (-?[\d.]+)', m.group(2))
        cur['state'] = m.group(1)
        cur['layers'] = [(int(a), float(b), float(c), int(d), int(f), float(g)) for a, b, c, d, e_, f, g in L]
        continue
    m = re.match(r'wshot (\S+)\.ppm shift (-?\d+)', ln)
    if m and cur:
        cur['base'] = m.group(1)
        cur['shift'] = int(m.group(2))
        shots.append(cur)
        cur = None

# OBJ sizes (shape, size) -> (w, h)
OBJ = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64), (1, 0): (16, 8), (1, 1): (32, 8),
       (1, 2): (32, 16), (1, 3): (64, 32), (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}


def jump(a, b):
    return np.abs(a - b).sum(axis=-1)


HUD_ROWS, HUD_COLS = 34, 192   # gpu2d/wide.h POR_HUD_ROWS / POR_HUD_COLS


def hud_run(oam):
    """the HUD's sprites as gpu2d/obj.c hud_run takes them: from the HP bar's first tile (8x8 at 36, 2) to the
    frame's last piece (32x8 at 68, 16), all priority 0 inside the corner, at least 16; boxes (x, y, w, h).
    The log lists entries parked at y 192 too (hidden ones look the same): those are skipped, as obj.c skips
    hidden ones"""
    run = []
    for (x, y, shp, sz, rs, mode, prio, i) in oam:
        if y >= 192 and not rs:
            continue
        ok = not rs and (shp, sz) in OBJ and prio == 0
        if ok:
            w, h = OBJ[(shp, sz)]
            ok = x >= 0 and x + w <= HUD_COLS and y + h <= HUD_ROWS
        if not ok:
            run = []
            continue
        if not run and not ((shp, sz) == (0, 0) and x == 36 and y == 2):
            continue
        run.append((x, y, w, h))
        if (shp, sz) == (1, 1) and x == 68 and y == 16:
            if len(run) >= 16:
                return run
            run = []
    return []


results = []
full = {os.path.basename(sh['base']): sh['base'] for sh in shots}
for sh in shots:
    wide = load(sh['base'] + '.ppm')
    game = load(sh['base'] + '_bot.ppm')
    res = {k: sh[k] for k in ('key', 'meta', 'W', 'H', 'k', 'x', 'y', 'shift')}
    res['state'] = sh.get('state')
    res['base'] = os.path.basename(sh['base'])
    flags = []
    if wide is None or game is None:
        res['flags'] = ['NOSHOT']
        results.append(res)
        continue
    Hh, Ww, _ = wide.shape
    e = (Ww - 256) // 2
    s = sh['shift']
    res['width'] = Ww
    mid = wide[:, e:e + 256]
    blk = lambda a: (a.sum(axis=-1) == 0)
    res['dark'] = float(blk(game).mean())
    res['lum'] = float(game.mean())
    inplay = sh.get('state') == '02'
    # the HUD (0.48): its sprites' boxes, and the column it belongs at (e: its DS place, through 0.47)
    hud = hud_run(sh['oam']) if inplay else []
    res['out'] = list(sh.get('out', (0, 0)))
    hx = e if hudstill else min(max(res['out'][0], 0), e)
    moved = bool(hud) and hx != e
    # middle
    if s == 0:
        same = np.abs(mid - game).sum(axis=-1) == 0
        if moved:
            same[:HUD_ROWS, :HUD_COLS] = True
        res['middle_diff'] = int((~same).sum())
        if res['middle_diff']:
            flags.append('middle')
    # the HUD where it belongs (from Order of Ecclesia Dual 0.6's check): its sprites' boxes from the game's screen,
    # against the wide picture at column hx and at every column 0..e. The boxes hold see-through pixels, where the
    # room behind matches at whatever column lines it up. Portrait of Ruin's frame pieces are more than half
    # see-through, so a HUD in its place scores 0.40-1.00 at hx (Ecclesia's rule, 0.45 and within 0.05 of the best
    # column, flagged 599 good shots of 3,709 at 16:9), and a HUD left at its DS place scores 0.85 or more there
    # when the room behind lines up too. So: the score at hx at least 0.35 and no other column at 0.85 or more. Tried
    # on 400 shots of each 16:9 scan: 0.48's all pass; 0.43's (the HUD at its DS place) checked for the edge fail
    # 285, and the rest are rooms one screen wide (the same place) or a room's end, where the room behind lines up at
    # hx itself: hudcheck.py (the HUD's own pixels) catches those
    if hud:
        mask = np.zeros((HUD_ROWS, HUD_COLS), bool)
        for (x, y, w, h) in hud:
            mask[y:y + h, x:x + w] = True
        g = game[:HUD_ROWS, :HUD_COLS]
        def hscore(X):
            return float((np.abs(wide[:HUD_ROWS, X:X + HUD_COLS] - g).sum(axis=-1) == 0)[mask].mean())
        scores = [hscore(X) for X in range(0, e + 1)]
        best = int(np.argmax(scores))
        res['hud'] = [hx, best, round(scores[hx], 2), round(scores[best], 2)]
        other = max([v for X, v in enumerate(scores) if X != hx] or [0.0])
        if scores[hx] < 0.35 or other >= 0.85:
            flags.append('hud')
    # sides: black share against the middle's 43 columns next to them
    rows = slice(32, 192)
    lb, rb = blk(wide[rows, :e]).mean(), blk(wide[rows, e + 256:]).mean()
    mlb, mrb = blk(mid[rows, :e]).mean(), blk(mid[rows, 256 - e:]).mean()
    res['black'] = [round(float(lb), 3), round(float(mlb), 3), round(float(mrb), 3), round(float(rb), 3)]
    lcols = int(blk(wide[rows, :e]).all(axis=0).sum())
    rcols = int(blk(wide[rows, e + 256:]).all(axis=0).sum())
    ml_full = bool(blk(mid[rows, :4]).all())
    mr_full = bool(blk(mid[rows, 252:]).all())
    res['blackcols'] = [lcols, rcols]
    narrow = sh['W'] <= 256
    if inplay and not narrow:
        if lb > mlb + 0.25 and lb > 0.3:
            flags.append('black-left')
        if rb > mrb + 0.25 and rb > 0.3:
            flags.append('black-right')
        if lcols >= 2 and not ml_full:
            flags.append('blackcols-left')
        if rcols >= 2 and not mr_full:
            flags.append('blackcols-right')
    # wrap: a side repeating the DS screen's far edge
    wl = float(np.abs(wide[rows, :e] - game[rows, 256 - e:]).mean())
    wr = float(np.abs(wide[rows, e + 256:] - game[rows, :e]).mean())
    vl = float(wide[rows, :e].std())
    vr = float(wide[rows, e + 256:].std())
    res['wrap'] = [round(wl, 2), round(wr, 2)]
    if inplay and not narrow:
        if wl < 1.0 and vl > 8:
            flags.append('wrap-left')
        if wr < 1.0 and vr > 8:
            flags.append('wrap-right')
    # seams
    def seamrows(c):
        js = jump(wide[rows, c - 1], wide[rows, c])
        jl = jump(wide[rows, c - 2], wide[rows, c - 1])
        jr = jump(wide[rows, c], wide[rows, c + 1])
        return int(((js > 60) & (jl < 18) & (jr < 18)).sum())
    res['seam'] = [seamrows(e), seamrows(e + 256)]
    if inplay and not narrow:
        if res['seam'][0] > 16:
            flags.append('seam-left')
        if res['seam'][1] > 16:
            flags.append('seam-right')
    # the stop at a room's end
    L0 = (sh.get('layers') or [None])[0]
    if L0:
        res['camx'], res['camy'] = -L0[1], -L0[5]
        res['rate'] = [l[2] for l in sh.get('layers') or []]
    if L0 and inplay and not narrow and sh['W'] > Ww - 0:
        camx = -L0[1]
        res['cam'] = camx
        if camx <= 0.5 and s != e:
            flags.append('stop-left')
        if camx >= sh['W'] - 256 - 0.5 and s != -e:
            flags.append('stop-right')
    # border beside one-screen rooms: not black and not the room wrapping round
    if inplay and narrow:
        res['border'] = [round(float(lb), 3), round(float(rb), 3)]
        if lb > 0.9 or rb > 0.9:
            flags.append('border-black')
        if wl < 1.0 or wr < 1.0:
            flags.append('border-wrap')
    # room sprites (OAM priority 1-3): where the room puts them
    sp = []
    for (x, y, shp, sz, rs, mode, prio, i) in sh['oam']:
        if prio == 0 or y >= 192 or rs or (shp, sz) not in OBJ:
            continue
        w, h = OBJ[(shp, sz)]
        if x < 0 or x + w > 256 or y + h > 192:
            continue
        blkg = game[y:y + h, x:x + w]
        if blkg.std() < 4:
            continue
        want = x + e - s
        def score(X):
            if X < 0 or X + w > Ww:
                return -1.0
            return float((np.abs(wide[y:y + h, X:X + w] - blkg).sum(axis=-1) == 0).mean())
        best, bx = -1.0, None
        for X in range(max(0, want - 48), min(Ww - w, want + 48) + 1):
            v = score(X)
            if v > best:
                best, bx = v, X
        at = score(want)
        ok = at >= best - 1e-9 or at > 0.85
        sp.append([x, y, w, h, prio, want, bx, round(at, 2), round(best, 2), ok])
        if not ok and inplay:
            flags.append('sprite')
    res['sprites'] = sp
    res['flags'] = sorted(set(flags))
    results.append(res)

# per room: did the warp land in the room asked for?
for key, ws in where.items():
    for w in ws:
        meta_ok = any(w['meta'] == r['meta'] for r in results if r['key'] == key) or not results
    rs = [r for r in results if r['key'] == key]
    if rs and ws and ws[0]['meta'] != rs[0]['meta']:
        for r in rs:
            r['flags'] = sorted(set(r['flags'] + ['wrong-room']))

# PNGs: per room its left end, middle and right end of the middle row, and every flagged shot
if pngdir:
    os.makedirs(pngdir, exist_ok=True)
    byroom = {}
    for r in results:
        byroom.setdefault(r['key'], []).append(r)
    for key, rs in byroom.items():
        W, H = rs[0]['W'], rs[0]['H']
        nrow = max(1, H // 192)
        per = max(1, len(rs) // nrow)
        row = nrow // 2
        rowshots = rs[row * per:(row + 1) * per] or rs
        rowshots = sorted(rowshots, key=lambda r: r['x'])
        pick = {rowshots[0]['k'], rowshots[len(rowshots) // 2]['k'], rowshots[-1]['k']}
        for r in rs:
            r['sheet'] = r['k'] in pick
            src = full[r['base']] + '.ppm'
            if os.path.exists(src):
                Image.open(src).save(os.path.join(pngdir, r['base'] + '.png'), compress_level=3)
                g = full[r['base']] + '_bot.ppm'
                if os.path.exists(g):
                    Image.open(g).save(os.path.join(pngdir, r['base'] + '_game.png'), compress_level=3)
json.dump(results, open(out, 'w'))
if not keep:
    for sh in shots:
        for suf in ('.ppm', '_bot.ppm', '_top.ppm'):
            try:
                os.remove(sh['base'] + suf)
            except OSError:
                pass
n = len(results)
nf = sum(1 for r in results if r['flags'])
from collections import Counter
c = Counter(f for r in results for f in r['flags'])
print('shots %d, flagged %d: %s' % (n, nf, ', '.join('%s %d' % kv for kv in c.most_common())))
