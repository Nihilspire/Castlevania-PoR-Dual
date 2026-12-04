#!/usr/bin/env python3
"""Where in the ROM are a vdump's BG tiles, tile map and palettes?
  match.py rom.nds dump.bin BG"""
import struct, sys
rom = open(sys.argv[1], 'rb').read()
d = open(sys.argv[2], 'rb').read()
bg = int(sys.argv[3])
hdr = struct.unpack_from('<32I', d, 0)
disp = hdr[1]
pal = d[128:128 + 0x400]
vram = d[128 + 0x800:]
bgcnt = hdr[8 + bg * 5]
scr = ((disp >> 27) & 7) * 0x10000 + ((bgcnt >> 8) & 31) * 0x800
chr_ = ((disp >> 24) & 7) * 0x10000 + ((bgcnt >> 2) & 15) * 0x4000

def lz10(src, off):
    if src[off] != 0x10: return None
    size = src[off + 1] | src[off + 2] << 8 | src[off + 3] << 16
    out = bytearray(); p = off + 4
    try:
        while len(out) < size:
            flags = src[p]; p += 1
            for b in range(8):
                if len(out) >= size: break
                if flags & (0x80 >> b):
                    x = src[p] << 8 | src[p + 1]; p += 2
                    n, disp_ = (x >> 12) + 3, (x & 0xFFF) + 1
                    for _ in range(n): out.append(out[-disp_])
                else:
                    out.append(src[p]); p += 1
    except IndexError:
        return None
    return bytes(out)

# files
files = []
for line in open('/home/nihilspire/por-work/theme/fs.txt'):
    fid, off, size, path = line.split(None, 3)
    files.append((path.strip(), int(off, 16), int(size)))

# map: which tiles and palettes does the BG use?
ent = [struct.unpack_from('<H', vram, scr + 2 * i)[0] for i in range(32 * 24)]
tiles = sorted(set(e & 0x3ff for e in ent))
pals = sorted(set(e >> 12 for e in ent))
print('BG%d: %d tiles used, palettes %s' % (bg, len(tiles), pals))
tileset = {}
for t in tiles:
    b = vram[chr_ + t * 32: chr_ + t * 32 + 32]
    if any(b): tileset.setdefault(b, []).append(t)
print('distinct non-empty tiles:', len(tileset))

for path, off, size in files:
    data = rom[off:off + size]
    for label, blob in (('raw', data), ('lz', lz10(rom, off))):
        if not blob: continue
        hit = sum(1 for k in range(0, len(blob) - 31, 32) if blob[k:k + 32] in tileset)
        if hit >= 8:
            # also where VRAM tile 1 sits in it
            print('%-28s %-3s %6d bytes  tiles matched %4d' % (path, label, len(blob), hit))

# tile map search: the first non-zero 32-entry row of the map, raw, anywhere in the ROM
rows = [bytes(vram[scr + r * 64: scr + r * 64 + 64]) for r in range(24)]
for r, row in enumerate(rows):
    if row.count(0) > 48: continue
    k = rom.find(row)
    print('map row %2d in ROM at %s' % (r, hex(k) if k >= 0 else '-'))
    break
# palettes
for pn in pals:
    row = pal[pn * 32: pn * 32 + 32]
    k = rom.find(row)
    hits = []
    while k >= 0 and len(hits) < 4:
        hits.append(hex(k)); k = rom.find(row, k + 1)
    print('palette %2d %s in ROM at %s' % (pn, row[:8].hex(), hits or '-'))
