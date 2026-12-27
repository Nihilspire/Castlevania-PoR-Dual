import sys
# Bytes 0x02111A60..0x02111AB0 in two RAM dumps, side by side, and the bits set.
a = open(sys.argv[1], 'rb').read()
b = open(sys.argv[2], 'rb').read()
for addr in range(0x02111A60, 0x02111AB0, 4):
    o = addr - 0x02000000
    wa, wb = a[o:o + 4], b[o:o + 4]
    ba = int.from_bytes(wa, 'little'); bb = int.from_bytes(wb, 'little')
    print('%08x  %s  %s   bits %2d / %2d' % (addr, wa.hex(), wb.hex(), bin(ba).count('1'), bin(bb).count('1')))
