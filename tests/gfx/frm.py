"""reads a .frm (porcap.h): python3 frm.py FILE Y0 Y1 prints the flat polygons whose edges fall in those rows"""
import struct, sys, numpy as np
def load(f):
    b = open(f, 'rb').read(); h = struct.unpack('<8i', b[:32]); w = h[1]          # seq w extra shift hud state layered nbox
    o = 32 + 40 * 8 + 192 * 384 * 8; o = (o + 7) // 8 * 8 + 8                      # boxes, ov, pic, pointer
    c = struct.unpack('<9iI4BI', b[o:o + 48]); n = c[1]; o += 48
    P = np.frombuffer(b, np.dtype([('attr', '<u4'), ('tex', '<u4'), ('pal', '<u2'), ('n', 'u1'), ('m', 'u1'), ('v', np.dtype([('p', '<i4', 4), ('st', '<i2', 2), ('col', '<u2'), ('pad', '<u2')]), 4)]), n, o)
    return h, c, P
if __name__ == '__main__':
    h, c, P = load(sys.argv[1]); print(h, c); y0, y1 = float(sys.argv[2]), float(sys.argv[3])
    for p in P:
        v = p['v'][:p['n']]; w = v['p'][:, 3]
        if (w != 4096).any(): continue
        y = 96 - v['p'][:, 1] * 96 / 4096; x = v['p'][:, 0] * 128 / 4096 + 128 + c[2]
        if y.min() >= y0 and y.min() <= y1: print('%08x tex %08x pal %x id %d m%d x %s y %s z %d st %s' % (p['attr'], p['tex'], p['pal'], p['attr'] >> 24 & 63, p['m'], np.round(x, 2), np.round(y, 3), v['p'][0, 2], (v['st'] / 16).tolist()))
