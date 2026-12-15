#!/usr/bin/env python3
"""creditshot.py [OUTDIR]: wide pictures of the good ending's credits in the desktop driver, for cardsmall.py's
whole-screen pictures (WSL python3; about 12 minutes under qemu). OUTDIR defaults to ~/por-work/end/credits.

From mkending.py's state 6 (Dracula just beaten, GOD and PHASE off; ~/por-work/end/dumps/root, copied so the
dumps' root isn't written), the game runs on as mkending.py ran it (60 frames at a time, A tapped every 3 s
without a change in play), in WIDE with room edges and the gilded border, as the app plays it. Once the credits are
on (game state 0x0C) it takes `wshot`s at a few points, each at 16:9 (43 a side) and 3:2 (16 a side):
OUTDIR/cred_<frame>_w43.ppm and _w16.ppm. Game art: stays on the PC."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drivefifo import Drive

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/por-work/end/credits')
SRC = os.path.expanduser('~/por-work/end/dumps/root')
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
root = os.path.join(OUT, 'root')
shutil.copytree(SRC, root)

d = Drive(root)
d.cmd('wide 43', 'edges 1', 'border 3', 'load 6', 'run 4')
AT = (600, 1800, 4200, 7200)   # frames into the credits
last, still, f, cred0, done = None, 0, 0, None, 0
while f < 60 * 60 * 9 and done < len(AT):
    d.cmd('run 60')
    f += 60
    g = d.peek(0x020F6284, 3)
    area = d.u8(0x02111785)
    key = (g[0], g[1], area)
    if key != last:
        print('f%6d state %02x %02x area %d' % (f, g[0], g[1], area), flush=True)
    if g[0] == 0x0C and cred0 is None:
        cred0 = f
    if cred0 is not None and f - cred0 >= AT[done]:
        for w in (43, 16):
            d.cmd('wide %d' % w, 'run 2', 'wshot %s/cred_%06d_w%d.ppm' % (OUT, f, w))
        d.cmd('wide 43', 'run 2')
        print('shots at f%d (%d into the credits)' % (f, f - cred0), flush=True)
        done += 1
    still = still + 60 if key == last else 0
    last = key
    if g[0] == 2 and still and still % 180 == 0:
        d.cmd('tap A 4')
print('done at f%d, %d shot points' % (f, done))
d.close()
