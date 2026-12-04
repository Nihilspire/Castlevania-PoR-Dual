#!/usr/bin/env python3
"""Render every enemy (0-154) to out/NNN.png and build a labelled contact sheet.

Usage:  python3 -I render_all.py rom.nds [--bestiary]
  default     : sprite frames (DSVEdit recipe) -> out/NNN.png, sheet.png
  --bestiary  : the bestiary pictures (f_rireNN.dat) -> out/bNNN.png, sheet_bestiary.png
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_enemy as R  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rom = R.Rom(sys.argv[1])
    best = '--bestiary' in sys.argv
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    cell_w, cell_h, cols = 120, 132, 12
    rows = (R.ENEMY_COUNT + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cell_w, rows * cell_h), (40, 40, 48, 255))
    draw = ImageDraw.Draw(sheet)
    ok, fails = 0, []
    log = []
    for eid in range(R.ENEMY_COUNT):
        name = R.enemy_name(rom, eid)
        cx, cy = (eid % cols) * cell_w, (eid // cols) * cell_h
        try:
            if best:
                W, H, img = R.render_bestiary(rom, eid)
                path = os.path.join(HERE, 'out', 'b%03d.png' % eid)
                desc = 'bestiary'
            else:
                W, H, img, res = R.render_enemy(rom, eid)
                path = os.path.join(HERE, 'out', '%03d.png' % eid)
                desc = '%s; %s f%d/%d; %d gfx; pal %08X+%d' % (
                    res['how'], res['sprite_source'], res['frame'], res['nframes'],
                    len(res['gfx']), res['palette'], res['palette_offset'])
            R.save_png(path, W, H, img)
            im = Image.frombytes('RGBA', (W, H), bytes(img))
            scale = min((cell_w - 4) / max(W, 1), (cell_h - 18) / max(H, 1))
            if scale >= 2:
                scale = int(scale) if scale < 3 else 2
            elif scale > 1:
                scale = 1
            nw, nh = max(1, int(W * scale)), max(1, int(H * scale))
            im = im.resize((nw, nh), Image.NEAREST)
            sheet.alpha_composite(im, (cx + (cell_w - nw) // 2, cy + 14 + (cell_h - 18 - nh) // 2))
            ok += 1
            log.append('%03d %02X %-20s OK  %dx%d  %s' % (eid, eid, name, W, H, desc))
        except Exception as e:  # noqa: BLE001
            fails.append((eid, name, str(e)))
            draw.rectangle([cx + 2, cy + 14, cx + cell_w - 3, cy + cell_h - 3], outline=(200, 60, 60, 255))
            log.append('%03d %02X %-20s FAIL %s' % (eid, eid, name, e))
            if '-v' in sys.argv:
                traceback.print_exc()
        draw.text((cx + 2, cy + 1), '%02X %s' % (eid, name[:17]), fill=(230, 230, 230, 255))
    out = os.path.join(HERE, 'sheet_bestiary.png' if best else 'sheet.png')
    sheet.save(out)
    with open(os.path.join(HERE, 'render_log_bestiary.txt' if best else 'render_log.txt'), 'w') as f:
        f.write('\n'.join(log) + '\n')
    print('rendered %d / %d' % (ok, R.ENEMY_COUNT))
    for eid, name, err in fails:
        print('FAIL %02X %s: %s' % (eid, name, err))
    print('sheet:', out)


if __name__ == '__main__':
    main()
