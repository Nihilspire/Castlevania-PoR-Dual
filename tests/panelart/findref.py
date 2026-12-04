#!/usr/bin/env python3
"""Find 32-bit words equal to any of the given values in arm9 and every overlay (as loaded in RAM).
  findref.py rom.nds VALUE [VALUE...]"""
import struct, sys
rom = open(sys.argv[1], 'rb').read()
vals = [int(v, 16) for v in sys.argv[2:]]
regions = []
off, ram, size = struct.unpack_from('<I', rom, 0x20)[0], struct.unpack_from('<I', rom, 0x28)[0], struct.unpack_from('<I', rom, 0x2C)[0]
regions.append(('arm9', off, ram, size))
y9_off, y9_len = struct.unpack_from('<II', rom, 0x50)
fat_off = struct.unpack_from('<I', rom, 0x48)[0]
for i in range(y9_len // 32):
    oid, ram_addr, ram_size, bss, sinit0, sinit1, fid, flags = struct.unpack_from('<IIIIIIII', rom, y9_off + 32 * i)
    a, b = struct.unpack_from('<II', rom, fat_off + 8 * fid)
    if flags & 0x01000000:
        continue  # compressed overlay: skip (none expected)
    regions.append(('ov%d' % oid, a, ram_addr, b - a))
for name, off, ram, size in regions:
    for i in range(0, size - 3, 4):
        w = struct.unpack_from('<I', rom, off + i)[0]
        if w in vals:
            print('%-6s %08x = %08x' % (name, ram + i, w))
