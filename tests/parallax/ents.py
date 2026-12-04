#!/usr/bin/env python3
"""ents.py [AREA] [TYPE]: every room's entity list (meta +0x14, in the sector's room overlay, 12 bytes each,
x, y, ?, type, subtype, ?, var_a, var_b; 0x7FFF ends) for an area; prints entities of TYPE (default 2,
special objects)."""
import struct, sys
rom = open('/home/nihilspire/por-work/rom.nds', 'rb').read()
def u32r(o): return struct.unpack_from('<I', rom, o)[0]
off, load, size = u32r(0x20), u32r(0x28), u32r(0x2C)
a9 = rom[off:off + size]
y9o, y9n, fato = u32r(0x50), u32r(0x54), u32r(0x48)
ov = {}
for i in range(y9n // 32):
    e = rom[y9o + i * 32: y9o + i * 32 + 32]
    oid, ram, fid = struct.unpack_from('<I', e, 0)[0], struct.unpack_from('<I', e, 4)[0], struct.unpack_from('<I', e, 24)[0]
    st, en = u32r(fato + fid * 8), u32r(fato + fid * 8 + 4)
    ov[oid] = (ram, rom[st:en])
AREA_OVERLAYS = [[78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90], [93, 94, 95], [104, 105, 106], [91, 92], [102, 103],
                 [96, 97, 98], [107, 108], [99, 100, 101], [109, 110, 111, 112], [113], [114, 114, 114], [115], [117]]
def a9u32(a):
    o = a - load
    return struct.unpack_from('<I', a9, o)[0] if 0 <= o < len(a9) - 3 else None
def ovread(n, a, k):
    ram, data = ov[n]; o = a - ram
    return data[o:o + k] if 0 <= o and o + k <= len(data) else None
def ptr(v): return v is not None and 0x02000000 <= v < 0x02400000
want_area = int(sys.argv[1]) if len(sys.argv) > 1 else 0
want_type = int(sys.argv[2]) if len(sys.argv) > 2 else 2
areas = []
for area in range(13):
    ap = a9u32(0x020DF36C + area * 4); secs = []
    if ptr(ap):
        for s in range(16):
            v = a9u32(ap + s * 4)
            if not ptr(v): break
            secs.append(v)
    areas.append(secs)
alls = sorted(v for s in areas for v in s)
for si, sp in enumerate(areas[want_area]):
    lim = min([v for v in alls if v > sp] + [0x7fffffff])
    ovn = AREA_OVERLAYS[want_area][si]
    r = 0
    while sp + r * 4 < lim:
        m = a9u32(sp + r * 4)
        if not ptr(m): break
        ents = a9u32(m + 0x14)
        for k in range(200):
            b = ovread(ovn, ents + k * 12, 12)
            if not b or struct.unpack_from('<H', b, 0)[0] == 0x7FFF: break
            x, y = struct.unpack_from('<hh', b, 0)
            if b[5] == want_type:
                va, vb = struct.unpack_from('<HH', b, 8)
                print('area %d sector %d room %2d meta %08x ent@%08x: x %5d y %5d b4 %02x type %d sub %02x b7 %02x var_a %04x var_b %04x'
                      % (want_area, si, r, m, ents + k * 12, x, y, b[4], b[5], b[6], b[7], va, vb))
        r += 1
