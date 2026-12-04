#!/usr/bin/env python3
"""textpos.py dump.bin [rows a-b]: where BG2 (the text layer) has lettering: per row, the runs of
non-empty tiles as pixel x ranges (8 px a tile), to place the panel's text where the game puts it."""
import struct, sys
d = open(sys.argv[1], 'rb').read()
r0, r1 = (int(x) for x in sys.argv[2].split('-')) if len(sys.argv) > 2 else (0, 23)
hdr = struct.unpack_from('<32I', d, 0)
disp = hdr[1]; vram = d[128 + 0x800:]
bgcnt = hdr[8 + 2 * 5]
scr = ((disp >> 27) & 7) * 0x10000 + ((bgcnt >> 8) & 31) * 0x800
chr_ = ((disp >> 24) & 7) * 0x10000 + ((bgcnt >> 2) & 15) * 0x4000
for r in range(r0, r1 + 1):
    runs, cur = [], None
    for c in range(32):
        e = struct.unpack_from('<H', vram, scr + (r * 32 + c) * 2)[0]
        t = e & 0x3ff
        lit = any(vram[chr_ + t * 32: chr_ + t * 32 + 32])
        if lit and cur is None: cur = c
        if not lit and cur is not None: runs.append((cur, c - 1)); cur = None
    if cur is not None: runs.append((cur, 31))
    if runs:
        # exact pixel extents inside the run
        out = []
        for a, b in runs:
            xs = []
            for c in range(a, b + 1):
                e = struct.unpack_from('<H', vram, scr + (r * 32 + c) * 2)[0]
                t = e & 0x3ff
                for x in range(8):
                    if any(((vram[chr_ + t * 32 + y * 4 + x // 2] >> (4 * (x & 1))) & 15) for y in range(8)):
                        xs.append(c * 8 + x)
            out.append('x %d-%d' % (min(xs), max(xs)))
        print('row %2d (y %3d): %s' % (r, r * 8, ', '.join(out)))
