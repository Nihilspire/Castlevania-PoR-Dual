#!/usr/bin/env python3
"""px13.py: City of Haze room 1 mid-room (state 7, walk right 12 x 30 frames), save state 8 there; the 2D
registers (POR_WIDE_INFO), the 3D runs (POR_WIDE_POLY) and a VRAM dump of that frame."""
L = ['wide 43', 'edges 1', 'border 3', 'load 7', 'run 10']
for k in range(12):
    L.append('run 30 %s' % ('R' if k % 6 else 'RA'))
L += ['run 2', 'save 8', 'frames', 'room mid', 'wshot /home/nihilspire/por-work/px/mid.ppm', 'run 1', 'shot /home/nihilspire/por-work/px/mid',
      'vdump /home/nihilspire/por-work/px/mid.vdump', 'run 2', 'quit']
open('/home/nihilspire/por-work/edge/px13.txt', 'w').write('\n'.join(L) + '\n')
