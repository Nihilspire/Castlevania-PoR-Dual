"""Compare every held rewind frame with its original WIDE image, including both edges.
Run under WSL with python3 tests/rewind/pictures.py [extra ...].
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

project = Path(__file__).resolve().parents[2]
work = Path(os.environ.get('POR_WORK', Path.home() / 'por-work'))


def check(extra):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        root = shutil.copytree(work / 'save35480', out / 'root')
        lines = ['load 1', 'run 30', 'god 1', 'phase 1', f'wide {extra}', 'edges 1',
                 'warp 0 1 4 128 140', 'settle 600 40', 'hold 64 140', 'rewind 1 2 64', 'run 20']
        def picture(tag):
            return f'wshot {out}/{tag}.ppm' if extra else f'shot {out}/{tag}'

        def pixels(tag):
            return (out / (tag + ('.ppm' if extra else '_bot.ppm'))).read_bytes()

        n = 0
        for x in (64, 256, 448):
            lines.append(f'hold {x} 140')
            for step in range(9):
                if extra:
                    lines += ['run 2 R', picture(f'f{n}')]
                else:
                    # DS video_out presents the previous frame. After a step
                    # back two frames, its output is three forward ticks later
                    # than a direct WIDE capture at the restored position.
                    lines += ['run 1 R']
                    if n >= 2:
                        lines.append(picture(f'f{n-2}'))
                    lines += ['run 1 R']
                n += 1
        lines += ['hold off', 'rwhold 1']
        for i in reversed(range(n - 1)):
            lines += ['run 1', picture(f'b{i}')]
        lines += ['rwinfo', 'rwhold 0', 'run 12 L', picture('released'), 'rwinfo', 'rwhold 1', 'run 60',
                  picture('oldest'), 'run 3', picture('again'), 'rwinfo', 'rwhold 0', 'run 6', 'quit']
        script = out / 'commands'
        script.write_text(chr(10).join(lines) + chr(10))
        r = subprocess.run(['bash', project / 'tools/drive.sh', script, root],
                           text=True, capture_output=True, check=True)
        offsets = [int(line.split()[-1]) for line in r.stdout.splitlines() if line.startswith('wshot ')]
        if extra:
            assert len(offsets) == 2*n + 2
            offsets = offsets[:-3]
            assert {-extra, 0, extra} <= set(offsets[:n]), offsets
        else:
            offsets = [0] * (2*n-1)
        assert 'last 0 holding 1' in r.stdout, r.stdout
        assert pixels('oldest') == pixels('again') and len(set(pixels('again'))) > 20
        assert f'holding 1 steps {n-1} ' in r.stdout, r.stdout
        info = [line for line in r.stdout.splitlines() if line.startswith('rwinfo ')]
        assert len(info) == 3 and 'holding 0' in info[1] and 'states 1 ' in info[2], info
        assert pixels('released') != pixels('b0')
        images = set()
        count = n - 1 if extra else n - 2
        if not extra:
            # First buffered frame was still in flight when the hold began.
            assert len(set(pixels(f'b{n-2}'))) > 20
        for i in range(count):
            f = pixels(f'f{i}')
            b = pixels(f'b{i}')
            assert f.splitlines()[1] == f'{256+2*extra} 192'.encode()
            assert len(set(f[-(256+2*extra)*192*3:])) > 20
            assert f == b, (extra, i, 'pixels differ')
            assert offsets[i] == offsets[-1-i], (extra, i, offsets[i], offsets[-1-i])
            images.add(f)
        assert len(images) > 10
        print(f'{extra}: {count} held frames matched exactly, shifts {min(offsets)} to {max(offsets)}', flush=True)


for width in map(int, sys.argv[1:] or [43, 32, 26, 16, 64, 0]):
    check(width)
