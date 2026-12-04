#!/usr/bin/env python3
"""Disassemble ARM code at a RAM address in arm9 or any uncompressed overlay.  ovdis.py rom.nds OVL ADDR [count]
  OVL: 'arm9' or an overlay number."""
import struct, sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
rom = open(sys.argv[1], 'rb').read()
ovl, addr = sys.argv[2], int(sys.argv[3], 16)
count = int(sys.argv[4]) if len(sys.argv) > 4 else 80
if ovl == 'arm9':
    off, ram = struct.unpack_from('<I', rom, 0x20)[0], struct.unpack_from('<I', rom, 0x28)[0]
else:
    y9_off = struct.unpack_from('<I', rom, 0x50)[0]
    fat_off = struct.unpack_from('<I', rom, 0x48)[0]
    oid, ram, size, bss, s0, s1, fid, flags = struct.unpack_from('<IIIIIIII', rom, y9_off + 32 * int(ovl))
    off = struct.unpack_from('<I', rom, fat_off + 8 * fid)[0]
def word(a):
    return struct.unpack_from('<I', rom, off + a - ram)[0]
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
for i in md.disasm(rom[off + addr - ram: off + addr - ram + 4 * count], addr):
    extra = ''
    if i.mnemonic.startswith('ldr') and '[pc, #' in i.op_str:
        imm = int(i.op_str.split('#')[1].rstrip(']'), 0)
        try:
            extra = '   ; =0x%08x' % word(i.address + 8 + imm)
        except Exception:
            pass
    print('%08x: %-8s %s%s' % (i.address, i.mnemonic, i.op_str, extra))
