"""the rooms over a limit: what does it, the light, the grid or both; sheet r25_0.png.."""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
D = os.path.expanduser('~/por-work/pass69/'); S = os.path.expanduser('~/por-work/takes/')
def bad(t): return [k for k, f in (('up', t['up'] > 60), ('wash', t['wash'] > 12), ('dn', t['dn'] < -60), ('white', t['white'] > 2)) if f]
def rooms(M):
    R = {}
    for x in M:
        k = tuple(map(int, x['n'].split('_')[:3])); b = bad(x['tot']) + bad(x['fx']); s = max(x['tot']['up'] / 60, x['tot']['wash'] / 12, x['fx']['wash'] / 12, x['tot']['white'] / 2)
        if b and (k not in R or s > R[k][0]): R[k] = (s, x)
    return R
if __name__ == '__main__':
    M = json.load(open(D + 'm.json')); R = rooms(M); it = []
    print(len(R), 'rooms'); print('frame      over        | light: up wash white | grid alone: up | both: up wash white | at, game colour there -> light -> both')
    for k in sorted(R):
        x = R[k][1]; z = np.load(D + 'px/%s.npz' % x['n']); by, bx = x['tot']['upat']; ol = x['ol']; y0, x0 = 34 + (by + 3) * 12, ol + bx * 16
        c = lambda v: z[v][y0:y0 + 12, x0:x0 + 16].reshape(-1, 3).mean(0).round().astype(int).tolist()
        print('%-10s %-12s| %3.0f %3.0f %4.1f | %3.0f | %3.0f %3.0f %4.1f | %d,%d %s -> %s -> %s' % (x['n'], ','.join(sorted(set(bad(x['tot']) + bad(x['fx'])))), x['fx']['up'], x['fx']['wash'], x['fx']['white'], x['lcd']['up'], x['tot']['up'], x['tot']['wash'], x['tot']['white'], x0, y0, c('plain'), c('light'), c('llcd')))
        it.append((x['n'], x0, y0))
    for s in range(0, len(it), 13):
        q = it[s:s + 13]; o = Image.new('RGB', (3 * 344, len(q) * 206), (40, 40, 40)); d = ImageDraw.Draw(o)
        for i, (n, a, b) in enumerate(q):
            z = np.load(D + 'px/%s.npz' % n); d.text((3, i * 206), n + ' game | light | light + LCD', fill=(255, 255, 120))
            for j, v in enumerate(('plain', 'light', 'llcd')): p = Image.fromarray(z[v]); (ImageDraw.Draw(p).rectangle((a, b, a + 16, b + 12), outline=(0, 255, 0)) if j == 0 else 0); o.paste(p, (j * 344, i * 206 + 13))
        o.save(S + 'r25_%d.png' % (s // 13))
