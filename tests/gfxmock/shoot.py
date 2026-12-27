"""capture scenes: python3 shoot.py [name...]; 5 drivers at a time, each on its own root copy, output ~/por-work/gfx/s/<name>"""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
G = os.path.expanduser('~/por-work/gfx/'); SR = os.path.expanduser('~/por-work/scan/root')
# room, x, y, frames to stand still
S = {'forest': ('0 0 0', 384, 110, 70), 'moon': ('0 6 8', 200, 110, 70), 'haze': ('1 0 1', 400, 110, 70), 'pyramid': ('4 1 30', 384, 110, 70),
     'cave': ('0 4 12', 256, 110, 70), 'school': ('7 1 6', 256, 110, 70), 'burnt': ('2 1 16', 256, 110, 70), 'hall': ('0 10 13', 512, 110, 70),
     'desert': ('4 0 26', 384, 110, 70), 'subway': ('1 1 12', 256, 110, 70)}
def go(n):
    room, x, y, t = S[n]; d = G + 's/' + n; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    r = G + 'root_' + n; shutil.rmtree(r, ignore_errors=True); shutil.copytree(SR, r)
    L = ['wide 64', 'edges 1', 'border 3', 'load 1', 'run 4', 'god 1', 'phase 1', 'run 2', 'warp %s %d %d' % (room, x, y), 'settle 600 6', 'where',
         'hold %d %d' % (x, y), 'run 40', 'hold off', 'run %d' % t]
    for k in range(3):
        L += ['room k%d' % k, 'scene %s/%d.scn' % (d, k), 'wshot %s/%d.ppm' % (d, k), 'vdump %s/%d.vd' % (d, k), 'dump %s/%d.ram' % (d, k), 'run 14']
    open(d + '/x.txt', 'w').write('\n'.join(L + ['quit']) + '\n')
    p = subprocess.run(['bash', os.path.expanduser('~/pd/tools/drive.sh'), d + '/x.txt', r], capture_output=True, text=True, env=dict(os.environ, POR_BUILD=G + 'build'), timeout=170)
    open(d + '/log', 'w').write(p.stdout + p.stderr); shutil.rmtree(r, ignore_errors=True)
    return n, p.returncode, os.path.getsize(d + '/0.scn') if os.path.exists(d + '/0.scn') else 0, [l[:330] for l in p.stdout.split('\n') if l.startswith('room k0')]
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(go, sys.argv[1:] or S): print(*r)
