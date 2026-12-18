#!/usr/bin/env python3
"""The panel's text and font against a decode of the ROM made here (0.46; Order of Ecclesia Dual 0.17's check).

  python3 tests/textenc/textenc.py [ROM] [RAM]     (defaults: ~/por-work/rom.nds,
                                                    ~/por-work/dumps/save35480_keep.bin; PAGE=dir: another copy of
                                                    app/assets/link, for before and after)

Runs the page in headless Chromium (tests/linktest.py --eval with tests/textenc/dump.js) and takes every text (0x749)
as POR.text gives it, the decoder's tables (POR.SPECIAL, POR.BUTTONS), the panel's font (POR.font8) and the texts the
panel shows. Then, from the ROM's own overlays and files (USA or Europe; the English text either way):

- The text: decoded here with DSVEdit's character table (dsvlib/text.rb's NDS_SPECIAL_CHARACTERS for bytes 0x5F-0xBE,
  read from ~/por-work/dsvsrc when it's there, else the copy below) and por.js's handling of the other codes. Every
  text must come out the same, and the page's own tables must equal these.
- The font (/font/LD_font_u8.DAT): its first 192 records are in the text's byte order (0x00-0x5E ASCII from 0x20,
  0x5F-0xBE the table's characters). Checked by shape: each lowercase accented letter's record must hold most of its
  base letter's glyph (the capitals are squashed under their marks, so not those). The page's glyph for every
  character must be the record at that character's place.
- Reported: characters the text uses that have no glyph (ART.text leaves a 4 px gap), and the characters past ASCII
  in the texts the panel shows (what a change to the font can change on screen).

Through 0.45 POR.font8 keyed the glyphs by id + 0x20 as if Latin-1, so past ASCII a character drew with another's
glyph or none: this is the check that catches it. Prints numbers and single characters only (no game art)."""
import json
import os
import struct
import subprocess
import sys
import unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(os.path.dirname(HERE))
W = os.environ.get('POR_WORK', os.path.expanduser('~/por-work'))
rom_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, 'rom.nds')
ram_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(W, 'dumps', 'save35480_keep.bin')

# DSVEdit's NDS_SPECIAL_CHARACTERS (bytes 0x5F-0xBE), as code points so this file stays ASCII
SPECIAL = ''.join(map(chr, (
    0x30FB, 0x00A1, 0x00A2, 0x00A3, 0x00A8, 0x00A9, 0x00AE, 0x00B0, 0x00B1, 0x00B4, 0x00B8, 0x00BF,
    0x00C0, 0x00C1, 0x00C2, 0x00C3, 0x00C4, 0x00C5, 0x00C6, 0x00C7, 0x00C8, 0x00C9, 0x00CA, 0x00CB,
    0x00CC, 0x00CD, 0x00CE, 0x00CF, 0x00D0, 0x00D1, 0x00D2, 0x00D3, 0x00D4, 0x00D5, 0x00D6, 0x00D7,
    0x00D8, 0x00D9, 0x00DA, 0x00DB, 0x00DC, 0x00DD, 0x00DF, 0x00E0, 0x00E1, 0x00E2, 0x00E3, 0x00E4,
    0x00E5, 0x00E6, 0x00E7, 0x00E8, 0x00E9, 0x00EA, 0x00EB, 0x00EC, 0x00ED, 0x00EE, 0x00EF, 0x00F0,
    0x00F1, 0x00F2, 0x00F3, 0x00F4, 0x00F5, 0x00F6, 0x00F7, 0x00F8, 0x00F9, 0x00FA, 0x00FB, 0x00FC,
    0x00FD, 0x0152, 0x0153, 0x02C6, 0x02DC, 0x2010, 0x2017, 0x2018, 0x2019, 0x201A, 0x201C, 0x201D,
    0x201E, 0x2022, 0x2026, 0x2032, 0x2033, 0x203A, 0x203B, 0x20AC, 0x2122, 0x00AB, 0x00BB, 0x2070)))
# DSVEdit's buttons for commands 0x0B-0x14 (bytes 0xEB-0xF4): L R A B X Y LEFT RIGHT UP DOWN
BUTTONS = ['L', 'R', 'A', 'B', 'X', 'Y', chr(0x2190), chr(0x2192), chr(0x2191), chr(0x2193)]
# the English text table by release (por.js REGIONS): the pointer table's overlay and address, and the strings'
# overlays (ids up to 0x00B and 0x6BE-0x747 in namesOv, the rest in mainOv)
REGIONS = {b'ACBE': dict(name='USA', textOv=0, text=0x0221BA50, mainOv=1, namesOv=2),
           b'ACBP': dict(name='Europe', textOv=6, text=0x02225280, mainOv=11, namesOv=12)}
COUNT = 0x749

faults = []
table_from = 'the copy in this script'
rb = os.path.join(W, 'dsvsrc', 'src', 'dsvlib', 'text.rb')
if os.path.exists(rb):
    for line in open(rb, encoding='utf-8'):
        if line.strip().startswith('NDS_SPECIAL_CHARACTERS = "'):
            theirs = line.split('"')[1]
            if theirs != SPECIAL:
                faults.append("this script's table differs from DSVEdit's text.rb")
            SPECIAL = theirs
            table_from = 'DSVEdit (%s)' % rb
            break
if len(SPECIAL) != 0xBE - 0x5F + 1:
    faults.append('the table has %d characters, not 96' % len(SPECIAL))
print('reference table: %s, %d characters' % (table_from, len(SPECIAL)))

rom = open(rom_path, 'rb').read()


def u32(o):
    return struct.unpack_from('<I', rom, o)[0]


def u16(o):
    return struct.unpack_from('<H', rom, o)[0]


R = REGIONS.get(rom[12:16])
if not R:
    sys.exit('not Portrait of Ruin USA or Europe (%r)' % rom[12:16])
print('ROM: %s' % R['name'])
fat = u32(0x48)
ovs = {}
for i in range(u32(0x54) // 32):
    e = u32(0x50) + i * 32
    fid = u32(e + 24)
    ovs[u32(e)] = (u32(e + 4), rom[u32(fat + fid * 8):u32(fat + fid * 8 + 4)], u32(e + 28))
for n in (R['textOv'], R['mainOv'], R['namesOv']):
    if ovs[n][2] & 0x01000000:
        sys.exit('overlay %d is compressed' % n)
files = {}


def walk(did, path):
    """The ROM's file name table, as por.js fileIndex()."""
    fnt = u32(0x40)
    off = fnt + (did & 0xFFF) * 8
    p, fid = fnt + u32(off), u16(off + 4)
    while rom[p]:
        t, n = rom[p], rom[p] & 0x7F
        name = rom[p + 1:p + 1 + n].decode('latin-1')
        p += 1 + n
        if t & 0x80:
            p += 2
            walk(u16(p - 2), path + name + '/')
        else:
            files[path + name] = rom[u32(fat + fid * 8):u32(fat + fid * 8 + 4)]
            fid += 1


walk(0xF000, '/')


def decode(d, o):
    """por.js text()'s loop with the reference tables; answers the text and how many table and arrow bytes it had."""
    s, spec, arrows, k = [], 0, 0, 0
    while o < len(d) and k < 2000:
        c = d[o]
        o += 1
        k += 1
        if c == 0xEA:
            break
        if c < 0x5F:
            s.append(chr(c + 0x20))
        elif c <= 0xBE:
            s.append(SPECIAL[c - 0x5F])
            spec += 1
        elif c == 0xE6:
            s.append('\n')
        elif c == 0xE1:
            o += 2
        elif c in (0xE2, 0xE3, 0xE7, 0xE8):
            o += 1
        elif 0xEB <= c <= 0xF4:
            s.append('(' + BUTTONS[c - 0xEB] + ')')
            arrows += c >= 0xF1
    return ''.join(s), spec, arrows


tram, tdata, _ = ovs[R['textOv']]
ref = []
for id in range(COUNT):
    p = struct.unpack_from('<I', tdata, R['text'] - tram + id * 4)[0]
    sram, sdata, _ = ovs[R['namesOv'] if id <= 0x00B or 0x6BE <= id <= 0x747 else R['mainOv']]
    ref.append(decode(sdata, p - sram + 2))

out = os.path.join(W, 'textenc')
os.makedirs(out, exist_ok=True)
cmd = [sys.executable, os.path.join(P, 'tests', 'linktest.py'), rom_path, ram_path, os.path.join(out, 'x'), '--tabs=',
       '--eval=' + open(os.path.join(HERE, 'dump.js')).read()]
if os.environ.get('PAGE'):
    cmd.append('--page=' + os.environ['PAGE'])
    print('page:', os.environ['PAGE'])
r = subprocess.run(cmd, capture_output=True, text=True, cwd=P)
line = next((l for l in r.stdout.splitlines() if l.startswith('eval: ')), None)
if r.returncode or not line:
    print(r.stdout[-2000:], r.stderr[-2000:])
    sys.exit('linktest.py failed (exit %d)' % r.returncode)
page = json.loads(line[6:])
if 'error' in page:
    sys.exit(page['error'])


def show(s):
    return ' '.join(c if c.isprintable() and ord(c) < 0x2000 else 'U+%04X' % ord(c) for c in s)


# ---- the text
if page['special'] is None:
    print("page's table: not exported (POR.SPECIAL)")
else:
    bad = [i for i in range(max(len(SPECIAL), len(page['special'])))
           if i >= len(page['special']) or i >= len(SPECIAL) or page['special'][i] != SPECIAL[i]]
    print("page's table: %d characters, %d differ from the reference" % (len(page['special']), len(bad)))
    if bad:
        faults.append("POR.SPECIAL differs at %d places, the first at byte 0x%02X" % (len(bad), 0x5F + bad[0]))
if page['buttons'] is not None and page['buttons'] != BUTTONS:
    faults.append('POR.BUTTONS differs: %s' % show(''.join(page['buttons'])))

pl = page['texts']
diff = [i for i, (a, b) in enumerate(zip(pl, ref)) if a != b[0]]
with_spec = [b for b in ref if b[1]]
kinds = Counter(c for b in with_spec for c in b[0] if c in SPECIAL)
used = Counter(c for b in ref for c in b[0])
print('%d texts, %d with table characters (%d kinds), %d with arrows; the page: %d the same, %d differ'
      % (len(pl), len(with_spec), len(kinds), sum(1 for b in ref if b[2]), len(pl) - len(diff), len(diff)))
for i in diff[:3]:
    a, b = pl[i], ref[i][0]
    j = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    print('   text 0x%03X at %d: page "%s" | reference "%s"' % (i, j, show(a[j:j + 6]), show(b[j:j + 6])))
if diff or len(pl) != COUNT:
    faults.append('%d texts differ' % (len(diff) + abs(COUNT - len(pl))))

# ---- the font
f = files.get('/font/LD_font_u8.DAT')
if not f or len(f) < 1920:
    sys.exit('no /font/LD_font_u8.DAT')
recs = [f[k * 10 + 2:k * 10 + 10] for k in range(len(f) // 10)]
ids = [(f[k * 10] << 8) | f[k * 10 + 1] for k in range(len(f) // 10)]
if ids[:192] != list(range(192)):
    faults.append("the font's first 192 ids are not 0-191")
place = {chr(k + 0x20): k for k in range(0x5F)}
place.update({c: 0x5F + i for i, c in enumerate(SPECIAL)})


def px(rows):
    return {(y, x) for y in range(8) for x in range(8) if (rows[y] >> (7 - x)) & 1}


def holds(g, base):
    """The best share of the base glyph's pixels found in g, over shifts of up to 3 rows and 1 column."""
    return max(len({(y + dy, x + dx) for y, x in base} & g) / len(base) for dy in range(-3, 4) for dx in range(-1, 2))


shares = []
for c in SPECIAL:
    d = unicodedata.normalize('NFD', c)
    if len(d) > 1 and 'a' <= d[0] <= 'z':
        shares.append((holds(px(recs[place[c]]), px(recs[place[d[0]]])), c))
weak = [(v, c) for v, c in shares if v < 0.6]
print("font: %d records; at the table's places the %d lowercase accented letters hold their base letter: %d fully, "
      'all at least %.2f' % (len(recs), len(shares), sum(1 for v, c in shares if v >= 0.999), min(shares)[0]))
if weak:
    faults.append("the font's order: %s hold too little of their base letter" % show(''.join(c for v, c in weak)))

glyphs = {chr(int(cp)): h for cp, h in page['glyphs'].items()}
wrong = [c for c, h in glyphs.items() if c not in place or bytes.fromhex(h) != recs[place[c]]]
absent = [c for c in place if c not in glyphs]
print("page's font: %d characters; %d with another record's glyph, %d of the text's characters left out"
      % (len(glyphs), len(wrong), len(absent)))
if wrong:
    faults.append("POR.font8 draws %d characters with another record's glyph: %s" % (len(wrong), show(''.join(sorted(wrong))[:20])))
if absent:
    faults.append('POR.font8 leaves out %d characters the font has: %s' % (len(absent), show(''.join(sorted(absent))[:20])))
for c in sorted((c for c in used if c != '\n' and c not in glyphs), key=ord):
    print('   no glyph for U+%04X %s (%s), %d uses%s' % (ord(c), show(c), unicodedata.name(c, '?'), used[c],
          '; the font has one' if c in place else ': not in the font (ART.text leaves a 4 px gap)'))

# ---- what the panel shows: the characters past ASCII in its texts (what a change to the font can change there)
for kind, texts in sorted(page['shown'].items()):
    non = Counter(c for s in texts for c in s if ord(c) > 0x7E)
    print('shown, %s: %d texts, %d with a character past ASCII%s' % (kind, len(texts),
          sum(1 for s in texts if any(ord(c) > 0x7E for c in s)),
          ''.join(' / U+%04X x%d %s' % (ord(c), k, 'glyph' if c in glyphs else 'no glyph') for c, k in sorted(non.items()))))

if faults:
    print('FAIL: ' + '; '.join(faults))
    sys.exit(1)
print("PASS: every text the same; the font in the text's order")
