#!/usr/bin/env python3
"""badwarp.py NAME CLEAR [STORY_BB0 STORY_BB4] [ROOM]: from the 1000% save's state 1, clear the boss flag bits in
CLEAR (hex mask of 0x021119DC), optionally set the story flags 0x02111BB0 / B4 (hex), warp to ROOM (default
0:11:1, the sisters' fight: Stella 0x91 with var_a 1 in its entity list) with GOD and PHASE on, and print the
live entities, the global flags and the game state for a few seconds; shots to ~/por-work/badend/NAME_*.
For finding which flags bring the sisters' fight back (WSL python3)."""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drivefifo import Drive

NAMES = {0x91: 'Stella', 0x92: 'Loretta', 0x93: 'Brauner', 0x98: "Whip's Memory", 0x90: 'Death', 0x99: 'Dracula'}
name, clear = sys.argv[1], int(sys.argv[2], 16)
story = [int(v, 16) for v in sys.argv[3:5]] if len(sys.argv) > 4 else None
room = [int(v) for v in sys.argv[5].split(':')] if len(sys.argv) > 5 else [0, 11, 1]
W = os.path.expanduser('~/por-work/badend')
root = os.path.join(W, 'root_' + name)
if os.path.exists(root):
    shutil.rmtree(root)
shutil.copytree(os.path.expanduser('~/por-work/save35480'), root, ignore=shutil.ignore_patterns('rom_[2-9].dss'))


def ents(d):
    out = []
    for s in range(0x31, 0x81):
        b = 0x020FC500 + 0x160 * s
        x = d.peek(b, 0x140)
        if struct.unpack_from('<I', x, 0)[0] > 0x02000000 and x[0x132]:
            out.append('%02x%s hp %d @%d,%d' % (x[0x132], ('(' + NAMES[x[0x132]] + ')') if x[0x132] in NAMES else '',
                                                 struct.unpack_from('<H', x, 0x128)[0],
                                                 struct.unpack_from('<i', x, 0x30)[0] >> 12,
                                                 struct.unpack_from('<i', x, 0x34)[0] >> 12))
    return out


d = Drive(root)
d.cmd('load 1', 'run 30', 'god 1', 'phase 1')
b = d.u32(0x021119DC)
if clear:   # the driver reads a bare number as hex: always write 0x
    d.cmd('poke 0x021119DC 0x%x 4' % (b & ~clear))
if story:
    d.cmd('poke 0x02111BB0 0x%x 4' % story[0], 'poke 0x02111BB4 0x%x 4' % story[1])
d.cmd('warp %d %d %d 128 150' % tuple(room), 'settle')
for t in range(6):
    d.cmd('run 60')
    g = d.peek(0x020F6284, 2)
    wh = [l for l in d.cmd('where') if l.startswith('where')]
    print('%s t%d: bosses %08x story %08x %08x global %08x state %02x %02x | %s | %s' % (
        name, t, d.u32(0x021119DC), d.u32(0x02111BB0), d.u32(0x02111BB4), d.u32(0x0211174C), g[0], g[1],
        wh[-1][6:46] if wh else '?', ', '.join(ents(d))), flush=True)
    if t in (1, 5):
        d.cmd('shot %s/%s_%d' % (W, name, t))
    if d.u32(0x0211174C) & 0x80000000:
        d.cmd('tap A 4')
d.close()
