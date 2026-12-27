"""a take: the driver played live, every second frame drawn with and without HD-2D LIGHT by flash.c and measured, then dropped.
The frames wait in /dev/shm (about 60 MB a take): on disk a run of the fights wrote over 40 GB and grew WSL's disk file on C:"""
import os, re, shutil, subprocess, sys
sys.path[:0] = [os.path.expanduser('~/pd/tests/endcard'), os.path.expanduser('~/pd/tests/boss')]
from drivefifo import Drive
H = os.path.expanduser('~/'); O = os.environ.get('TAKES', H + 'por-work/takes/')
KEY = 'n r up ux uy dn white wash pop qx qy la lz lamps nfx fx'.split()
LIM = (('up', 60, 1), ('white', 2, 1), ('wash', 12, 1), ('pop', 20, 1), ('dn', -60, -1))
class Take:
    def __init__(s, name, root=H + 'por-work/save35480', step=2, exe=H + 'por-work/look/flash'):
        s.name, s.step, s.dir, s.buf, s.rows, s.tag, s.i = name, step, O + name + '/', [], [], '', 0
        shutil.rmtree(s.dir, True); s.fr = '/dev/shm/take_%s/' % name; shutil.rmtree(s.fr, True); os.makedirs(s.dir); os.makedirs(s.fr); shutil.copytree(root, s.dir + 'root'); s.d = Drive(s.dir + 'root')
        s.p = subprocess.Popen(['nice', exe, s.dir, str(step / 60)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1, env=dict(os.environ, LP_NUM_THREADS='2'))
    def cmd(s, *a): return s.d.cmd(*a)
    def run(s, n, keys=''):
        for _ in range(n // s.step):
            f = f'{s.fr}{s.i:05d}'; s.i += 1; s.d.cmd(f'run {s.step} {keys}', 'frm ' + f); s.buf.append((f, s.tag))
            if len(s.buf) >= 40: s.flush()
    def flush(s):
        for f, _ in s.buf: s.p.stdin.write(f + '\n')
        s.p.stdin.write('sync\n'); s.p.stdin.flush(); k = 0
        while True:
            l = s.p.stdout.readline()
            if not l: raise RuntimeError('meter ended')
            if l.strip() == 'sync': break
            v = l.split();
            if len(v) == len(KEY): s.rows.append(dict(zip(KEY, map(float, v)), tag=s.buf[k][1]))
            k += 1
        for f, _ in s.buf: os.path.exists(f) and os.remove(f)
        s.buf = []; keep = {int(r['n']) for q in s.worst().values() for r in q}
        for f in os.listdir(s.dir):
            if f.endswith('.ppm') and int(f[:-4]) not in keep: os.remove(s.dir + f)
    def worst(s, n=3):
        """the worst frames of each kind, 20 frames apart"""
        o = {}
        for k, lim, sg in LIM:
            q = []
            for r in sorted((r for r in s.rows if r['r'] == 2 and r[k] * sg > lim * sg), key=lambda r: -r[k] * sg):
                if len(q) < n and all(abs(r['n'] - w['n']) > 20 for w in q): q.append(r)
            o[k] = q
        return o
    def close(s):
        try: s.flush(); s.p.stdin.close(); s.p.wait(20)
        finally:
            s.d.close(); shutil.rmtree(s.dir + 'root', True); shutil.rmtree(s.fr, True)
        R = [r for r in s.rows if r['r'] == 2]; w = s.worst()
        return '%-14s %4d of %4d frames; ' % (s.name, len(R), len(s.rows)) + ('  '.join('%s %d frames, worst %s' % (k, sum(r[k] * sg > l * sg for r in R), ' '.join('%.0f@%d(%s)' % (r[k], r['n'], r['tag']) for r in w[k])) for k, l, sg in LIM if w[k]) or 'nothing over a limit') + ('  | most up %.0f pop %.0f fx %.1f' % (max(r['up'] for r in R), max(r['pop'] for r in R), max(r['fx'] for r in R)) if R else '')
def sheet(items, out, w=342):
    """items: (take, frame, label): the game | the light"""
    from PIL import Image, ImageDraw
    items = [i for i in items if os.path.exists(f'{O}{i[0]}/{i[1]:05d}.ppm')]; C = 2; R = -(-len(items) // C)
    if not items: return
    o = Image.new('RGB', (C * (2 * w + 6), R * 206), (40, 40, 40)); d = ImageDraw.Draw(o)
    for k, (t, n, l) in enumerate(items):
        x, y = k % C * (2 * w + 6), k // C * 206; d.text((x + 3, y), f'{t} {n} {l}', fill=(255, 255, 120)); o.paste(Image.open(f'{O}{t}/{n:05d}.ppm'), (x, y + 13))
    o.save(out)
S = os.path.expanduser('~/por-work/takes/')
