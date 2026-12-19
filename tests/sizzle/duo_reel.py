"""The house showcase ("shizzle") reel: the game on a Retroid Pocket Duo's top screen, the Link on its lower screen, the
feature's name in the game's lettering in the band between them. Guide: 11-showcase-reel.md. Python 3, PIL, ffmpeg, gifsicle.

Portrait of Ruin Dual's copy of Dual Playbook/templates/showcase/duo_reel.py. One change: a clip is
[k, title, name]; the title goes in the band (empty: a blank band, for the first scene grab before the user
picks the words), the name in the file names. Temp files per clip under /tmp/duo_reel_por_*.

  python3 duo_reel.py sheet CONFIG.json OUTDIR            a contact sheet per clip, to check the takes first
  python3 duo_reel.py make  CONFIG.json OUTDIR [clip...]  each clip: PNG still, MP4 (30 fps), GIF (540 wide, 15 fps)
  python3 duo_reel.py gif   CONFIG.json OUTDIR [clip...]  each clip's GIF alone (Portrait of Ruin Dual: the second takes)
  python3 duo_reel.py reel  CONFIG.json OUTDIR            title card + every clip, cross-faded, and 00 Overview.jpg

CONFIG.json
  {"frames": "/home/me/sizzle",                 one folder per clip: g0000.png (game), l0000.png (Link, 1280x960), meta.json
   "title": "Spyro 2 Link", "subtitle": "a second screen for collectors", "title_picture": "book.png",
   "clips": [["01", "Every gem you have left"], ...],
   "font": {"png": "font.png", "glyphs": "glyphs.json", "cell": [12, 9], "shape": 0.625, "space": 5},
                                                glyphs.json {char: [x, y, advance, flags]} (flag 2 = sits 2 px lower);
                                                shape = how wide a font pixel is beside its height on a 4:3 screen
                                                (PS1: 512 wide 0.625, 640 wide 0.5, 320 wide 1, 256 wide 1.25)
   "ttf": "path.ttf",                           used instead of font, for games whose lettering can't be taken
   "gold": [245, 200, 74], "back": [[30, 22, 54], [16, 12, 30]],      the title's colour; the backdrop, top to bottom
   "bottom": "pixels"}                          "pixels" = panel pixel for panel pixel (the default); "duo" / "lite" = the
                                                lower panel at its real size beside the top one
meta.json (per clip)
  {"frames": 240, "taps": [[frame, x, y]],      taps in the Link's CSS pixels (640x480), drawn as a white disc
   "aspect": [1.778, ...],                      per frame: under 1.5 the game is shown 4:3 with black at the sides
   "still": 0.5, "cut": [[100, 260]]}           which moment is the still; frames left out (say so in the README)"""
import os, sys, json, subprocess, shutil
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
TW, TH, BW, BH = 1920, 1080, 1280, 960                     # the panels of the Retroid Pocket Duo and Duo Lite
M, HINGE, RIM = 40, 120, 14                                # margin, the band with the title, a screen's bezel
SIZE = {'pixels': 1.0, 'lite': 1.051, 'duo': 1.126}        # lower panel beside the 5.5 inch top one: 4.2 and 4.5 inch
CFG = {}


def load(path):
    CFG.update(json.load(open(path))); base = os.path.dirname(os.path.abspath(path)); CFG['_path'] = path
    for k in ('title_picture', 'ttf'):
        if CFG.get(k): CFG[k] = os.path.join(base, CFG[k])
    if CFG.get('font'):
        for k in ('png', 'glyphs'): CFG['font'][k] = os.path.join(base, CFG['font'][k])
    k = SIZE[CFG.get('bottom', 'pixels')]; CFG['_b'] = (int(BW * k) & ~1, int(BH * k) & ~1); CFG['_top'] = (TW, TH)
    if CFG.get('one'):                                     # one screen (Portrait of Ruin Dual's one-screen GIF, a 960 x 640
        CFG['_top'] = tuple(2 * v for v in CFG['one'])     # handheld): its pixels doubled, the band under it, no lower screen
        CFG['_b'] = (0, 0)
    CFG['_size'] = (CFG['_top'][0] + 2 * M, (CFG['_top'][1] + CFG['_b'][1] + HINGE + 2 * M) & ~1)


def lettering(text, scale, rgb):
    """the game's own letters, tinted, in their own shape on the screen (never the sheet's square pixels)"""
    f = CFG.get('font')
    if not f:
        ft = ImageFont.truetype(CFG['ttf'], 9 * scale * 8 // 5); w = int(ft.getlength(text)); im = Image.new('RGBA', (w + 8, 16 * scale), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2, 0), text, font=ft, fill=tuple(rgb) + (255,)); return im
    src = Image.open(f['png']).convert('RGBA'); gl = json.load(open(f['glyphs'])); cw0, ch0 = f['cell']; x = 0; parts = []
    for c in text:
        g = gl.get(c) or gl.get(c.upper())
        if c == ' ' or not g: x += f.get('space', 5); continue
        adv = g[2] + 1; parts.append((x, g, min(cw0, adv))); x += adv
    im = Image.new('RGBA', (max(1, x), ch0 + 3), (0, 0, 0, 0))
    for px, g, cw in parts:
        r, gg, b, a = src.crop((g[0], g[1], g[0] + cw, g[1] + ch0)).split()
        t = Image.merge('RGBA', [c.point(lambda v, k=k: min(255, v * k * 3 // 510)) for c, k in zip((r, gg, b), rgb)] + [a]); im.alpha_composite(t, (px, 2 if len(g) > 3 and g[3] & 2 else 0))
    return im.resize((im.width * scale, round(im.height * scale / f.get('shape', 1))), Image.NEAREST)


def backdrop(title):
    W, H = CFG['_size']; bw, bh = CFG['_b']; tw, th = CFG['_top']; a, b = CFG.get('back', [[30, 22, 54], [16, 12, 30]]); im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(p + (q - p) * t) for p, q in zip(a, b)))
    for x, y, w, h in ((M, M, tw, th), ((W - bw) // 2, M + th + HINGE, bw, bh))[:1 if CFG.get('one') else 2]:
        d.rounded_rectangle([x - RIM, y - RIM, x + w + RIM - 1, y + h + RIM - 1], 22, fill=(8, 7, 12), outline=(74, 64, 110), width=2)
    if title:                                              # in the middle of the band between the two screens (one: under it)
        gold = CFG.get('gold', [245, 200, 74]); sc = 5
        while sc > 2 and lettering(title, sc, gold).width > W - 2 * M: sc -= 1
        t = lettering(title, sc, gold); s = lettering(title, sc, [20, 10, 4]); x = (W - t.width) // 2; y = M + th + RIM + (HINGE - 2 * RIM - t.height) // 2 + 4
        im.paste(s, (x + 4, y + 4), s); im.paste(t, (x, y), t)
    return im


class Clip:
    def __init__(self, k, title):
        self.k, self.title, self.dir = k, title, os.path.join(CFG['frames'], k); self.m = json.load(open(os.path.join(self.dir, 'meta.json'))); self.bg = None
        self.keep = [i for i in range(self.m['frames']) if not any(a < i < b for a, b in self.m.get('cut', []))]
    def game(self, i):
        g = Image.open(os.path.join(self.dir, 'g%04d.png' % i)).convert('RGB'); asp = self.m.get('aspect')
        if CFG.get('one'): return g.resize(CFG['_top'], Image.NEAREST)   # the one screen's own pixels, doubled
        if not asp or asp[i] > 1.5: return g.resize((TW, TH), Image.BILINEAR)
        top = Image.new('RGB', (TW, TH)); w = TH * 4 // 3; top.paste(g.resize((w, TH), Image.BILINEAR), ((TW - w) // 2, 0)); return top
    def link(self, i):
        l = Image.open(os.path.join(self.dir, 'l%04d.png' % i)).convert('RGB')
        for f, x, y in self.m.get('taps', []):             # a finger: a white disc, fading, for a third of a second
            if f <= i < f + 11:
                t = (i - f) / 11; o = Image.new('RGBA', l.size, (0, 0, 0, 0)); r = 26 + 30 * t; a = int(210 * (1 - t))
                ImageDraw.Draw(o).ellipse([x * 2 - r, y * 2 - r, x * 2 + r, y * 2 + r], fill=(255, 255, 255, a // 2), outline=(255, 255, 255, a), width=5); l = Image.alpha_composite(l.convert('RGBA'), o).convert('RGB')
        return l if l.size == CFG['_b'] else l.resize(CFG['_b'], Image.LANCZOS)
    def frame(self, i):
        if self.bg is None: self.bg = backdrop(self.title)
        W, H = CFG['_size']; im = self.bg.copy(); im.paste(self.game(i), (M, M))
        if not CFG.get('one'): im.paste(self.link(i), ((W - CFG['_b'][0]) // 2, M + TH + HINGE))
        return im
    def at(self, t): return self.frame(self.keep[min(len(self.keep) - 1, int(t * len(self.keep)))])


def name(k, title): return '%s %s' % (k, title.replace(':', ' -').replace('/', '-').replace('?', ''))


def sheet(a):
    load(a[0]); k, title, nm, out = a[1:]; c = Clip(k, title); W, H = CFG['_size']; w = 320; h = w * H // W; S = Image.new('RGB', (5 * w, 4 * h))
    for j in range(20): S.paste(c.at((j + .5) / 20).resize((w, h), Image.BILINEAR), ((j % 5) * w, (j // 5) * h))
    S.save(os.path.join(out, 'sheet %s.png' % name(k, nm)))


def make(a):
    load(a[0]); k, title, nm, out = a[1:]; c = Clip(k, title); base = os.path.join(out, name(k, nm)); tmp = '/tmp/duo_reel_por_%s' % k; W, H = CFG['_size']
    c.at(c.m.get('still', .5)).save(base + '.png')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp + '.mp4'], stdin=subprocess.PIPE)
    for i in c.keep: ff.stdin.write(c.frame(i).tobytes())
    ff.stdin.close(); ff.wait()
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp + '.mp4', '-vf', 'fps=15,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=224:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', tmp + '.gif'])
    if shutil.which('gifsicle'): subprocess.call(['gifsicle', '-O3', '--lossy=60', '-b', tmp + '.gif'])
    for e in ('.mp4', '.gif'): shutil.copy(tmp + e, base + e)
    return name(k, nm), round(len(c.keep) / 30, 1), os.path.getsize(base + '.mp4') // 1024, os.path.getsize(base + '.gif') // 1024


def gif(a):
    """the GIF alone (540 wide, 15 fps, as make's): the frames straight into the palette pass, no MP4 or still"""
    load(a[0]); k, title, nm, out = a[1:]; c = Clip(k, title); base = os.path.join(out, name(k, nm)); tmp = '/tmp/duo_reel_por_%s' % k; W, H = CFG['_size']
    # a clip's `keep` colours, as squares on the palette's copy of the frames only, every other frame (it counts what changes)
    sw = ''.join("drawbox=x=%d:y=0:w=24:h=24:color=0x%s:t=fill:enable='mod(n,2)'," % (24 * i, v) for i, v in enumerate(CFG.get('keep', {}).get(k, [])))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-vf', 'fps=15,scale=540:-1:flags=lanczos,split[a][b];[a]' + sw + 'palettegen=max_colors=224:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', tmp + '.gif'], stdin=subprocess.PIPE)
    for i in c.keep: ff.stdin.write(c.frame(i).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit('%s: the GIF encode failed (%d)' % (k, ff.returncode))
    if shutil.which('gifsicle'): subprocess.call(['gifsicle', '-O3', '--lossy=60', '-b', tmp + '.gif'])
    shutil.copy(tmp + '.gif', base + '.gif')
    return name(k, nm), round(len(c.keep) / 30, 1), os.path.getsize(base + '.gif') // 1024


def gifstill(a):
    """the GIF and the still PNG, no MP4 (Portrait of Ruin Dual's all-features reel, 2026-12-10: the user's "Include png
    and gif, no mp4 file, except for the combination reel")"""
    r = gif(a); k, title, nm, out = a[1:]; c = Clip(k, title)
    c.at(c.m.get('still', .5)).save(os.path.join(out, name(k, nm)) + '.png'); return r


def title_card():
    W, H = CFG['_size']; bw, bh = CFG['_b']; im = backdrop(''); gold = [min(255, v + 10) for v in CFG.get('gold', [245, 200, 74])]; im.paste((10, 8, 18), [M, M, M + TW, M + TH])
    sc = 15
    while sc > 4 and lettering(CFG['title'], sc, gold).width > TW - 120: sc -= 1
    t = lettering(CFG['title'], sc, gold); s = lettering(CFG['title'], sc, [70, 40, 10]); x, y = (W - t.width) // 2, M + (TH - t.height) // 2; im.paste(s, (x + 10, y + 12), s); im.paste(t, (x, y), t)
    lx, ly = (W - bw) // 2, M + TH + HINGE; im.paste((24, 17, 46), [lx, ly, lx + bw, ly + bh]); top = 90
    if CFG.get('title_picture'):                           # e.g. the Link's quiet picture, already at its own shape
        p = Image.open(CFG['title_picture']).convert('RGBA'); k = min((bw - 180) / p.width, (bh - 320) / p.height); p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS); im.paste(p, (lx + (bw - p.width) // 2, ly + top), p); top += p.height
    u = lettering(CFG.get('subtitle', ''), 4, gold) if CFG.get('subtitle') else None
    if u: im.paste(u, (lx + (bw - u.width) // 2, ly + top + (bh - top - u.height) // 2), u)
    im.save('/tmp/duo_reel_title.png'); return '/tmp/duo_reel_title.png'


def reel(out):
    """The title card (2.2 s), then every clip, 0.5 s cross-fades, mixed here from the clips' own frames into one
    encoder. (ffmpeg's xfade over the fourteen clip MP4s decoded them all at once and queued the later ones: about
    20 GB, so with 13 clips it ran out of memory partway and lost data in a clip's input.)"""
    cl = [tuple(c) for c in CFG['clips']]; p = title_card(); W, H = CFG['_size']; F = 15; n = 0
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '/tmp/duo_reel_all.mp4'], stdin=subprocess.PIPE)
    t = Image.open(p).convert('RGB'); parts = [(66, lambda j: t)] + [(len(c.keep), lambda j, c=c: c.frame(c.keep[j])) for c in (Clip(k, title) for k, title, nm in cl)]
    held = []                                              # the last F frames of the part before, to mix with the next part's first F
    for x, (cnt, frame) in enumerate(parts):
        nxt = []
        for j in range(cnt):
            im = frame(j)
            if j < len(held): im = Image.blend(held[j], im, (j + 1) / (F + 1))
            if x < len(parts) - 1 and j >= cnt - F: nxt.append(im); continue
            ff.stdin.write(im.tobytes()); n += 1
        held = nxt
    ff.stdin.close()
    if ff.wait(): raise SystemExit('the reel encode failed (%d)' % ff.returncode)
    o = os.path.join(out, '00 %s - showcase reel.mp4' % CFG['title'])
    shutil.copy('/tmp/duo_reel_all.mp4', o); print(o, os.path.getsize(o) // 1024, 'KB', round(n / 30, 1), 's')
    W, H = CFG['_size']; w = 296; h = w * H // W; S = Image.new('RGB', (6 * 300, len(cl) * (h + 10)), (14, 11, 26))
    for r, (k, title, nm) in enumerate(cl):                # each row: the still, then five moments
        c = Clip(k, title); S.paste(c.at(c.m.get('still', .5)).resize((w, h), Image.LANCZOS), (2, r * (h + 10) + 5))
        for j in range(5): S.paste(c.at((j + .5) / 5).resize((w, h), Image.LANCZOS), ((j + 1) * 300 + 2, r * (h + 10) + 5))
    if CFG.get('overview') == 'png': S.save(os.path.join(out, '00 Overview.png'), optimize=True)   # PNG and GIF only
    else: S.save(os.path.join(out, '00 Overview.jpg'), quality=90)


if __name__ == '__main__':
    cmd, cfg, out = sys.argv[1:4]; load(cfg); os.makedirs(out, exist_ok=True); jobs = [(cfg, k, t, nm, out) for k, t, nm in CFG['clips'] if not sys.argv[4:] or k in sys.argv[4:]]
    if cmd == 'reel': reel(out)
    else:
        with Pool(2 if cmd == 'make' else 4) as p:             # one x264 'slow' encode of a 2000x2240 frame holds about 2.2 GB: four at once ran WSL's 12 GB out (the kernel killed ffmpeg, seen as BrokenPipe)
            for r in p.imap_unordered({'sheet': sheet, 'make': make, 'gif': gif, 'gifstill': gifstill}[cmd], jobs): print(r, flush=True)
