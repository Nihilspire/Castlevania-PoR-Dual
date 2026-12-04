#!/usr/bin/env python3
"""blscan.py DUMP TARGET [TARGET...]: every ARM BL/BLX (immediate) in a main-RAM dump that calls TARGET,
and every literal-pool word equal to it (a pointer to it). Finds a function's callers in arm9 and the
overlays loaded at the time of the dump."""
import struct
import sys

ram = open(sys.argv[1], 'rb').read()
targets = [int(t, 16) for t in sys.argv[2:]]
n = len(ram) // 4
for i in range(n):
    w = struct.unpack_from('<I', ram, i * 4)[0]
    a = 0x02000000 + i * 4
    if (w >> 24) & 0x0F == 0x0B and (w >> 28) != 0xF:  # BL cond
        off = w & 0xFFFFFF
        if off & 0x800000:
            off -= 0x1000000
        dest = a + 8 + off * 4
        if dest in targets:
            print('%08x: bl %08x (word %08x)' % (a, dest, w))
    if w in targets:
        print('%08x: literal %08x' % (a, w))
