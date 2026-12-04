#!/usr/bin/env python3
"""fonts.py rom.nds out.png: both LD fonts as glyph sheets, and a sample line in each, proportional
(width from the glyph's lit columns + 1)."""
import struct, sys
from PIL import Image
rom = open(sys.argv[1], 'rb').read()
files = {}
for line in open('/home/nihilspire/por-work/theme/fs.txt'):
    fid, off, size, path = line.split(None, 3)
    files[path.strip()] = (int(off, 16), int(size))
def load(name, rows, bpr):
    off, size = files[name]
    rec = 2 + rows * bpr
    g = {}
    for k in range(size // rec):
        p = off + k * rec
        cid = rom[p] << 8 | rom[p + 1]
        bits = []
        for r in range(rows):
            v = int.from_bytes(rom[p + 2 + r * bpr: p + 2 + (r + 1) * bpr], 'big')
            bits.append(v)
        g[cid] = bits
    return g
f8 = load('/font/LD_font_u8.DAT', 8, 1)
f12 = load('/font/LD_font_u12.DAT', 12, 2)
print('u8 glyphs', len(f8), 'ids', min(f8), '-', max(f8), ' u12 glyphs', len(f12), 'ids', min(f12), '-', max(f12))
def width(bits, w):
    cols = [c for c in range(w) if any((r >> (w - 1 - c)) & 1 for r in bits)]
    return (max(cols) + 2) if cols else 4
def draw(g, rows, w, text, im, x0, y0):
    px = im.load(); x = x0
    for ch in text:
        bits = g.get(ord(ch) - 0x20)
        if bits is None: x += 4; continue
        for r in range(rows):
            for c in range(w):
                if (bits[r] >> (w - 1 - c)) & 1: px[x + c, y0 + r] = (255, 255, 255)
        x += width(bits, w)
im = Image.new('RGB', (420, 70), (24, 16, 40))
draw(f8, 8, 8, '001 Zombie  Select an enemy to view.', im, 4, 4)
draw(f8, 8, 8, 'MASTERY QUESTS DROPS ENEMIES 0123456789', im, 4, 16)
draw(f12, 12, 16, 'An animated corpse. Hobo\'s Clothes', im, 4, 32)
draw(f12, 12, 16, 'MASTERY QUESTS DROPS ENEMIES 0123456789', im, 4, 50)
im.resize((1260, 210), Image.NEAREST).save(sys.argv[2])
