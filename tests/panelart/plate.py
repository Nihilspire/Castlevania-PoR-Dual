#!/usr/bin/env python3
"""plate.py rom.nds: in /bc/f_zuenesel.dat with palette 0x022D7168, the title plate (sheet tile rows 12-13,
y 96-111) and its scroll ends (tiles 0x46-0x49 / 0x56-0x59): which pixel columns of the plate are
identical runs (no lettering), to use as the plate's repeatable middle."""
import struct, sys
rom = open(sys.argv[1], 'rb').read()
files = {}
for line in open('/home/nihilspire/por-work/theme/fs.txt'):
    fid, off, size, path = line.split(None, 3)
    files[path.strip()] = int(off, 16)
sh = rom[files['/bc/f_zuenesel.dat']: files['/bc/f_zuenesel.dat'] + 8192]
def px(x, y):
    t = (y // 8) * 16 + x // 8
    b = sh[t * 32 + (y % 8) * 4 + (x % 8) // 2]
    return (b >> 4) if x & 1 else (b & 15)
cols = []
for x in range(128):
    cols.append(tuple(px(x, y) for y in range(96, 112)))
runs = []
start = 0
for x in range(1, 129):
    if x == 128 or cols[x] != cols[start]:
        if x - start >= 3: runs.append((start, x - start, cols[start]))
        start = x
for s, n, c in runs:
    print('plate x %3d-%3d (%d px) same column: %s' % (s, s + n - 1, n, ''.join('%x' % v for v in c)))
print('first columns:', [''.join('%x' % v for v in cols[x]) for x in range(0, 12)])
print('last columns :', [''.join('%x' % v for v in cols[x]) for x in range(84, 100)])
# the band tiles 0x42/0x43 and scroll 0x46.. rows 4-5: show column patterns of the scroll end
for x in range(48, 80, 1):
    pass
