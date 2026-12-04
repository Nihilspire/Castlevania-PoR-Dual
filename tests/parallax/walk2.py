#!/usr/bin/env python3
"""walk2.py LOG: per wide shot, the room pointer, shift and each layer (x, rate, width, polygon id)."""
import re, sys
ptr = ''
for ln in open(sys.argv[1], errors='replace'):
    if ln.startswith('02111768:'):
        b = ln.split()[1:5]; ptr = ''.join(reversed(b))
    elif ln.startswith('room '):
        name = ln.split()[1]
        lay = re.findall(r'L(\d) x (-?[\d.]+) rate ([\d.]+) w (\d+) id (\d+)', ln)
        cur = (name, ptr, ' '.join('L%s %s r%s w%s id%s' % l for l in lay))
    elif ln.startswith('wshot '):
        print('%-5s %s shift %4s | %s' % (cur[0], cur[1], ln.split()[-1], cur[2]))
