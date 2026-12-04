#!/usr/bin/env python3
"""mkbadending.py [OUTDIR]: the bad ending in the desktop driver, with RAM dumps all the way through, for
endtest.py (WSL python3). OUTDIR defaults to ~/por-work/badend/dumps.

The bad ending comes from beating Stella and Loretta without casting Sanctuary on them. Their fight is in
the Master's Keep's dining room, 0:11:1 (Stella, enemy 0x91, var_a 1 in the room's entity list; Loretta is
0x92), and boss flag bit 14 (0x021119DC & 0x4000) marks it done: clear it and the sisters are back. Story
flag bits 14 and 16 (0x02111BB0) are the room's scenes (its event objects 0xA2 and 0xA4, var_a 0x0E and 0x10):
cleared too, the scene plays and the fight starts after it. Story bit 31 picks the scene after the fight: set
(as in any save past the sisters) it frees them, the good path; cleared, it's the bad ending (event 15).

From the 1000% Jonathan save (~/por-work/save35480, state 1): DEV GOD and PHASE on, bit 14 cleared, warp to
0:11:1. Each sister is set to 1 HP and hit (the player held on her, Y), as mkending.py does with Dracula.
GOD and PHASE go off, then the game runs on its own with A tapped every second while a talk runs in play (and
after every 10 s in any other state but the credits); it stops at the title, or after 50 s in play with no
talk. A dump every 600 frames and at each change of
game state (0x020F6284), area (0x02111785) or global flags' event bit; a shot of both screens at each change.

Writes OUTDIR/seq/NNNN_FFFFFF.bin, play_ / epi_ / cred_ / after_*.bin (as mkending.py names them),
shots/*.ppm, log.txt; states in OUTDIR/root: 5 the fight's start, 6 after it."""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drivefifo import Drive

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/por-work/badend/dumps')
SAVE = os.path.expanduser('~/por-work/save35480')
SISTERS = (0x91, 0x92)
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'seq'))
os.makedirs(os.path.join(OUT, 'shots'))
root = os.path.join(OUT, 'root')
shutil.copytree(SAVE, root, ignore=shutil.ignore_patterns('rom_[2-9].dss'))
log = open(os.path.join(OUT, 'log.txt'), 'w')


def say(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + '\n')
    log.flush()


d = Drive(root)
n = [0]


def dump(kind, f):
    n[0] += 1
    p = os.path.join(OUT, 'seq', '%04d_%06d.bin' % (n[0], f))
    d.cmd('dump ' + p)
    shutil.copy(p, os.path.join(OUT, '%s_%06d.bin' % (kind, f)))


def where():
    w = [l for l in d.cmd('where') if l.startswith('where')]
    return w[-1][6:52] if w else '?'


def sisters():
    out = []
    for s in range(0x31, 0x81):
        b = 0x020FC500 + 0x160 * s
        x = d.peek(b, 0x140)
        if struct.unpack_from('<I', x, 0)[0] > 0x02000000 and x[0x132] in SISTERS:
            out.append(dict(at=b, sub=x[0x132], hp=struct.unpack_from('<H', x, 0x128)[0],
                            x=struct.unpack_from('<i', x, 0x30)[0] >> 12, y=struct.unpack_from('<i', x, 0x34)[0] >> 12))
    return out


d.cmd('load 1', 'run 30')
dump('play', 0)
# boss bit 14 (the sisters beaten) and story bits 14 and 16 of 0x02111BB0 cleared: the room's events 0x0E and
# 0x10 (its special objects 0xA2 and 0xA4) play again; with this save's other flags it's the scene where Jonathan
# tells them Brauner tricked them, then the fight
# The scene after the fight is one of the room's two event objects: 0xA4 (event 16, the sisters freed) if story
# flag bit 31 (0x02111BB0 & 0x80000000) is set, else 0xA3 (event 15, the bad ending). Both create functions test
# that bit (overlay code at 0x022E8DB4 and 0x022E91F4 as loaded here, the special-object table at 0x0221D908;
# the game struct 0x020F6270 + 0x1B940). This finished save has it set, so it's cleared too (the first two tries
# of this script went the good way). Sanctuary (skill 41: the high nibble of 0x02111A80) is taken away as well,
# as a player on the bad path wouldn't have it; owning it isn't what decides.
SANCT = 0x02111A6C + 41 // 2
d.cmd('god 1', 'phase 1', 'poke 0x021119DC 0x%x 4' % (d.u32(0x021119DC) & ~0x4000),
      'poke 0x02111BB0 0x%x 4' % (d.u32(0x02111BB0) & ~0x80014000), 'poke 0x%08x 0x%x 1' % (SANCT, d.u8(SANCT) & 0x0F),
      'warp 0 11 1 128 150', 'settle', 'run 60')
say('Sanctuary owned: %d' % (d.u8(SANCT) >> 4))
d.cmd('shot %s/shots/scene' % OUT)
for i in range(300):
    if not (d.u32(0x0211174C) & 0x80000000):
        break
    d.cmd('tap A 4', 'run 20')
d.cmd('run 30', 'save 5', 'shot %s/shots/fight' % OUT)
say('fight starts after %d taps, boss flags %08x, story %08x, global %08x, %s' % (
    i, d.u32(0x021119DC), d.u32(0x02111BB0), d.u32(0x0211174C), where()))
seen = set()
for i in range(400):
    bs = sisters()
    for b in bs:
        if b['sub'] not in seen:
            seen.add(b['sub'])
            say('  i%d: %02x up, hp %d at %d,%d' % (i, b['sub'], b['hp'], b['x'], b['y']))
    live = [b for b in bs if b['hp'] > 0]
    for b in live:
        if b['hp'] > 1:
            d.cmd('poke 0x%08x 1 2' % (b['at'] + 0x128))
    g = d.u32(0x0211174C)
    if i % 20 == 0:
        say('  i%d: global %08x boss flags %08x sisters %s' % (i, g, d.u32(0x021119DC),
            ' '.join('%02x:%d' % (b['sub'], b['hp']) for b in bs) or '-'))
    if g & 0x80000000 or (not live and i > 10 and not (g & 2)):
        say('  i%d: fight over: global %08x boss flags %08x' % (i, g, d.u32(0x021119DC)))
        break
    if not live:
        d.cmd('hold off', 'run 30')
        continue
    t = live[0]
    d.cmd('hold %d %d' % (t['x'], t['y']), 'tap Y 3', 'run 10', 'tap Y 3', 'run 10')
d.cmd('hold off', 'god 0', 'phase 0', 'run 30', 'save 6')
say('after the fight: boss flags %08x story %08x %08x, %s' % (d.u32(0x021119DC), d.u32(0x02111BB0), d.u32(0x02111BB4),
                                                             where()))

last, still, f, since = None, 0, 0, 0
while f < 60 * 60 * 15:
    d.cmd('run 60')
    f += 60
    since += 60
    g = d.peek(0x020F6284, 3)
    area = d.u8(0x02111785)
    ev = d.u32(0x0211174C) >> 31
    key = (g[0], g[1], area, ev)
    kind = 'cred' if g[0] == 0x0C else 'epi' if (g[0] == 2 and area == 12) else 'play' if g[0] == 2 else 'after'
    if key != last or since >= 600:
        if key != last:
            say('f%6d state %02x %02x area %d event %d -> %s | %s' % (f, g[0], g[1], area, ev, kind, where()))
            d.cmd('shot %s/shots/f%06d' % (OUT, f))
        dump(kind, f)
        since = 0
    still = still + 60 if key == last else 0
    last = key
    if still and ((g[0] == 2 and ev) or (g[0] not in (2, 0x0C) and still % 600 == 0)):
        d.cmd('tap A 4')   # a talk: every second (its text types out slowly); other screens every 10 s
        if g[0] != 2 or still % 1800 == 0:
            say('f%6d tap A (state %02x event %d held %d frames)' % (f, g[0], ev, still))
    if g[0] == 5 and still >= 600:
        break
    if g[0] == 2 and not ev and still >= 3000:
        say('f%6d in play with nothing going on for %d frames: stop (story %08x)' % (f, still, d.u32(0x02111BB0)))
        d.cmd('shot %s/shots/idle' % OUT)
        break
say('done at f', f, 'dumps', n[0])
d.close()
