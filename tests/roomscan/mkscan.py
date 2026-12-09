#!/usr/bin/env python3
"""mkscan.py ROOMS.json OUTDIR SCRIPT KEYS...: a driver script that visits the given rooms in WIDE
(wide 43, edges 1, gilded border; SCAN_WIDE=16 for 3:2, 0.36) with GOD and PHASE on, and pans each one.

KEYS are "area:sector:room". For each room: `load 1` (the 1000% save at a Master's Keep save
statue), `warp` to the room's middle (the game's TeleportPlayer + TriggerRoomTransition), `settle`,
then a serpentine pan over its screen rows: per row the player held
(`hold`, velocity 0) at the left end (x 16), then every 128 px, then the right end (W*256 - 16), or the
reverse on odd rows. Each sample, once the camera has caught up: the layers (`room`), the frame's
sprites (`oam`), the wide picture (`wshot`) and the game's own screen of the same frame (`shot` one frame
later; the driver's screen snapshot lags by one). Rooms one screen wide get one sample per row.

Echo lines the checker reads: `ROOM a s r meta w h`, `SHOT a s r k x y`."""
import json
import os
import sys

rooms = {(r['area'], r['sector'], r['room']): r for r in json.load(open(sys.argv[1]))}
outdir, script = sys.argv[2], sys.argv[3]
keys = [tuple(int(v) for v in k.split(':')) for k in sys.argv[4:]]
STEP, RUN_STEP, RUN_ROW, RUN_END = 128, 16, 44, 26
WARP_AT_START = {(3, 0, 8), (3, 0, 10), (4, 0, 10)}

# SCAN_WIDE (0.36): the width each side, 43 (16:9) unless set; 16 is 3:2, as a 960 x 640 screen gets
L = ['wide %d' % int(os.environ.get('SCAN_WIDE', '43')), 'edges 1', 'border 3', 'load 1', 'run 4', 'god 1', 'phase 1', 'run 2']
for key in keys:
    r = rooms[key]
    a, s, n = key
    W, H = r['w'] * 256, r['h'] * 192
    tag = '%d_%d_%d' % key
    rowsy = [min(H - 40, row * 192 + 110) for row in range(r['h'])]
    if r['w'] <= 1:
        xs = [128]
    else:
        xs = list(range(16, W - 16, STEP)) + [W - 16]
    # each room from the save room's state: an event in one room (the Throne Room's) can bar
    # transitions, and nothing a room does carries into the next. The warp lands mid-room: landing
    # at a room's very edge sends 19 rooms' players straight through a door into the next room; and
    # three rooms the other way round (mid-room sends them on), so those land at the pan's start.
    wx = xs[0] if key in WARP_AT_START else W // 2
    L += ['echo ROOM %d %d %d %s %d %d' % (a, s, n, r['meta'], W, H),
          'hold off', 'load 1', 'run 3', 'warp %d %d %d %d %d' % (a, s, n, wx, rowsy[0]), 'settle 600 6', 'where']
    k = 0
    for row, y in enumerate(rowsy):
        seq = xs if row % 2 == 0 else xs[::-1]
        for i, x in enumerate(seq):
            wait = RUN_ROW if i == 0 else (RUN_END if i == len(seq) - 1 else RUN_STEP)
            L += ['hold %d %d' % (x, y), 'run %d' % wait, 'echo SHOT %d %d %d %d %d %d' % (a, s, n, k, x, y),
                  'oam', 'run 1', 'room %s_%d' % (tag, k), 'wshot %s/%s_%d.ppm' % (outdir, tag, k), 'run 1',
                  'shot %s/%s_%d' % (outdir, tag, k)]
            k += 1
    L += ['where']
L += ['echo END', 'quit']
open(script, 'w').write('\n'.join(L) + '\n')
