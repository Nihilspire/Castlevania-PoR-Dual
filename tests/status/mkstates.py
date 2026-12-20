#!/usr/bin/env python3
"""SELECT's status page as the game draws it (0.61), in many states: the driver opens it, changes the game's memory under
it (who leads by X, the rest by poke) and keeps the upper screen beside the memory it was drawn from, for statustest.py.

python3 mkstates.py [usa|eu] [N]      N states (default 60) to ~/por-work/status/<usa|eu>: N.bin (4 MB of RAM) and N.ppm

Game memory and pictures: local only."""
import os, random, re, subprocess, sys
W = os.path.expanduser('~/por-work'); HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, '..', '..')
eu = len(sys.argv) > 1 and sys.argv[1] == 'eu'; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
OUT = os.path.join(W, 'status', 'eu' if eu else 'usa'); os.makedirs(OUT, exist_ok=True)
ROOT = os.path.join(W, 'eu/root' if eu else 'alt/root'); D = 0x3520 if eu else 0
random.seed(61)
G = 0x020F6270 + D
out = []
def poke(a, v, n=1): out.append('poke %x 0x%x %d' % (a, v & (1 << 8 * n) - 1, n))
def pick(i):
    """One state: the last enemy and what is known of it, stats, gear, level, gold, ailments."""
    foe = [None, 0, 1, 0x1F, 0x81, 0x8F, 0x9A, 5, 24, 60][i] if i < 10 else random.randrange(155)
    if foe is not None: poke(G + 0x1BCDD, foe)     # the first as the game starts: none hit yet (0x9B)
    for base, p in ((0x02111AAC, .75), (0x02111AC4, .6), (0x02111ADC, .6)):
        for k in range(20): poke(base + D + k, sum((random.random() < p) << b for b in range(8)))
    if foe is not None: poke(0x02111D76 + D + foe * 2, random.choice([0, 1, 37, 999, 12345, 65535]), 2)
    for c in range(2):
        for s in range(7):
            raw = random.choice([0, 5, 47, 126, 999]); poke(G + 0x1BD50 + c * 0x50 + s * 2, raw, 2)
            poke(G + 0x1BD64 + c * 0x50 + s * 2, raw + random.choice([0, 0, 3, 25, 120, -4, -33]), 2)
        poke(G + 0x1BF0C + c * 0x6C, random.randrange(73), 2)                                     # weapon
        poke(G + 0x1BF0E + c * 0x6C, random.randrange(1, 39) if c == 0 else random.randrange(39, 80), 2)
        poke(G + 0x1BF12 + c * 0x6C, random.choice([0, 1, 2, 2, 7]), 2)                           # head: 2 shows the chances
        poke(G + 0x1BF16 + c * 0x6C, random.choice([0, 11, 4]), 2); poke(G + 0x1BF18 + c * 0x6C, random.choice([0, 11, 4]), 2)
        poke(G + 0x1BF58 + c * 0x6C, random.choice([0, 0, 1, 2, 4, 6]), 2)
    lv = random.choice([1, 9, 10, 37, 49, 50, 51, 98, 99]); poke(G + 0x1BEF8, lv, 2); poke(G + 0x1BCEB, random.choice([50, 99]))
    poke(G + 0x1BF50, random.choice([0, 100, 4321, 300000]), 4); poke(G + 0x1BF54, random.choice([0, 7, 10252, 9999999]), 4)
    for k in range(81): poke(G + 0x1BA48 + k * 2, random.choice([0, 100, 0x7FF, 0x85DC, 0x9FFF]), 2)
out += ['load 1', 'run 30', 'tap E 4', 'run 60']
for i in range(N):
    if i % 3 == 2: out += ['tap X 3', 'run 50']
    pick(i)
    out += ['run 8', 'shot %s/%d' % (OUT, i), 'dump %s/%d.bin' % (OUT, i)]
out.append('quit')
open(os.path.join(OUT, 'states.txt'), 'w').write('\n'.join(out) + '\n')
env = dict(os.environ)
if eu: env['POR_ROM'] = os.path.join(W, 'eu/eu.nds')
r = subprocess.run(['bash', os.path.join(PD, 'tools/drive.sh'), os.path.join(OUT, 'states.txt'), ROOT], env=env, capture_output=True, text=True)
got = len([f for f in os.listdir(OUT) if re.match(r'\d+\.bin$', f)]); print('%d states of %d' % (got, N), r.stdout[-200:] if got < N else '', r.stderr[-200:] if got < N else '')
