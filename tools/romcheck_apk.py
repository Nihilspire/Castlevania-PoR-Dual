#!/usr/bin/env python3
"""Nothing from the game in the APK: 400 random 32-byte pieces of the ROM's code and data
(arm9 and the text/room overlays) must not appear in any APK entry.
  romcheck_apk.py app.apk rom.nds"""
import random
import struct
import sys
import zipfile

apk, rom_path = sys.argv[1], sys.argv[2]
rom = open(rom_path, 'rb').read()
u32 = lambda o: struct.unpack_from('<I', rom, o)[0]
spans = [(u32(0x20), u32(0x2C))]
y9, fat = u32(0x50), u32(0x48)
for i in range(u32(0x54) // 32):
    fid = u32(y9 + i * 32 + 24)
    spans.append((u32(fat + fid * 8), u32(fat + fid * 8 + 4) - u32(fat + fid * 8)))
rnd = random.Random(7)
pieces = []
while len(pieces) < 400:
    s, n = rnd.choice(spans)
    if n < 64:
        continue
    o = s + rnd.randrange(0, n - 32)
    p = rom[o:o + 32]
    w = struct.unpack('<8I', p)
    if len({w[i + 1] - w[i] for i in range(7)}) == 1:
        continue                 # a counting run (words 0x30, 0x31, ...): a dex file's own index tables hold them too
    if len(set(p)) > 6:          # skip runs of zeros and other filler
        pieces.append(p)
z = zipfile.ZipFile(apk)
hits = []
for name in z.namelist():
    data = z.read(name)
    for p in pieces:
        if p in data:
            hits.append(name)
            break
if hits:
    print('ROM DATA FOUND IN:', ', '.join(hits))
    sys.exit(1)
print('romcheck: no ROM pieces in %d entries' % len(z.namelist()))
