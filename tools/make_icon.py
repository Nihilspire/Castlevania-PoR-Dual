# The adaptive app icon of Portrait of Ruin Dual and Portrait of Ruin Link (only the word differs), in the
# family's format (the user's Pixel Icon Lab icons for Tomb Raider and Shantae, after Spyro 2 Link's
# tools/make_icon.py): a 54 x 54 pixel grid (2 dp a pixel), pixel art of something from the game over a
# five-step banded background, DUAL or LINK in pixel letters across the bottom, a monochrome layer for
# themed icons. The art is one of the game's cursed paintings: a gilded frame round a moonlit castle,
# drawn here from scratch (no game art). Everything sits inside the 66 dp circle (16.5 pixels round the
# middle). 0.14; it replaces the 0.1 square icon.
#   python3 make_icon.py DUAL|LINK RES_DIR            mipmap-*/ic_launcher* into RES_DIR
#   python3 make_icon.py DUAL|LINK --lab DIR          a Pixel Icon Lab export (project file, all sizes)
#   python3 make_icon.py DUAL|LINK --png FILE SIZE    the visible square (72 dp) as one picture
#   python3 make_icon.py                              both: app/res (DUAL) and linkapp/res (LINK)
import json, math, os, sys
from PIL import Image

N = 54
INK, WHITE = '#181425', '#ffffff'
OUTER, INNER = '#7a2a4c', '#141032'                  # the background's bands, rim to middle: wine to night
RINGS = (26.2, 19.6, 13.2, 7)
#       dark       mid-dark   main       light      shine
GOLD = ('#733e39', '#be7a2b', '#feae34', '#fee761', '#fff7c0')
SKY = ('#1b1747', '#2d1f5a', '#4a2a5e')             # the painting's sky, top to horizon
MOON, MOON_SEA, CASTLE, LIGHT, STAR = '#f2e4bc', '#d8c69a', '#0e0a1c', '#feae34', '#c8c0ff'
GLYPH = {
    'D': ['1111.', '1...1', '1...1', '1...1', '1...1', '1...1', '1111.'], 'U': ['1...1'] * 6 + ['.111.'],
    'A': ['.111.', '1...1', '1...1', '11111', '1...1', '1...1', '1...1'], 'L': ['1....'] * 6 + ['11111'],
    'I': ['111', '.1.', '.1.', '.1.', '.1.', '.1.', '111'], 'N': ['1...1', '1...1', '11..1', '1.1.1', '1..11', '1...1', '1...1'],
    'K': ['1...1', '1..1.', '1.1..', '11...', '1.1..', '1..1.', '1...1']}


def rgb(s): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
def hexa(c): return '#%02x%02x%02x' % tuple(c[:3])


def background():
    """five bands from OUTER at the rim to INNER in the middle: {(x, y): colour}"""
    a, b, out = rgb(OUTER), rgb(INNER), {}
    for y in range(N):
        for x in range(N):
            k = sum(math.hypot(x + .5 - N / 2, y + .5 - N / 2) < r for r in RINGS) / len(RINGS)
            out[x, y] = hexa([round(p + (q - p) * k) for p, q in zip(a, b)])
    return out


def painting(fg):
    """the gilded frame x 19-35, y 13-29, and the picture inside it (x 21-33, y 15-27)"""
    X0, X1, Y0, Y1 = 19, 35, 13, 29
    dark, mid, main, light, shine = GOLD
    for x in range(X0, X1 + 1):                         # outer moulding: lit from the top left
        fg[x, Y0] = light; fg[x, Y1] = mid
    for y in range(Y0, Y1 + 1):
        fg[X0, y] = light; fg[X1, y] = mid
    for x in range(X0 + 1, X1):                         # inner bevel, the other way round
        fg[x, Y0 + 1] = mid; fg[x, Y1 - 1] = main
    for y in range(Y0 + 1, Y1):
        fg[X0 + 1, y] = mid; fg[X1 - 1, y] = main
    for (x, y) in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):
        fg[x, y] = shine                                 # a bright stud at each corner
    for (x, y) in (((X0 + X1) // 2, Y0), ((X0 + X1) // 2, Y1)):
        fg[x, y] = shine; fg[x - 1, y] = main; fg[x + 1, y] = main   # and a cartouche top and bottom
    for x in range(X0 + 1, X1):                          # ink round the frame (not at the corners, which
        fg[x, Y0 - 1] = INK; fg[x, Y1 + 1] = INK         # would leave the 66 dp circle)
    for y in range(Y0 + 1, Y1):
        fg[X0 - 1, y] = INK; fg[X1 + 1, y] = INK
    # the picture, pixel by pixel: a night sky in three bands, stars, the moon behind the keep, a castle
    # of three towers on its hill, lit windows
    colour = {'*': STAR, 'M': MOON, 'm': MOON_SEA, 'C': CASTLE, 'w': LIGHT}
    for r, row in enumerate(PICTURE):
        y = 15 + r
        for k, ch in enumerate(row):
            fg[21 + k, y] = colour.get(ch) or (SKY[0] if y < 20 else SKY[1] if y < 23 else SKY[2])


#   x 21 ......... 33 (13 wide), y 15-27; '.' sky, '*' a star, 'M' the moon, 'm' its seas, 'C' the castle,
#   'w' a lit window
PICTURE = [
    '......C......',
    '.*...CCC.....',
    '.....CCC.MMM.',
    '..C..CwCMMmMM',
    '.CCC.CCCMMMMM',
    '.CCC.CCCMmMMM',
    '.CwC.CCC.MMM.',
    '.CCC.CCC..C..',
    '.CCCCCCC.CCC.',
    '.CCCCCCCCCwC.',
    'CCCCwCCCCCCCC',
    'CCCCCCCCCCCCC',
    'CCCCCCCCCCCCC']


def letters(word, y0):
    w = sum(len(GLYPH[c][0]) for c in word) + len(word) - 1; x = math.ceil(N / 2 - w / 2); pts = set()
    for c in word:
        pts |= {(x + k, y0 + r) for r, row in enumerate(GLYPH[c]) for k, ch in enumerate(row) if ch == '1'}
        x += len(GLYPH[c][0]) + 1
    return pts


def foreground(word):
    """(foreground {(x, y): colour}, the letters' pixels)"""
    fg = {}
    painting(fg)
    pts = letters(word, 31)
    for (x, y) in pts:
        if (x, y + 1) not in pts: fg[x, y + 1] = INK              # the drop under the letters
    for p in pts: fg[p] = WHITE
    return fg, pts


def layer(px, size=N):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for (x, y), c in px.items(): im.putpixel((x, y), rgb(c) + (255,))
    return im.resize((size, size), Image.NEAREST)


def mono(fg, pts, size):
    """in one colour: the letters (a clear line round them so they stay readable), the frame and the
    castle's silhouette with its windows as holes; sky, stars and moon left clear"""
    halo = {(x + dx, y + dy) for (x, y) in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    keep = {p for p, c in fg.items() if p in pts or (c in GOLD + (CASTLE,) and p not in halo)}
    return layer({p: WHITE for p in keep}, size)


def square(word, size, shape=None):
    """the visible 72 dp (the middle 36 pixels), as a launcher without adaptive icons shows it"""
    im = layer(background()); im.alpha_composite(layer(foreground(word)[0])); big = im.crop((9, 9, 45, 45)).resize((576, 576), Image.NEAREST)
    if shape:
        m = Image.new('L', (576, 576), 0); p = m.load(); r = 288 if shape == 'round' else 105
        for y in range(576):
            for x in range(576):
                if math.hypot(max(r - x - .5, x + .5 - (576 - r), 0), max(r - y - .5, y + .5 - (576 - r), 0)) <= r: p[x, y] = 255
        big.putalpha(m)
    return big.resize((size, size), Image.BOX if 576 % size == 0 else Image.LANCZOS)


XML = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/%(n)s_background"/>
    <foreground android:drawable="@mipmap/%(n)s_foreground"/>
    <monochrome android:drawable="@mipmap/%(n)s_monochrome"/>
</adaptive-icon>
'''


def resources(word, res, name='ic_launcher', rounds=False):
    fg, pts = foreground(word); bg = background()
    for d, k in (('mdpi', 2), ('hdpi', 3), ('xhdpi', 4), ('xxhdpi', 6), ('xxxhdpi', 8)):      # 108 dp layers, 48 dp old icons
        out = os.path.join(res, 'mipmap-' + d); os.makedirs(out, exist_ok=True); s = N * k; old = 24 * k
        layer(bg, s).convert('RGB').save(os.path.join(out, name + '_background.png'), optimize=True)
        layer(fg, s).save(os.path.join(out, name + '_foreground.png'), optimize=True)
        mono(fg, pts, s).save(os.path.join(out, name + '_monochrome.png'), optimize=True)
        square(word, old, 'square').save(os.path.join(out, name + '.png'), optimize=True)
        if rounds: square(word, old, 'round').save(os.path.join(out, name + '_round.png'), optimize=True)
    out = os.path.join(res, 'mipmap-anydpi-v26'); os.makedirs(out, exist_ok=True)
    for f in [name] + ([name + '_round'] if rounds else []): open(os.path.join(out, f + '.xml'), 'w', newline='\n').write(XML % {'n': name})


def lab(word, out):
    """the same as Pixel Icon Lab's own export: res/, the 512 picture and the project file it opens"""
    name = 'por_' + word.lower(); os.makedirs(out, exist_ok=True); resources(word, os.path.join(out, 'res'), name, True)
    square(word, 512).convert('RGB').save(os.path.join(out, name + '-playstore.png'), optimize=True)

    def packed(px):
        pal = []; d = []
        for y in range(N):
            for x in range(N):
                c = px.get((x, y))
                if c and c not in pal: pal.append(c)
                d.append(pal.index(c) + 1 if c else 0)
        return {'pal': pal, 'd': d}
    proj = {'app': 'pixel-icon-lab', 'v': 1, 'n': N, 'fg': packed(foreground(word)[0]), 'bg': packed(background()), 'primary': WHITE, 'secondary': OUTER,
            'palette': 'endesga', 'monoMode': 'light', 'custom': [], 'recent': [WHITE, INK, OUTER, INNER, GOLD[2], GOLD[3], MOON, CASTLE],
            'mask': 'circle', 'grid': True, 'guides': True, 'name': name, 'label': 'Portrait of Ruin ' + word.title(), 'dimOther': False}
    json.dump(proj, open(os.path.join(out, 'project.pixelicon.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..')
    if len(sys.argv) < 3:
        resources('DUAL', os.path.join(root, 'app', 'res'))
        resources('LINK', os.path.join(root, 'linkapp', 'res'))
        print('icon: DUAL -> app/res, LINK -> linkapp/res')
        sys.exit(0)
    word = sys.argv[1].upper()
    if sys.argv[2] == '--lab': lab(word, sys.argv[3])
    elif sys.argv[2] == '--png': square(word, int(sys.argv[4])).save(sys.argv[3], optimize=True)
    else: resources(word, sys.argv[2])
    print('icon:', word, sys.argv[2:])
