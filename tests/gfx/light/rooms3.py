"""rooms3.py film|draw [FLASH GLTEST]: room changes with the light on. film: walks through doors of rooms with lamps, paintings entered,
the save statue, a state loaded from another room; frames kept in ~/por-work/rm3/NAME. draw: each sequence drawn running (as the app)
and each frame drawn settled (as if the room had always been there); the most a 16 x 12 block differs = light carried over or late"""
import collections, json, os, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.expanduser('~/'); O = H + 'por-work/rm3/'; S = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path[:0] = [H + 'pd/tests/endcard', H + 'pd/tests/boss']
from drivefifo import Drive
ROOM, STEP, AFTER = 0x02111768, 2, 75
def doors():
    c = collections.defaultdict(list)
    for x in json.load(open(H + 'por-work/pass69/m.json')):
        n = int(re.search(r'lamps (\d+)', x['ab']).group(1)); k = tuple(map(int, x['n'].split('_')[:3]))
        if n >= 2 and k not in c[k[0]]: c[k[0]].append(k)
    return [k for a in sorted(c) if a < 9 for k in c[a][::max(1, len(c[a]) // 3)][:3]]
def paintings():
    """special objects 0x1A, 0x76, 0x86, 0x87 (the portraits)"""
    sys.argv[1:] = [H + 'por-work/rom.nds', '/tmp/rl.json']; g = {'__name__': 'x'}; exec(open(H + 'pd/tests/roomscan/roomlist.py').read(), g); q = []
    for r in g['rooms']:
        m = int(r['meta'], 16); p = g['a9u32'](m + 0x14)
        for i in range(60):
            b = g['ovread'](r['overlay'], p + i * 12, 12) if p else None
            if not b or len(b) < 12: break
            x, y = struct.unpack_from('<hh', b)
            if x == 0x7fff: break
            if b[5] == 2 and b[6] in (0x1A, 0x76, 0x86, 0x87): q.append((r['area'], r['sector'], r['room'], x, y, b[6]))
    return q
class Seq:
    def __init__(s, name):
        s.name = name; s.dir = O + name + '/'; shutil.rmtree(s.dir, True); os.makedirs(s.dir); s.root = '/tmp/rm3_' + name; shutil.rmtree(s.root, True)
        shutil.copytree(H + 'por-work/save35480', s.root); s.d = Drive(s.root); s.q = []; s.i = 0; s.at = None
        s.d.cmd('load 1', 'run 30', 'god 1', 'phase 1', 'wide 43')
    def one(s, keys=''):
        f = '%s%04d.frm' % (s.dir, s.i); s.i += 1; s.d.cmd('run %d %s' % (STEP, keys), 'frm ' + f); s.q.append(f)
        if s.at is None and len(s.q) > 14: os.path.exists(s.q[0]) and os.remove(s.q[0]); s.q.pop(0)
    def go(s, keys, most):
        r = s.d.u32(ROOM)
        for _ in range(most):
            s.one(keys)
            if s.d.u32(ROOM) != r: s.at = s.i - 1; break
        if s.at is None: return False
        for _ in range(AFTER): s.one()
        return True
    def end(s, ok):
        s.d.close(); shutil.rmtree(s.root, True)
        if not ok: shutil.rmtree(s.dir, True)
        else: open(s.dir + 'at', 'w').write(str(s.at))
def film(j):
    k, a = j; s = None
    try:
        if k == 'door':
            for side in 'LR':
                s = Seq('door_%d_%d_%d_%s' % (*a[:3], side)); s.d.cmd('warp %d %d %d %d %d' % (*a[:3], 44 if side == 'L' else a[3] * 256 - 44, 110), 'settle 600 40', 'cap 1 0')
                ok = s.go(side, 60); s.end(ok)
                if ok: return s.name + ' ok'
            return s.name[:-2] + ' no door on foot'
        if k == 'paint':
            s = Seq('paint_%d_%d_%d' % a[:3]); s.d.cmd('warp %d %d %d %d %d' % (*a[:3], a[3], max(20, a[4] - 20)), 'settle 600 40', 'cap 1 0')
            ok = s.go('U', 240); s.end(ok); return '%s %s (%x at %d %d)' % (s.name, 'ok' if ok else 'not entered', a[5], a[3], a[4])
        if k == 'statue':
            s = Seq('statue'); s.d.cmd('cap 1 0', 'run 20'); s.at = 0
            for q in [''] * 5 + ['U'] * 3 + [''] * 50 + ['L'] * 2 + [''] * 8 + ['A'] * 2 + [''] * 80: s.one(q)
            s.end(True); return 'statue filmed'
        s = Seq('load_%d_%d_%d' % a[:3]); s.d.cmd('warp %d %d %d 128 110' % a[:3], 'settle 600 60', 'save 5', 'warp %d %d %d 128 110' % a[4:7], 'settle 600 60', 'cap 1 0');
        for _ in range(12): s.one()
        s.at = s.i; s.d.cmd('load 5')
        for _ in range(60): s.one()
        s.end(True); return s.name + ' ok'
    except Exception as e:
        try: s.end(False)
        except Exception: pass
        return '%s %s FAILED %r' % (k, a, e)
def ppm(f):
    b = open(f, 'rb').read(); _, wh, _, d = b.split(b'\n', 3); w, h = map(int, wh.split()); return np.frombuffer(d, np.uint8).reshape(h, w, 3).astype(float)
def draw(n, fl, gl):
    d = O + n + '/'; t = d + 'o/'; shutil.rmtree(t, True); os.makedirs(t); fs = sorted(f for f in os.listdir(d) if f.endswith('.frm')); at = int(open(d + 'at').read()); e = dict(os.environ, LP_NUM_THREADS='2', ALL='1')
    subprocess.run(['nice', fl, t, str(STEP / 60)], input=''.join(d + f + '\n' for f in fs), text=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=e)
    subprocess.run(['nice', gl, 'shot', 'light', '192', t] + [d + f for f in fs], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=e); o = []; K = np.array([.299, .587, .114])
    for i, f in enumerate(fs):
        a, b = t + '%05d.ppm' % i, t + f[:-4] + '_light.ppm'
        if not os.path.exists(a) or not os.path.exists(b): continue
        p = ppm(a) @ K; w = p.shape[1] // 2; g, r = p[36:, :w], p[36:, w:]; q = (r - ppm(b)[36:] @ K)[:, :w // 16 * 16].reshape(13, 12, -1, 16).mean((1, 3)); o.append((int(f[:4]) - at, g.mean(), abs(q).max(), q.mean(), f))
    lit = [x for x in o if x[0] >= 0 and x[1] > 6]; w = max(lit, key=lambda x: x[2]) if lit else None
    json.dump(o, open(d + 'o.json', 'w')); return n, w, lit
if __name__ == '__main__':
    W = int(os.environ.get('W', '3'))
    if sys.argv[1] == 'film':
        R = {(r['area'], r['sector'], r['room']): r['w'] for r in json.load(open(H + 'por-work/scan/rooms.json'))}; D = [k + (R.get(k, 1),) for k in doors()]; P = paintings(); print('paintings', P)
        J = [('door', k) for k in D] + [('paint', p) for p in P[:10]] + [('statue', None)] + [('load', D[i] + D[-1 - i]) for i in range(0, min(12, len(D)), 3)]
        with ThreadPoolExecutor(W) as x:
            for l in x.map(film, J): print(l, flush=True)
    else:
        fl, gl = (sys.argv[2:4] + [H + 'por-work/look/flash_new', H + 'por-work/look/gltest'])[:2]
        with ThreadPoolExecutor(4) as x:
            for n, w, lit in x.map(lambda n: draw(n, fl, gl), sorted(os.listdir(O))):
                if not w: print('%-18s nothing lit' % n); continue
                late = [x[0] for x in lit if x[2] > 10]; print('%-18s most off %5.1f at frame %+4d (picture %3.0f, whole %+5.1f); over 10 in %2d of %d, last %s' % (n, w[2], w[0] * STEP, w[1], w[3], len(late), len(lit), late and late[-1] * STEP), flush=True)
