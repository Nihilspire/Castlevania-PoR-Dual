"""read a .scn: polygons (clip space), textures decoded to RGBA"""
import struct, sys, numpy as np
from collections import Counter

def tex(vt, vp, param, pal):
    f = param >> 26 & 7; w = 8 << (param >> 20 & 7); h = 8 << (param >> 23 & 7); a = (param & 0xffff) * 8; c0 = param >> 29 & 1; n = w * h
    out = np.zeros((n, 4), np.uint8)
    def col(c): c = c.astype(int); return np.stack([(c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31], 1)
    P = np.frombuffer(vp, '<u2')
    def pl(off, i): return P[np.minimum(off // 2 + i, len(P) - 1)]
    V = np.frombuffer(vt, np.uint8)
    if f == 7:
        c = np.frombuffer(vt[a:a + n * 2], '<u2'); out[:, :3] = col(c); out[:, 3] = (c >> 15) * 255
    elif f in (2, 3, 4):
        bpp = {2: 2, 3: 4, 4: 8}[f]; b = V[a:a + n * bpp // 8].astype(int)
        i = b if bpp == 8 else np.stack([(b >> s) & ((1 << bpp) - 1) for s in range(0, 8, bpp)], 1).reshape(-1)
        out[:, :3] = col(pl(pal * (8 if f == 2 else 16), i)); out[:, 3] = np.where((i == 0) & (c0 == 1), 0, 255)
    elif f == 1:
        b = V[a:a + n].astype(int); out[:, :3] = col(pl(pal * 16, b & 31)); al = b >> 5; out[:, 3] = ((al * 4 + al // 2) * 255 // 31)
    elif f == 6:
        b = V[a:a + n].astype(int); out[:, :3] = col(pl(pal * 16, b & 7)); out[:, 3] = (b >> 3) * 255 // 31
    elif f == 5:
        O = out.reshape(h, w, 4); bl = np.frombuffer(vt[a:a + n // 4], '<u4'); aux = 0x20000 + (a & 0x1ffff) // 2 + (0x10000 if a >= 0x40000 else 0)
        ex = np.frombuffer(vt[aux:aux + n // 8], '<u2')
        for k in range(len(bl)):
            e = int(ex[k]); m = e >> 14; o = pal * 16 + (e & 0x3fff) * 4; c = col(pl(o, np.arange(4))).astype(int); A = [255] * 4
            if m == 0: A[3] = 0
            elif m == 1: c[2] = (c[0] + c[1]) // 2; A[3] = 0
            elif m == 3: c[2], c[3] = (c[0] * 5 + c[1] * 3) // 8, (c[0] * 3 + c[1] * 5) // 8
            y, x = k // (w // 4) * 4, k % (w // 4) * 4
            i = (int(bl[k]) >> np.arange(0, 32, 2)) & 3
            O[y:y + 4, x:x + 4, :3] = c[i].reshape(4, 4, 3); O[y:y + 4, x:x + 4, 3] = np.array(A)[i].reshape(4, 4)
    return out.reshape(h, w, 4)

def load(path):
    d = open(path, 'rb').read(); p = 0; polys = []; carry = []; tp = pb = 0
    def u(n):
        nonlocal p; v = struct.unpack_from('<%dI' % n, d, p); p += 4 * n; return v
    bn = 0
    while True:
        tag, = u(1)
        if tag == 0x444e4553: break
        assert tag == 0x48435442, hex(tag)
        n, nr, nt, rtp, rpb = u(5)
        V = np.frombuffer(d, '<i4', n * 4, p).reshape(n, 4); p += 16 * n
        C = u(n); T = np.frombuffer(d, '<i2', n * 2, p).reshape(n, 2); p += 4 * n
        R = [u(3) for _ in range(nr)]; X = [u(3) for _ in range(nt)]
        R = [(a, t & 0xff, f & 0xff) for a, t, f in R]
        for r, (at, ty, a) in enumerate(R):
            b = R[r + 1][2] if r + 1 < nr else n
            vs = [(tuple(int(q) for q in V[i]), C[i], (int(T[i][0]), int(T[i][1]))) for i in range(a, b)]
            for x in X:
                if x[2] & 0xff <= a: tp, pb = x[0], x[1] & 0xffff
            if ty in (6, 7): vs = carry[-2:] + vs; ty -= 4
            carry = vs
            if ty == 0: F = [vs[i:i + 3] for i in range(0, len(vs) - 2, 3)]
            elif ty == 1: F = [vs[i:i + 4] for i in range(0, len(vs) - 3, 4)]
            elif ty == 2: F = [[vs[i], vs[i + 1], vs[i + 2]] if i % 2 == 0 else [vs[i + 1], vs[i], vs[i + 2]] for i in range(len(vs) - 2)]
            else: F = [[vs[i], vs[i + 1], vs[i + 3], vs[i + 2]] for i in range(0, len(vs) - 3, 2)]
            for f in F: polys.append((at, tp, pb, bn, f))
        bn += 1
    H = {}; H['disp'], H['clear'], H['atest'], H['fogc'], H['fogo'] = u(5)
    H['fog'] = d[p:p + 32]; p += 32; H['toon'] = struct.unpack_from('<32H', d, p); p += 64; H['edge'] = struct.unpack_from('<8H', d, p); p += 16
    H['vt'] = d[p:p + 0x80000]; p += 0x80000; H['vp'] = d[p:p + 0x18000]
    return polys, H

if __name__ == '__main__':
    for f in sys.argv[1:]:
        P, H = load(f); print('==', f.split('/')[-2], 'polys', len(P), 'disp %08x clear %08x' % (H['disp'], H['clear']))
        g = {}
        for at, tp, pb, bn, vs in P:
            w = vs[0][0][3]; k = (at >> 24 & 63, at >> 16 & 31, at >> 4 & 3, 'flat' if w == 4096 else 'PERSP', tp >> 26 & 7)
            e = g.setdefault(k, [0, 1e9, -1e9, set(), set(), [1e9, -1e9, 1e9, -1e9]]); e[0] += 1
            for q in vs:
                x, y, z, w = q[0]; w = w or 1; e[1] = min(e[1], z); e[2] = max(e[2], z)
                sx, sy = 128 + 128 * x / w, 96 - 96 * y / w; e[5] = [min(e[5][0], sx), max(e[5][1], sx), min(e[5][2], sy), max(e[5][3], sy)]
            e[3].add((tp, pb)); e[4].add(tuple(q[1] for q in vs))
        for k, e in sorted(g.items()): print('  id %2d alpha %2d mode %d %5s fmt %d: n %4d z %6d..%6d tex %3d cols %s box %s' % (*k, e[0], e[1], e[2], len(e[3]), [['%04x' % c for c in t] for t in list(e[4])[:1]], [round(q) for q in e[5]]))
