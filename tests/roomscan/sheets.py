#!/usr/bin/env python3
"""sheets.py WORK ROOMS.json OUTDIR [--per 16] [--flagged-only]: contact sheets of a scan, per area.

Each room one row: its left end, middle and right end on the middle screen row (the shots checkshots.py
marked `sheet`), at full size, under a label (area:sector:room, sector name, size in screens, the flags of
any of its shots). A flagged shot gets a red frame, the room's label is red when any shot is flagged.
Pages of --per rooms: OUTDIR/A<area>_<name>_<page>.png. Then OUTDIR/flagged_<n>.png: every flagged shot
of the scan, wide picture beside the game's own screen, with its numbers.
The sheets are game art: write them only under ..\\Renders (never in a chat, a page or a note)."""
import glob
import json
import os
import re
import sys
from collections import defaultdict

from PIL import Image, ImageDraw

work, roomsf, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
per = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else 16
flagged_only = '--flagged-only' in sys.argv
os.makedirs(outdir, exist_ok=True)
rooms = {}
for r in json.load(open(roomsf)):
    rooms['%d:%d:%d' % (r['area'], r['sector'], r['room'])] = r
shots = []
for f in sorted(glob.glob(os.path.join(work, 'res', '*.json'))):
    shots += json.load(open(f))
truth = {}
tp = os.path.join(work, 'truth.json')
if os.path.exists(tp):
    for t in json.load(open(tp)):
        truth[(t['key'], t['k'])] = t
hud = {}
hp = os.path.join(work, 'hud.json')
if os.path.exists(hp):
    for t in json.load(open(hp)):
        hud[(t['key'], t['k'])] = t['flags']
by = defaultdict(list)
for s in shots:
    t = truth.get((s['key'], s['k']))
    if t:
        s['flags'] = sorted(set(s.get('flags', []) + t['flags']))
        s['truth'] = [t['left'], t['left_base'], t['right'], t['right_base']]
    s['flags'] = sorted(set(s.get('flags', []) + hud.get((s['key'], s['k']), [])))
    by[s['key']].append(s)


def keyf(k):
    return tuple(int(v) for v in k.split(':'))


def png(s, game=False):
    p = os.path.join(work, 'png', s['key'].split(':')[0], s['base'] + ('_game.png' if game else '.png'))
    return Image.open(p).convert('RGB') if os.path.exists(p) else None


RED, WHITE, GREY, BG = (255, 60, 60), (235, 235, 235), (150, 150, 150), (24, 24, 28)
LH = 14
areas = defaultdict(list)
for key in sorted(by, key=keyf):
    areas[keyf(key)[0]].append(key)
made = 0
for a, keys in sorted(areas.items()):
    if flagged_only:
        keys = [k for k in keys if any(s['flags'] for s in by[k])]
    name = re.sub(r'[^A-Za-z0-9]+', '', rooms.get(keys[0], {}).get('area_name', 'area')) if keys else 'area'
    for page in range(0, len(keys), per):
        ks = keys[page:page + per]
        W = 3 * (342 + 6) + 6
        rowh = LH + 192 + 10
        sheet = Image.new('RGB', (W, len(ks) * rowh + 6), BG)
        d = ImageDraw.Draw(sheet)
        y = 4
        for key in ks:
            rs = sorted(by[key], key=lambda s: s['k'])
            info = rooms.get(key, {})
            picks = [s for s in rs if s.get('sheet')] or rs[:1]
            picks = sorted(picks, key=lambda s: s['x'])[:3]
            fl = sorted({f for s in rs for f in s['flags']})
            lab = '%s  %s / %s  %dx%d screens  %d shots%s' % (key, info.get('area_name', ''), info.get('sector_name', ''),
                                                            info.get('w', 0), info.get('h', 0), len(rs),
                                                            ('   FLAGS: ' + ', '.join(fl)) if fl else '')
            d.text((6, y), lab, fill=RED if fl else WHITE)
            x = 6
            for s in picks:
                im = png(s)
                if im is not None:
                    sheet.paste(im, (x, y + LH))
                    if s['flags']:
                        d.rectangle([x - 2, y + LH - 2, x + im.width + 1, y + LH + im.height + 1], outline=RED, width=2)
                    d.text((x + 2, y + LH + 180), 'k%d cam %s sh %d' % (s['k'], s.get('camx', '?'), s['shift']), fill=GREY)
                x += 342 + 6
            y += rowh
        out = os.path.join(outdir, 'A%02d_%s_%02d.png' % (a, name, page // per + 1))
        sheet.save(out, optimize=True)
        made += 1

# every flagged shot, wide beside game
fl = [s for key in sorted(by, key=keyf) for s in sorted(by[key], key=lambda s: s['k']) if s['flags']]
PER = 12
for page in range(0, len(fl), PER):
    ss = fl[page:page + PER]
    W = 342 + 256 + 18
    rowh = LH * 2 + 192 + 10
    sheet = Image.new('RGB', (W, len(ss) * rowh + 6), BG)
    d = ImageDraw.Draw(sheet)
    y = 4
    for s in ss:
        info = rooms.get(s['key'], {})
        d.text((6, y), '%s k%d  %s / %s  hold %d,%d  cam %s,%s  shift %d' % (s['key'], s['k'], info.get('area_name', ''), info.get('sector_name', ''),
                                                                         s['x'], s['y'], s.get('camx', '?'), s.get('camy', '?'), s['shift']), fill=WHITE)
        d.text((6, y + LH), ', '.join(s['flags']) + ('   truth %s' % ['-' if v is None else round(v, 2) for v in s['truth']] if s.get('truth') else ''), fill=RED)
        im, g = png(s), png(s, True)
        if im is not None:
            sheet.paste(im, (6, y + 2 * LH))
        if g is not None:
            sheet.paste(g, (6 + 342 + 6, y + 2 * LH))
        y += rowh
    sheet.save(os.path.join(outdir, 'flagged_%03d.png' % (page // PER + 1)), optimize=True)
    made += 1
print('sheets written: %d in %s (%d flagged shots)' % (made, outdir, len(fl)))
