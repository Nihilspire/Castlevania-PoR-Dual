#!/usr/bin/env python3
"""walklist.py walk.log: each shot with the room's camera, width and the frame's shift."""
import re, sys
room = None
for line in open(sys.argv[1]):
    m = re.match(r'room (\d+) state (\w+):(.*)', line)
    if m:
        L = re.findall(r'L(\d) x (-?[\d.]+) rate ([\d.]+) w (\d+) id (\d+)', m.group(3))
        room = 'state %s ' % m.group(2) + ' '.join('L%s x%s r%s w%s' % (a, b, c, d) for a, b, c, d, e in L[:2])
        continue
    m = re.match(r'wshot (\S+) shift (-?\d+)', line)
    if m:
        print('%-10s shift %4s  %s' % (m.group(1).split('/')[-1], m.group(2), room))
