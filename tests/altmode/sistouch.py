#!/usr/bin/env python3
"""The Sisters' cursor against the game (0.56), in the desktop driver: the very touches SisterCursor makes for a short press of R
(SisterCursorTest --track) given to the game frame by frame, aimed at Astarte. Counts how many of them hurt her, as Stella and
as Loretta, and for a still touch (which Stella's blade doesn't cut with) and none. About a minute and a half.
   python3 sistouch.py [eu]     POR_BUILD: the driver's build, with `stylus` (0.55 on)"""
import os, shutil, struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(PD, 'tests', 'endcard'))
from drivefifo import Drive
W = os.path.expanduser('~/por-work'); EU = 'eu' in sys.argv[1:]; S = 0x3520 if EU else 0
if EU: os.environ['POR_ROM'] = W + '/eu/eu.nds'
tmp = tempfile.mkdtemp(prefix='sis'); J = PD + '/app/src/com/jack/pordual/'
subprocess.check_call(['javac', '-nowarn', '--release', '8', '-encoding', 'UTF-8', '-d', tmp, J + 'SisterCursor.java', HERE + '/SisterCursorTest.java'])
def track(who, x, y, ms):
    o = subprocess.check_output(['java', '-cp', tmp, 'com.jack.pordual.SisterCursorTest', '--track', str(who), str(x), str(y), str(ms)], text=True).split('\n')
    return [None if l == 'up' else tuple(map(int, l.split())) for l in o if l]
# one stroke and one hold at the middle, moved to each aim
STROKE, HOLD = track(2, 128, 96, 30), track(3, 128, 96, 30)
print('Stella: %d frames down, %s to %s; Loretta: %d frames down' % (sum(p is not None for p in STROKE), STROKE[0], [p for p in STROKE if p][-1], sum(p is not None for p in HOLD)))
root = tempfile.mkdtemp(prefix='sisroot') + '/root'
shutil.copytree(W + ('/alt/eu_root' if EU else '/alt/root'), root, ignore=shutil.ignore_patterns(*(['rom_*.dss'] if EU else ['rom_%d.dss' % i for i in range(1, 10) if i != 2])))
d = Drive(root)
def i32(a): return struct.unpack('<i', d.peek(a + S, 4))[0] >> 12
def boss():
    raw = d.peek(0x020FC500 + S + 0x160 * 0x31, 0x160 * 0x20)
    for k in range(0x20):
        x = raw[k * 0x160:(k + 1) * 0x160]
        if x[0x132] == 0x8D and struct.unpack_from('<H', x, 0x120)[0] & 0x80:
            return 0x020FC500 + S + 0x160 * (0x31 + k), struct.unpack_from('<H', x, 0x128)[0], struct.unpack_from('<i', x, 0x30)[0] >> 12, struct.unpack_from('<i', x, 0x34)[0] >> 12
if EU:   # no state of theirs on Europe: their file from SELECT DATA (the third)
    d.cmd('run 700', 'tap T 4', 'run 100', 'tap T 4', 'run 60', 'tap T 4', 'run 60', 'tap A 4', 'run 120', 'tap A 4', 'run 120', 'tap D 4', 'run 20', 'tap D 4', 'run 20', 'tap A 4', 'run 400')
else: d.cmd('load 2', 'run 30')
print('mode', d.peek(0x02111F51 + S, 6).hex(), 'state', d.u8(0x020F6284 + S)); bad = 0
if d.u8(0x02111F51 + S) != 2: print('FAIL not the Sisters'); sys.exit(1)
d.cmd('god 1', 'phase 1', 'poke %08x 0x%x 4' % (0x021119DC + S, d.u32(0x021119DC + S) & ~(1 << 7)), 'warp 3 0 12 64 150', 'settle', 'run 60 R')
def go(name, frames, want):
    global bad
    hit = n = lost = 0
    for k in range(60):
        if n >= 12: break
        if d.u32(0x0211174C + S) & 0x80000000: d.cmd('tap T 4', 'run 20'); continue
        b = boss()
        if not b: d.cmd('run 10'); continue
        x, y = b[2] - i32(0x02111A08), b[3] - i32(0x02111A0C) - 24
        d.cmd('poke %08x 0x5dc 2' % (b[0] + 0x128))   # 1500, her own
        if not (24 <= x <= 232 and 16 <= y <= 176): d.cmd('hold %d 150' % max(24, b[2] - 70), 'run 4', 'hold off', 'run 20'); continue
        n += 1
        for p in frames:
            if p is None: d.cmd('stylus up', 'run 1')
            else: d.cmd('stylus %d %d 1' % (max(0, min(255, p[0] - 128 + x)), max(0, min(191, p[1] - 96 + y))))
        d.cmd('stylus up', 'run 10'); e = boss()
        if e and e[1] < 1500: hit += 1; lost += 1500 - e[1]
    good = hit >= want if want else hit == 0
    if not good: bad += 1
    print('%s %s: %d of %d hurt her%s' % ('PASS' if good else 'FAIL', name, hit, n, ', %d HP a time' % (lost // hit) if hit else ''), flush=True)
def lead(who):
    for _ in range(6):
        if d.u8(0x02111F56 + S) == who: return
        d.cmd('tap X 4', 'run 50')
    print('FAIL the lead stays', d.u8(0x02111F56 + S))
lead(2); go('Stella, no touch', [None] * 20, 0); go('Stella, a touch held still', [(128, 96)] * 8 + [None] * 12, 0); go('Stella, the stroke a tap of R makes', STROKE[:24], 8)
lead(3); go('Loretta, no touch', [None] * 20, 0); go('Loretta, the touch a tap of R makes', HOLD[:24] + [None] * 30, 5)
d.close(); shutil.rmtree(os.path.dirname(root), ignore_errors=True)
sys.exit(1 if bad else 0)
