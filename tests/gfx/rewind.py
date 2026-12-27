"""REWIND with a graphics mode on (0.68): every frame handed to the GPU renderer while REWIND is held, against the same frame
going forward: its polygons, camera, layers, texture memory and the 2D over it. Then: play goes on after letting go; the mode
on midway (held back past that, no polygons: the core's picture); the mode off again (the core's pictures as without it).
WSL: python3 tests/gfx/rewind.py   (POR_BUILD: another build)"""
import os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
pd = Path(__file__).resolve().parents[2]; W = Path(os.environ.get('POR_WORK', Path.home() / 'por-work'))
OV = 32 + 40 * 8; ONE = 192 * 384 * 4; CAP = (OV + 2 * ONE + 7) // 8 * 8 + 8


def parts(f):
    b = Path(f).read_bytes(); w = struct.unpack('<i', b[4:8])[0]; d = {'ov': b[OV:OV + w * 192 * 4], 'pic': b[OV + ONE:OV + ONE + w * 192 * 4]}
    if len(b) <= CAP: return dict(d, polys=None)
    n = struct.unpack('<i', b[CAP + 4:CAP + 8])[0]; at = CAP + 48; e = at + n * 108
    return dict(d, head=b[CAP + 4:at], polys=b[at:e], mem=b[e:e + 0x98000], tail=b[e + 0x98000:])


def drive(o, name, lines):
    root = shutil.copytree(W / 'save35480', o / ('root' + name)); s = o / ('s' + name); s.write_text('\n'.join(lines + ['quit']) + '\n')
    r = subprocess.run(['bash', pd / 'tools/drive.sh', s, root], text=True, capture_output=True); assert r.returncode == 0, r.stderr[-500:]
    return r.stdout


def walk(o, tag, on=0):
    L, n = [], 0
    for x in (64, 256, 448):
        L.append(f'hold {x} 140')
        for _ in range(9):
            if n == on: L.append('cap 1 0')
            L += ['run 2 R'] + ([f'frm {o}/{tag}f{n}'] if n >= on else []); n += 1
    return L + ['hold off'], n


def back(o, tag, n): return [y for i in reversed(range(n - 1)) for y in ('run 1', f'frm {o}/{tag}b{i}')]


def check(job):
    e, part = job
    start = ['load 1', 'run 30', 'god 1', 'phase 1', f'wide {e}', 'edges 1', 'warp 0 1 4 128 140', 'settle 600 40', 'hold 64 140', 'rewind 1 2 64', 'run 20']
    with tempfile.TemporaryDirectory() as t:
        o = Path(t)
        if part == 'held':
            L, n = walk(o, 'a'); out = drive(o, 'a', start + ['cap 1 0', 'run 4'] + L + ['rwinfo', 'rwhold 1'] + back(o, 'a', n) + ['rwhold 0', 'run 30 R', f'frm {o}/after'])
            bad, seen = [], set()
            for i in range(1, n - 1):
                f, b = parts(o / f'af{i}'), parts(o / f'ab{i}'); seen.add(b['polys']); d = [k for k in f if f[k] != b.get(k)]
                if d: bad.append((i, d))
            a = parts(o / 'after'); ok = not bad and len(seen) > 10 and a['polys'] and a['polys'] not in seen
            return ok, f'held {n - 2 - len(bad)} of {n - 2} the same, {len(seen)} distinct, first differences {bad[:4]}; ' + re.search('rwinfo.*', out)[0]
        if part == 'midway':
            L, n = walk(o, 'm', 13); drive(o, 'm', start + L + ['rwhold 1'] + back(o, 'm', n)); bad = []
            for i in range(n - 1):
                b = parts(o / f'mb{i}')['polys']
                if i > 14 and b != parts(o / f'mf{i}')['polys']: bad.append((i, 'differs'))
                if i < 12 and b: bad.append((i, 'another frame'))
            return not bad, f'mode on midway {bad[:4] or "ok"}'
        shots = [y for i in range(12) for y in ('run 1', f'wshot {o}/X{i}.ppm')]; res = []      # off again, and after a slot load
        L, n = walk(o, 'o', 99); L = ['cap 1 0'] + L + ['cap 0', 'rwhold 1'] + shots + ['rwhold 0', 'cap 1 0', 'run 9', 'load 1', 'run 9', 'cap 0', 'run 3', f'wshot {o}/X12.ppm']
        for k in 'pq':
            drive(o, k, start + [l.replace('/X', '/' + k) for l in (L if k == 'p' else [l for l in L if not l.startswith('cap')])]); res.append([(o / f'{k}{i}.ppm').read_bytes() for i in range(13)])
        return res[0] == res[1] and len(set(res[0])) > 6, f'mode off again: {sum(a == b for a, b in zip(*res))} of 13 pictures the same, {len(set(res[0]))} distinct'


if __name__ == '__main__':
    jobs = [(e, p) for e in (43, 26, 0) for p in ('held', 'midway')] + [(43, 'off'), (26, 'off')]
    with ThreadPoolExecutor(8) as x: res = list(x.map(check, jobs))
    for j, (ok, s) in zip(jobs, res): print('PASS' if ok else 'FAIL', 'wide', j[0], s)
    sys.exit(0 if all(r[0] for r in res) else 1)
