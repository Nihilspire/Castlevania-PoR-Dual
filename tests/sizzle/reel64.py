#!/usr/bin/env python3
"""reel64.py OUTDIR [WORK]: the 0.64 patch notes, one looping GIF (2026-12-22; clips.py's V64), in the look of Secret of Mana
Dual's reel53.py: 800 x 912, the opening (DUAL v0.64 / Patch Notes over the launcher's own drawn night castle), then each
take cut to CUTS with its title in the band between the screens, in the game's 8 px font, and a small box naming its
kind. The frames are compose.py's (WORK/frames), taken at 12.5 a second straight from the 30. Each clip has a palette of
its own; the GIF is kept under MAX_BYTES (Discord's 10 MB): every clip starts at SETS[0] and the biggest goes down a step at
a time until the whole fits. Also WORK/check/K.png, a sheet of each clip as it is in the GIF.
SIZZLE_SET=v64 is set here. Game art: the GIF stays on this PC."""
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

os.environ['SIZZLE_SET'] = 'v64'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips      # noqa: E402
import duo_reel   # noqa: E402
from PIL import Image, ImageChops   # noqa: E402

OUT = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel-64')
NAME = "Portrait of Ruin Dual 0.64 - what's new"
OPEN, UNDER, OPEN_S = 'DUAL v0.64', 'Patch Notes', 1.6
KINDS = {'Bug Fix': ('30',), 'Ease of Use': ('31', '32', '33', '34', '35', '36'), 'Misc Changes': ('37',)}
CUTS = {   # key: [(from s, to s)] of its take
    '30': [(2.0, 6.7)], '31': [(0.1, 5.6)], '32': [(0.2, 5.5)], '33': [(3.2, 8.0)], '34': [(0.1, 4.4)],
    '35': [(0.3, 5.7)], '36': [(0.6, 5.6)], '37': [(0.2, 5.3)],
}
FPS = 12.5
SETS = [(255, 20), (200, 40), (160, 50), (128, 60), (96, 80), (80, 100), (64, 130)]   # colours, gifsicle --lossy
MAX_BYTES = 9_900_000
GW, GH, BAND = 800, 912, (448, 512)       # the band between the screens: its rows
GOLD, DARK = [245, 200, 74], [20, 10, 4]
FONT = {'png': os.path.join(W, 'font', 'font.png'), 'glyphs': os.path.join(W, 'font', 'glyphs.json'), 'cell': [8, 8], 'shape': 1, 'space': 4}


def text(im, s, k, x, y, rgb, drop=True):
    if drop:
        t = duo_reel.lettering(s, k, DARK); im.paste(t, (x + k, y + k), t)
    t = duo_reel.lettering(s, k, rgb); im.paste(t, (x, y), t)


def width(s, k):
    return duo_reel.lettering(s, k, GOLD).width


def setup():
    duo_reel.CFG.update(font=FONT, gold=GOLD, back=[[40, 25, 74], [10, 9, 32]], _b=(1280, 960), _top=(1920, 1080), _size=(2000, 2280))
    duo_reel.HINGE = 160


def base(key):
    """The house frame at 0.4 (duo_reel's), the band 16 rows taller, with the clip's title."""
    im = duo_reel.backdrop('').resize((GW, GH), Image.LANCZOS)
    s, k = clips.TITLES[key], 3
    text(im, s, k, (GW - width(s, k)) // 2, (BAND[0] + BAND[1]) // 2 - 4 * k, GOLD)
    return im


def tag(im, key, x=26, y=60, k=2):
    """The kind's box: over the game's upper left, under its HP bar (which sits in the corner itself)."""
    s = [t for t, ks in KINDS.items() if key in ks][0]
    w, h = width(s, k) + 7 * k, 14 * k
    b = Image.new('RGB', (w, h), (180, 166, 255)); b.paste((18, 14, 40), (k, k, w - k, h - k))
    text(b, s, k, 4 * k, 3 * k + 1, [250, 250, 255], False)
    im.paste(b, (x, y))


def times(key):
    return [min(int((a + i / FPS) * 30 + 0.5), clips.n_of(clips.by_key(key)) - 1) for a, b in CUTS[key] for i in range(round((b - a) * FPS))]


def game(key, f, g):
    """The top screen at 768 x 432: the game's own hard pixels, from the film (smoothed, the same clip is half as big again);
    the app's text over it (TRACK's box, REWIND: where compose.py's frame isn't the film's enlarged) smoothed."""
    raw = Image.open(os.path.join(W, key, 'raw', 'w%04d.ppm' % clips.gframe(clips.by_key(key), f))).convert('RGB')
    hard = raw.resize((768, 432), Image.NEAREST)
    s = min(g.width / raw.width, g.height / raw.height)          # compose.py's fit(): 1920 x 1078 of the 1080
    iw, ih, plain = round(raw.width * s), round(raw.height * s), Image.new('RGB', g.size)
    plain.paste(raw.resize((iw, ih), Image.NEAREST), ((g.width - iw) // 2, (g.height - ih) // 2))
    box = ImageChops.difference(g, plain).convert('L').point(lambda v: 255 if v > 0 else 0).getbbox()
    if box:
        k = 768 / g.width
        r = [max(0, int(box[0] * k) - 1), max(0, int(box[1] * k) - 1), min(768, int(box[2] * k) + 2), min(432, int(box[3] * k) + 2)]
        hard.paste(g.resize((768, 432), Image.LANCZOS).crop(r), r[:2])
    return hard, box


def frames(key):
    d, bg = os.path.join(W, 'frames', key), base(key)
    for f in times(key):
        im = bg.copy()
        im.paste(game(key, f, Image.open('%s/g%04d.png' % (d, f)).convert('RGB'))[0], (16, 16))
        im.paste(Image.open('%s/l%04d.png' % (d, f)).convert('RGB').resize((512, 384), Image.LANCZOS), ((GW - 512) // 2, BAND[1]))
        tag(im, key)
        yield im


def opening():
    from playwright.sync_api import sync_playwright
    fn = os.path.join(W, 'open.png')
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': GW, 'height': GH})
        pg.set_content('<html><body style="margin:0;background:#000"></body></html>')
        pg.add_style_tag(content='#scene{position:fixed;left:0;top:0;width:100vw;height:100vh;image-rendering:pixelated}')
        pg.add_script_tag(path=os.path.join(HERE, '..', '..', 'app', 'assets', 'menu', 'scene.js'))
        pg.wait_for_timeout(600); pg.evaluate('window.sceneSleep && sceneSleep()'); pg.screenshot(path=fn); b.close()
    im = Image.open(fn).convert('RGB')
    rows = [(OPEN, 7), (UNDER, 11)]
    h = sum(8 * k for _, k in rows) + 30; y = (GH - h) // 2
    strip = im.crop((0, y - 34, GW, y + h + 34)); im.paste(strip.point(lambda v: v // 4), (0, y - 34))
    for s, k in rows:
        text(im, s, k, (GW - width(s, k)) // 2, y, GOLD); y += 8 * k + 30
    im.save(fn)
    return im


def lossless(key):
    """A clip's frames as they go into the GIF, kept once for every palette tried; and its sheet."""
    setup()
    fr = [opening()] * round(OPEN_S * FPS) if key == 'open' else list(frames(key))
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (GW, GH), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', os.path.join(W, 'gif', key + '.mkv')], stdin=subprocess.PIPE)
    for im in fr:
        q.stdin.write(im.tobytes())
    q.stdin.close()
    if q.wait():
        raise SystemExit('%s: ffmpeg failed' % key)
    n = 1 if key == 'open' else 10
    s = Image.new('RGB', (5 * 404, ((n + 4) // 5) * 460), (60, 60, 60))
    for j in range(n):
        s.paste(fr[int((j + 0.5) / n * len(fr))].resize((400, 456), Image.LANCZOS), ((j % 5) * 404, (j // 5) * 460))
    s.save(os.path.join(W, 'check', key + '.png'))
    return key, len(fr)


def small(a):
    key, st = a
    col, lossy = SETS[st]
    fn = os.path.join(W, 'gif', '%s_%d.gif' % (key, st))
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', os.path.join(W, 'gif', key + '.mkv'), '-filter_complex',
                           'split[a][b];[a]palettegen=stats_mode=full:max_colors=%d[p];[b][p]paletteuse=dither=none:diff_mode=rectangle' % col, fn])
    subprocess.check_call(['gifsicle', '--no-warnings', '-O3', '--lossy=%d' % lossy, '-b', fn])
    return fn, os.path.getsize(fn)


def main():
    order = ['open'] + [c['k'] for c in clips.CLIPS]
    for d in ('gif', 'check'):
        os.makedirs(os.path.join(W, d), exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        count = dict(ex.map(lossless, order))
    step, done = {k: 0 for k in order}, {}
    todo = list(order)
    while todo:
        with ThreadPoolExecutor(8) as ex:
            done.update(zip(todo, ex.map(small, [(k, step[k]) for k in todo])))
        total = sum(v[1] for v in done.values())
        print('%.2f MB  %s' % (total / 1e6, ' '.join('%s:%d/%.2f' % (k, step[k], done[k][1] / 1e6) for k in order)), flush=True)
        if total <= MAX_BYTES:
            break
        # the biggest go down a step, about as many as the size asks for
        big = sorted((k for k in order if step[k] < len(SETS) - 1), key=lambda k: -done[k][1])
        todo = big[:max(1, min(4, round((total - MAX_BYTES) / 4e5)))]
        for k in todo:
            step[k] += 1
    fn = os.path.join(OUT, NAME + '.gif')
    subprocess.check_call(['gifsicle', '--no-warnings', '--loopcount=forever'] + [done[k][0] for k in order] + ['-o', fn])
    at, info = 0.0, []
    for k in order:
        n = count[k] / FPS
        info.append([k, round(at, 1), round(at + n, 1), clips.TITLES.get(k, OPEN + ' / ' + UNDER), SETS[step[k]][0]]); at += n
        print('%5.1f - %5.1f s  %s (%d colours)' % (info[-1][1], info[-1][2], info[-1][3], info[-1][4]))
    size = os.path.getsize(fn)
    json.dump({'clips': info, 'bytes': size}, open(os.path.join(W, 'gif.json'), 'w'), indent=1)
    print('%s: %.1f s, %d bytes%s' % (fn, at, size, '' if size <= MAX_BYTES else '  OVER the limit'))


if __name__ == '__main__':
    main()