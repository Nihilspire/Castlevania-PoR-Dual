"""a scene as separate layers at 1x (384 x 192, the game's 256 + 64 a side), drawn from its own geometry; checked against the game's picture.
Out: s/<name>/L.npz: names, rgba (premultiplied float32) back to front; persp triangles; lights; hud"""
import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scn
G = os.path.expanduser('~/por-work/gfx/s/'); E = 64; W, H = 256 + 2 * E, 192

def raster(tris, S=1, w=W, h=H, zbuf=True, filt=False):
    """tris: (xy screen px 3x2, w 3, z 3, st 3x2 texels, texture, colour, alpha), drawn in order with a depth test"""
    out = np.zeros((h * S, w * S, 4), np.float32); zb = np.full((h * S, w * S), 1e9, np.float32)
    for xy, ww, zz, st, T, col, al in tris:
        p = xy * S; x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, w * S), min(y1, h * S)
        if x0 >= x1 or y0 >= y1: continue
        a, b, c = p; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        l1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; l2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; l0 = 1 - l1 - l2
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any(): continue
        iw = l0 / ww[0] + l1 / ww[1] + l2 / ww[2]; q = [l0 / ww[0] / iw, l1 / ww[1] / iw, l2 / ww[2] / iw]
        z = q[0] * zz[0] + q[1] * zz[1] + q[2] * zz[2]
        s = q[0] * st[0][0] + q[1] * st[1][0] + q[2] * st[2][0]; t = q[0] * st[0][1] + q[1] * st[1][1] + q[2] * st[2][1]
        if T is None: C = np.broadcast_to(np.float32([1, 1, 1, 1]), s.shape + (4,))
        else:
            th, tw = T.shape[:2]
            if filt:
                fs, ft = s - .5, t - .5; i, j = np.floor(fs).astype(int), np.floor(ft).astype(int); u, v = (fs - i)[..., None], (ft - j)[..., None]
                g = lambda a, b: T[b % th, a % tw]
                C = (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
            else: C = T[np.floor(t + 1e-4).astype(int) % th, np.floor(s + 1e-4).astype(int) % tw]
        A = C[..., 3:] * al; Z = zb[y0:y1, x0:x1]; m &= (A[..., 0] > (.45 if filt and al == 1 else 0)) & ((z <= Z + .5) if zbuf else True)
        if filt and al == 1: A = np.ones_like(A)
        col = col if np.ndim(col) == 1 else sum(q[i][..., None] * col[i] for i in range(3)); O = out[y0:y1, x0:x1]; rgb = np.concatenate([C[..., :3] * col * A, A], -1)
        O[m] = (rgb + O * (1 - A))[m]
        if al >= 1: Z[m] = z[m]
    return out

def scene(name, k=0):
    P, HD = scn.load(G + '%s/%d.scn' % (name, k)); cache = {}
    def T(tp, pb):
        if (tp >> 26 & 7) == 0: return None
        if (tp, pb) not in cache:
            t = scn.tex(HD['vt'], HD['vp'], tp, pb).astype(np.float32) / 255
            if tp >> 18 & 1: t = np.concatenate([t, t[:, ::-1]], 1)
            if tp >> 19 & 1: t = np.concatenate([t, t[::-1]], 0)
            cache[(tp, pb)] = t
        return cache[(tp, pb)]
    groups, persp, lamps, glows = {}, [], [], []
    for at, tp, pb, bn, vs in P:
        w = np.array([v[0][3] for v in vs], float); pid = at >> 24 & 63; al = (at >> 16 & 31) or 31
        if (w <= 0).any(): continue
        x = np.array([v[0][0] for v in vs]) / w * 128 + 128 + E; y = 96 - np.array([v[0][1] for v in vs]) / w * 96; z = np.array([v[0][2] for v in vs], float)
        xy = np.stack([x, y], 1); st = np.array([v[2] for v in vs]) / 16.; c = vs[0][1]
        col = np.float32([(c & 31) / 31, (c >> 5 & 31) / 31, (c >> 10 & 31) / 31])
        flat = w[0] == 4096
        if flat and z[0] < -3000: continue                       # the portrait and other HUD pieces: from the game's picture
        g = 'persp' if not flat else 'back' if z[0] > 4000 else 'L%d' % pid if 14 <= pid <= 17 else 'glow' if pid == 31 and al <= 4 else 'lamp' if pid == 13 else 'player' if pid == 5 else 'fx' if al < 31 else 'spr'
        if g == 'lamp' and al < 31: g = 'glow'
        box = (x.min(), y.min(), x.max(), y.max())
        if g == 'glow': glows.append(box)
        if g == 'lamp': lamps.append(box)
        for i in range(1, len(vs) - 1):
            j = [0, i, i + 1]; col = np.float32([[q[1] & 31, q[1] >> 5 & 31, q[1] >> 10 & 31] for q in (vs[0], vs[i], vs[i + 1])]).mean(0) / 31 if g != 'fx' else np.float32([[q[1] & 31, q[1] >> 5 & 31, q[1] >> 10 & 31] for q in (vs[0], vs[i], vs[i + 1])]) / 31; e = (xy[j], w[j], z[j], st[j], T(tp, pb), col, al / 31.)
            (persp if g == 'persp' else groups.setdefault(g, [])).append(e)
    L = {}
    order = lambda g: -np.mean([t[2].mean() for t in groups[g]])
    for g in groups: L[g] = raster(sorted(groups[g], key=lambda t: -t[2].mean()) if g in ('fx', 'glow') else groups[g])
    for g, a in L.items():                                         # a picture that stops inside the wide view: mirrored there, as WIDE does
        if g == 'back' or g[0] == 'L':
            cs = np.where(a[..., 3].max(0) > 0)[0]; l, r = cs[0], cs[-1] + 1
            if g == 'back': l, r = E, E + 256
            if l > 0 and l < 2 * E: a[:, :l] = a[:, l:2 * l][:, ::-1]
            if r < W and W - r < E + 1: a[:, r:] = a[:, 2 * r - W:r][:, ::-1]
    z = {g: np.mean([t[2].mean() for t in groups[g]]) for g in groups}
    return L, z, persp, lamps, glows, HD

def over(d, s): return s + d * (1 - s[..., 3:])
def flat_order(L, z, persp):
    names = [g for g in L if g not in ('glow', 'fx')]; zz = dict(z)
    if persp: names.append('persp'); zz['persp'] = 3000 if 'back' in L else 1900
    names.sort(key=lambda g: -zz[g])
    for g in ('glow', 'fx'):
        if g in L: names.append(g)
    return names

if __name__ == '__main__':
    for name in sys.argv[1:]:
        best = None
        for k in range(1):
            L, z, persp, lamps, glows, HD = scene(name, k)
            if persp: L['persp'] = raster(persp)
            names = flat_order({g: L[g] for g in L if g != 'persp'}, z, persp)
            if 'glow' in names: names.remove('glow'); names.insert(names.index('lamp') if 'lamp' in names else len(names), 'glow')
            if 'player' in names and 'spr' in names: names.remove('player'); names.append('player')
            im = np.zeros((H, W, 4), np.float32)
            for g in names: im = over(im, L[g])
            ref = np.asarray(Image.open(G + '%s/%d.ppm' % (name, k))).astype(np.float32) / 255
            d = np.abs(im[..., :3] - ref).max(2); body = d[34:]
            hud = (d[:34] > 24 / 255.).copy(); hud[:, 200:] = False
            from scipy.ndimage import binary_closing
            hud = binary_closing(np.pad(hud, 4), np.ones((3, 3)))[4:-4, 4:-4]
            hudim = np.zeros((34, W, 4), np.float32); hudim[..., :3] = ref[:34] * hud[..., None]; hudim[..., 3] = hud
            print('%-8s %s  below the HUD: %.2f%% of pixels off by over 24; lamps %d glows %d' % (name, ' '.join('%s@%d' % (g, z.get(g, 0)) for g in names), 100 * (body > 24 / 255.).mean(), len(lamps), len(glows)))
            Image.fromarray((np.concatenate([im[..., :3], ref, np.repeat(d[..., None], 3, 2)], 1).clip(0, 1) * 255).astype(np.uint8)).save(G + name + '/check.png')
            import pickle
            pickle.dump(dict(names=names, L=L, z=z, persp=persp, lamps=lamps, glows=glows, hud=hudim, ref=ref), open(G + name + '/L.pkl', 'wb'))
