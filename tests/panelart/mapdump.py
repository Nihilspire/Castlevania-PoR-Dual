#!/usr/bin/env python3
"""mapdump.py dump.bin BG: the BG's tile map as hex (tile | flips/palette in brackets), and which ROM file holds a ROM offset."""
import struct, sys
d = open(sys.argv[1], 'rb').read()
bg = int(sys.argv[2])
hdr = struct.unpack_from('<32I', d, 0)
disp = hdr[1]
vram = d[128 + 0x800:]
bgcnt = hdr[8 + bg * 5]
scr = ((disp >> 27) & 7) * 0x10000 + ((bgcnt >> 8) & 31) * 0x800
for r in range(24):
    row = []
    for c in range(32):
        e = struct.unpack_from('<H', vram, scr + (r * 32 + c) * 2)[0]
        t = e & 0x3ff
        f = ('h' if e & 0x400 else '') + ('v' if e & 0x800 else '')
        row.append('%03x%s%-2s' % (t, e >> 12, f))
    print('%2d ' % r + ' '.join(row))
for a in sys.argv[3:]:
    off = int(a, 16)
    for line in open('/home/nihilspire/por-work/theme/fs.txt'):
        fid, o, size, path = line.split(None, 3)
        if int(o, 16) <= off < int(o, 16) + int(size):
            print('%s is in %s at +%x' % (a, path.strip(), off - int(o, 16)))
