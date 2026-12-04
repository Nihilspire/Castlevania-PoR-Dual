#!/usr/bin/env python3
"""Contact sheet of every skill's icons -> skill_icons.png (local only).
Each cell: skill index + name, the menu/pickup icon (game: ov0 0x021E37C4), and the HUD
quickswap icon from the common sprite where one exists (Richter / Maria / Old Axe Armor).
Also writes item_icons.png: every item in the 6 item tables with its own icon.
Usage: python3 -I render_skill_icons.py rom.nds"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_enemy as R  # noqa: E402
import render_icon as I  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
rom = R.Rom(sys.argv[1])


def to_img(W, H, img, scale):
    return Image.frombytes('RGBA', (W, H), bytes(img)).resize((W * scale, H * scale), Image.NEAREST)


cw, ch, cols = 150, 64, 6
rows = (I.SKILL_COUNT + cols - 1) // cols
sheet = Image.new('RGBA', (cols * cw, rows * ch), (40, 40, 48, 255))
d = ImageDraw.Draw(sheet)
n_menu = n_hud = 0
for s in range(I.SKILL_COUNT):
    x0, y0 = (s % cols) * cw, (s // cols) * ch
    d.text((x0 + 2, y0 + 1), '%02X %s' % (s, R.text(rom, 0x3E6 + s)[:20]), fill=(230, 230, 230, 255))
    v = I.skill_icon_field(rom, s)
    if v is not None:
        sheet.alpha_composite(to_img(*I.render_icon_field(rom, v), 2), (x0 + 4, y0 + 16))
        d.text((x0 + 40, y0 + 18), 'menu %X/p%d' % (v & 0x7FF, v >> 11), fill=(160, 160, 170, 255))
        n_menu += 1
    f = I.hud_icon_frame(rom, s)
    if f is not None:
        W, H, img = I.render_hud_icon(rom, s)
        sheet.alpha_composite(to_img(W, H, img, 2), (x0 + 110, y0 + 16))
        d.text((x0 + 40, y0 + 32), 'HUD fr %X' % f, fill=(160, 200, 160, 255))
        n_hud += 1
sheet.save(os.path.join(HERE, 'skill_icons.png'))
print('skills: %d with a menu icon, %d with a HUD quickswap icon' % (n_menu, n_hud))

# items
items = []
for kind, (addr, count, size) in I.ITEM_TABLES.items():
    for i in range(count):
        items.append((kind, i))
cw, ch, cols = 120, 40, 12
rows = (len(items) + cols - 1) // cols
sheet = Image.new('RGBA', (cols * cw, rows * ch), (40, 40, 48, 255))
d = ImageDraw.Draw(sheet)
for j, (kind, i) in enumerate(items):
    x0, y0 = (j % cols) * cw, (j // cols) * ch
    v = I.item_icon_field(rom, kind, i)
    item_id = R.u16(rom.read(I.ITEM_TABLES[kind][0] + i * I.ITEM_TABLES[kind][2], 2), 0)
    sheet.alpha_composite(to_img(*I.render_icon_field(rom, v), 2), (x0 + 2, y0 + 4))
    d.text((x0 + 38, y0 + 4), R.text(rom, 0x0C + item_id)[:13], fill=(230, 230, 230, 255))
    d.text((x0 + 38, y0 + 18), '%s %X p%d' % (kind[:4], v & 0x7FF, v >> 11), fill=(150, 150, 160, 255))
sheet.save(os.path.join(HERE, 'item_icons.png'))
print('items:', len(items))
