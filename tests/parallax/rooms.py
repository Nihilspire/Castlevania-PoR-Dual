#!/usr/bin/env python3
"""rooms.py [AREA]: from the ROM's arm9, each area's sectors and rooms (as por.js reads them, list at
0x020DF36C): room metadata pointer and its first 0x20 bytes as words."""
import struct, sys
rom = open('/home/nihilspire/por-work/rom.nds', 'rb').read()
off, load, size = struct.unpack_from('<I', rom, 0x20)[0], struct.unpack_from('<I', rom, 0x28)[0], struct.unpack_from('<I', rom, 0x2C)[0]
a9 = rom[off:off + size]
def u32(a):
    o = a - load
    return struct.unpack_from('<I', a9, o)[0] if 0 <= o < len(a9) - 3 else None
def ptr(v): return v is not None and 0x02000000 <= v < 0x02400000
areas = []
for area in range(13):
    ap = u32(0x020DF36C + area * 4); secs = []
    if ptr(ap):
        for s in range(16):
            v = u32(ap + s * 4)
            if not ptr(v): break
            secs.append(v)
    areas.append(secs)
alls = sorted(v for s in areas for v in s)
want = int(sys.argv[1]) if len(sys.argv) > 1 else None
for area, secs in enumerate(areas):
    if want is not None and area != want: continue
    for si, sp in enumerate(secs):
        lim = min([v for v in alls if v > sp] + [0x7fffffff])
        r = 0
        while sp + r * 4 < lim:
            m = u32(sp + r * 4)
            if not ptr(m): break
            words = [u32(m + k * 4) for k in range(8)]
            print('area %d sector %d room %2d meta %08x: %s' % (area, si, r, m, ' '.join('%08x' % (w or 0) for w in words)))
            r += 1
