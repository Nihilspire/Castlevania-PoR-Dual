"""frames for the GPU renderer's PC test: python3 shoot.py OUT EXTRA [name=area:sector:room:x:y ...]
Runs the desktop driver on its own root copies, 8 at a time; per room OUT/<name>_<k>.frm (porcap.h) and .ppm (the
core's own wide picture of the same frame). No names: the ten test rooms. `all`: every room of the scan's list, once."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W = os.path.expanduser('~/por-work/'); SR = os.environ.get('ROOT', W + 'scan/root')      # ROOT=, POR_ROM=: another save, another release
HERE = os.path.dirname(os.path.abspath(__file__))
S = {'forest': '0:0:0:384:110', 'moon': '0:6:8:200:110', 'haze': '1:0:1:400:110', 'pyramid': '4:1:30:384:110', 'cave': '0:4:12:256:110',
     'school': '7:1:6:256:110', 'burnt': '2:1:16:256:110', 'hall': '0:10:13:512:110', 'desert': '4:0:26:384:110', 'subway': '1:1:12:256:110'}
out, extra = sys.argv[1], int(sys.argv[2]); args = sys.argv[3:]; os.makedirs(out, exist_ok=True)
shots = 3
if args == ['all']:
    shots = 1; S = {}
    for r in json.load(open(W + 'scan/rooms.json')):
        if r['area'] > 9: continue
        w, h = r.get('w', 1), r.get('h', 1)
        S['r%d_%d_%d' % (r['area'], r['sector'], r['room'])] = '%d:%d:%d:%d:%d' % (r['area'], r['sector'], r['room'], w * 128, 110)
    S = {n: v for n, v in S.items() if not os.path.exists('%s/%s_0.ppm' % (out, n))}      # goes on where it stopped
elif args: S = dict(a.split('=') if '=' in a else (a, S[a]) for a in args)
def go(job):
    i, names = job; r = W + 'tb/root_%d_%d' % (os.getpid(), i); shutil.rmtree(r, ignore_errors=True); shutil.copytree(SR, r)
    L = ['wide %d' % extra, 'edges 1', 'border 3', 'cap 1 ' + os.environ.get('MARGIN', '64'), 'load 1', 'run 4', 'god 1', 'phase 1', 'run 2']
    for n in names:
        a, s, m, x, y = S[n].split(':')
        L += ['warp %s %s %s %s %s' % (a, s, m, x, y), 'settle 600 6', 'hold %s %s' % (x, y), 'run 40', 'hold off', 'run 50']
        for k in range(shots): L += ['frm %s/%s_%d.frm' % (out, n, k), 'wshot %s/%s_%d.ppm' % (out, n, k), 'run 9']
    f = r + '/x.txt'; open(f, 'w').write('\n'.join(L + ['quit']) + '\n')
    p = subprocess.run(['nice', 'bash', os.path.join(HERE, '../../tools/drive.sh'), f, r], capture_output=True, text=True, timeout=1500)
    shutil.rmtree(r, ignore_errors=True); return p.returncode, p.stdout, p.stderr
os.makedirs(W + 'tb', exist_ok=True); N = min(int(os.environ.get('JOBS', 5)), max(1, len(S))); names = list(S); jobs = [(i, names[i::N]) for i in range(N)]
with ThreadPoolExecutor(N) as ex:
    for rc, o, e in ex.map(go, jobs):
        for l in o.splitlines():
            if l.startswith('frm') and (len(S) < 20 or ' ok ' not in l): print(l.replace(out + '/', ''))
        if rc: print('rc', rc, e[-600:])
