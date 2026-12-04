#!/usr/bin/env python3
"""where.py rom.nds OFFSET...: which overlay (or arm9) holds a ROM offset, and its RAM address there."""
import struct, sys
rom = open(sys.argv[1], 'rb').read()
y9_off, y9_len = struct.unpack_from('<II', rom, 0x50)
fat_off = struct.unpack_from('<I', rom, 0x48)[0]
a9_off, a9_ram, a9_size = struct.unpack_from('<I', rom, 0x20)[0], struct.unpack_from('<I', rom, 0x28)[0], struct.unpack_from('<I', rom, 0x2C)[0]
for a in sys.argv[2:]:
    off = int(a, 16)
    if a9_off <= off < a9_off + a9_size:
        print(a, 'arm9 RAM %08x' % (a9_ram + off - a9_off)); continue
    for i in range(y9_len // 32):
        oid, ram, size, bss, s0, s1, fid, flags = struct.unpack_from('<IIIIIIII', rom, y9_off + 32 * i)
        st, en = struct.unpack_from('<II', rom, fat_off + 8 * fid)
        if st <= off < en:
            print(a, 'overlay %d (file %d) RAM %08x' % (oid, fid, ram + off - st))
