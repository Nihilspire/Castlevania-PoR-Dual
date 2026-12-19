#!/usr/bin/env python3
"""The real endings of the other modes, with the RAM dumped along the way (0.56): the last fight as Richter & Maria, the Sisters and Old
Axe Armor from the 1000% save's finished files (~/por-work/alt/root, states 3, 2 and 4: README.md), GOD and PHASE on and the bosses' HP cut
to 1, then the epilogue, the credits and the title. A dump at every change of game state, area or bosses' bits, every 120 frames of play and
every 3,000 after it: OUT/<name>/NNN.bin (game memory: local only), read by RunWatchTest --seq and altpage.py. About 10 minutes, all at once.
   python3 mkend.py [richter] [sisters] [axe]      OUT=~/por-work/altmode/end   POR_BUILD: the driver's build (0.55 on, for `stylus`)"""
import os, shutil, struct, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'endcard'))
from drivefifo import Drive
ROOT = os.path.expanduser('~/por-work/alt/root')
OUT = os.path.expanduser(os.environ.get('OUT') or '~/por-work/altmode/end')
STATES = {'richter': 3, 'sisters': 2, 'axe': 4}
SLOTS, SIZE = 0x020FC500, 0x160

def play(name):
    st = STATES[name]; out = os.path.join(OUT, name); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    tmp = tempfile.mkdtemp(prefix='mkend'); root = tmp + '/root'
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(*['rom_%d.dss' % i for i in range(1, 10) if i != st]))
    d = Drive(root); s = {'f': 0, 'n': 0, 'at': -999, 'was': None}; log = []
    def look():
        now = (d.u8(0x020F6284), d.u8(0x02111785), d.u8(0x02111A32), d.u32(0x021119DC))   # game state, area, sector, bosses' bits
        gap = s['f'] - s['at']
        if now != s['was'] or (gap >= 120 and now[0] == 2) or gap >= 3000:
            if now != s['was']: log.append('%s f%6d %03d.bin time %d state %02x area %d sector %d bits %08x' % ((name, s['f'], s['n'], d.u32(0x021119E0)) + now))
            d.cmd('dump %s/%03d.bin' % (out, s['n'])); s['n'] += 1; s['at'] = s['f']; s['was'] = now
        return now
    def run(n, *pre):
        for _ in range(0, n, 5): d.cmd(*pre, 'run 5'); pre = (); s['f'] += 5; now = look()
        return now
    def bosses():
        raw = d.peek(SLOTS + SIZE * 0x31, SIZE * 0x50)
        for k in range(0x50):
            x = raw[k * SIZE:(k + 1) * SIZE]; hp = struct.unpack_from('<H', x, 0x128)[0]
            if struct.unpack_from('<I', x, 0)[0] > 0x02200000 and x[0x132] in (0x90, 0x99, 0x9A) and struct.unpack_from('<H', x, 0x120)[0] & 0xC0 and hp:
                yield SLOTS + SIZE * (0x31 + k), x[0x132], hp, struct.unpack_from('<i', x, 0x30)[0] >> 12, struct.unpack_from('<i', x, 0x34)[0] >> 12
    try:
        d.cmd('load %d' % st, 'run 30', 'god 1', 'phase 1', 'warp 0 9 1', 'settle', 'run 60')
        for i in range(200):
            if not (d.u32(0x0211174C) & 0x80000000) and list(bosses()): break
            d.cmd('tap T 4' if i % 4 == 1 else 'tap A 4', 'run 20')
        if name == 'sisters' and d.u8(0x02111F56) != 2: d.cmd('tap X 6', 'run 60')   # Stella: her blade reaches
        now = look()
        for i in range(900):
            if now[0] != 2 or now[1] == 12 or (now[1] == 0 and now[2] == 12): break
            bs = list(bosses())
            for b in bs:
                if b[2] > 1: d.cmd('poke %08x 1 2' % (b[0] + 0x128))
            if not bs:
                now = run(30, 'hold off')
                if i % 5 == 0: d.cmd('tap A 3')
            elif name == 'sisters':
                b = bs[i % len(bs)]; cx, cy = (struct.unpack('<i', d.peek(a, 4))[0] >> 12 for a in (0x02111A08, 0x02111A0C))
                for k in range(12): d.cmd('stylus %d %d 1' % (max(2, min(253, b[3] - cx - 30 + 5 * k)), max(2, min(189, b[4] - cy - 14 + (k % 3) * 8 - 8))))
                d.cmd('stylus up', 'run 2'); s['f'] += 14; now = look()
            else:
                b = next((b for b in bs if b[1] == 0x90), bs[0])
                run(10, 'hold %d %d' % (b[3], b[4]), 'tap Y 3'); now = run(10, 'tap Y 3')
        d.cmd('hold off', 'god 0', 'phase 0')
        for i in range(700):
            if run(30)[0] == 5: break
            if i % 8 == 0: d.cmd('tap A 3')
        run(120)
    except Exception as e: log.append('%s FAILED %r' % (name, e))
    finally: d.close(); shutil.rmtree(tmp, ignore_errors=True)
    return '\n'.join(log + ['%s: %d dumps' % (name, s['n'])])

if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex:
        for o in ex.map(play, sys.argv[1:] or list(STATES)): print(o, flush=True)
