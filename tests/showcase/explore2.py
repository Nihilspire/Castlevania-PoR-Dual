#!/usr/bin/env python3
"""explore2.py out.txt: from the 1000% save, a route out of the save room (as explore.txt found), then
legs that each log the room and shoot when it changes."""
import sys
L = ['wide 43', 'edges 1', 'border 3', 'load 1', 'run 20',
     'run 120 L', 'run 20 LB', 'run 60 L', 'run 20 UB', 'run 40 L']
legs = sys.argv[2].split(',') if len(sys.argv) > 2 else ['L:240', 'LB:20', 'L:240', 'R:480', 'RB:20', 'R:480']
n = 0
for leg in legs:
    keys, frames = leg.split(':')
    left = int(frames)
    while left > 0:
        step = min(30, left); left -= step
        L.append('run %d %s' % (step, keys)); n += 1
        L.append('room x%d' % n)
        L.append('wshot /home/nihilspire/por-work/show/x%d.ppm' % n)
L.append('save 5')
L.append('quit')
open(sys.argv[1], 'w').write('\n'.join(L) + '\n')
print(n)
