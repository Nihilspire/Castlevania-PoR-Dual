#!/usr/bin/env python3
"""badorder.py [ROOT]: in the bad ending, which comes first: area 12 (0x02111785) or story bit 15 (0x02111BB0 &
0x8000, the flag the card keys the bad ending on since 0.22)? WSL python3.

ROOT is a copy of mkbadending.py's OUTDIR/root (state 6: just after the sisters' fight); default: a fresh copy of
~/por-work/badend/dumps/root in ~/por-work/badend/order. The game runs on 2 frames at a time, A tapped every second
while a talk runs (as mkbadending.py does); every change of game state, area or bit 15 is printed with its frame.
Stops 600 frames after both are seen, or at frame 6000."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drivefifo import Drive

if len(sys.argv) > 1:
    ROOT = sys.argv[1]
else:
    ROOT = os.path.expanduser('~/por-work/badend/order/root')
    if os.path.exists(ROOT):
        shutil.rmtree(ROOT)
    shutil.copytree(os.path.expanduser('~/por-work/badend/dumps/root'), ROOT)

d = Drive(ROOT)
d.cmd('load 6', 'run 2')
last, f, both = None, 0, None
area12 = bit15 = None
while f < 6000:
    d.cmd('run 2')
    f += 2
    st = d.u8(0x020F6284)
    area = d.u8(0x02111785)
    story = d.u32(0x02111BB0)
    ev = d.u32(0x0211174C) >> 31
    key = (st, area, (story >> 15) & 1)
    if key != last:
        print('f%5d state %02x area %2d bit15 %d event %d story %08x' % (f, st, area, key[2], ev, story), flush=True)
        last = key
    if area == 12 and area12 is None:
        area12 = f
    if key[2] and bit15 is None:
        bit15 = f
    if area12 is not None and bit15 is not None and both is None:
        both = f
    if both is not None and f - both >= 600:
        break
    if st == 2 and ev and f % 60 == 0:
        d.cmd('tap A 4')
print('area 12 at f%s, bit 15 at f%s: %s' % (area12, bit15,
      'bit 15 first or together' if (bit15 is not None and area12 is not None and bit15 <= area12)
      else 'area 12 first, by %s frames' % (bit15 - area12) if (bit15 is not None and area12 is not None)
      else 'not both seen'), flush=True)
d.close()
