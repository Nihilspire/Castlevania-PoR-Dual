#!/usr/bin/env python3
"""doors.py META: a room's metadata (arm9, from the ROM) and its door list (+0x18), 0x14 bytes a door,
until the bytes stop looking like doors (dest not a room metadata pointer)."""
import struct, sys
rom = open('/home/nihilspire/por-work/rom.nds', 'rb').read()
off, load, size = struct.unpack_from('<III', rom, 0x20)[0], struct.unpack_from('<I', rom, 0x28)[0], struct.unpack_from('<I', rom, 0x2C)[0]
a9 = rom[off:off + size]
def rd(a, n): o = a - load; return a9[o:o + n]
m = int(sys.argv[1], 16)
w = struct.unpack('<8I', rd(m, 32))
print('meta %08x:' % m, ' '.join('%08x' % x for x in w))
d = w[6]
for k in range(12):
    b = rd(d + k * 0x14, 0x14)
    dest = struct.unpack_from('<I', b, 0)[0]
    print('door %d @%08x: dest %08x  bytes %s' % (k, d + k * 0x14, dest, b[4:].hex(' ')))
    if not (0x020C0000 <= dest < 0x02100000): break
