#!/usr/bin/env python3
"""px17.py TAG [env]: City of Haze room 1 from state 8, walk right to near its end, then 2-frame steps with
a wide shot each, into ~/por-work/px/TAG/fN.ppm (refcheck.py's layout)."""
import os, sys
tag = sys.argv[1]
E = int(os.environ.get('WIDE_E', '43'))   # 0.36: the width each side (16 for 3:2)
L = ['wide %d' % E, 'edges 1', 'border 3', 'load 8', 'run 6', 'run 114 R']
for k in range(1, 41):
    L += ['run 2 R', 'room f%d' % k, 'wshot /home/nihilspire/por-work/px/%s/f%d.ppm' % (tag, k)]
L.append('quit')
open('/home/nihilspire/por-work/edge/px17_%s.txt' % tag, 'w').write('\n'.join(L) + '\n')
