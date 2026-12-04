#!/usr/bin/env python3
"""sheet.py rom.nds dump.bin out.png file1 [file2 ...]: each 8 KiB 4bpp /bc sheet (128x128) drawn with
palettes 0, 1 and 2 from the dump (one column per palette), and a 16x16 block grid. Also: which ROM file
holds offset 0x288828 (the menu palettes)."""
import struct, sys
from PIL import Image, ImageDraw
rom = open(sys.argv[1], 'rb').read()
d = open(sys.argv[2], 'rb').read()
pal = d[128:128 + 0x400]
files = {}
for line in open('/home/nihilspire/por-work/theme/fs.txt'):
    fid, off, size, path = line.split(None, 3)
    files[path.strip()] = (int(off, 16), int(size))
    o = int(off, 16)
    if o <= 0x288828 < o + int(size):
        print('palettes 0x288828 are in', path.strip(), 'at +%x' % (0x288828 - o))
def color(c): return ((c & 31) << 3, ((c >> 5) & 31) << 3, ((c >> 10) & 31) << 3)
names = sys.argv[4:]
S = Image.new('RGB', (3 * 136, len(names) * 136), (40, 40, 40))
dr = ImageDraw.Draw(S)
for fi, name in enumerate(names):
    off, size = files[name]
    data = rom[off:off + 8192]
    for pn in range(3):
        im = Image.new('RGB', (128, 128), (255, 0, 255))
        px = im.load()
        for t in range(256):
            tx, ty = (t % 16) * 8, (t // 16) * 8
            for y in range(8):
                for x in range(8):
                    b = data[t * 32 + y * 4 + x // 2]
                    c = (b >> 4) if x & 1 else (b & 15)
                    if c:
                        px[tx + x, ty + y] = color(struct.unpack_from('<H', pal, pn * 32 + 2 * c)[0])
        S.paste(im, (pn * 136, fi * 136))
S = S.resize((S.size[0] * 3, S.size[1] * 3), Image.NEAREST)
dr = ImageDraw.Draw(S)
for fi in range(len(names)):
    for pn in range(3):
        for k in range(9):
            x0, y0 = pn * 136 * 3, fi * 136 * 3
            dr.line([(x0 + k * 48, y0), (x0 + k * 48, y0 + 384)], fill=(0, 90, 0))
            dr.line([(x0, y0 + k * 48), (x0 + 384, y0 + k * 48)], fill=(0, 90, 0))
S.save(sys.argv[3])
