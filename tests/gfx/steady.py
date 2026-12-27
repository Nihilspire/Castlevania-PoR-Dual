"""HD-2D LIGHT in motion (0.69): rooms with lamps played frame by frame, standing still, then carried 3 px a frame. A lamp hangs in
the room, so its light must keep its place there and its strength; it may only come and go softly.
WSL: python3 tests/gfx/steady.py [ROOM...]   (rooms as area_sector_room_x_y; POR_BUILD: another build)"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
pd = Path(__file__).resolve().parents[2]; W = Path(os.environ.get('POR_WORK', Path.home() / 'por-work')); BIN = W / 'look/steady'
STILL, MOVE = 30, 60


def rooms():
    """from the room pass's frames: the spots with the most lamps, two a sector"""
    fs = sorted((W / 'pass/f').glob('*.frm')); out = ''
    with ThreadPoolExecutor(6) as x:
        for o in x.map(lambda k: subprocess.run([W / 'look/gltest', 'check', '192', *fs[k::6]], text=True, capture_output=True).stdout, range(6)): out += o
    by = {}
    for m in re.finditer(r'(\d+)_(\d+)_(\d+)_\d\.frm .*? cam (-?\d+) (-?\d+) lamps (\d+)', out):
        a, s, r, cx, cy, n = map(int, m.groups())
        if n: by.setdefault((a, s), {}).setdefault(r, []).append((n, cx + 128, cy + 110))
    return ['%d_%d_%d_%d_%d' % (*k, r, *max(v)[1:]) for k, q in sorted(by.items()) for r, v in sorted(q.items(), key=lambda t: -max(t[1])[0])[:2]]


def play(room):
    a, s, r, x, y = room.split('_')
    with tempfile.TemporaryDirectory() as t:
        o = Path(t); root = shutil.copytree(W / 'save35480', o / 'root'); L = ['load 1', 'run 30', 'god 1', 'phase 1', 'wide 43', 'edges 1', f'warp {a} {s} {r} {x} {y}', 'settle 600 40', f'hold {x} {y}', 'cap 1 0', 'run 20']
        for i in range(STILL + MOVE): L += ([f'hold {int(x) + 3 * (i - STILL)} {y}'] if i >= STILL else []) + ['run 1', f'frm {o}/{i:03d}.frm']
        (o / 's').write_text('\n'.join(L + ['quit']) + '\n'); p = subprocess.run(['bash', pd / 'tools/drive.sh', o / 's', root], text=True, capture_output=True)
        fs = sorted(o.glob('*.frm'))
        if p.returncode or len(fs) < STILL + MOVE: return room, None, 'driver: ' + p.stderr[-200:]
        txt = subprocess.run(['nice', BIN, *fs], text=True, capture_output=True).stdout
    if os.environ.get('STEADY_LOG'): (W / 'look' / f'steady_{room}.txt').write_text(txt)
    fr = {}; moved = set()
    for l in txt.splitlines():
        p = l.split()
        if len(p) < 6 or not p[0].isdigit(): continue
        fr.setdefault(int(p[0]), {'cam': [], 'lamp': [], 'fx': []})[p[1]].append(tuple(map(float, p[2:6]))); moved.add(p[2] if p[1] == 'cam' else None)
    bad = []
    for i in range(1, len(fr)):
        (x0, y0, n0, r0), (x1, y1, n1, r1) = fr[i - 1]['cam'][0], fr[i]['cam'][0]
        if r0 != r1 or min(n0, n1) < 9 or abs(x1 - x0) + abs(y1 - y0) > 16: continue        # another room, a dark frame, the view cut
        was, now = fr[i - 1]['lamp'], fr[i]['lamp']; none = (0, 0, 0, 0)
        for A, B, new in ((was, now, 0), (now, was, 1)):
            for l in A:
                near = min((q for q in B if abs(q[0] - l[0]) + abs(q[1] - l[1]) < 25), key=lambda q: abs(q[0] - l[0]) + abs(q[1] - l[1]), default=none)
                if near is none:
                    if l[2] > .25: bad.append((i, 'new' if new else 'gone', round(l[3]), l[2]))
                # under 3 px a frame is a light settling once, as its lamp scrolls in piece by piece
                elif not new and (abs(near[0] - l[0]) > 3 or abs(near[1] - l[1]) > 3): bad.append((i, 'moved', round(near[0] - l[0], 1), round(near[1] - l[1], 1)))
                elif not new and abs(near[2] - l[2]) > .25: bad.append((i, 'strength', l[2], near[2]))
    n = max((len(f['lamp']) for f in fr.values()), default=0)
    return room, (n, len(moved) - 1, bad), ''


if __name__ == '__main__':
    subprocess.run(['gcc', '-O2', '-w', f'-I{pd}/native', f'-I{pd}/native/gfx', pd / 'tests/gfx/steady.c', '-o', BIN, '-lEGL', '-lGLESv2', '-lm'], check=True)
    R = sys.argv[1:] or rooms(); fail = 0
    with ThreadPoolExecutor(6) as x:
        for room, res, err in x.map(play, R):
            if res is None: print('ERR ', room, err); fail += 1; continue
            n, cams, bad = res; fail += bool(bad); print('FAIL' if bad else 'PASS', room, f'lamps {n}, camera places {cams}, jumps {len(bad)}', bad[:5])
    print(len(R) - fail, 'of', len(R), 'rooms steady'); sys.exit(fail > 0)
