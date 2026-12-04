#!/usr/bin/env python3
"""Disassemble ARM9 code from the ROM (arm9 only: addresses below 0x020F61C0).
  dis.py rom.nds ADDR [count] [--thumb]"""
import struct
import sys

from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

rom = open(sys.argv[1], 'rb').read()
addr = int(sys.argv[2], 16)
count = int(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 120
thumb = '--thumb' in sys.argv
off = 0x4000 + addr - 0x02000000
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
code = rom[off:off + count * 4]
for i in md.disasm(code, addr):
    extra = ''
    if i.mnemonic.startswith('ldr') and '[pc, #' in i.op_str:
        try:
            imm = int(i.op_str.split('#')[1].rstrip(']'), 0)
            lit = i.address + (4 if thumb else 8) + imm
            if thumb:
                lit = (i.address + 4 & ~3) + imm
            v = struct.unpack_from('<I', rom, 0x4000 + lit - 0x02000000)[0]
            extra = '   ; =0x%08x' % v
        except Exception:
            pass
    print('%08x: %-8s %s%s' % (i.address, i.mnemonic, i.op_str, extra))
