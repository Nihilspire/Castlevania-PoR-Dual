import struct, sys
# For skills 0..0x26: the owned count (nibble at 0x02111A6C) and the SP word (0x02111CB8), per dump.
for path in sys.argv[1:]:
    r = open(path, 'rb').read()
    def u32(a): return struct.unpack_from('<I', r, a - 0x02000000)[0]
    def u16(a): return struct.unpack_from('<H', r, a - 0x02000000)[0]
    rows = []
    for s in range(0, 0x27):
        n = (u32(0x02111A6C + (s >> 3) * 4) >> ((s & 7) * 4)) & 0xF
        sp = u16(0x02111CB8 + 2 * s)
        rows.append('%02x:%d%s' % (s, n, '*' if sp & 0x8000 else ''))
    print(path.split('/')[-1]); print('  ' + ' '.join(rows))
    owned = [s for s in range(108) if (u32(0x02111A6C + (s >> 3) * 4) >> ((s & 7) * 4)) & 0xF]
    print('  owned (all 108):', len(owned), 'mastered-but-not-owned:', [hex(s) for s in range(0x27) if u16(0x02111CB8 + 2 * s) & 0x8000 and s not in owned])
