#!/usr/bin/env python3
"""Render a Portrait of Ruin (USA, ACBE) item or skill icon from the ROM.

Usage:  python3 -I render_icon.py rom.nds KIND INDEX out.png [--hud]
  KIND   consumable | weapon | body | head | legs | accessory | skill | icon
         (an item KIND takes the local index in that table; "icon" takes a raw icon field
          value, e.g. 0x0040 or 0x1042 = icon 0x42 with palette 2)
  --hud  for KIND=skill: draw the HUD quickswap icon from the common sprite instead (only
         Richter/Maria/Old Axe Armor subweapons have one)

Follows DSVEdit @ d252b042 (see research/por-sprites.md):
  generic_editable.rb:295-316  icon field = icon index (bits 0-10) + palette (bits 11-15)
  renderer.rb:1548-1605        16x16 icons, 64 per /sc/f_itemNN.dat page, 1-D tiles, palette list 0x022C2B14
  entity_layer_item.rb:370-380 skills have no icon field: subweapon 0x40 pal 0, dual crush 0x41 pal 0,
                               spell 0x42 pal 2, relic 0x43 pal 0
and the game's own code (checked by disassembly): arm9 0x0202C62C (icon tiles), ov0 0x021E37C4
(skill -> icon), ov0 0x021FD464 (HUD quickswap icon frame).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_enemy as R  # noqa: E402

ITEM_ICONS_PALETTE_POINTER = 0x022C2B14      # overlay 7
ITEM_TABLES = {                              # kind: (RAM address, count, entry size)
    'consumable': (0x020E2724, 96, 12),
    'weapon': (0x020E3114, 73, 32),
    'body': (0x020E2BA4, 58, 24),
    'head': (0x020E1FA4, 38, 24),
    'legs': (0x020E1CEC, 29, 24),
    'accessory': (0x020E2334, 42, 24),
}
SKILL_TABLE, SKILL_COUNT, SKILL_SIZE = 0x020E3CFC, 108, 24
# Quickswap subweapon lists (RAM Map:1068-1075): 7 players x {u16 count, u16 first icon frame, u32 list}
QUICKSWAP_LISTS = 0x0221E3F4
COMMON_SPRITE = 0x022B36E8
COMMON_GFX_LIST = 0x020BFF24
COMMON_PALETTE = 0x022B7660


SKILL_KIND_STARTS = 0x0221ECF4      # overlay 0: 4 u32 first-skill-index per kind [0x00, 0x51, 0x5C, 0x5C]


def skill_kind(rom, skill_index):
    """Game function 0x02215634: 0 = subweapon/spell, 1 = dual crush, 3 = relic."""
    starts = [rom.r32(SKILL_KIND_STARTS + k * 4) for k in range(4)]
    for k in range(1, 4):
        if skill_index < starts[k]:
            return k - 1
    return 3


def skill_icon_field(rom, skill_index):
    """The icon a skill gets in menus/pickups, as an icon field value, or None.
    Game code ov0:0x021E37C4 builds a fake item for the skill:
      kind 0 and (skill byte +6 >> 2) & 3 == 0 -> icon 0x40, palette 0   (subweapon)
      kind 0 and (skill byte +6 >> 2) & 3 == 1 -> icon 0x42, palette 2   (spell, 'is spell' bit 0x04)
      kind 0 otherwise                          -> no icon
      kind 1 -> icon 0x41, palette 0 (dual crush);  kind 3 -> icon 0x43, palette 0 (relic)
    DSVEdit's pickup preview (entity_layer_item.rb:370-380) uses the same icons by index range."""
    k = skill_kind(rom, skill_index)
    if k == 0:
        flags = rom.read(SKILL_TABLE + skill_index * SKILL_SIZE + 6, 1)[0]
        sub = (flags >> 2) & 3
        if sub == 0:
            return 0x40 | (0 << 11)
        if sub == 1:
            return 0x42 | (2 << 11)
        return None
    if k == 1:
        return 0x41 | (0 << 11)
    if k == 3:
        return 0x43 | (0 << 11)
    return None


ICON_PAGE_ASSETS = 0x020DF264       # arm9: 6 u32 asset indexes (game: LoadItemIconGFXPage 0x0202CC60)


def icon_pages(rom):
    """The 6 icon pages (/sc/f_item00.dat .. f_item05.dat), each via its GFX wrapper (asset pointer).
    DSVEdit finds them by file name (renderer.rb:1584-1605); the game reads asset indexes here."""
    pages = []
    for k in range(6):
        asset = rom.assets[rom.r32(ICON_PAGE_ASSETS + k * 4)]
        pages.append(R.GfxPage(rom, asset['ptr']))
    return pages


def render_icon_field(rom, value):
    rom.reset_loaded()                       # overlay 7 (palette, GFX wrappers) is a constant overlay
    icon = value & 0x7FF
    pal_index = (value >> 11) & 0x1F
    pals = R.read_palettes(rom, ITEM_ICONS_PALETTE_POINTER, 16)
    pal = pals[pal_index] if pal_index < len(pals) else pals[0]
    pages = icon_pages(rom)
    page = pages[icon // 64]
    k = icon % 64
    # The page is 8x8 4bpp tiles laid out 16 per row (128x128). Icon k is the 16x16 block at
    # column k%8, row k//8, i.e. tiles (2r)*16+2c, +1, (2r+1)*16+2c, +1.
    W = H = 16
    img = bytearray(W * H * 4)
    for y in range(16):
        for x in range(16):
            col = (k % 8) * 2 + x // 8
            row = (k // 8) * 2 + y // 8
            b = page.data[(row * 16 + col) * 32 + (y % 8) * 4 + (x % 8) // 2]
            c = (b >> 4) if (x & 1) else (b & 0x0F)
            if c:
                o = (y * W + x) * 4
                img[o:o + 4] = bytes((pal[c][0], pal[c][1], pal[c][2], 255))
    return W, H, img


def item_icon_field(rom, kind, index):
    addr, count, size = ITEM_TABLES[kind]
    if index >= count:
        raise ValueError('index out of range')
    return R.u16(rom.read(addr + index * size, 4), 2)      # +0 u16 item id, +2 u16 icon


def hud_icon_frame(rom, skill_index):
    """Common-sprite frame of a quickswap subweapon icon, or None. First matching player list wins.
    Game code ov0:0x021FD464-0x021FD4FC: frame = first_icon_frame + position in the list,
    except player 6 (Old Axe Armor) at position > 0 -> hardcoded frame 0x152."""
    for p in range(7):
        e = rom.read(QUICKSWAP_LISTS + p * 8, 8)
        n, first, lst = R.u16(e, 0), R.u16(e, 2), R.u32(e, 4)
        for k in range(n):
            if R.u16(rom.read(lst + k * 2, 2), 0) == skill_index:
                if p == 6 and k != 0:
                    return 0x152
                return first + k
    return None


def render_hud_icon(rom, skill_index):
    f = hud_icon_frame(rom, skill_index)
    if f is None:
        raise ValueError('skill %02X has no quickswap HUD icon' % skill_index)
    rom.reset_loaded()
    res = {'gfx': R.unpack_gfx_pointer_list(rom, COMMON_GFX_LIST), 'palette': COMMON_PALETTE,
           'palette_offset': 0, 'sprite': COMMON_SPRITE}
    W, H, img, _, _ = R.render_frame(rom, res, f)
    return R.crop_to_content(W, H, img)


def main():
    a = sys.argv[1:]
    if len(a) < 4:
        print(__doc__)
        sys.exit(1)
    rom = R.Rom(a[0])
    kind, index, out = a[1], int(a[2], 0), a[3]
    if kind == 'skill' and '--hud' in a:
        W, H, img = render_hud_icon(rom, index)
        R.save_png(out, W, H, img)
        print('skill %02X %s: HUD frame %X' % (index, R.text(rom, 0x3E6 + index), hud_icon_frame(rom, index)))
        return
    if kind == 'skill':
        value = skill_icon_field(rom, index)
        name = R.text(rom, 0x3E6 + index)
        if value is None:
            print('skill %02X %s: no menu icon' % (index, name))
            sys.exit(2)
    elif kind == 'icon':
        value, name = index, ''
    else:
        value = item_icon_field(rom, kind, index)
        item_id = R.u16(rom.read(ITEM_TABLES[kind][0] + index * ITEM_TABLES[kind][2], 2), 0)
        name = R.text(rom, 0x0C + item_id)
    W, H, img = render_icon_field(rom, value)
    R.save_png(out, W, H, img)
    print('%s %02X %s: icon %03X palette %d' % (kind, index, name, value & 0x7FF, value >> 11))


if __name__ == '__main__':
    main()
