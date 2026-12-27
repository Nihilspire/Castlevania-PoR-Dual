"""the mock-ups: python3 fx.py SCENE [modes] -> s/<scene>/m_<mode>.png at 1920 x 1080 (the app's 16:9 view, 342 x 192, drawn at 6x)"""
import os, pickle, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as GF, gaussian_filter1d as G1, zoom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layers
G = layers.G; S = 6; X0 = 21; VW, VH = 342, 192; OW, OH = VW * S, VH * S
crop = lambda a: a[:, X0:X0 + VW]
near = lambda a: a.repeat(S, 0).repeat(S, 1)
over = layers.over
def blur(a, s): return np.stack([GF(a[..., c], s) for c in range(a.shape[2])], -1) if a.ndim == 3 else GF(a, s)
def save(im, f):
    im = np.nan_to_num(im[..., :3]).clip(0, 1); Image.fromarray((im * 255 + .5).astype(np.uint8)).resize((1920, 1080), Image.LANCZOS).save(f)

def xbr(a):
    """xBR level 2 (Hyllian's rules) at S x, straight colour with alpha as a fourth channel, in premultiplied space"""
    p = 3; P = np.pad(a, ((p, p), (p, p), (0, 0)), 'edge'); h, w = a.shape[:2]
    out = near(a).copy(); amt = np.zeros((h * S, w * S), np.float32)
    f = (np.arange(S) + .5) / S; fy, fx = np.meshgrid(f, f, indexing='ij')
    W = np.float32([.299, .587, .114, 1.2])
    def dd(m, n): return (np.abs(m - n) * W).sum(-1)
    eq = lambda m, n: dd(m, n) < .06
    for r in range(4):
        rot = [(0, 1, 1, 0), (1, 0, 0, -1), (0, -1, -1, 0), (-1, 0, 0, 1)][r]          # local (right, down) -> (dy, dx)
        ry, rx = [(0, 1), (1, 0), (0, -1), (-1, 0)][r]; dy, dx = [(1, 0), (0, -1), (-1, 0), (0, 1)][r]
        def n(i, j): oy, ox = i * ry + j * dy, i * rx + j * dx; return P[p + oy:p + oy + h, p + ox:p + ox + w]
        E, B, C, D, F, GG, HH, I = n(0, 0), n(0, -1), n(1, -1), n(-1, 0), n(1, 0), n(-1, 1), n(0, 1), n(1, 1)
        F4, I4, H5, I5 = n(2, 0), n(2, 1), n(0, 2), n(1, 2)
        w1 = dd(E, C) + dd(E, GG) + dd(I, H5) + dd(I, F4) + 4 * dd(HH, F); w2 = dd(HH, D) + dd(HH, I5) + dd(F, I4) + dd(F, B) + 4 * dd(E, I)
        ir = ~eq(E, F) & ~eq(E, HH)
        ir1 = ir & ((~eq(F, B) & ~eq(F, C)) | (~eq(HH, D) & ~eq(HH, GG)) | (eq(E, I) & ((~eq(F, F4) & ~eq(F, I4)) | (~eq(HH, H5) & ~eq(HH, I5)))) | eq(E, GG) | eq(E, C))
        edr = (w1 < w2) & ir1; k1, k2 = dd(F, GG), dd(HH, C)
        left = edr & (2 * k1 <= k2) & ~eq(E, GG) & ~eq(D, GG); up = edr & (k1 >= 2 * k2) & ~eq(E, C) & ~eq(B, C)
        px = np.where((dd(E, F) <= dd(E, HH))[..., None], F, HH)
        # local coordinates of each output pixel: u along right, v along down
        cx, cy = fx - .5, fy - .5; u, v = cx * rx + cy * ry + .5, cx * dx + cy * dy + .5
        sm = lambda t: np.clip(t * S / 1.4 + .5, 0, 1)
        k45 = sm((u + v - 1.5) / 1.414); k30 = sm((u * .5 + v - 1.) / 1.118); k60 = sm((u + v * .5 - 1.) / 1.118)
        K = np.zeros((h * S, w * S), np.float32); up_ = lambda m: m.repeat(S, 0).repeat(S, 1); T = lambda k: np.tile(k, (h, w)).astype(np.float32)
        K = np.maximum(K, up_(edr) * T(k45)); K = np.maximum(K, up_(left) * T(k30)); K = np.maximum(K, up_(up) * T(k60))
        m = K > amt; q = up_(px); e = up_(E); out = np.where(m[..., None], e * (1 - K[..., None]) + q * K[..., None], out); amt = np.maximum(amt, K)
    return out.astype(np.float32)

# ---- light: ambient (r g b), key light place in the view (0-1) and colour, fog colour and amount, dust colour and how many, lamp colour and reach
MOOD = {
 'haze':    dict(amb=(.70, .74, .82), key=None, fog=(.62, .65, .68), fa=.50, dust=(.70, .72, .74), nd=45, lamp=(1.0, .72, .36), reach=62, rain=0),
 'moon':    dict(amb=(.50, .56, .78), key=(.66, .22), kc=(.72, .80, 1.0), fog=(.20, .28, .55), fa=.34, dust=(.95, .85, .55), nd=90, lamp=(1.0, .62, .26), reach=58),
 'pyramid': dict(amb=(.40, .37, .42), key=None, fog=(.50, .34, .18), fa=.20, dust=(1.0, .74, .38), nd=150, lamp=(1.0, .55, .20), reach=84),
 'burnt':   dict(amb=(.58, .54, .72), key=(.50, .60), kc=(1.0, .55, .25), fog=(.62, .36, .28), fa=.30, dust=(1.0, .62, .28), nd=140, lamp=(1.0, .74, .42), reach=60),
 'school':  dict(amb=(.62, .60, .62), key=(.10, .02), kc=(1.0, .86, .58), fog=(.70, .60, .42), fa=.12, dust=(1.0, .92, .70), nd=170, lamp=(1, .8, .5), reach=60, shafts=1),
 'forest':  dict(amb=(.60, .70, .86), key=(.44, .05), kc=(.62, .80, 1.0), fog=(.42, .60, .80), fa=.55, dust=(.60, 1.0, .75), nd=80, lamp=(1, .8, .5), reach=60, shafts=1),
}
def lum(a): return a[..., :3] @ np.float32([.3, .59, .11])
def noise(seed, w, h, s):
    r = np.random.default_rng(seed); n = sum(GF(r.standard_normal((h, w)), (s / (2.2 * k), s / k), mode='wrap') * s / k / k for k in (1, 2, 4)); n -= n.min(); return n / n.max()

DEPTH = {'back': 1.0, 'persp': .8, 'L17': .75, 'L16': .6, 'L15': .35, 'L14': 0., 'lamp': 0., 'glow': 0., 'spr': -.05, 'player': -.05, 'fx': -.1}
def lights(d, name, t=0.):
    M = MOOD[name]; out = []
    seen = []
    for b in d['lamps']:
        cx, cy = (b[0] + b[2]) / 2, b[1] + (b[3] - b[1]) * .22
        for q in seen:
            if abs(q[0] - cx) < 30: q[1] = min(q[1], cy); break
        else: seen.append([cx, cy])
    for i, (x, y) in enumerate(seen): out.append((x - X0, y, np.float32(M['lamp']) * (1.75 + .16 * np.sin(t * 11 + i * 2.1) + .1 * np.sin(t * 23 + i)), M['reach']))
    if 'fx' in d['L']:
        a = d['L']['fx'][..., 3]; c = np.argwhere(a > .1).mean(0); out.append((c[1] - X0, c[0], np.float32([1.0, .60, .24]) * 1.0, 84))
    return out

def light_layer(a, g, d, name, LS, scale):
    """a: a layer at 1x (view crop) already at `scale`; the light that falls on it"""
    M = MOOD[name]; h, w = a.shape[:2]; amb = np.float32(M['amb']); z = DEPTH[g]
    if g in ('glow', 'fx'): return a * np.float32([1.15, 1.1, 1.0, 1])
    base = a if scale == 1 else a[scale // 2::scale, scale // 2::scale]
    hh = GF(lum(base), .7) * .9 + GF(base[..., 3], 1.2) * .9                       # a height guessed from the art: brighter is nearer, the outline rounds off
    ny, nx = np.gradient(hh); nx, ny = -nx * 3.2, -ny * 3.2
    if scale > 1: nx, ny = near(nx), near(ny)
    Y, X = np.meshgrid((np.arange(h) + .5) / scale, (np.arange(w) + .5) / scale, indexing='ij')
    L = np.broadcast_to(amb * (1 + .12 * z), (h, w, 3)).copy().astype(np.float32)
    if g == 'back': L = np.broadcast_to(np.float32([.92, .92, .97]) if name != 'haze' else np.float32([.80, .82, .87]), (h, w, 3)).copy().astype(np.float32)
    for x, y, c, R in LS:
        dx, dy = x - X, y - Y; dz = 14 + 46 * max(z, 0); r = np.sqrt(dx * dx + dy * dy + dz * dz)
        f = np.exp(-(r / R) ** 2 * .9) * np.clip(.62 + (nx * dx + ny * dy) / r * .9 + .38 * dz / r, .15, 1.8); L += f[..., None] * c * (1 - .45 * max(z, 0))
    if M.get('key') and g != 'back':
        kx, ky = M['key'][0] * VW, M['key'][1] * VH; dx, dy = kx - X, ky - Y; r = np.sqrt(dx * dx + dy * dy) + 1
        rim = np.clip((nx * dx + ny * dy) / r, 0, 1.2); L += (rim * np.exp(-r / 170) * 1.25)[..., None] * np.float32(M['kc'])
    if g in ('spr', 'player'): L += .16
    c = a[..., :3] * L; c = np.where(c > .8, .8 + (1 - np.exp(-(c - .8) * 2.2)) * .28, c)
    return np.concatenate([c, a[..., 3:]], -1).astype(np.float32)

def fog_at(name, h, w, z, t=0., seed=3):
    M = MOOD[name]; Y = np.linspace(0, 1, h)[:, None]; n = zoom(noise(seed + int(z * 10), 96, 54, 9), (h / 54, w / 96), order=1)
    n = np.roll(n, int(t * 14 * w / VW), 1); return (M['fa'] * z * (.35 + .9 * n) * (.45 + .75 * Y))[..., None].astype(np.float32)

def finish(im, name, LS, bright, t=0., glow=1., dust=True, hudk=True):
    """bloom, shafts, dust, colour and vignette over a finished h x w x 3 picture"""
    M = MOOD[name]; h, w = im.shape[:2]; k = w / VW
    q = im[::4, ::4]; b = np.clip(q - .70, 0, 1) * 2.0
    b = b * (.35 + .65 * bright[::4, ::4, None])
    B = blur(b, 2.2 * k / 4) * .55 + blur(b, 9 * k / 4) * .75
    Y, X = np.meshgrid(np.arange(0, h, 4) / k, np.arange(0, w, 4) / k, indexing='ij')
    for x, y, c, R in LS: B += (np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (R * .42) ** 2) * .13)[..., None] * c
    if M.get('key'):
        kx, ky = M['key'][0] * w / 4, M['key'][1] * h / 4
        if M.get('shafts'):
            a = np.arctan2(Y * 1. + 30, X - M['key'][0] * VW + 60); s = (.5 + .5 * np.sin(a * 23 + .4 + t * .2)) * (.5 + .5 * np.sin(a * 9 + 1)); B += (s * np.exp(-Y / 150) * .17)[..., None] * np.float32(M['kc'])
        else:
            src = np.clip(lum(q) - .62, 0, 1) * bright[::4, ::4] * 2.2; acc = np.zeros_like(src); iy, ix = np.meshgrid(np.arange(src.shape[0]), np.arange(src.shape[1]), indexing='ij')
            for i in range(40):
                f = 1 - i / 40 * .62; acc += src[np.clip(ky + (iy - ky) * f, 0, src.shape[0] - 1).astype(int), np.clip(kx + (ix - kx) * f, 0, src.shape[1] - 1).astype(int)] * .955 ** i
            B += (GF(acc / 40, 1.2) * 1.5)[..., None] * np.float32(M['kc'])
    B = np.stack([zoom(B[..., c], 4, order=1)[:h, :w] for c in range(3)], -1) * glow
    im = 1 - (1 - im.clip(0, 1)) * (1 - B.clip(0, .95))
    if dust:
        r = np.random.default_rng(11); D = np.zeros((h, w), np.float32)
        for i in range(M['nd']):
            x, y, s, v = r.random(4); x = (x + t * (.02 + .03 * v) + .01 * np.sin(t * 1.3 + i)) % 1; y = (y - t * .03 * (.3 + v)) % 1; R = (.35 + s * s * 1.1) * k; a = .25 + .6 * v
            cx, cy = x * w, y * h; x0, x1, y0, y1 = int(cx - 3 * R), int(cx + 3 * R) + 1, int(cy - 3 * R), int(cy + 3 * R) + 1
            if x0 < 0 or y0 < 0 or x1 >= w or y1 >= h: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; D[y0:y1, x0:x1] += a * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / R ** 2)
        near_l = np.full((h // 4 + 1, w // 4 + 1), .35, np.float32); yy, xx = np.mgrid[0:h // 4 + 1, 0:w // 4 + 1] * 4 / k
        for x, y, c, R in LS: near_l += np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (R * 1.2) ** 2) * .9
        im = im + (D * zoom(near_l, 4, order=1)[:h, :w])[..., None] * np.float32(M['dust']) * .8
    yy, xx = np.meshgrid(np.linspace(-1, 1, h), np.linspace(-1, 1, w), indexing='ij'); v = 1 - .30 * np.clip(xx ** 2 * .7 + yy ** 2 * .6 - .25, 0, 1)
    im = im.clip(0, 1); im = im * v[..., None]; g = lum(im)[..., None]; im = g + (im - g) * 1.10; return (im * 1.04 - .012).clip(0, 1)

def hud_over(im, d):
    return hud_put(im, near(d['hud'][:, :VW]))
def hud_put(im, H): im = im.copy(); im[:34 * S] = H[..., :3] + im[:34 * S] * (1 - H[..., 3:]); return im

def sprites(d, a1, g, mode):
    return near(crop(a1)) if mode == 'near' else xbr(crop(a1))

def persp_hi(d, shift=0):
    if not d['persp']: return None
    tr = [(t[0] - np.float32([X0, 0]),) + tuple(t[1:]) for t in d['persp']]
    return layers.raster(tr, S, VW, VH)

def compose(d, L6):
    im = np.zeros((OH, OW, 4), np.float32)
    for g in d['names']: im = over(im, L6[g])
    return im[..., :3]

def flat_modes(name, modes):
    d = pickle.load(open(G + name + '/L.pkl', 'rb')); out = {}
    n6 = {g: near(crop(d['L'][g])) for g in d['names']}
    if 'now' in modes: save(hud_over(compose(d, n6), d), G + name + '/m_now.png')
    hi = persp_hi(d); A = dict(n6)
    if hi is not None: A['persp'] = hi
    if 'sharp' in modes and hi is not None: save(hud_over(compose(d, A), d), G + name + '/m_sharp.png')
    if 'smooth' in modes:
        B = {g: (A[g] if g == 'persp' else xbr(crop(d['L'][g]))) for g in d['names']}; H = d['hud'][:, :VW]
        im = compose(d, B); im = hud_put(im, xbr(H)); save(im,G + name + '/m_smooth.png')
    if 'light' in modes:
        LS = lights(d, name); im = np.zeros((OH, OW, 3), np.float32); br = np.zeros((OH, OW), np.float32)
        for i, g in enumerate(d['names']):
            a = light_layer(A[g], g, d, name, LS, S); z = DEPTH[g]
            if g == 'back': a = np.concatenate([blur(a[..., :3], 5), a[..., 3:]], -1)
            elif g in ('L16', 'L17') and z > .5: a = blur(a, 1.6)
            if i and g not in ('glow', 'fx'):                                                    # a soft shadow on whatever is behind
                gap = {'L14': 5, 'L15': 7, 'spr': 2.2, 'player': 2.2, 'lamp': 2.2}.get(g, 6); sh = GF(np.roll(a[..., 3], (int(gap * .55 * S), int(gap * .5 * S)), (0, 1)), gap * S * .5)
                im = im * (1 - .50 * sh[..., None])
            if g in ('L14', 'spr') and not any(x.startswith('_f') for x in ()): pass
            im = over(im, a) if False else a[..., :3] + im * (1 - a[..., 3:])
            br = np.maximum(br * (1 - a[..., 3]), a[..., 3] * (1. if g in ('back', 'glow', 'fx', 'lamp') or z > .55 else .25))
            nxt = [x for x in d['names'][i + 1:] if x not in ('glow',)]
            if nxt and DEPTH[nxt[0]] < z - .01:
                f = fog_at(name, OH, OW, z); im = im * (1 - f) + np.float32(MOOD[name]['fog']) * f * (.75 if name == 'pyramid' else 1.)
        save(hud_over(finish(im, name, LS, br), d), G + name + '/m_light.png')

# ---- the 3D view: every layer a slab at its own depth, under a camera that can turn
F = 430.
def cam(yaw, pitch, zoomk, piv):
    a, b = np.radians(yaw), np.radians(pitch); Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    R = Rx @ Ry; c = np.array([192., 96., 0.]); piv = np.array(piv, float)
    def f(p):
        q = (p - piv) @ R.T + piv; q = q - c; w = F / zoomk + q[..., 2]; return np.stack([q[..., 0] / w * F + VW / 2, q[..., 1] / w * F + VH / 2], -1), w
    return f
PADX = 128
def slab(im, a, z, proj, k, shade=1.):
    """a layer (384 wide + PADX a side) as a sheet at depth z, placed so that it looks the same from straight on"""
    h, w = a.shape[:2]; s = (F + z) / F
    uv = np.float64([[0, 0], [w, 0], [w, h], [0, h]]); P = np.stack([192 + (uv[:, 0] - PADX - 192) * s, 96 + (uv[:, 1] - 96) * s, np.full(4, z)], 1); q, ww = proj(P); q = q * k
    A = []; b = []
    for (x, y), (u, v) in zip(q, uv): A += [[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -y * u, -y * v]]; b += [x, y]
    Hm = np.append(np.linalg.solve(np.array(A), np.array(b)), 1).reshape(3, 3); Hi = np.linalg.inv(Hm)
    oh, ow = im.shape[:2]; X, Y = slab.g if getattr(slab, 'g', None) is not None and slab.g[0].shape == (oh, ow) else np.meshgrid(np.arange(ow) + .5, np.arange(oh) + .5); slab.g = (X, Y)
    D = Hi[2, 0] * X + Hi[2, 1] * Y + Hi[2, 2]; u = ((Hi[0, 0] * X + Hi[0, 1] * Y + Hi[0, 2]) / D); v = ((Hi[1, 0] * X + Hi[1, 1] * Y + Hi[1, 2]) / D)
    ui, vi = np.floor(u).astype(int), np.floor(v).astype(int); m = (ui >= 0) & (ui < w) & (vi >= 0) & (vi < h)
    c = a[vi.clip(0, h - 1), ui.clip(0, w - 1)] * m[..., None]; return c[..., :3] * shade + im * (1 - c[..., 3:]), c[..., 3]

ZL = {'spr': -5, 'player': -13, 'lamp': -1, 'glow': -2, 'fx': -8}
def thickness(al, most):
    """how deep each pixel's thing is: as deep as it is wide (the largest disc inside it that covers the pixel); ground and walls that run off the picture go all the way"""
    from scipy.ndimage import distance_transform_edt as edt
    p = 40; A = np.pad(al > .3, p, 'edge'); e = edt(A); T = np.zeros(A.shape, np.float32)
    for rr in list(range(1, 12)) + list(range(12, most // 2 + 2, 3)): T[edt(~(e >= rr)) < rr] = 2 * rr          # opening by a disc of radius rr
    return np.minimum(T, most)[p:-p, p:-p]
def view3d(name, yaw, pitch, k=6, t=0., zoomk=1.10, d=None, lit=True):
    d = d or pickle.load(open(G + name + '/L.pkl', 'rb')); names = d['names']; LS = lights(d, name, t)
    LL = [g for g in names if g[0] == 'L']; LL.sort(reverse=True); z = {}; step = 58; deep = 0
    for i, g in enumerate(sorted(LL)): z[g] = i * step
    deep = len(LL) * step
    # front to back: each room layer is solid as far back as the next one
    thick = {g: step for g in LL}; thick[sorted(LL)[-1]] = 10 if 'back' not in names and not d['persp'] else step
    X = {}
    for g in names:
        if g == 'persp': continue
        a = d['L'][g]
        if lit:
            LS1 = [(x + X0, y, c, R) for x, y, c, R in LS]; MOOD[name], keep = dict(MOOD[name]), MOOD[name]
            if keep.get('key'): MOOD[name]['key'] = (keep['key'][0] + X0 / VW, keep['key'][1])
            a = light_layer(a, g, d, name, LS1, 1); MOOD[name] = keep
        X[g] = np.pad(a, ((0, 0), (PADX, PADX), (0, 0)), 'reflect' if g[0] == 'L' or g == 'back' else 'constant')
    proj = cam(yaw, pitch, zoomk, (192, 118, 26)); im = np.zeros((VH * k, VW * k, 3), np.float32); br = np.zeros(im.shape[:2], np.float32); M = MOOD[name]
    if 'back' in X:                                                                     # the sky: far away, turned only a little
        b = X['back'][:, PADX + X0 - int(yaw * 2.0) - 6:][:, :VW + 12, :3]; b = np.pad(b, ((14, 14), (0, 0), (0, 0)), 'edge'); o = 8 + int(pitch * .8); b = b[o:o + VH + 12]
        im = np.stack([zoom(b[..., c], (VH * k / b.shape[0], VW * k / b.shape[1]), order=1) for c in range(3)], -1).astype(np.float32); br[:] = 1
    def fog(zz):
        nonlocal im
        if lit: f = fog_at(name, im.shape[0], im.shape[1], zz, t); im = im * (1 - f) + np.float32(M['fog']) * f
    if 'back' in X: fog(.9)
    if d['persp']:
        w0 = min(t_[1].min() for t_ in d['persp']); T = []; amb = np.float32(M['amb']) * 1.04 if lit else 1.
        w0 = np.percentile(np.concatenate([t_[1] for t_ in d['persp']]), 1); squash = 1. if name == 'school' else .55
        for xy, w, zz, st, tx, col, al in d['persp']:
            Zv = deep + F * squash * (w / w0 - 1); s = (F + Zv) / F; P = np.stack([192 + (xy[:, 0] - 192) * s, 96 + (xy[:, 1] - 96) * s, Zv], 1); q, ww = proj(P)
            if (ww < 20).any(): continue
            T.append((q, ww, ww, st, tx, col * amb * 1.06, al))
        a = layers.raster(T, k, VW, VH)
        if lit:
            yy, xx = np.meshgrid((np.arange(VH * k)) / k, np.arange(VW * k) / k, indexing='ij'); add = np.ones(a.shape[:2] + (3,), np.float32)
            for x, y, c, R in LS: add += (np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (R * .9) ** 2) * .55)[..., None] * c
            a[..., :3] *= add
        im = a[..., :3] + im * (1 - a[..., 3:]); br *= 1 - a[..., 3]; fog(.5)
    todo = []
    for g in X:
        if g == 'back': continue
        if g in LL:
            side = X[g].copy(); al = side[..., 3:]; m = np.maximum(blur(side, (2.5)), 1e-4); side[..., :3] = m[..., :3] / np.maximum(m[..., 3:], .05) * al
            n = thick[g]
            th = thickness(al[..., 0], n)
            for i in range(n, 0, -1): todo.append((z[g] + i, g, side * (th >= i)[..., None], .30 + .42 * (1 - i / n), 0))
            todo.append((z[g], g, X[g], 1., 1))
        else:
            zz = ZL[g]
            for i in range(4 if g in ('spr', 'player', 'lamp') else 0, 0, -1): todo.append((zz + i, g, X[g], .55, 0))
            todo.append((zz, g, X[g], 1., 1))
    todo.sort(key=lambda e: -e[0]); last = None; todo = [e for e in todo if e[4] or e[2][..., 3].any()]
    for zz, g, a, sh, face in todo:
        if face and g in LL and zz and lit and last != g: last = g
        # soft shadow of the front layer on the one behind: a blurred, darker copy just in front of it
        im, al = slab(im, a, zz, proj, k, sh); br = br * (1 - al) + al * (1. if g in ('glow', 'fx', 'lamp') or (g in LL and z[g] >= 100) else .25)
        if face and g in LL and zz > 0: fog(min(.75, .28 * zz / step + .12))
    if lit:
        LP = []
        for x, y, c, R in LS: q, _ = proj(np.array([[x + X0, y, 0.]])); LP.append((q[0][0], q[0][1], c, R))
        im = finish(im, name, LP, br, t)
    return im, d
if __name__ == '__main__':
    n = sys.argv[1]; modes = sys.argv[2].split(',') if len(sys.argv) > 2 else ['now', 'sharp', 'smooth', 'light', '3d']
    flat_modes(n, modes)
    if '3d' in modes: im, d = view3d(n, *{'haze': (-13, 7), 'school': (-14, 6), 'moon': (13, 7), 'pyramid': (-14, 7), 'burnt': (13, 6), 'forest': (-13, 7)}[n]); save(hud_over(im, d), G + n + '/m_3d.png')
