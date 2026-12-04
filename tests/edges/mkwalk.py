#!/usr/bin/env python3
"""Write a driver script: a walk with room logs and wide shots.
  mkwalk.py out.txt shotdir --extra 43 --state 4 --steps 40 --every 15 --keys R [--edges 0|1] [--border N]
  --plan "R:300,L:200" walks in legs (frames per leg), shooting every --every frames."""
import argparse, os

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('shots')
ap.add_argument('--extra', type=int, default=43)
ap.add_argument('--state', type=int, default=4)
ap.add_argument('--every', type=int, default=15)
ap.add_argument('--plan', default='R:600')
ap.add_argument('--edges', type=int, default=1)
ap.add_argument('--border', type=int, default=-1)
ap.add_argument('--shots-too', action='store_true', help='also the game screen (shot) one frame later')
ap.add_argument('--start', default='', help='extra commands before the walk, ; separated')
a = ap.parse_args()
os.makedirs(a.shots, exist_ok=True)
L = ['wide %d' % a.extra, 'edges %d' % a.edges]
if a.border >= 0:
    L.append('border %d' % a.border)
L += ['load %d' % a.state, 'run 4']
L += [c.strip() for c in a.start.split(';') if c.strip()]
n = 0
for leg in a.plan.split(','):
    keys, frames = leg.split(':')
    left = int(frames)
    while left > 0:
        step = min(a.every, left)
        L.append('run %d %s' % (step, keys))
        left -= step
        n += 1
        L.append('room %d' % n)
        L.append('wshot %s/f%d.ppm' % (a.shots, n))
        if a.shots_too:
            L.append('run 1 %s' % keys)
            L.append('shot %s/f%d' % (a.shots, n))
L += ['frames', 'quit']
open(a.out, 'w').write('\n'.join(L) + '\n')
print(a.out, n, 'shots')
