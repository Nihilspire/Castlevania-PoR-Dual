#!/usr/bin/env python3
"""swatch.py rom.nds out.png [from to]: 16-colour palettes in overlay 8 as swatch rows, labelled by RAM address."""
import struct, sys
from PIL import Image, ImageDraw
rom = open(sys.argv[1], 'rb').read()
lo = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x022D7000
hi = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x022D7400
y9_off = struct.unpack_from('<I', rom, 0x50)[0]; fat_off = struct.unpack_from('<I', rom, 0x48)[0]
oid, ram, size, bss, s0, s1, fid, flags = struct.unpack_from('<IIIIIIII', rom, y9_off + 32 * 8)
st = struct.unpack_from('<I', rom, fat_off + 8 * fid)[0]
n = (hi - lo) // 32
im = Image.new('RGB', (16 * 12 + 90, n * 12), (40, 40, 40))
d = ImageDraw.Draw(im)
for r in range(n):
    a = lo + r * 32
    d.text((2, r * 12), '%08x' % a, fill=(200, 200, 200))
    for c in range(16):
        v = struct.unpack_from('<H', rom, st + a - ram + 2 * c)[0]
        rgb = ((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3)
        d.rectangle([90 + c * 12, r * 12, 90 + c * 12 + 10, r * 12 + 10], fill=rgb)
im.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST).save(sys.argv[2])
