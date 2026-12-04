#!/usr/bin/env python3
"""bgmap.py VDUMP BG: a text BG's map from a POR_HOST vdump (PVD1: 32 header words, palette 1 KiB, OAM
1 KiB, BG VRAM 512 KiB): per 32x32 screen block, how many entries are non-zero, and per column of the
whole map whether it holds any non-zero entry."""
import struct, sys
d = open(sys.argv[1], 'rb').read()
bg = int(sys.argv[2])
hdr = struct.unpack_from('<32I', d, 0)
vram = d[128 + 0x800:]
bgcnt, ofs, sbase, cbase, win = hdr[8 + bg * 5: 8 + bg * 5 + 5]
size = (bgcnt >> 14) & 3
cols, rows = [(32, 32), (64, 32), (32, 64), (64, 64)][size]
print('bg%d bgcnt %04x hofs %d vofs %d screen_base %08x char_base %08x window off %08x size %dx%d' %
      (bg, bgcnt, ofs & 0xffff, ofs >> 16, sbase, cbase, win, cols * 8, rows * 8))
base = win + ((bgcnt >> 8) & 31) * 0x800
def entry(c, r):
    blk = (c // 32) + (r // 32) * (cols // 32)
    o = base + blk * 0x800 + ((r % 32) * 32 + (c % 32)) * 2
    return struct.unpack_from('<H', vram, o)[0]
colfill = []
for c in range(cols):
    n = sum(1 for r in range(rows) if entry(c, r) & 0x3ff)
    colfill.append(n)
print('non-zero tiles per column:', ' '.join('%d:%d' % (c, n) for c, n in enumerate(colfill)))
