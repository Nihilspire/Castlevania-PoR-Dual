#!/usr/bin/env python3
"""px12.py: City of Haze from state 7 (its entry room): walk right through the area, a wide shot every
30 frames with the room's layers; states 8 and 9 on the way."""
L = ['wide 43', 'edges 1', 'border 3', 'load 7', 'run 10']
n = 0
for k in range(70):
    n += 1
    keys = 'R' if k % 6 else 'RA'
    L += ['run 30 %s' % keys, 'peek 02111768 4', 'room h%d' % n, 'wshot /home/nihilspire/por-work/px/h%d.ppm' % n]
    if n == 35: L.append('save 8')
L += ['save 9', 'quit']
open('/home/nihilspire/por-work/edge/px12.txt', 'w').write('\n'.join(L) + '\n')
