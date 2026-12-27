"""setups4.py film CFG | all | measure: 48 rooms, the same warp in each setup, the light measured in each and against the USA game at 16:9"""
import glob, json, os, re, shutil, subprocess, sys, numpy as np
H = os.path.expanduser('~/'); D = H + 'por-work/pass69/'; O = H + 'por-work/set4/'; S = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path[:0] = [H + 'pd/tests/endcard', D, S]
C = {'usa': ('save35480', 43, 0), 'usa32': ('save35480', 16, 0), 'usa43': ('save35480', 0, 0), 'eu': ('eu/root', 43, 1), 'ric': ('scan/rootric', 43, 0), 'sis': ('scan/rootsis', 43, 0), 'axe': ('scan/rootaxe', 43, 0)}
def rooms():
    n = sorted({tuple(map(int, x['n'].split('_')[:3])) for x in json.load(open(D + 'm_before25.json'))}); n = [k for k in n if k[0] < 10]
    from r25 import bad; w = [tuple(map(int, x['n'].split('_')[:3])) for x in json.load(open(D + 'm_before25.json')) if bad(x['tot']) or bad(x['fx'])]
    return sorted(set(n[::len(n) // 30][:30]) | set(sorted(set(w))[:18]))
def film(c):
    from drivefifo import Drive
    root, wide, eu = C[c]; t = '/tmp/set4_' + c; shutil.rmtree(t, True); shutil.copytree(H + 'por-work/' + root, t); os.makedirs(O, exist_ok=True)
    if eu: os.environ['POR_ROM'] = H + 'por-work/eu/eu.nds'
    d = Drive(t); d.cmd('load 1', 'run 30', 'god 1', 'phase 1', 'wide %d' % wide)
    for k in rooms():
        d.cmd('warp %d %d %d 128 110' % k, 'settle 600 40', 'cap 1 0', 'run 3', 'frm %s%s_%d_%d_%d.frm' % (O, c, *k), 'cap 0 0')
    d.close(); shutil.rmtree(t, True)
def measure():
    from measure import run; from r25 import bad
    fs = sorted(glob.glob(O + '*.frm')); print(len(fs), 'frames'); s = open(D + 'lcd.c').read()
    for v, k in (('crt', 'LOOK_CRT'), ('crtflat', 'LOOK_CRTFLAT')):
        open(D + v + '.c', 'w').write(s.replace('LOOK_LCD', k)); subprocess.run('gcc -O2 -w -Inative -Inative/gfx native/gfx/por_gl.c native/gfx/look.c %s%s.c -o %sbin/%s -lEGL -lGLESv2 -lm' % (D, v, D, v), shell=True, cwd=H + 'pd', check=True)
    R = {x['n']: x for x in run('s4', D + 'bin/base', fs, True)}; U = {n[4:]: x for n, x in R.items() if n.startswith('usa_')}
    for c in C:
        q = {n[len(c) + 1:]: x for n, x in R.items() if n.startswith(c + '_')}
        if not q: continue
        ab = lambda x: re.match(r'area (\S+)', x['ab']).group(1) if 'area' in x['ab'] else '?'
        rt = np.array([(x['fx']['lz'] / max(8, x['fx']['la'])) / (U[k]['fx']['lz'] / max(8, U[k]['fx']['la'])) for k, x in q.items() if k in U])
        off = [(k, round(float(r), 2)) for k, r in zip([k for k in q if k in U], rt) if abs(r - 1) > .08]
        print('%-6s %2d rooms, not drawn %d, wrong mood %d | most up %.0f, with LCD %.0f; blacks %.0f; down %.0f; white %.1f | over a limit: %s | light against usa: mean %.3f, off by over 8%%: %s' % (
            c, len(q), sum(x['r'] != 2 for x in q.values()), sum(ab(x).replace('/', '_') != k for k, x in q.items()), *(max(x[a][b] for x in q.values()) for a, b in (('fx', 'up'), ('tot', 'up'), ('tot', 'wash'))),
            min(x['tot']['dn'] for x in q.values()), max(x['tot']['white'] for x in q.values()), [(k, bad(x['fx']), bad(x['tot'])) for k, x in q.items() if bad(x['fx']) or bad(x['tot'])], rt.mean(), off))
    for v in ('crt', 'crtflat'):
        Q = run('s4' + v, D + 'bin/' + v, [f for f in fs if '/usa_' in f], False); m = lambda a, b, f: f(x[a][b] for x in Q)
        print('%-8s %d rooms; light under it: up %.0f, blacks %.0f, down %.0f, white %.1f; the look alone: light x%.2f, over the light x%.2f; over a limit %s' % (v, len(Q), m('fxlcd', 'up', max), m('fxlcd', 'wash', max), m('fxlcd', 'dn', min), m('fxlcd', 'white', max),
            np.median([x['lcd']['lz'] / max(8, x['lcd']['la']) for x in Q]), np.median([x['lcdonfx']['lz'] / max(8, x['lcdonfx']['la']) for x in Q]), [(x['n'], bad(x['fxlcd'])) for x in Q if bad(x['fxlcd'])]))
if __name__ == '__main__':
    if sys.argv[1] == 'film': film(sys.argv[2])
    elif sys.argv[1] == 'all':
        shutil.rmtree(O, True); P = [(c, subprocess.Popen([sys.executable, __file__, 'film', c], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)) for c in C]
        for c, p in P: e = p.communicate()[1]; print(c, 'filmed', len(glob.glob(O + c + '_*.frm')), '' if p.returncode == 0 else e[-400:], flush=True)
        measure()
    else: measure()
