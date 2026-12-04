#!/usr/bin/env python3
"""List an NDS ROM's file system (FNT + FAT): id, offset, size, path."""
import struct, sys
rom = open(sys.argv[1], 'rb').read()
fnt_off, fnt_len, fat_off, fat_len = struct.unpack_from('<IIII', rom, 0x40)
def fat(i):
    a, b = struct.unpack_from('<II', rom, fat_off + 8 * i)
    return a, b - a
def walk(dir_id, path):
    sub_off, first, _ = struct.unpack_from('<IHH', rom, fnt_off + 8 * (dir_id & 0xFFF))
    p = fnt_off + sub_off
    fid = first
    while True:
        t = rom[p]; p += 1
        if t == 0:
            break
        n = t & 0x7F
        name = rom[p:p + n].decode('latin1'); p += n
        if t & 0x80:
            sub = struct.unpack_from('<H', rom, p)[0]; p += 2
            walk(sub, path + name + '/')
        else:
            off, size = fat(fid)
            print('%4d %08x %7d %s%s' % (fid, off, size, path, name))
            fid += 1
walk(0xF000, '/')
