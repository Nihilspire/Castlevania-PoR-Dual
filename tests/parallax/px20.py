#!/usr/bin/env python3
"""px20.py TAG META [ENV]: from the 1000% save's save room, its door sent to a castle portrait room (META),
in through the portrait (Up along the room), then a walk right with a wide shot every 30 frames and the
layers; state 9 at the end. Writes ~/por-work/edge/px20_TAG.txt; shots in ~/por-work/px/TAG/."""
import sys
tag, meta = sys.argv[1], int(sys.argv[2], 16)
b = meta.to_bytes(4, 'little')
L = ['wide 43', 'edges 1', 'border 3', 'load 1', 'run 20'] + ['poke %08X %02X' % (0x020E7D68 + i, b[i]) for i in range(4)]
L += ['run 120 L', 'run 20 LB', 'run 60 L', 'run 30']
for k in range(14):
    L += ['run 8 R', 'tap U 4', 'run 6']
for k in range(14):
    L += ['run 8 L', 'tap U 4', 'run 6']
L += ['run 300', 'peek 02111785 1']
for k in range(40):
    L += ['run 30 %s' % ('R' if k % 5 else 'RA'), 'peek 02111768 4', 'room %s%d' % (tag, k + 1),
          'wshot /home/nihilspire/por-work/px/%s/w%d.ppm' % (tag, k + 1)]
L += ['save 9', 'quit']
open('/home/nihilspire/por-work/edge/px20_%s.txt' % tag, 'w').write('\n'.join(L) + '\n')
