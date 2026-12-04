#!/usr/bin/env python3
"""Render one enemy's still sprite frame from a Castlevania: Portrait of Ruin (USA, ACBE) ROM.

Usage:  python3 -I render_enemy.py rom.nds ENEMY_ID out.png [--frame N] [--full] [--dsvedit] [--bestiary]
  --frame N    draw sprite frame N instead of the icon frame
  --full       keep DSVEdit's canvas (bounds of every part+hitbox in the sprite) instead of cropping
  --dsvedit    exactly DSVEdit: skip ICON_FRAME_OVERRIDES and EXTRA_ENEMY_INFO (my additions)
  --bestiary   draw the game's own 64x64 bestiary picture (/sc/f_rireNN.dat) instead of a sprite frame

Follows DSVEdit (LagoLunatic/DSVEdit @ d252b042) as described in research/por-sprites.md:
  - dsvlib/nds_file_system.rb   : FNT/FAT/overlays, "loaded files" RAM model, asset list
  - dsvlib/enemy_dna.rb         : per-enemy files-to-load list + create-code scan
  - dsvlib/sprite_info.rb       : how GFX pages, palette and sprite are picked
  - dsvlib/gfx_wrapper.rb       : GFX page header and data
  - dsvlib/sprite.rb            : sprite file (/so/*.dat) and in-overlay sprite formats
  - dsvlib/renderer.rb          : palettes, GFX page decode, part composition
  - constants/por_constants.rb  : PoR addresses and per-enemy overrides

Written plainly (no clever Python) so it ports line by line to JavaScript.
Nothing from the game is embedded here: every byte comes from the ROM you pass in.
"""
import struct
import sys

# ---------------------------------------------------------------- constants (por_constants.rb)
ENEMY_DNA = 0x020BE568          # 155 entries x 0x20; +0 create code, +4 update code
ENEMY_COUNT = 155
ENEMY_FILES_TO_LOAD_LIST = 0x020CD88C   # u32 per enemy -> list of {u32 value, u32 type}
ASSET_LIST_START = 0x020CDAFC
ASSET_LIST_END = 0x020DF15B
ASSET_ENTRY_LEN = 0x20
CONSTANT_OVERLAYS = [0, 5, 6, 7, 8]
OVERLAY_FILES_WITH_SPRITE_DATA = [5, 6]
RICHTERS_LIST_OF_GFX_POINTERS = 0x0221E6B0
TEXT_LIST = 0x0221BA50          # overlay 0
ENEMY_NAME_TEXT = 0x2AC

OVERLAY_FILE_FOR_ENEMY_AI = {
    0x13: 72, 0x15: 76, 0x21: 44, 0x22: 48, 0x25: 68, 0x2A: 69, 0x2C: 62, 0x2D: 54,
    0x45: 45, 0x4E: 47, 0x51: 46, 0x52: 44, 0x55: 71, 0x5A: 77, 0x5C: 48, 0x64: 73,
    0x72: 69, 0x78: 45, 0x7A: 47, 0x7D: 75, 0x81: 43, 0x82: 50, 0x83: 49, 0x84: 67,
    0x85: 51, 0x87: 70, 0x88: 70, 0x89: 70, 0x8A: 58, 0x8B: 53, 0x8C: 56, 0x8D: 74,
    0x8E: 52, 0x8F: 59, 0x90: 64, 0x91: 63, 0x92: 63, 0x93: 55, 0x94: 60, 0x95: 57,
    0x96: 61, 0x97: 66, 0x98: 25, 0x99: 64, 0x9A: 65,
}

# init_code -1 = "no sprite". Others override which pointers are taken from the code scan.
REUSED_ENEMY_INFO = {
    0x31: {'palette_offset': 2},
    0x0F: {'init_code': -1},
    0x44: {'init_code': -1},
    0x46: {'init_code': 0x02297320, 'palette_offset': 3},
    0x4E: {'init_code': 0x022D7930},
    0x54: {'palette_offset': 1},
    0x58: {'init_code': 0x022744DC, 'gfx_sheet_ptr_index': 1, 'palette_list_ptr_index': 1},
    0x5C: {'init_code': 0x022D7918, 'palette_list_ptr_index': 1},
    0x5E: {'init_code': 0x02259EE4},
    0x63: {'init_code': 0x022630F8},
    0x72: {'init_code': 0x022D7900, 'gfx_sheet_ptr_index': 1, 'palette_list_ptr_index': 1, 'sprite_ptr_index': 1},
    0x79: {'init_code': 0x02297320, 'gfx_sheet_ptr_index': 1, 'palette_list_ptr_index': 1, 'sprite_ptr_index': 1},
    0x7A: {'init_code': 0x022D7930, 'gfx_sheet_ptr_index': 1, 'palette_list_ptr_index': 1, 'sprite_ptr_index': 1},
    0x7E: {'palette_offset': 1},
    0x98: {'gfx_wrapper': 0x0221B690, 'sprite': 0x0213DB30, 'palette': 0x022C79D0},
}

BEST_SPRITE_FRAME_FOR_ENEMY = {
    0x00: 0x1A, 0x0B: 0x07, 0x0E: 0x10, 0x11: 0x1A, 0x14: 0x08, 0x17: 0x02, 0x1A: 0x33,
    0x1B: 0x06, 0x1E: 0x0F, 0x20: 0x06, 0x21: 0x14, 0x22: 0x24, 0x25: 0x5F, 0x26: 0x03,
    0x28: 0x04, 0x29: 0x11, 0x2D: 0x27, 0x30: 0x01, 0x31: 0x12, 0x32: 0x01, 0x37: 0x11,
    0x38: 0x02, 0x3D: 0x0A, 0x3E: 0x0F, 0x3F: 0x1B, 0x40: 0x02, 0x41: 0x03, 0x42: 0x1F,
    0x43: 0x1B, 0x45: 0x0F, 0x4C: 0x11, 0x4D: 0x12, 0x52: 0x14, 0x53: 0x1B, 0x54: 0x1A,
    0x56: 0x05, 0x57: 0x1A, 0x58: 0x01, 0x5C: 0x24, 0x5E: 0x0B, 0x5F: 0x05, 0x63: 0x44,
    0x64: 0x0A, 0x67: 0x0E, 0x68: 0x1B, 0x69: 0x25, 0x6A: 0x01, 0x71: 0x0B, 0x74: 0x2D,
    0x76: 0x1A, 0x77: 0x16, 0x78: 0x0F, 0x7B: 0x2A, 0x7C: 0x0D, 0x7D: 0x01, 0x80: 0x18,
    0x81: 0x05, 0x82: 0x10, 0x8A: 0x5E, 0x8B: 0x35, 0x8C: 0x5B, 0x8D: 0x1B, 0x90: 0x19,
    0x96: 0x36, 0x9A: 0x09,
}

# NOT from DSVEdit: my picks where DSVEdit's frame (or frame 0) is not a good still of the enemy
# (checked by eye against the bestiary portraits). Used before BEST_SPRITE_FRAME_FOR_ENEMY.
ICON_FRAME_OVERRIDES = {
    0x2A: 1,     # Sand Worm: frame 0 is one body segment; 1 = the tentacle mass
    0x47: 3,     # Maneating Plant: frame 0 is the bud; 3 = open flower
    0x72: 1,     # Poison Worm: as Sand Worm
    0x87: 8,     # Fake Trevor: shared sprite p_ralf.dat, frame 0 is a skeleton; 8 = anim 0 first frame
    0x88: 108,   # Fake Grant: first Grant frame in p_ralf.dat
    0x89: 168,   # Fake Sypha: first Sypha frame in p_ralf.dat
    0x99: 29,    # Dracula: frame 0 is his back (intro); 29 = anim 5 first frame, facing front
}

# NOT from DSVEdit: what the shared zombie create code (ov4 0x0222D5DC) does by subtype, read by
# disassembly. Subtypes 0x11 Wight and 0x76 Ghoul King call EntitySetVertexColorMultipliers
# (0x0202125C) with the 4 bytes at 0x022B1294 (R, G, B, unused; 0-31 each); 0x54 Ghoul and
# 0x76 Ghoul King set the same flag (+0x130 = 1) that DSVEdit models as palette_offset 1 for Ghoul.
EXTRA_ENEMY_INFO = {
    0x11: {'tint_ptr': 0x022B1294},
    0x76: {'tint_ptr': 0x022B1294, 'palette_offset': 1},
}

# Bestiary portraits (por_constants.rb OTHER_SPRITES "Bestiary enemies NN-NN"):
# /sc/f_rireNN.dat holds 4 enemies, palette list at 0x022C16F8 + NN*0x84 (overlay 7).
BESTIARY_PALETTE_BASE = 0x022C16F8
BESTIARY_PALETTE_STEP = 0x84


def u8(b, o):
    return b[o]


def u16(b, o):
    return b[o] | (b[o + 1] << 8)


def s16(b, o):
    v = u16(b, o)
    return v - 0x10000 if v & 0x8000 else v


def u32(b, o):
    return b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)


def is_pointer(v):                       # nds_file_system.rb:458
    return 0x02000000 <= v < 0x02400000


class ConversionError(Exception):
    pass


# ---------------------------------------------------------------- ROM file system
class Rom:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.d = f.read()
        d = self.d
        if d[0x0C:0x10] != b'ACBE':
            raise ValueError('not Portrait of Ruin USA (ACBE)')
        self.arm9_rom, self.arm9_ram, self.arm9_size = u32(d, 0x20), u32(d, 0x28), u32(d, 0x2C)
        fnt_off, fat_off, fat_size = u32(d, 0x40), u32(d, 0x48), u32(d, 0x4C)
        ovt_off, ovt_size = u32(d, 0x50), u32(d, 0x54)
        # FAT: file id -> (rom start, rom end)
        self.fat = []
        for i in range(fat_size // 8):
            self.fat.append((u32(d, fat_off + i * 8), u32(d, fat_off + i * 8 + 4)))
        # FNT: file id -> path
        self.paths = {}
        self.by_path = {}
        self._fnt_dir(fnt_off, 0xF000, '')
        for fid, p in self.paths.items():
            self.by_path[p] = fid
        # ARM9 overlay table (y9): overlay id -> (ram, size, file id)
        self.overlays = {}
        for o in range(0, ovt_size, 32):
            e = ovt_off + o
            self.overlays[u32(d, e)] = (u32(d, e + 4), u32(d, e + 8), u32(d, e + 0x18))
        self.reset_loaded()
        self._read_assets()

    def _fnt_dir(self, fnt, dir_id, prefix):
        e = fnt + (dir_id & 0xFFF) * 8
        sub_off, first_id = u32(self.d, e), u16(self.d, e + 4)
        o = fnt + sub_off
        fid = first_id
        while True:
            ln = self.d[o]
            o += 1
            if ln == 0 or ln == 0x80:
                break
            if ln < 0x80:
                name = self.d[o:o + ln].decode('latin-1')
                o += ln
                self.paths[fid] = prefix + '/' + name
                fid += 1
            else:
                ln &= 0x7F
                name = self.d[o:o + ln].decode('latin-1')
                o += ln
                sub = u16(self.d, o)
                o += 2
                self._fnt_dir(fnt, sub, prefix + '/' + name)

    def file_bytes(self, fid):
        s, e = self.fat[fid]
        return self.d[s:e]

    def path_bytes(self, path):
        return self.file_bytes(self.by_path[path])

    # ---- the "currently loaded files" RAM model (nds_file_system.rb:185-231)
    def reset_loaded(self):
        # list of [ram_start, size, rom_start, name]
        self.loaded = [[self.arm9_ram, self.arm9_size, self.arm9_rom, 'arm9']]
        for n in CONSTANT_OVERLAYS:
            self.load_overlay(n)

    def load_overlay(self, n):
        ram, size, fid = self.overlays[n]
        for f in self.loaded:
            if f[0] == ram and f[3] == 'ov%d' % n:
                return
        keep = []
        for f in self.loaded:
            overlap = (f[0] <= ram <= f[0] + f[1] - 1) or (ram <= f[0] <= ram + size - 1)
            if not overlap:
                keep.append(f)
        keep.append([ram, size, self.fat[fid][0], 'ov%d' % n])
        self.loaded = keep

    def locate(self, addr):
        for f in self.loaded:
            if f[0] <= addr < f[0] + f[1]:
                return f
        raise ConversionError('%08X not in a loaded file' % addr)

    def read(self, addr, n, allow_short=False):
        f = self.locate(addr)
        off = addr - f[0]
        if off + n > f[1]:
            if not allow_short:
                raise ConversionError('%08X+%X past end of %s' % (addr, n, f[3]))
            n = f[1] - off
        return self.d[f[2] + off:f[2] + off + n]

    def r32(self, addr):
        return u32(self.read(addr, 4), 0)

    # ---- asset list (nds_file_system.rb:829-867)
    def _read_assets(self):
        self.assets = []              # index -> {'ptr','type','path'}
        self.asset_by_ptr = {}        # RAM pointer -> asset
        a = ASSET_LIST_START
        while a < ASSET_LIST_END:
            e = self.read(a, ASSET_ENTRY_LEN)
            ptr, typ = u32(e, 0), u16(e, 4)
            path = e[6:].split(b'\0')[0].decode('latin-1')
            asset = {'ptr': ptr, 'type': typ, 'path': path}
            self.assets.append(asset)
            if ptr != 0:
                self.asset_by_ptr[ptr] = asset
            a += ASSET_ENTRY_LEN
        # Richter's GFX (/sc2/s0_ri_NN.dat) have no pointer in the asset list; their GFX wrapper
        # pointers are a list at 0x0221E6B0 (overlay 0), in file order (nds_file_system.rb:855-866)
        with_ptr = set(a['path'] for a in self.assets if a['ptr'])
        i = 0
        for fid in sorted(self.paths):
            p = self.paths[fid]
            if p.startswith('/sc2/s0_ri_') and p.endswith('.dat') and len(p) == len('/sc2/s0_ri_00.dat') \
                    and p not in with_ptr:
                ptr = self.r32(RICHTERS_LIST_OF_GFX_POINTERS + i * 4)
                self.asset_by_ptr[ptr] = {'ptr': ptr, 'type': None, 'path': p}
                i += 1
        # sprite assets = /so/p_*.dat (nds_file_system.rb:606-613)
        self.sprite_ptrs = set()
        for asset in self.assets:
            if asset['path'].startswith('/so/p_') and asset['ptr']:
                self.sprite_ptrs.add(asset['ptr'])


# ---------------------------------------------------------------- text (enemy names)
def text(rom, tid):
    rom.load_overlay(0)
    p = rom.r32(TEXT_LIST + tid * 4)
    rom.load_overlay(2 if (tid <= 0xB or 0x6BE <= tid <= 0x747) else 1)
    b = rom.read(p, 0x200, allow_short=True)
    out = ''
    i = 2
    while i < len(b) and b[i] != 0xEA:
        c = b[i]
        if c <= 0x5E:
            out += chr(c + 0x20)
        elif c == 0xE6:
            out += ' '
        elif c in (0xE1,):
            i += 2
        elif c in (0xE2, 0xE3, 0xE7, 0xE8):
            i += 1
        i += 1
    rom.load_overlay(1)
    return out.strip()


def enemy_name(rom, eid):
    return text(rom, ENEMY_NAME_TEXT + eid)


# ---------------------------------------------------------------- GFX pages (gfx_wrapper.rb)
class GfxPage:
    def __init__(self, rom, ptr):
        h = rom.read(ptr, 12)
        self.ptr = ptr
        self.render_mode = h[1]          # 1 = 4bpp (16 colours), 2 = 8bpp (256 colours)
        self.canvas_width = u16(h, 2)    # in 8-px units: 0x10 = 128 px, 0x20 = 256 px
        data_ptr = u32(h, 8)
        if self.canvas_width > 0x10:
            length = 0x8000 * self.render_mode
        else:
            length = 0x2000 * self.render_mode
        if data_ptr == 0:
            asset = rom.asset_by_ptr.get(ptr)
            if asset is None:
                raise ConversionError('no GFX file for asset pointer %08X' % ptr)
            self.path = asset['path']
            self.data = rom.path_bytes(asset['path'])[:length]
        else:
            self.path = None
            self.data = rom.read(data_ptr, length, allow_short=True)
        self.width = self.canvas_width * 8
        self.one_d = False

    def pixel(self, x, y):
        """Palette index of pixel (x, y). Data is a LINEAR bitmap (not 8x8 tiles)."""
        if self.one_d:
            return self.pixel_1d(x, y)
        if self.render_mode == 1:
            o = y * (self.width // 2) + (x // 2)
            if o >= len(self.data):
                return 0
            b = self.data[o]
            return (b >> 4) if (x & 1) else (b & 0x0F)
        o = y * self.width + x
        return self.data[o] if o < len(self.data) else 0

    def pixel_1d(self, x, y):
        """1-D (tiled) mode, used by menus/icons: 8x8 tiles, 16 tiles per 128-px row
        (renderer.rb:529-629)."""
        tile = (y // 8) * 16 + (x // 8)
        if self.render_mode == 1:
            o = tile * 32 + (y % 8) * 4 + (x % 8) // 2
            if o >= len(self.data):
                return 0
            b = self.data[o]
            return (b >> 4) if (x & 1) else (b & 0x0F)
        o = tile * 64 + (y % 8) * 8 + (x % 8)
        return self.data[o] if o < len(self.data) else 0


def unpack_gfx_pointer_list(rom, list_ptr):     # sprite_info.rb:428-440
    data = rom.r32(list_ptr + 4)
    if is_pointer(data):
        count = rom.read(list_ptr, 4)[2]
        return [rom.r32(data + i * 4) for i in range(count)]
    return [list_ptr]


# ---------------------------------------------------------------- palettes (renderer.rb:631-712)
def bgr555(c):
    r, g, b = c & 0x1F, (c >> 5) & 0x1F, (c >> 10) & 0x1F
    return ((r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2))


def read_palettes(rom, ptr, colors_per_palette):
    h = rom.read(ptr, 4)
    if h[0] != 0 or h[3] != 0:
        raise ConversionError('bad palette list %08X' % ptr)
    rows = h[2]                                   # number of 16-colour rows
    if colors_per_palette == 256:
        step = 256                                # PoR: one index = a whole 256-colour block
        count = (rows + 15) // 16
    else:
        step = 16
        count = rows
    start = ptr + 4
    end = start + rows * 32
    pals = []
    for i in range(count):
        p = start + 2 * step * i
        n = min(colors_per_palette, (end - p) // 2)
        raw = rom.read(p, n * 2)
        pal = [bgr555(u16(raw, j * 2)) for j in range(n)]
        while len(pal) < colors_per_palette:
            pal.append((255, 0, 0))
        pals.append(pal)
    return pals


# ---------------------------------------------------------------- sprite (sprite.rb)
class Part:
    def __init__(self, b, o):
        self.x = s16(b, o)
        self.y = s16(b, o + 2)
        self.gx = u16(b, o + 4)
        self.gy = u16(b, o + 6)
        self.w = u16(b, o + 8)
        self.h = u16(b, o + 10)
        self.page = b[o + 12]
        flip = b[o + 13]
        self.vflip = (flip & 1) != 0
        self.hflip = (flip & 2) != 0
        self.pal = b[o + 14]


class Box:
    def __init__(self, b, o):
        self.x = s16(b, o)
        self.y = s16(b, o + 2)
        self.w = u16(b, o + 4)
        self.h = u16(b, o + 6)


class Sprite:
    """frames: list of {'parts': [Part], 'boxes': [Box]}; anims: list of [frame indexes]."""

    def __init__(self, rom, ptr):
        self.frames = []
        self.anims = []
        self.parts = []
        self.boxes = []
        asset = rom.asset_by_ptr.get(ptr)
        if asset is not None:
            self._from_file(rom.path_bytes(asset['path']))
            self.source = asset['path']
        else:
            self._from_ram(rom, ptr)
            self.source = 'RAM %08X' % ptr

    def _from_file(self, b):                                   # sprite.rb:47-109
        if u32(b, 0) != 0xBEEFF00D:
            raise ConversionError('bad sprite magic')
        part_off, box_off, frame_off = u32(b, 4), u32(b, 8), u32(b, 0x0C)
        delay_off, anim_off, footer_off = u32(b, 0x10), u32(b, 0x14), u32(b, 0x20)
        nframes = u32(b, 0x24)
        by_off = {}
        for o in range(part_off, box_off, 16):
            p = Part(b, o)
            self.parts.append(p)
            by_off[o - part_off] = p
        for o in range(box_off, frame_off, 8):
            self.boxes.append(Box(b, o))
        next_box = 0
        for i in range(nframes):
            o = frame_off + i * 12
            nboxes, nparts, first_part = b[o + 2], b[o + 3], u32(b, o + 8)
            parts = [by_off[first_part + k * 16] for k in range(nparts)]
            boxes = self.boxes[next_box:next_box + nboxes]       # hitboxes are taken in order
            next_box += nboxes
            self.frames.append({'parts': parts, 'boxes': boxes})
        delays = []
        if delay_off != 0:
            for o in range(delay_off, anim_off, 8):
                delays.append(u16(b, o))                         # frame index (u16 delay, u32 ?)
        if anim_off != 0:
            nd = 0
            for o in range(anim_off, footer_off, 8):
                n = u32(b, o)
                self.anims.append(delays[nd:nd + n])             # delays are taken in order
                nd += n

    def _from_ram(self, rom, ptr):                              # sprite.rb:111-235
        h = rom.read(ptr, 12)
        nframes, nanims, frame_list, anim_list = u16(h, 0), u16(h, 2), u32(h, 4), u32(h, 8)
        seen_parts = {}
        seen_boxes = {}
        for i in range(nframes):
            f = rom.read(frame_list + i * 12, 12)
            nboxes, nparts, first_box, first_part = f[2], f[3], u32(f, 4), u32(f, 8)
            parts = []
            for k in range(nparts):
                a = first_part + k * 16
                if a not in seen_parts:
                    seen_parts[a] = Part(rom.read(a, 16), 0)
                parts.append(seen_parts[a])
            boxes = []
            for k in range(nboxes):
                a = first_box + k * 8
                if a not in seen_boxes:
                    seen_boxes[a] = Box(rom.read(a, 8), 0)
                boxes.append(seen_boxes[a])
            self.frames.append({'parts': parts, 'boxes': boxes})
        self.parts = [seen_parts[k] for k in sorted(seen_parts)]
        self.boxes = [seen_boxes[k] for k in sorted(seen_boxes)]
        for i in range(nanims):
            a = rom.read(anim_list + i * 8, 8)
            n, first = u32(a, 0), u32(a, 4)
            self.anims.append([u16(rom.read(first + k * 8, 2), 0) for k in range(n)])


# ---------------------------------------------------------------- finding an enemy's files
def valid_gfx_wrapper(rom, p):                 # sprite_info.rb:464-493
    try:
        h = rom.read(p, 4)
        data = rom.r32(p + 4)
    except ConversionError:
        return False
    if is_pointer(data):
        return False
    if data == 0x10:
        return h[0] == 0 and h[1] in (1, 2) and h[2] == 0x10 and h[3] == 0
    if data == 0x20:
        return h[0] == 0 and h[1] in (1, 2) and h[2] == 0x20 and h[3] == 0
    return False


def valid_gfx_list(rom, p):                    # sprite_info.rb:495-523
    try:
        h = rom.read(p, 4)
        data = rom.r32(p + 4)
        if not is_pointer(data):
            return False
        first = rom.r32(data)
    except ConversionError:
        return False
    if not is_pointer(first):
        return False
    return all(v < 0x50 for v in h) and h[1] in (1, 2)


def valid_palette(rom, p):                     # sprite_info.rb:525-533
    try:
        h = rom.read(p, 4)
    except ConversionError:
        return False
    return h[0] == 0 and h[1] == 1 and h[2] > 0 and h[3] == 0


def valid_sprite(rom, p):                      # sprite_info.rb:535-546
    if p in rom.sprite_ptrs:
        return True
    for n in OVERLAY_FILES_WITH_SPRITE_DATA:
        ram, size, _ = rom.overlays[n]
        if ram <= p <= ram + size - 1:
            return True
    return False


def find_enemy_assets(rom, eid, dsvedit_only=False):
    """Returns dict: gfx (list of GFX page pointers), palette, palette_offset, sprite, how.
    Mirrors SpriteInfo.extract_gfx_and_palette_and_sprite_from_create_code for PoR enemies."""
    rom.reset_loaded()
    info = REUSED_ENEMY_INFO.get(eid, {})
    if eid in OVERLAY_FILE_FOR_ENEMY_AI:
        rom.load_overlay(OVERLAY_FILE_FOR_ENEMY_AI[eid])
    rom.load_overlay(4)                                          # sprite_info.rb:67-69

    dna = rom.read(ENEMY_DNA + eid * 0x20, 0x20)
    create, update = u32(dna, 0), u32(dna, 4)
    init_code = info.get('init_code', create)
    pal_off = info.get('palette_offset', 0)
    extra = {} if dsvedit_only else EXTRA_ENEMY_INFO.get(eid, {})
    if 'palette_offset' in extra:
        pal_off = extra['palette_offset']
    res = {'palette_offset': pal_off, 'create': create, 'init_code': init_code}
    if 'tint_ptr' in extra:
        t = rom.read(extra['tint_ptr'], 3)                   # overlay 4 is loaded
        res['tint'] = (t[0], t[1], t[2])

    # 1. Fully hardcoded override (Whip's Memory)
    if 'sprite' in info and 'gfx_wrapper' in info and 'palette' in info:
        res.update(gfx=unpack_gfx_pointer_list(rom, info['gfx_wrapper']),
                   palette=info['palette'], sprite=info['sprite'], how='override')
        return res
    if init_code == -1:
        raise ConversionError('no sprite (DSVEdit init_code -1)')

    # 2. The enemy's asset list (what the game's LoadEntityAssets reads)
    gfx_files, sprite_files, pal_from_list = [], [], None
    lst = rom.r32(ENEMY_FILES_TO_LOAD_LIST + eid * 4)
    i = 0
    while True:
        e = rom.read(lst + i * 8, 8)
        val, typ = u32(e, 0), u32(e, 4)
        if val == 0xFFFFFFFF:
            break
        if typ == 1 or typ == 2:
            asset = rom.assets[val]
            if typ == 1:
                gfx_files.append(asset['ptr'])
            elif asset['path'].startswith('/so/') or asset['path'].startswith('/so2/'):
                sprite_files.append(asset['ptr'])
            # (/jnt/ skeleton, /sm/ 3D model/texture: not used for 2D drawing)
        elif typ == 3:
            pal_from_list = val
        else:
            raise ConversionError('unknown file type %d in asset list' % typ)
        i += 1
    if gfx_files and sprite_files and pal_from_list is not None:
        res.update(gfx=gfx_files, palette=pal_from_list, sprite=sprite_files[0], how='asset list')
        return res

    # 3. Scan the create code for pointer-looking words
    code = rom.read(init_code & 0xFFFFFFFC, 4 * 1000, allow_short=True)
    words = [u32(code, k) for k in range(0, len(code) - 3, 4)]
    cands = [w for w in words if is_pointer(w)]
    valid_gfx = [w for w in cands if valid_gfx_wrapper(rom, w) or valid_gfx_list(rom, w)]
    pal_cands = [w for w in cands if w not in valid_gfx]
    gfx = None
    if not gfx_files:
        k = info.get('gfx_sheet_ptr_index', 0)
        if k >= len(valid_gfx):
            raise ConversionError('no GFX pointer found in create code')
        g = valid_gfx[k]
        gfx = unpack_gfx_pointer_list(rom, g) if valid_gfx_list(rom, g) else [g]
    pal_cands = [w for w in pal_cands if w not in gfx_files]
    valid_pals = [w for w in pal_cands if valid_palette(rom, w)]
    k = info.get('palette_list_ptr_index', 0)
    palette = valid_pals[k] if k < len(valid_pals) else None
    sprite = None
    if not sprite_files:
        valid_spr = [w for w in cands if valid_sprite(rom, w)]
        k = info.get('sprite_ptr_index', 0)
        if k >= len(valid_spr):
            raise ConversionError('no sprite pointer found in create code')
        sprite = valid_spr[k]
    # list entries win over scanned ones (sprite_info.rb:404-417)
    src = {'gfx': 'scan', 'palette': 'scan', 'sprite': 'scan'}
    if gfx_files:
        gfx = gfx_files
        src['gfx'] = 'list'
    if pal_from_list is not None:
        palette = pal_from_list
        src['palette'] = 'list'
    if sprite_files:
        sprite = sprite_files[0]
        src['sprite'] = 'list'
    if palette is None:
        raise ConversionError('no palette pointer found')
    how = 'gfx:%s sprite:%s pal:%s' % (src['gfx'], src['sprite'], src['palette'])
    res.update(gfx=gfx, palette=palette, sprite=sprite, how=how)
    return res


# ---------------------------------------------------------------- drawing
def render_frame(rom, res, frame_index, full_canvas=False):
    """Returns (width, height, rgba bytearray). Parts are drawn last-to-first (first part on top)."""
    pages = [GfxPage(rom, p) for p in res['gfx']]
    for pg in pages:
        pg.one_d = res.get('one_d', False)
    # A 256x256 page occupies 4 page-index slots (renderer.rb:1377-1382)
    slots = []
    for pg in pages:
        slots.append(pg)
        for _ in range((pg.canvas_width // 0x10 - 1) * 3):
            slots.append(None)
    cpp = 16 if slots[0].render_mode == 1 else 256
    pals = read_palettes(rom, res['palette'], cpp)
    spr = Sprite(rom, res['sprite'])
    if frame_index >= len(spr.frames):
        frame_index = 0
    frame = spr.frames[frame_index]
    items = frame['parts'] + frame['boxes']
    if full_canvas:                                  # DSVEdit's canvas: all parts+hitboxes of the sprite
        items = spr.parts + spr.boxes
    if not items:
        raise ConversionError('empty frame')
    min_x = min(it.x for it in items)
    min_y = min(it.y for it in items)
    max_x = max(it.x + it.w for it in items)
    max_y = max(it.y + it.h for it in items)
    W, H = max_x - min_x, max_y - min_y
    img = bytearray(W * H * 4)
    tint = res.get('tint')
    for part in reversed(frame['parts']):
        if part.page >= len(slots) or slots[part.page] is None:
            continue                                 # DSVEdit draws a red box here
        pg = slots[part.page]
        pi = part.pal + res['palette_offset']
        pal = pals[pi] if pi < len(pals) else None
        w = min(part.w, pg.width - part.gx)
        h = min(part.h, pg.width - part.gy)
        for yy in range(h):
            sy = part.gy + (h - 1 - yy if part.vflip else yy)
            for xx in range(w):
                sx = part.gx + (w - 1 - xx if part.hflip else xx)
                c = pg.pixel(sx, sy)
                if c == 0:
                    continue                         # index 0 is transparent
                rgb = pal[c] if pal is not None else (255, 0, 0)
                if tint is not None:                 # vertex colour multiply, 0-31 per channel
                    rgb = (rgb[0] * (tint[0] + 1) // 32, rgb[1] * (tint[1] + 1) // 32,
                           rgb[2] * (tint[2] + 1) // 32)
                dx, dy = part.x - min_x + xx, part.y - min_y + yy
                if 0 <= dx < W and 0 <= dy < H:
                    o = (dy * W + dx) * 4
                    img[o:o + 4] = bytes((rgb[0], rgb[1], rgb[2], 255))
    return W, H, img, spr, frame_index


def crop_to_content(W, H, img):
    xs, ys = [], []
    for y in range(H):
        for x in range(W):
            if img[(y * W + x) * 4 + 3]:
                xs.append(x)
                ys.append(y)
    if not xs:
        return W, H, img
    x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
    out = bytearray((x1 - x0) * (y1 - y0) * 4)
    for y in range(y0, y1):
        out[(y - y0) * (x1 - x0) * 4:(y - y0 + 1) * (x1 - x0) * 4] = img[(y * W + x0) * 4:(y * W + x1) * 4]
    return x1 - x0, y1 - y0, out


def icon_frame(eid, dsvedit_only=False):
    if not dsvedit_only and eid in ICON_FRAME_OVERRIDES:
        return ICON_FRAME_OVERRIDES[eid]
    return BEST_SPRITE_FRAME_FOR_ENEMY.get(eid, 0)


def render_enemy(rom, eid, frame=None, full_canvas=False, dsvedit_only=False):
    res = find_enemy_assets(rom, eid, dsvedit_only)
    if frame is None:
        frame = icon_frame(eid, dsvedit_only)
    W, H, img, spr, used = render_frame(rom, res, frame, full_canvas)
    if not full_canvas:
        W, H, img = crop_to_content(W, H, img)
    res['frame'] = used
    res['sprite_source'] = spr.source
    res['nframes'] = len(spr.frames)
    res['nanims'] = len(spr.anims)
    return W, H, img, res


# ---------------------------------------------------------------- bestiary portrait (f_rireNN.dat)
def render_bestiary(rom, eid):
    """The bestiary picture: /sc/f_rire{eid//4:02d}.dat, 8x8-tiled 4bpp, 4 enemies per file."""
    rom.reset_loaded()
    n = eid // 4
    data = rom.path_bytes('/sc/f_rire%02d.dat' % n)
    pals = read_palettes(rom, BESTIARY_PALETTE_BASE + n * BESTIARY_PALETTE_STEP, 16)
    k = eid % 4
    pal = pals[k] if k < len(pals) else pals[0]
    # The page is 8x8 tiles (32 bytes each), laid out 16 tiles per row (128x128 px).
    # Enemy k is the 64x64 quadrant k: top-left, top-right, bottom-left, bottom-right.
    W = H = 64
    img = bytearray(W * H * 4)
    for t in range(64):
        col, row = (k % 2) * 8 + t % 8, (k // 2) * 8 + t // 8
        base = (row * 16 + col) * 32
        tx, ty = (t % 8) * 8, (t // 8) * 8
        for py in range(8):
            for px in range(8):
                b = data[base + py * 4 + px // 2]
                c = (b >> 4) if (px & 1) else (b & 0x0F)
                if c == 0:
                    continue
                o = ((ty + py) * W + tx + px) * 4
                img[o:o + 4] = bytes((pal[c][0], pal[c][1], pal[c][2], 255))
    return W, H, img


def save_png(path, W, H, img):
    from PIL import Image
    Image.frombytes('RGBA', (W, H), bytes(img)).save(path)


def main():
    args = sys.argv[1:]
    if len(args) < 3:
        print(__doc__)
        sys.exit(1)
    rom = Rom(args[0])
    eid = int(args[1], 0)
    out = args[2]
    frame = None
    if '--frame' in args:
        frame = int(args[args.index('--frame') + 1], 0)
    if '--bestiary' in args:
        W, H, img = render_bestiary(rom, eid)
        save_png(out, W, H, img)
        print('%02X %s: bestiary %dx%d' % (eid, enemy_name(rom, eid), W, H))
        return
    W, H, img, res = render_enemy(rom, eid, frame, '--full' in args, '--dsvedit' in args)
    save_png(out, W, H, img)
    print('%02X %s: %s; sprite %s frame %d/%d; gfx %s; palette %08X+%d; %dx%d' % (
        eid, enemy_name(rom, eid), res['how'], res['sprite_source'], res['frame'], res['nframes'],
        ' '.join('%08X' % g for g in res['gfx']), res['palette'], res['palette_offset'], W, H))


if __name__ == '__main__':
    main()
