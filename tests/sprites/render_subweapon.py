#!/usr/bin/env python3
"""Draw the MASTERY-tab picture of one of Jonathan's 23 masterable sub-weapons from a
Castlevania: Portrait of Ruin (USA, ACBE) ROM.

Usage:  python3 -I render_subweapon.py rom.nds SKILL_INDEX out.png [--mastered] [--frame N] [--nocrop]
        python3 -I render_subweapon.py rom.nds --sheet out.png      (all 23, with names, for review)
  SKILL_INDEX  0x0A-0x26 (a skill with a non-zero "SP to master")
  --mastered   draw the frame the game uses once the sub-weapon is mastered (where it differs)
  --frame N    draw frame N of the skill's effect sprite instead of the picked one
  --nocrop     skip the extra crop (only Javelin has one)

How (research/por-sprites.md 4.6):
  skill +4 "Sprite" byte s  ->  skill GFX entry 0x0221ED18 + (s-1)*16   (1-based; game code ov0 0x022157C8)
  entry: u16 GFX asset index, u16 sprite asset index, u32 GFX wrapper (ov7), u32 0, u32 palette (ov7)
  one 4bpp 128x128 LINEAR page, a /so/p_*.dat sprite file, 16-colour palettes, every part on page 0.
  Rocket Slash draws nothing of its own (it is Jonathan's dash), so its picture is a frame of
  Jonathan's own player sprite (player list 0x0221E7F4).
The frame numbers in PICKS were read from each skill's code (overlay 0) and picked by eye.
Nothing from the game is embedded here: every byte comes from the ROM you pass in.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_enemy as R  # noqa: E402

SKILL_TABLE = 0x020E3CFC        # arm9, 0x18 bytes per skill, +4 = skill GFX entry + 1 (0 = none)
SKILL_SIZE = 0x18
SKILL_EXTRA = 0x020E3B14        # arm9, 6 bytes per skill, u16 +2 = SP to master
SKILL_GFX_LIST = 0x0221ED18     # overlay 0, 0x29 entries x 16 bytes
PLAYER_LIST = 0x0221E7F4        # overlay 0, 88 bytes per player; Jonathan = player 0
SKILL_NAME_TEXT = 0x3E6

# skill: (frame, mastered frame, extra)    -- frames of the skill's own effect sprite
#   normal/mastered = what the skill's code draws at mastery level 1 / 2 (entity +0x11E).
#   'frame' is the picture; where it is not the game's normal frame the comment says why.
PICKS = {
    0x0A: (15, 16, {}),             # Knife          frame = level + 0x0E
    0x0B: (4, 6, {}),               # Axe            frame = (level-1)*2 + 4
    0x0C: (0, 2, {}),               # Cross          frame = (level-1)*2
    0x0D: (1, 0, {}),               # Holy Water     game throws frame 0 (8x10); frame 1 is the same bottle at 10x15 [MINE]
    0x0E: (13, 14, {}),             # Bible          frame = level + 0x0C
    0x0F: (17, 18, {'crop_right': 32}),  # Javelin   frame = level + 0x10; 77x8, keep the head end [MINE]
    0x10: (8, 8, {}),               # Ricochet Rock  anim 0 = frames 8-11 (a glowing stone)
    0x11: (0, 1, {}),               # Boomerang      frame = level - 1
    0x12: (2, 3, {}),               # Bwaka Knife    frame = level + 1
    0x13: (6, 7, {}),               # Shuriken       frame = level + 5
    0x14: (8, 11, {}),              # Yagyu Shuriken anim level-1: anim 0 = 8-10, anim 1 = 11-13
    0x15: (0, 0, {}),               # Discus         single-frame sprite
    0x16: (0, 0, {}),               # Kunimitsu      frame 0
    0x17: (1, 1, {}),               # Kunai          frame 1
    0x18: (8, 9, {}),               # Paper Airplane frame 8; mastered: random anim 1-3 (riders; 9, 12, 15)
    0x19: (2, 2, {}),               # Cream Pie      frame 2 (3-7 = splat)
    0x1A: (1, 1, {}),               # Crossbow       anim 0 = 1 1 1 2 2 3 3 4 5 ...; 0 = the bolt
    0x1B: (14, 14, {}),             # Dart           random frame 14-16 (red/blue/green); 19 = dartboard
    0x1C: (17, 18, {}),             # Grenade        frame = level + 0x10
    0x1D: (4, 5, {}),               # Steel Ball     frame = level + 3
    0x22: (5, 5, {}),               # Wrecking Ball  game: level + 3 like Steel Ball; spiked ball picked [MINE]
    0x25: (0, 0, {}),               # Aura Blast     no weapon: anim 0 flames (0-3) + anim 1 crescents (4-12)
    0x26: (404, 404, {'player': 0, 'player_state': 0x2C}),  # Rocket Slash: Jonathan's dash pose [MINE]
}


def skill_gfx_entry(rom, skill):
    """(gfx asset index, sprite asset index, gfx wrapper ptr, palette ptr) or None."""
    s = rom.read(SKILL_TABLE + skill * SKILL_SIZE + 4, 1)[0]
    if s == 0:
        return None
    e = rom.read(SKILL_GFX_LIST + (s - 1) * 16, 16)
    return R.u16(e, 0), R.u16(e, 2), R.u32(e, 4), R.u32(e, 12)


def sources(rom, skill):
    """What to draw for this skill: pages (GfxPage list), palette list, outline fix, sprite, label."""
    rom.reset_loaded()                     # arm9 + overlays 0, 5, 6, 7, 8 (0 and 7 are what we need)
    extra = PICKS[skill][2]
    if 'player' in extra:
        p = rom.read(PLAYER_LIST + extra['player'] * 88, 88)
        gfx_list, sprite_ptr, pal_ptr = R.u32(p, 0), R.u32(p, 4), R.u32(p, 8)
        pages = [R.GfxPage(rom, g) for g in R.unpack_gfx_pointer_list(rom, gfx_list)]
        outline = (R.u16(p, 0x42), R.u16(p, 0x44))       # outline colour index, BGR555 colour
        sprite = R.Sprite(rom, sprite_ptr)
        label = '%s (player %d)' % (sprite.source, extra['player'])
        return pages, pal_ptr, outline, sprite, label
    ga, sa, wrapper, pal_ptr = skill_gfx_entry(rom, skill)
    page = R.GfxPage(rom, wrapper)         # == rom.assets[ga]['ptr']; data = the asset's own file
    sprite = R.Sprite(rom, rom.assets[sa]['ptr'])
    label = '%s + %s' % (rom.assets[sa]['path'], rom.assets[ga]['path'])
    return [page], pal_ptr, None, sprite, label


def compose(pages, palettes, sprite, frame_index):
    """Draw one frame (parts last-to-first, so the first part is on top), cropped to opaque pixels.
    Returns (W, H, rgba bytearray, colour indexes used)."""
    slots = []                              # a 256-px page takes 4 slots (renderer.rb:1377-1382)
    for pg in pages:
        slots.append(pg)
        for _ in range((pg.canvas_width // 0x10 - 1) * 3):
            slots.append(None)
    parts = sprite.frames[frame_index]['parts']
    if not parts:
        raise R.ConversionError('frame %d has no parts' % frame_index)
    x0 = min(p.x for p in parts)
    y0 = min(p.y for p in parts)
    W = max(p.x + p.w for p in parts) - x0
    H = max(p.y + p.h for p in parts) - y0
    img = bytearray(W * H * 4)
    used = set()
    for part in reversed(parts):
        pg = slots[part.page]
        pal = palettes[part.pal]
        w = min(part.w, pg.width - part.gx)
        h = min(part.h, pg.width - part.gy)
        for yy in range(h):
            sy = part.gy + (h - 1 - yy if part.vflip else yy)
            for xx in range(w):
                sx = part.gx + (w - 1 - xx if part.hflip else xx)
                c = pg.pixel(sx, sy)                 # linear 4bpp page, low nibble = even x
                if c == 0:
                    continue                         # colour 0 is transparent
                used.add((part.pal, c))
                o = ((part.y - y0 + yy) * W + (part.x - x0 + xx)) * 4
                img[o:o + 4] = bytes((pal[c][0], pal[c][1], pal[c][2], 255))
    W, H, img = R.crop_to_content(W, H, img)
    return W, H, img, used


def crop_right(W, H, img, keep):
    """Keep the right-most `keep` columns (the head end of a long weapon pointing right)."""
    if W <= keep:
        return W, H, img
    out = bytearray(keep * H * 4)
    for y in range(H):
        out[y * keep * 4:(y + 1) * keep * 4] = img[(y * W + W - keep) * 4:(y * W + W) * 4]
    return R.crop_to_content(keep, H, out)


def render_subweapon(rom, skill, mastered=False, frame=None, nocrop=False):
    if skill not in PICKS:
        raise ValueError('skill %02X is not one of the 23 masterable sub-weapons' % skill)
    pick, mpick, extra = PICKS[skill]
    if frame is None:
        frame = mpick if mastered else pick
    pages, pal_ptr, outline, sprite, label = sources(rom, skill)
    palettes = R.read_palettes(rom, pal_ptr, 16)        # every page here is 4bpp: 16-colour rows
    if outline is not None:                             # the game recolours the player's outline index
        idx, col = outline
        palettes[0][idx] = R.bgr555(col)
    W, H, img, used = compose(pages, palettes, sprite, frame)
    if 'crop_right' in extra and not nocrop and frame == pick:
        W, H, img = crop_right(W, H, img, extra['crop_right'])
    info = {'frame': frame, 'nframes': len(sprite.frames), 'label': label, 'palette': pal_ptr,
            'pals': sorted(set(p for p, _ in used)), 'colours': sorted(used),
            'pages': sorted(set(p.page for p in sprite.frames[frame]['parts'])),
            'flips': sorted(set((p.hflip, p.vflip) for p in sprite.frames[frame]['parts']))}
    return W, H, img, info


def masterable(rom):
    rom.reset_loaded()
    out = []
    for i in range(0x0A, 0x27):
        if R.u16(rom.read(SKILL_EXTRA + 6 * i, 6), 2) != 0:
            out.append(i)
    return out


def sheet(rom, path):
    from PIL import Image, ImageDraw
    skills = masterable(rom)
    rows = []
    for s in skills:
        name = R.text(rom, SKILL_NAME_TEXT + s)
        W, H, img, info = render_subweapon(rom, s)
        pic = Image.frombytes('RGBA', (W, H), bytes(img))
        mW, mH, mimg, _ = render_subweapon(rom, s, mastered=True)
        mpic = Image.frombytes('RGBA', (mW, mH), bytes(mimg))
        rows.append((s, name, pic, mpic, info))
    S = 2
    cell = 34
    colw = [210, 210, 60, 210]
    rowh = max(max(r[2].height, r[3].height) * S for r in rows)
    rowh = max(rowh, 40) + 6
    half = (len(rows) + 1) // 2
    blockw = sum(colw)
    img = Image.new('RGBA', (blockw * 2 + 20, 22 + half * rowh), (34, 34, 46, 255))
    d = ImageDraw.Draw(img)
    for b in range(2):
        bx = b * (blockw + 20)
        d.text((bx + 4, 4), 'skill / name', fill=(255, 255, 160, 255))
        d.text((bx + colw[0] + 4, 4), 'picture x2', fill=(255, 255, 160, 255))
        d.text((bx + colw[0] + colw[1] + 4, 4), 'in 32px', fill=(255, 255, 160, 255))
        d.text((bx + colw[0] + colw[1] + colw[2] + 4, 4), 'mastered x2', fill=(255, 255, 160, 255))
    for n, (s, name, pic, mpic, info) in enumerate(rows):
        bx = (n // half) * (blockw + 20)
        by = 22 + (n % half) * rowh
        d.rectangle((bx, by, bx + blockw - 1, by + rowh - 2), fill=(52, 52, 68, 255))
        d.text((bx + 4, by + 4), '%02X %s' % (s, name), fill=(255, 255, 255, 255))
        d.text((bx + 4, by + 18), 'frame %d  %dx%d' % (info['frame'], pic.width, pic.height),
               fill=(190, 190, 210, 255))
        big = pic.resize((pic.width * S, pic.height * S), Image.NEAREST)
        if big.width > colw[1] - 8:
            big = pic.copy()
        img.alpha_composite(big, (bx + colw[0] + 4, by + (rowh - big.height) // 2))
        # 32x32 box preview: shrink (area average) only if bigger than the box
        small = pic
        k = min(1.0, 32.0 / pic.width, 32.0 / pic.height)
        if k < 1.0:
            small = pic.resize((max(1, round(pic.width * k)), max(1, round(pic.height * k))), Image.BOX)
        bx2 = bx + colw[0] + colw[1] + 4
        by2 = by + (rowh - cell) // 2
        d.rectangle((bx2, by2, bx2 + cell - 1, by2 + cell - 1), outline=(90, 90, 110, 255))
        img.alpha_composite(small, (bx2 + 1 + (32 - small.width) // 2, by2 + 1 + (32 - small.height) // 2))
        mbig = mpic.resize((mpic.width * S, mpic.height * S), Image.NEAREST)
        if mbig.width > colw[3] - 8:
            mbig = mpic.copy()
        img.alpha_composite(mbig, (bx + colw[0] + colw[1] + colw[2] + 4, by + (rowh - mbig.height) // 2))
    img.save(path)


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[1] == '--sheet':
        rom = R.Rom(a[0])
        sheet(rom, a[2])
        print('wrote ' + a[2])
        return
    if len(a) < 3:
        print(__doc__)
        sys.exit(1)
    rom = R.Rom(a[0])
    skill, out = int(a[1], 0), a[2]
    frame = int(a[a.index('--frame') + 1], 0) if '--frame' in a else None
    W, H, img, info = render_subweapon(rom, skill, '--mastered' in a, frame, '--nocrop' in a)
    R.save_png(out, W, H, img)
    print('%02X %s: %s frame %d/%d, palette %08X rows %s, pages %s, flips %s, %dx%d' % (
        skill, R.text(rom, SKILL_NAME_TEXT + skill), info['label'], info['frame'], info['nframes'],
        info['palette'], info['pals'], info['pages'], info['flips'], W, H))


if __name__ == '__main__':
    main()
