#!/usr/bin/env python3
"""mkpause.py out.txt shotdir EXTRA [--state N] [--items 8]: open the pause menu, go into each of its
pages (A, a look, B), close it; a room line and a wide shot (+ the game's screen) along the way."""
import os, sys
out, shots, extra = sys.argv[1], sys.argv[2], int(sys.argv[3])
state = int(sys.argv[sys.argv.index('--state') + 1]) if '--state' in sys.argv else 1
items = int(sys.argv[sys.argv.index('--items') + 1]) if '--items' in sys.argv else 8
os.makedirs(shots, exist_ok=True)
L = ['wide %d' % extra, 'edges 1', 'border 3', 'load %d' % state, 'run 30']
n = [0]
def shot(tag):
    n[0] += 1
    L.append('room %s' % tag)
    L.append('wshot %s/f%d.ppm' % (shots, n[0]))
    L.append('run 1')
    L.append('shot %s/f%d' % (shots, n[0]))
def frames(count, every, tag):
    for _ in range(count // every):
        L.append('run %d' % every)
        shot(tag)
shot('play')
L.append('tap T 4'); frames(30, 2, 'opening')
for i in range(items):
    if i:
        L.append('tap D 4'); frames(10, 10, 'item%d' % i)
    L.append('tap A 4'); frames(40, 5, 'page%d' % i)
    L.append('tap B 4'); frames(30, 10, 'back%d' % i)
L.append('tap T 4'); frames(30, 2, 'closing')
L.append('quit')
open(out, 'w').write('\n'.join(L) + '\n')
print(out, n[0], 'shots')
