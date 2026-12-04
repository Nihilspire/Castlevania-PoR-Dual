#!/usr/bin/env python3
"""ramdis.py DUMP ADDR [count] [--thumb]: ARM disassembly from a 4 MiB main-RAM dump (the driver's `dump`),
so overlay code loaded at the time is there too (tools/armdis.py reads arm9 from the ROM only).
Run with python3 -I (capstone)."""
import struct
import sys

from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

ram = open(sys.argv[1], 'rb').read()
addr = int(sys.argv[2], 16)
count = int(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 80
thumb = '--thumb' in sys.argv


def u32(a):
    o = a - 0x02000000
    return struct.unpack_from('<I', ram, o)[0] if 0 <= o <= len(ram) - 4 else None


md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
off = addr - 0x02000000
for i in md.disasm(ram[off:off + count * 4], addr):
    extra = ''
    if i.mnemonic.startswith('ldr') and '[pc, #' in i.op_str:
        try:
            imm = int(i.op_str.split('#')[1].rstrip(']'), 0)
            lit = ((i.address + 4) & ~3) + imm if thumb else i.address + 8 + imm
            extra = '   ; =0x%08x' % u32(lit)
        except Exception:
            pass
    print('%08x: %08x  %-8s %s%s' % (i.address, u32(i.address) if not thumb else 0, i.mnemonic, i.op_str, extra))
