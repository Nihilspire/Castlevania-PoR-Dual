#!/usr/bin/env python3
"""Read a `vdump` file (PVD1): render each enabled text BG layer of the play screen, report bases.
  vdump.py dump.bin outprefix"""
import struct, sys
from PIL import Image

d = open(sys.argv[1], 'rb').read()
out = sys.argv[2]
hdr = struct.unpack_from('<32I', d, 0)
assert hdr[0] == 0x31445650
disp = hdr[1]
pal = d[128:128 + 0x400]
oam = d[128 + 0x400:128 + 0x800]
vram = d[128 + 0x800:]

def color(c):
    return ((c & 31) << 3, ((c >> 5) & 31) << 3, ((c >> 10) & 31) << 3)

def palette(off):
    return [color(struct.unpack_from('<H', pal, off + 2 * i)[0]) for i in range(256)]

bgpal = palette(0)
print('dispcnt %08x mode %d  screen_base %x char_base %x  bldcnt %04x' % (disp, disp & 7, hdr[2], hdr[3], hdr[5]))
info = {}
for i in range(4):
    bgcnt, ofs, sb, cb, win = hdr[8 + i * 5:8 + i * 5 + 5]
    on = (disp >> (8 + i)) & 1
    scr = ((disp >> 27) & 7) * 0x10000 + ((bgcnt >> 8) & 31) * 0x800
    chr_ = ((disp >> 24) & 7) * 0x10000 + ((bgcnt >> 2) & 15) * 0x4000
    bpp8 = (bgcnt >> 7) & 1
    size = (bgcnt >> 14) & 3
    w, h = [(256, 256), (512, 256), (256, 512), (512, 512)][size]
    print('BG%d %s bgcnt %04x prio %d  screen %05x char %05x %s %dx%d  hofs %d vofs %d' % (
        i, 'on ' if on else 'off', bgcnt, bgcnt & 3, scr, chr_, '8bpp' if bpp8 else '4bpp', w, h, ofs & 0xffff, ofs >> 16))
    if not on or (i == 0 and disp & 8):
        continue
    img = Image.new('RGB', (w, h))
    px = img.load()
    used = set()
    for ty in range(h // 8):
        for tx in range(w // 8):
            # screen blocks of 32x32 entries
            blk = (tx // 32) + (ty // 32) * (w // 256)
            e = struct.unpack_from('<H', vram, scr + blk * 0x800 + ((ty % 32) * 32 + (tx % 32)) * 2)[0]
            tile, hf, vf, pn = e & 0x3ff, (e >> 10) & 1, (e >> 11) & 1, e >> 12
            used.add(tile)
            for y in range(8):
                for x in range(8):
                    sx, sy = (7 - x if hf else x), (7 - y if vf else y)
                    if bpp8:
                        c = vram[chr_ + tile * 64 + sy * 8 + sx]
                        rgb = bgpal[c] if c else (0, 0, 0)
                    else:
                        b = vram[chr_ + tile * 32 + sy * 4 + sx // 2]
                        c = (b >> 4) if sx & 1 else (b & 15)
                        rgb = bgpal[pn * 16 + c] if c else (0, 0, 0)
                    px[tx * 8 + x, ty * 8 + y] = rgb
    img.save('%s_bg%d.png' % (out, i))
    info[i] = (scr, chr_, bpp8, sorted(used))
    print('   tiles used: %d (max %d)' % (len(used), max(used)))
open(out + '_info.txt', 'w').write(repr(info))
