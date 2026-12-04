#!/usr/bin/env python3
"""mkshots.py: driver scripts for the 0.7 showcase, from the 1000% save (state 1, the Master's Keep
save room). The walk west is the one explore2.py found: steps of 30 frames; capture after given steps.
Each capture: the wide picture (NAME_wide.ppm) and both DS screens a frame later (NAME_top/_bot.ppm)."""
D = '/home/nihilspire/por-work/show/cap'
PREFIX = ['wide 43', 'edges 1', 'border 3', 'load 1', 'run 20']
ROUTE = ['run 120 L', 'run 20 LB', 'run 60 L', 'run 20 UB', 'run 40 L']
LEGS = [('L', 240), ('LB', 20), ('L', 240), ('R', 480)]

def cap(name):
    return ['wshot %s/%s_wide.ppm' % (D, name), 'run 1', 'shot %s/%s' % (D, name)]

def steps():
    out = []
    for keys, frames in LEGS:
        left = frames
        while left > 0:
            s = min(30, left); left -= s
            out.append('run %d %s' % (s, keys))
    return out

# A: the save room, then the dining hall's right end (step 6), its middle (9), the gallery (17)
a = PREFIX + cap('saveroom') + ROUTE
for i, st in enumerate(steps(), 1):
    a.append(st)
    if i == 6: a += cap('hall_end')
    if i == 9: a += cap('hall')
    if i == 17: a += cap('gallery')
    if i == 17: break
a.append('quit')
open('/home/nihilspire/por-work/edge/showA.txt', 'w').write('\n'.join(a) + '\n')

# B: the game's pause menu in the dining hall, and one of its pages
b = PREFIX + ROUTE + steps()[:9] + ['tap T 4', 'run 60'] + cap('pause') + \
    ['tap D 4', 'tap D 4', 'tap D 4', 'tap D 4', 'tap D 4', 'tap D 4', 'run 6', 'tap A 4', 'run 40', 'tap A 4', 'run 60'] + \
    cap('pause_enemies') + ['quit']
open('/home/nihilspire/por-work/edge/showB.txt', 'w').write('\n'.join(b) + '\n')

# C: the title screen, from boot
c = ['wide 43', 'edges 1', 'border 3', 'run 700', 'tap T 4', 'run 100', 'tap T 4', 'run 60'] + cap('title') + ['quit']
open('/home/nihilspire/por-work/edge/showC.txt', 'w').write('\n'.join(c) + '\n')
print('ok')
