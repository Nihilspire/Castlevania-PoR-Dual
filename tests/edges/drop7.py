#!/usr/bin/env python3
"""drop7.py: the Change Cube room (new game). Part 1 (drop7a.txt): from the forest's end (state 6),
in through the talk, stopped where the camera has just begun to move: state 5. Part 2 (drop7b.txt TAG):
from state 5 right, left and right again in 6-frame steps, short of the cube: each step the wide
picture and the game's own screen after it."""
import os, sys
E = int(os.environ.get('WIDE_E', '43'))   # 0.36: the width each side (16 for 3:2)
a = ['wide %d' % E, 'edges 1', 'border 3', 'load 6', 'run 4']
a += ['run 10 R'] * 22
for k in range(4):
    a += ['tap A 4', 'run 20']
a += ['run 6 R', 'room s5', 'save 5', 'quit']
open('/home/nihilspire/por-work/edge/drop7a.txt', 'w').write('\n'.join(a) + '\n')

for tag in ('fix', 'still'):
    b = ['wide %d' % E, 'edges 1', 'border 3', 'load 5', 'run 2', 'run 76 R']
    n = 0
    for keys, k in (('R', 9), ('L', 14), ('R', 12), ('', 3)):
        for i in range(k):
            n += 1
            nm = '/home/nihilspire/por-work/show/drop/%s%d' % (tag, n)
            b += [('run 3 %s' % keys).strip(), 'room %s%d' % (tag, n), 'wshot %s.ppm' % nm, 'run 1 %s' % keys, 'shot %s' % nm]
    b.append('quit')
    open('/home/nihilspire/por-work/edge/drop7%s.txt' % tag, 'w').write('\n'.join(b) + '\n')
print('ok')
