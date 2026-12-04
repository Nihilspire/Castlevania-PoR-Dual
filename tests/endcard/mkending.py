#!/usr/bin/env python3
"""mkending.py [OUTDIR]: the real ending in the desktop driver, with RAM dumps all the way through, for endtest.py
(WSL python3; about 25 minutes under qemu). OUTDIR defaults to ~/por-work/end/dumps.

From the 1000% Jonathan save (~/por-work/save35480, state 1 at a Master's Keep save statue; its Dracula is
unbeaten): DEV GOD and PHASE on, warp to the Throne Room (0:9:1), A through its talk until the fight starts
(global flags 0x0211174C lose bit 0x80000000), then each boss (Death 0x90, Dracula 0x99, True Dracula 0x9A,
entity +0x132 subtype, +0x128 HP) is set to 1 HP and hit (the player held on it, Y), as a quick fight would.
GOD and PHASE go off, then the game runs on its own: the after-battle scene in Master's Keep (0:12:0), the
epilogue (area 12, game state 2), the credits (game state 0x0C), the logos (0x0B), the title (5). A is
tapped every 3 s in play (the scenes' talk). A dump every 600 frames and at each change of state.

Writes OUTDIR/play_*.bin (in play before the ending: the save itself and the after-battle scene), epi_*.bin,
cred_*.bin, after_*.bin, seq/NNNN_FFFFFF.bin (every dump in order) and log.txt. States in the driver's own
root copy (OUTDIR/root): 5 the fight's start, 6 after it."""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drivefifo import Drive

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/por-work/end/dumps')
SAVE = os.path.expanduser('~/por-work/save35480')
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'seq'))
root = os.path.join(OUT, 'root')
shutil.copytree(SAVE, root, ignore=shutil.ignore_patterns('rom_[2-9].dss'))
log = open(os.path.join(OUT, 'log.txt'), 'w')


def say(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + '\n')
    log.flush()


d = Drive(root)
n = [0]


def dump(kind, f):
    n[0] += 1
    p = os.path.join(OUT, 'seq', '%04d_%06d.bin' % (n[0], f))
    d.cmd('dump ' + p)
    shutil.copy(p, os.path.join(OUT, '%s_%06d.bin' % (kind, f)))


def bosses():
    out = []
    for s in range(0x31, 0x81):
        b = 0x020FC500 + 0x160 * s
        x = d.peek(b, 0x140)
        if struct.unpack_from('<I', x, 0)[0] > 0x02200000 and x[0x132] in (0x90, 0x99, 0x9A):
            out.append(dict(at=b, sub=x[0x132], hp=struct.unpack_from('<H', x, 0x128)[0],
                            x=struct.unpack_from('<i', x, 0x30)[0] >> 12, y=struct.unpack_from('<i', x, 0x34)[0] >> 12))
    return out


d.cmd('load 1', 'run 30')
dump('play', 0)
d.cmd('god 1', 'phase 1', 'warp 0 9 1', 'settle', 'run 60')
for i in range(120):
    if not (d.u32(0x0211174C) & 0x80000000):
        break
    d.cmd('tap A 4', 'run 20')
d.cmd('run 60', 'save 5')
say('fight starts, flags %08x' % d.u32(0x0211174C))
for i in range(200):
    if d.u8(0x02111A32) == 12:
        break
    bs, tgt = bosses(), None
    for b in bs:
        if b['hp'] > 1:
            d.cmd('poke %08x 1 2' % (b['at'] + 0x128))
        if b['hp'] > 0 and (tgt is None or b['sub'] == 0x90):
            tgt = b
    if tgt is None:
        d.cmd('hold off', 'run 30')
        continue
    d.cmd('hold %d %d' % (tgt['x'], tgt['y']), 'tap Y 3', 'run 10', 'tap Y 3', 'run 10')
d.cmd('hold off', 'god 0', 'phase 0', 'run 30', 'save 6')
say('bosses beaten, boss flags %08x, room %d:%d:%d' % (d.u32(0x021119DC), d.u8(0x02111785), d.u8(0x02111A32), d.u8(0x02111A33)))

last, still, f, since = None, 0, 0, 0
while f < 60 * 60 * 12:
    d.cmd('run 60')
    f += 60
    since += 60
    g = d.peek(0x020F6284, 3)
    area = d.u8(0x02111785)
    key = (g[0], g[1], area)
    kind = 'cred' if g[0] == 0x0C else 'epi' if (g[0] == 2 and area == 12) else 'play' if g[0] == 2 else 'after'
    if key != last or since >= 600:
        if key != last:
            say('f%6d state %02x %02x area %d -> %s' % (f, g[0], g[1], area, kind))
        dump(kind, f)
        since = 0
    still = still + 60 if key == last else 0
    last = key
    if g[0] == 2 and still and still % 180 == 0:
        d.cmd('tap A 4')
    if g[0] == 5 and still >= 600:
        break
say('done at f', f, 'dumps', n[0])
d.close()
