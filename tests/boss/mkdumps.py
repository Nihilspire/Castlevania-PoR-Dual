#!/usr/bin/env python3
"""BOSS HP's fights in the desktop driver (0.38), for the reader's tests: RAM dumps of every boss fight from the 1000%
save's state 1 (Master's Keep) and the Europe file's. WSL python3 -I; README.md here.

  python3 -I tests/boss/mkdumps.py [NAME... | eu]      (default: every USA fight; JOBS=6 at once)

Each USA fight: the boss's beaten bit cleared (and the scene flags its fight needs), GOD and PHASE on, a warp into its
room, a few steps right, then POLLS rounds (61) of: talks tapped through (0x0211174C bit 31), the player put beside a
live boss (the driver's hold) and four sub-weapon throws (Y). Dumps at rounds 3, 30 and 60 as DUMPS/NAME_tNN.bin
(4 MiB of main RAM: game memory, keep it local), and a line each time the boss slots change. `eu`: Dullahan, Keremet
and Death on the Europe ROM (POR_ROM=~/por-work/eu/eu.nds, its own root; addresses 0x3520 on), a dump at round 2.
DUMPS: ~/por-work/boss/dumps (POR_WORK=... moves it)."""
import os
import shutil
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'endcard'))
from drivefifo import Drive  # noqa: E402

W = os.path.join(os.environ.get('POR_WORK', os.path.expanduser('~/por-work')), 'boss')
DUMPS = os.environ.get('DUMPS', os.path.join(W, 'dumps'))
SAVE = os.path.expanduser('~/por-work/save35480')        # the 1000% save; state 1 at a Master's Keep save statue
EU_ROOT = os.path.expanduser('~/por-work/eu/root')       # the same file for the Europe ROM (eu.dsv, state eu_1.dss)
ENTS, SLOTS, SIZE = 0x020FC500, 0xC0, 0x160
BOSS_FLAGS, STORY, FLAGS, AREA, SECTOR = 0x021119DC, 0x02111BB0, 0x0211174C, 0x02111785, 0x02111A32
# name: (beaten bits to clear at 0x021119DC, story bits to clear at 0x02111BB0, area, sector, room, x, y, keys held
# a moment after the warp)
CASES = {
    'dullahan': (1 << 1, 0, 1, 2, 11, 64, 150, 'R'), 'behemoth1': (1 << 2, 0, 0, 0, 9, 64, 150, 'R'),
    'keremet': (1 << 4, 0, 0, 4, 10, 64, 150, 'R'), 'legion': (1 << 5, 0, 5, 2, 12, 64, 150, 'R'),
    'dagon': (1 << 6, 0, 7, 0, 14, 96, 300, 'R'), 'astarte': (1 << 7, 0, 3, 0, 12, 64, 150, 'R'),
    'werewolf': (1 << 8, 0, 2, 2, 20, 64, 150, 'R'), 'creature': (1 << 9, 0, 8, 0, 4, 64, 150, 'R'),
    'mummy': (1 << 10, 0, 4, 1, 8, 64, 150, 'R'), 'medusa': (1 << 11, 0, 6, 0, 5, 128, 60, ''),
    'whip': (1 << 12, 0, 0, 11, 1, 128, 150, ''), 'stella': (1 << 13, 0, 0, 8, 15, 64, 150, 'R'),
    # the sisters: their beaten bit, and story bits 14 and 16 (the scene before) and 31 (the good way after)
    'sisters': (1 << 14, 0x80014000, 0, 11, 1, 128, 150, ''),
    'brauner': (1 << 15, 0, 11, 0, 0, 64, 150, 'R'), 'death': (1 << 16, 0, 0, 7, 2, 64, 150, 'R'),
    'dracula': (1 << 17, 0, 0, 9, 1, 64, 150, 'R'), 'doppel': (1 << 25, 0, 9, 0, 61, 64, 150, 'R'),
    # the Nest of Evil's rooms (area 9): no beaten bit to clear
    'balore': (0, 0, 9, 0, 10, 64, 150, 'R'), 'gergoth': (0, 0, 9, 0, 20, 64, 150, 'R'),
    'zephyr': (0, 0, 9, 0, 29, 64, 150, 'R'), 'aguni': (0, 0, 9, 0, 38, 64, 150, 'R'),
    'creature2': (0, 0, 9, 0, 41, 64, 150, 'R'), 'abaddon': (0, 0, 9, 0, 47, 64, 150, 'R'),
    'trio': (0, 0, 9, 0, 57, 64, 150, 'R'),
}
# story bits to set at 0x02111BB4 first: Whip's Memory is in his room's list behind event 32 (bit 0 there), the sisters'
# ritual (0.53, read in the list, an entity of type 8, sub 0x20, before his; his beaten bit alone never brought him)
STORY2, STORY2_SET = 0x02111BB4, {'whip': 1}
EU = (('eu_dullahan', 1, (1, 2, 11)), ('eu_keremet', 4, (0, 4, 10)), ('eu_death', 16, (0, 7, 2)))
EU_SHIFT = 0x3520


def bosses(d, shift=0):
    """the slots holding a boss (enemy id 0x81-0x9A) with code to run"""
    raw = d.peek(ENTS + shift, SIZE * SLOTS)
    out = []
    for s in range(SLOTS):
        x = raw[s * SIZE:(s + 1) * SIZE]
        code = struct.unpack_from('<I', x, 0)[0]
        if 0x81 <= x[0x132] <= 0x9A and code >= 0x02000000:
            out.append(dict(s=s, id=x[0x132], type=x[0x133], code=code, hp=struct.unpack_from('<H', x, 0x128)[0],
                            flags=struct.unpack_from('<H', x, 0x120)[0],
                            x=struct.unpack_from('<i', x, 0x30)[0] >> 12, y=struct.unpack_from('<i', x, 0x34)[0] >> 12))
    return out


def fresh_root(name, src, keep):
    root = os.path.join(W, 'root_' + name)
    if os.path.exists(root):
        shutil.rmtree(root)
    shutil.copytree(src, root, ignore=shutil.ignore_patterns(keep))
    return root


def fight(name):
    bits, story, a, s, r, px, py, walk = CASES[name]
    out = []
    d = Drive(fresh_root(name, SAVE, 'rom_[2-9].dss'))
    try:
        d.cmd('load 1', 'run 30', 'god 1', 'phase 1')
        if bits:
            d.cmd('poke 0x%08x 0x%x 4' % (BOSS_FLAGS, d.u32(BOSS_FLAGS) & ~bits))
        if story:
            d.cmd('poke 0x%08x 0x%x 4' % (STORY, d.u32(STORY) & ~story))
        if name in STORY2_SET:
            d.cmd('poke 0x%08x 0x%x 4' % (STORY2, d.u32(STORY2) | STORY2_SET[name]))
        d.cmd('warp %d %d %d %d %d' % (a, s, r, px, py), 'settle')
        if walk:
            d.cmd('run 90 ' + walk)
        last = None
        for t in range(int(os.environ.get('POLLS', '61'))):
            bs, fl = bosses(d), d.u32(FLAGS)
            key = tuple((b['s'], b['id'], b['type'], b['hp'], b['flags'] & 0xC0) for b in bs)
            if key != last or t % 15 == 0:
                out.append('%s t%02d flags %08x area %d sector %d | %s' % (
                    name, t, fl, d.u8(AREA), d.u8(SECTOR), ' '.join('s%02x:%02x/t%d/%08x hp%d f%04x' % (
                        b['s'], b['id'], b['type'], b['code'], b['hp'], b['flags']) for b in bs[:10])
                    + (' +%d more' % (len(bs) - 10) if len(bs) > 10 else '')))
                last = key
            if fl & 0x80000000:          # a talk: tap it on
                d.cmd('tap A 4', 'run 10')
                continue
            live = [b for b in bs if b['code'] >= 0x02200000 and b['hp'] > 0 and (b['flags'] & 0x80)]
            if live:
                b = live[(t // 3) % len(live)]
                d.cmd('hold %d %d' % (b['x'] - 12, max(b['y'], 16)))
            for _ in range(4):
                d.cmd('tap Y 4', 'run 6')
            if t in (3, 30, 60):
                d.cmd('dump %s/%s_t%02d.bin' % (DUMPS, name, t))
        out.append('%s end: beaten %08x flags %08x' % (name, d.u32(BOSS_FLAGS), d.u32(FLAGS)))
    except Exception as e:
        out.append('%s FAILED %s' % (name, e))
    finally:
        try:
            d.close()
        except Exception:
            pass
    return '\n'.join(out)


def europe():
    os.environ['POR_ROM'] = os.path.expanduser('~/por-work/eu/eu.nds')
    for name, bit, room in EU:
        d = Drive(fresh_root(name, EU_ROOT, 'eu_[2-9].dss'))
        try:
            d.cmd('load 1', 'run 30', 'god 1', 'phase 1',
                  'poke 0x%08x 0x%x 4' % (BOSS_FLAGS + EU_SHIFT, d.u32(BOSS_FLAGS + EU_SHIFT) & ~(1 << bit)))
            d.cmd('warp %d %d %d 64 150' % room, 'settle', 'run 90 R')   # the driver's warp adds the shift itself
            for t in range(6):
                bs = bosses(d, EU_SHIFT)
                print(name, 't%d' % t, 'flags %08x area %d sector %d' % (
                    d.u32(FLAGS + EU_SHIFT), d.u8(AREA + EU_SHIFT), d.u8(SECTOR + EU_SHIFT)),
                    ' '.join('s%02x:%02x/t%d/%08x hp%d' % (b['s'], b['id'], b['type'], b['code'], b['hp']) for b in bs[:6]),
                    flush=True)
                for _ in range(3):
                    d.cmd('tap Y 4', 'run 6')
                if t == 2:
                    d.cmd('dump %s/%s_t%02d.bin' % (DUMPS, name, t))
        finally:
            d.close()


if __name__ == '__main__':
    os.makedirs(DUMPS, exist_ok=True)
    names = sys.argv[1:] or list(CASES)
    if 'eu' in names:
        names.remove('eu')
        europe()
    with ThreadPoolExecutor(int(os.environ.get('JOBS', '6'))) as ex:
        for o in ex.map(fight, names):
            print(o, flush=True)
