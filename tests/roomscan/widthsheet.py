#!/usr/bin/env python3
"""widthsheet.py BIG SMALL OUTDIR KEY:K ... (0.36): per shot, a sheet: the narrow picture, the wide picture's same
columns, their difference in red, and the game's own screen; 3x. Game art: OUTDIR in Renders only."""
import glob, json, os, sys
import numpy as np
from PIL import Image

big, small, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
def shots(w):
    d = {}
    for f in glob.glob(os.path.join(w, 'res', '*.json')):
        for s in json.load(open(f)):
            d['%s:%d' % (s['key'], s['k'])] = s
    return d
B, S = shots(big), shots(small)
def png(w, s, game=False):
    return Image.open(os.path.join(w, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))).convert('RGB')
for want in sys.argv[4:]:
    s, b = S[want], B[want]
    ws, wb, g = png(small, s), png(big, b), png(small, s, True)
    e, E = (ws.size[0] - 256) // 2, (wb.size[0] - 256) // 2
    d = (s['shift'] - e) - (b['shift'] - E)
    crop = wb.crop((d, 0, d + ws.size[0], 192))
    a, c = np.asarray(ws, dtype=np.int16), np.asarray(crop, dtype=np.int16)
    m = (np.abs(a - c).sum(axis=-1) > 0)
    diff = (np.asarray(ws) // 3).copy()
    diff[m] = (255, 0, 0)
    W = ws.size[0]
    sheet = Image.new('RGB', (W * 2 + 8, 192 * 2 + 8), (50, 50, 50))
    sheet.paste(ws, (0, 0)); sheet.paste(crop, (W + 8, 0))
    sheet.paste(Image.fromarray(diff), (0, 200)); sheet.paste(g, (W + 8 + e, 200))
    sheet = sheet.resize((sheet.size[0] * 3, sheet.size[1] * 3), Image.NEAREST)
    name = want.replace(':', '_') + '.png'
    sheet.save(os.path.join(out, name))
    print(name, 'diff px', int(m.sum()), 'shift', s['shift'], b['shift'], 'rates', s.get('rate'))
