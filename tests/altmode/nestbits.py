#!/usr/bin/env python3
"""Which bit of 0x021119DC each of the Nest of Evil's bosses sets as they fall (0.56): bits 19 up cleared in the 1000% save, each fight
won in the desktop driver (GOD and PHASE, HP cut to 1, the player on the boss and on either side in turn), the bits after. 19 to 23 are Balore,
Gergoth, Zephyr, Aguni and Abaddon, 25 the Doppelganger; the trio and the second Creature pair set none. (Setting a bit first proves
nothing for 19-23: those five come back with it set; the Doppelganger doesn't.)
   python3 nestbits.py [name...]     a minute or two   ~/por-work/alt/root: README.md"""
import os, shutil, struct, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'endcard'))
from drivefifo import Drive
ROOT = os.path.expanduser('~/por-work/alt/root')
ROOMS = {'Balore': 10, 'Gergoth': 20, 'Zephyr': 29, 'Aguni': 38, 'Creature': 41, 'Abaddon': 47, 'trio': 57, 'Doppelganger': 61}
SLOTS, SIZE, BITS, FLAGS = 0x020FC500, 0x160, 0x021119DC, 0x0211174C

def fight(n):
    tmp = tempfile.mkdtemp(prefix='nest'); root = tmp + '/root'
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('rom_[2-9].dss'))
    d = Drive(root); seen = set()
    def bosses():
        raw = d.peek(SLOTS + SIZE * 0x31, SIZE * 0x50)
        for s in range(0x50):
            x = raw[s * SIZE:(s + 1) * SIZE]
            if struct.unpack_from('<I', x, 0)[0] >= 0x02200000 and 0x81 <= x[0x132] <= 0x9A and struct.unpack_from('<H', x, 0x120)[0] & 0x80:
                yield SLOTS + SIZE * (0x31 + s), x[0x132], struct.unpack_from('<H', x, 0x128)[0], struct.unpack_from('<i', x, 0x30)[0] >> 12, struct.unpack_from('<i', x, 0x34)[0] >> 12
    try:
        d.cmd('load 1', 'run 30', 'god 1', 'phase 1'); d.cmd('poke %08x 0x%x 4' % (BITS, d.u32(BITS) & 0x7FFFF))
        was = d.u32(BITS); d.cmd('warp 9 0 %d 64 150' % ROOMS[n], 'settle', 'run 90 R'); on = False
        for t in range(600):
            if d.u32(FLAGS) & 0x80000000: d.cmd('tap T 4', 'run 10')
            live = list(bosses())
            for b in live:
                seen.add('%02x' % b[1])
                if b[2] > 1: d.cmd('poke %08x 1 2' % (b[0] + 0x128))
            on = on or bool(d.u32(FLAGS) & 2)
            if on and not d.u32(FLAGS) & 2: break
            if live:
                b = live[(t // 6) % len(live)]; dx = (0, -28, 28)[t % 3]
                d.cmd('hold %d %d' % (max(20, b[3] + dx), max(16, b[4])), 'run 2 %s' % ('R' if dx < 0 else 'L'), 'tap Y 4', 'run 10', 'tap Y 4', 'run 10')
            else: d.cmd('hold off', 'run 10')
        d.cmd('hold off', 'run 300'); new = d.u32(BITS) & ~was
        return '%-12s (%s) %s: bits set %s' % (n, ' '.join(sorted(seen)), 'won' if on and not d.u32(FLAGS) & 2 else 'NOT WON', [i for i in range(32) if new >> i & 1] or 'none')
    finally: d.close(); shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex:
        for o in ex.map(fight, sys.argv[1:] or list(ROOMS)): print(o, flush=True)
