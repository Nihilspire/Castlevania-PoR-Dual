#!/usr/bin/env python3
"""fitpal.py rom.nds dump.bin shot_bot.ppm SHEET [rows a-b]: for each palette number the BG1 map uses
(in rows a..b), the 2-byte-aligned 16-colour palette in overlay 8 that best reproduces the screenshot's
pixels for those tiles (drawn from the ROM sheet SHEET). Prints mismatching pixel counts."""
import struct, sys
from PIL import Image
rom = open(sys.argv[1], 'rb').read()
d = open(sys.argv[2], 'rb').read()
shot = Image.open(sys.argv[3]).convert('RGB').load()
sheet_path = sys.argv[4]
r0, r1 = (int(x) for x in sys.argv[5].split('-')) if len(sys.argv) > 5 else (0, 23)
hdr = struct.unpack_from('<32I', d, 0)
disp = hdr[1]; vram = d[128 + 0x800:]
bgcnt = hdr[8 + 5]
scr = ((disp >> 27) & 7) * 0x10000 + ((bgcnt >> 8) & 31) * 0x800
files = {}
for line in open('/home/nihilspire/por-work/theme/fs.txt'):
    fid, off, size, path = line.split(None, 3)
    files[path.strip()] = int(off, 16)
sheet = rom[files[sheet_path]: files[sheet_path] + 8192]
y9_off = struct.unpack_from('<I', rom, 0x50)[0]; fat_off = struct.unpack_from('<I', rom, 0x48)[0]
oid, ram, size, bss, s0, s1, fid, flags = struct.unpack_from('<IIIIIIII', rom, y9_off + 32 * 8)
st = struct.unpack_from('<I', rom, fat_off + 8 * fid)[0]
ov8 = rom[st: st + size]
def rgb(v): return ((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3)
# samples per palette number: (colour index, screen pixel)
samples = {}
for ty in range(r0, r1 + 1):
    for tx in range(32):
        e = struct.unpack_from('<H', vram, scr + (ty * 32 + tx) * 2)[0]
        t, hf, vf, pn = e & 0x3ff, (e >> 10) & 1, (e >> 11) & 1, e >> 12
        if t >= 256: continue
        for y in range(8):
            for x in range(8):
                sx, sy = (7 - x if hf else x), (7 - y if vf else y)
                b = sheet[t * 32 + sy * 4 + sx // 2]
                c = (b >> 4) if sx & 1 else (b & 15)
                if c:
                    samples.setdefault(pn, []).append((c, shot[tx * 8 + x, ty * 8 + y]))
for pn, sm in sorted(samples.items()):
    best = None
    for a in range(0, len(ov8) - 32, 2):
        cols = [rgb(struct.unpack_from('<H', ov8, a + 2 * i)[0]) for i in range(16)]
        bad = sum(1 for c, p in sm if cols[c] != p)
        if best is None or bad < best[0]:
            best = (bad, a)
            if bad == 0: break
    print('palette %d: %d samples, best ov8 RAM %08x with %d mismatching' % (pn, len(sm), ram + best[1], best[0]))
