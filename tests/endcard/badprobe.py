#!/usr/bin/env python3
"""badprobe.py: where each of the user's test saves stands, for the bad ending (WSL python3, about a minute a
save). Copies each save's root to ~/por-work/badend/probe/<save>, loads its state 1 and prints the place,
the boss flags (0x021119DC), the story flags (0x02111BB0 / B4), the mode, the level and the play time."""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drivefifo import Drive

W = os.path.expanduser('~/por-work/badend/probe')
saves = sys.argv[1:] or ['save16524', 'save18639', 'save21719', 'save35480']
for s in saves:
    root = os.path.join(W, s)
    if os.path.exists(root):
        shutil.rmtree(root)
    shutil.copytree(os.path.expanduser('~/por-work/' + s), root, ignore=shutil.ignore_patterns('rom_[2-9].dss'))
    d = Drive(root)
    d.cmd('load 1', 'run 30')
    room = (d.u8(0x02111785), d.u8(0x02111A32), d.u8(0x02111A33))
    boss = d.u32(0x021119DC)
    ev = d.peek(0x02111BB0, 8)
    t = d.u32(0x021119E0)
    print('%s: room %d:%d:%d  bosses %08x (%s)  story %08x %08x  mode %d  lv %d  time %d:%02d' % (
        s, room[0], room[1], room[2], boss, ' '.join(str(b) for b in range(32) if boss >> b & 1),
        struct.unpack_from('<I', ev, 0)[0], struct.unpack_from('<I', ev, 4)[0], d.u8(0x02111F51), d.u8(0x02112168),
        t // 216000, t // 3600 % 60), flush=True)
    d.close()
