#!/usr/bin/env python3
"""px11.py: from the 1000% save's save room, its one door (left) sent to the City of Haze portrait room
(area 0 sector 1 room 0, meta 0x020E4F88); walk left through it, then step right pressing Up."""
L = ['wide 43', 'edges 1', 'border 3', 'load 1', 'run 20',
     'poke 020E7D68 88', 'poke 020E7D69 4F', 'poke 020E7D6A 0E', 'poke 020E7D6B 02',
     'run 120 L', 'run 20 LB', 'run 60 L', 'run 30',
     'peek 02111768 4', 'room portrait', 'wshot /home/nihilspire/por-work/px/t0.ppm']
for k in range(14):
    L += ['run 8 R', 'tap U 4', 'run 6', 'peek 02111785 1', 'wshot /home/nihilspire/por-work/px/t%d.ppm' % (k + 1)]
for k in range(14):
    L += ['run 8 L', 'tap U 4', 'run 6', 'peek 02111785 1']
L += ['run 300', 'peek 02111785 1', 'peek 02111768 4', 'room after', 'wshot /home/nihilspire/por-work/px/t_after.ppm', 'save 7', 'quit']
open('/home/nihilspire/por-work/edge/px11.txt', 'w').write('\n'.join(L) + '\n')
