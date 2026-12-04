#!/usr/bin/env python3
"""roomlist.py ROM OUT.json: every room of every area from the ROM, with its size.

Area list at 0x020DF36C (arm9): per area its sector list, per sector the room list (as DSVEdit and
tests/parallax/rooms.py read them). Room metadata (0x20 bytes, arm9): +0x08 layer list, +0x14
entities, +0x18 doors, +0x1C extra (doors = x & 0x7F, map x/y). The layer list (in the sector's room
overlay): up to 4 entries of 16 bytes, the layer data pointer at +0x0C; the layer data's byte 0 is the
width in screens, byte 1 the height. The room's size is its first layer's (the one the game's camera
and the room edges use: `L0` in the driver's `room` line)."""
import json
import struct
import sys

rom = open(sys.argv[1], 'rb').read()


def u32r(o):
    return struct.unpack_from('<I', rom, o)[0]


off, load, size = u32r(0x20), u32r(0x28), u32r(0x2C)
a9 = rom[off:off + size]
y9o, y9n, fato = u32r(0x50), u32r(0x54), u32r(0x48)
ov = {}
for i in range(y9n // 32):
    e = rom[y9o + i * 32: y9o + i * 32 + 32]
    oid, ram, fid = struct.unpack_from('<I', e, 0)[0], struct.unpack_from('<I', e, 4)[0], struct.unpack_from('<I', e, 24)[0]
    st, en = u32r(fato + fid * 8), u32r(fato + fid * 8 + 4)
    ov[oid] = (ram, rom[st:en])
# DSVEdit AREA_INDEX_TO_OVERLAY_INDEX (research/por-rom-format.md 7.1)
AREA_OVERLAYS = [[78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90], [93, 94, 95], [104, 105, 106], [91, 92],
                 [102, 103], [96, 97, 98], [107, 108], [99, 100, 101], [109, 110, 111, 112], [113], [114, 114, 114],
                 [115], [117], [118]]
AREA_NAMES = ["Dracula's Castle", 'City of Haze', '13th Street', 'Sandy Grave', 'Forgotten City', 'Nation of Fools',
              'Burnt Paradise', 'Forest of Doom', 'Dark Academy', 'Nest of Evil', 'Boss Rush', 'Lost Gallery',
              'Epilogue', 'Co-op Boss Rush & Shop']
SECTOR0 = {0: 'Entrance', 1: 'Entrance', 2: 'Buried Chamber', 3: 'Great Stairway', 4: 'Great Stairway',
           5: 'Great Stairway', 6: 'Great Stairway', 7: 'Tower of Death', 8: 'Tower of Death', 9: 'The Throne Room',
           10: "Master's Keep", 11: "Master's Keep", 12: "Master's Keep"}


def a9u32(a):
    o = a - load
    return struct.unpack_from('<I', a9, o)[0] if 0 <= o < len(a9) - 3 else None


def ovread(n, a, k):
    """k bytes at RAM address a: arm9 if there (Nest of Evil, Boss Rush and the other special areas keep
    their layer lists in arm9), else the sector's room overlay; None past the file (bss: the castle's
    unused rooms, DSVEdit's "unused room's layer list")."""
    o = a - load
    if 0 <= o and o + k <= 0x020F61C0 - load:
        return a9[o:o + k]
    if n is None:
        return None
    ram, data = ov[n]
    o = a - ram
    return data[o:o + k] if 0 <= o and o + k <= len(data) else None


def ptr(v):
    return v is not None and 0x02000000 <= v < 0x02400000


areas = []
for area in range(14):
    ap = a9u32(0x020DF36C + area * 4)
    secs = []
    if ptr(ap):
        for s in range(16):
            v = a9u32(ap + s * 4)
            if not ptr(v):
                break
            secs.append(v)
    areas.append(secs)
alls = sorted(v for s in areas for v in s)
rooms = []
for area, secs in enumerate(areas):
    for si, sp in enumerate(secs):
        lim = min([v for v in alls if v > sp] + [0x7fffffff])
        ovn = AREA_OVERLAYS[area][si] if si < len(AREA_OVERLAYS[area]) else None
        r = 0
        while sp + r * 4 < lim:
            m = a9u32(sp + r * 4)
            if not ptr(m):
                break
            words = [a9u32(m + k * 4) or 0 for k in range(8)]
            layers = []
            if True:
                for k in range(4):
                    ent = ovread(ovn, words[2] + 16 * k, 16)
                    if not ent:
                        break
                    lp = struct.unpack_from('<I', ent, 12)[0]
                    if not ptr(lp):
                        continue
                    ld = ovread(ovn, lp, 2)
                    if ld:
                        layers.append({'z': ent[0], 'scroll': ent[1], 'w': ld[0], 'h': ld[1]})
            extra = words[7]
            rooms.append({'area': area, 'sector': si, 'room': r, 'meta': '%08x' % m, 'overlay': ovn,
                          'area_name': AREA_NAMES[area],
                          'sector_name': SECTOR0.get(si, '') if area == 0 else AREA_NAMES[area],
                          'w': layers[0]['w'] if layers else 0, 'h': layers[0]['h'] if layers else 0,
                          'layers': layers, 'doors': extra & 0x7F, 'map_x': (extra >> 7) & 0x7F,
                          'map_y': (extra >> 14) & 0x7F})
            r += 1
json.dump(rooms, open(sys.argv[2], 'w'), indent=0)
from collections import Counter
c = Counter(x['area'] for x in rooms)
for a in sorted(c):
    rs = [x for x in rooms if x['area'] == a]
    print('area %2d %-28s rooms %3d  screens %4d  no layers %d' % (a, AREA_NAMES[a], c[a],
          sum(x['w'] * x['h'] for x in rs), sum(1 for x in rs if not x['layers'])))
print('total', len(rooms))
