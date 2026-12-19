#!/usr/bin/env python3
"""watch.py [NAME...]: each boss fight filmed in the desktop driver, to check the panel's hints (app.js BOSS_TIPS)
against what the boss really does (Dec 10; the user: "Yes check them"). WSL python3 -I; README.md here.

Each fight starts as mkdumps.py's does (the 1000% save, the boss's beaten bit and story bits cleared, a warp in, a few
steps), but with GOD only: the player loses no HP, while hits still land, knock back, grab and petrify (PHASE off).
Talks are tapped through. Then up to SECS seconds (75) of 6-second cycles: 4 s watching (the player let go, walking
to stay 50-110 px from the boss) and 2 s of attacks (held beside the boss, Y every other quarter second). A third of
the way in every live boss's HP is cut to 60% of full, two thirds in to 25% (logged as POKE), so the low-HP phases
show inside the take. A shot every 15 frames, and a log line each: the bosses' HP, alive bits and places, the
player's place, and what's in the thrown / called-up slots (0x81 on: code and id). NAME_j plays as Jonathan.

Out: WATCH/NAME/ (W00000.png..., the game screen at 1x: game art, keep it local), WATCH/NAME.log, and contact sheets
WATCH/NAME_sheetN.png (2 shots a second, 40 a sheet). WATCH: ~/por-work/boss/watch (WATCH= moves it). JOBS=6."""
import os
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mkdumps  # noqa: E402
from mkdumps import CASES, BOSS_FLAGS, STORY, FLAGS, ENTS, SIZE, Drive  # noqa: E402

WATCH = os.environ.get('WATCH', os.path.join(mkdumps.W, 'watch'))
SECS = int(os.environ.get('SECS', '75'))
ROUND = 15                       # frames a round: a shot and a log line each
LONG = {'dracula': 150, 'sisters': 110, 'trio': 100, 'stella_ev': 90, 'death_ev': 90,
        'dracula_kill': 120, 'dracula_kill2': 150, 'dracula_kill3': 180, 'dracula_kill4': 180}                                                     # a talk first, or more
                                                                                       # to see (seconds)
# fights mkdumps.py doesn't have, as its CASES: Whip's Memory never came with only his beaten bit cleared, so these
# also clear one late story bit each (0x02111BB0; the save has 1-14, 16-19, 30, 31). None did: he needs event 32 set
# (mkdumps.STORY2_SET, 0.53), which `whip` now does
VARIANTS = {'whip%d' % b: (1 << 12, 1 << b, 0, 11, 1, 128, 150, '') for b in (16, 17, 18, 19)}
# and in the other rooms of the Master's Keep's sector 11 (whip_room0, ...): which one holds his fight
VARIANTS.update({'whip_room%d' % r: (1 << 12, 0, 0, 11, r, 128, 150, '') for r in (0, 2, 3, 4, 5, 6)})
# Keremet: Charlotte's hits never stirred the cauldron, Jonathan's raise a slime column (its head ~120 px up)
VARIANTS['keremet_hi'] = VARIANTS['keremet_up'] = VARIANTS['keremet_mix'] = CASES['keremet']
# Stella's and Death's fights never started with only their beaten bit cleared (frozen 75 s; warped just inside the
# door, the same): their rooms' event objects (type 2, var_a = the story bit) are 9 (Stella, 0:8:15, object 0x9D) and
# 12 (Death, 0:7:2, object 0xA0), read in the driver from the room's entity list (metadata +0x14)
VARIANTS['stella_in'] = (1 << 13, 0, 0, 8, 15, 20, 150, 'R')
VARIANTS['death_in'] = (1 << 16, 0, 0, 7, 2, 20, 150, 'R')
VARIANTS['stella_ev'] = (1 << 13, 1 << 9, 0, 8, 15, 64, 150, 'R')
VARIANTS['death_ev'] = (1 << 16, 1 << 12, 0, 7, 2, 64, 150, 'R')
# dracula_kill: Death's HP set to 0 at round 240 (60 s): does True Dracula (0x9A) come? (neither fell in 150 s;
# he fought on at 0 HP: the game only checks on a hit). dracula_kill2: Dracula set to 1, the next hit fells him
# (Dracula felled: the fight ended at once, both beaten bits, a scene; Death was still up.) dracula_kill3: Death set
# to 1 HP at 15 s, so the first hit that reaches him fells him
# (Death felled: the same, a scene at once.) dracula_kill4: Dracula set to 1 at 15 s, and the take goes on through the
# scene after (NOBREAK): is there a True Dracula after it?
VARIANTS['dracula_kill'] = VARIANTS['dracula_kill2'] = VARIANTS['dracula_kill3'] = CASES['dracula']
VARIANTS['dracula_kill4'] = CASES['dracula']
KILL = {'dracula_kill': (240, 0x90, 0), 'dracula_kill2': (240, 0x99, 1), 'dracula_kill3': (60, 0x90, 1),
        'dracula_kill4': (60, 0x99, 1)}
NOBREAK = {'dracula_kill4'}
# keremet_mix: the second second of each attack window held at the column's head, (dx, dy) from the piece
MIX = {'keremet_mix': (0, -110)}
HOLD_DY = {'dagon': -100, 'keremet_hi': -30, 'keremet_up': -120}   # held this far above the piece: Dagon's body
                                                                   # guards (the frog sits on its back)
PLAYER = 0x02111F98              # the controlled player's slot (drive.c where)


def thrown(d):
    """what the boss has thrown or called up: slots 0x81 on with code, as 'code/id xN' (most common first)"""
    raw = d.peek(ENTS + 0x81 * SIZE, SIZE * 0x3F)
    seen = {}
    for s in range(0x3F):
        x = raw[s * SIZE:(s + 1) * SIZE]
        code = struct.unpack_from('<I', x, 0)[0]
        if code >= 0x02000000 and code < 0x02400000:
            k = '%08x/%02x' % (code, x[0x132])
            seen[k] = seen.get(k, 0) + 1
    return ' '.join('%s x%d' % kv for kv in sorted(seen.items(), key=lambda kv: -kv[1])[:6])


HP = (3000, 3800, 3210, 4000, 5000, 2000, 3800, 3800, 3200, 600, 800, 666, 1500, 2000, 1800, 4444, 2500, 2500, 6000,
      4000, 4500, 3500, 4500, 5000, 6666, 6666)   # BossWatch.HP, 0x81-0x9A


def mkdumps_full(i, area, sector):
    """a boss's full HP as BossWatch.fullHp gives it"""
    if i == 0x90 and area == 0 and sector == 7:
        return 3333
    if i == 0x91 and area == 0 and sector == 8:
        return 1875
    if i == 0x86 and area == 9:
        return 4000
    if i == 0x88 and area == 9:
        return 3500
    return HP[i - 0x81] if 0x81 <= i <= 0x9A else 0


def room_width(d):
    """the room's width in pixels: the full-rate layer's (+0x38) of the four at 0x02112458 (drive.c `room`)"""
    raw = d.peek(0x02112458, 0x70 * 4)
    for i in range(4):
        v = struct.unpack_from('<22I', raw, 0x70 * i)
        if 0x02000000 <= v[0] < 0x02400000 and v[5] == 4096:
            return v[0x0e] & 0xFFFF
    return 0


def player(d):
    e = d.u32(PLAYER)
    if not (ENTS <= e < 0x02111740):
        e = 0x020FCA80
    b = d.peek(e + 0x30, 8)
    return struct.unpack_from('<i', b, 0)[0] >> 12, struct.unpack_from('<i', b, 4)[0] >> 12


def watch(name):
    """NAME: a mkdumps.py case; NAME_j: the same with Jonathan (X before the warp: the save plays as Charlotte)"""
    jon = name.endswith('_j')
    base = name[:-2] if jon else name
    bits, story, a, s, r, px, py, walk = CASES[base] if base in CASES else VARIANTS[base]
    out_dir = os.path.join(WATCH, name)
    os.makedirs(out_dir, exist_ok=True)
    log = []
    rounds = LONG.get(name, SECS) * 60 // ROUND
    d = Drive(mkdumps.fresh_root('w_' + name, mkdumps.SAVE, 'rom_[2-9].dss'))
    try:
        d.cmd('load 1', 'run 30', 'god 1', 'phase 0')
        if jon:
            d.cmd('tap X 4', 'run 90')
        if bits:
            d.cmd('poke 0x%08x 0x%x 4' % (BOSS_FLAGS, d.u32(BOSS_FLAGS) & ~bits))
        if story:
            d.cmd('poke 0x%08x 0x%x 4' % (STORY, d.u32(STORY) & ~story))
        if base in mkdumps.STORY2_SET:
            d.cmd('poke 0x%08x 0x%x 4' % (mkdumps.STORY2, d.u32(mkdumps.STORY2) | mkdumps.STORY2_SET[base]))
        d.cmd('warp %d %d %d %d %d' % (a, s, r, px, py), 'settle')
        if walk:
            d.cmd('run 90 ' + walk)
        # warped in, the boss room's doors never sealed: keep the walk and the hold this far from both ends
        width, EDGE = room_width(d), 56
        log.append('%s room width %d' % (name, width))
        dead_for, held = 0, False
        for t in range(rounds):
            bs = mkdumps.bosses(d)
            fl = d.u32(FLAGS)
            plx, ply = player(d)
            live = [b for b in bs if b['code'] >= 0x02200000 and b['hp'] > 0 and (b['flags'] & 0x80)]
            # the low-HP phases: a third of the way in, every live boss to 60% of its full HP at most, two thirds in
            # to 25% (logged; the next hit is the game's own)
            if base in KILL and t == KILL[base][0]:
                for b in live:
                    if b['id'] == KILL[base][1]:
                        d.cmd('poke 0x%08x %d 2' % (ENTS + b['s'] * SIZE + 0x128, KILL[base][2]))
                        log.append('%s t%04d KILL %02x hp %d -> %d' % (name, t, b['id'], b['hp'], KILL[base][2]))
            elif t in (rounds // 3, 2 * rounds // 3) and base not in KILL:
                share = 0.6 if t == rounds // 3 else 0.25
                for b in live:
                    full = mkdumps_full(b['id'], a, s)
                    if b['hp'] > full * share:
                        d.cmd('poke 0x%08x 0x%x 2' % (ENTS + b['s'] * SIZE + 0x128, int(full * share)))
                        log.append('%s t%04d POKE %02x hp %d -> %d' % (name, t, b['id'], b['hp'], int(full * share)))
            log.append('%s t%04d %5.2fs flags %08x | P %d,%d | %s | thrown %s' % (
                name, t, t * ROUND / 60, fl, plx, ply,
                ' '.join('%02x hp%d f%04x %d,%d' % (b['id'], b['hp'], b['flags'], b['x'], b['y']) for b in bs[:4]),
                thrown(d)))
            keys = ''
            if fl & 0x80000000:                      # a talk: tap it on
                if held:
                    d.cmd('hold off')
                    held = False
                d.cmd('tap A 4', 'run %d' % (ROUND - 6))
            else:
                phase = t % 24
                if live and phase >= 16:             # 2 s of attacks, held beside the boss
                    b = live[(t // 24) % len(live)]
                    side = -30 if plx <= b['x'] else 30
                    hx, hy = b['x'] + side, b['y'] + HOLD_DY.get(base, 0)
                    if base in MIX and phase >= 20:
                        hx, hy = b['x'] + MIX[base][0], b['y'] + MIX[base][1]
                    if width:
                        hx = min(max(hx, EDGE), width - EDGE)
                    d.cmd('hold %d %d' % (hx, max(hy, 16)))
                    held = True
                    if phase % 2 == 0:
                        # turned toward the boss first: the walk away left the player facing off (Dec 10, Keremet's
                        # first take: every attack went the other way)
                        d.cmd('run 1 %s' % ('R' if b['x'] > hx else 'L'), 'tap Y 4', 'run %d' % (ROUND - 7))
                    else:
                        d.cmd('run %d' % ROUND)
                else:
                    if held:
                        d.cmd('hold off')
                        held = False
                    if live:
                        dx = live[0]['x'] - plx
                        if abs(dx) > 110:
                            keys = 'R' if dx > 0 else 'L'
                        elif abs(dx) < 50:
                            keys = 'L' if dx > 0 else 'R'
                        if width and ((keys == 'L' and plx < EDGE) or (keys == 'R' and plx > width - EDGE)):
                            keys = ''
                    d.cmd('run %d %s' % (ROUND, keys) if keys else 'run %d' % ROUND)
            d.cmd('shot %s/s%05d' % (out_dir, t))
            if bs and not live:
                dead_for += 1
            elif live:
                dead_for = 0
            if dead_for > 16 and base not in NOBREAK:   # 4 s after the last boss fell
                break
        log.append('%s end: beaten %08x flags %08x' % (name, d.u32(BOSS_FLAGS), d.u32(FLAGS)))
    except Exception as e:
        log.append('%s FAILED %s' % (name, e))
    finally:
        try:
            d.close()
        except Exception:
            pass
    open(os.path.join(WATCH, name + '.log'), 'w').write('\n'.join(log) + '\n')
    sheets(name)
    return '%s: %d rounds, %s' % (name, len(log) - 1, log[-1])


def sheets(name):
    """the game screen (whichever of the two DS screens has the HUD's moving picture: the busier one) as PNG at 1x,
    and contact sheets of every other shot, 40 a sheet (8 x 5), each captioned with its time"""
    from PIL import Image, ImageDraw
    out_dir = os.path.join(WATCH, name)
    shots = sorted(f for f in os.listdir(out_dir) if f.endswith('_top.ppm'))
    frames = []
    for f in shots:
        t = int(f[1:6])
        top = Image.open(os.path.join(out_dir, f)).convert('RGB')
        bot = Image.open(os.path.join(out_dir, f.replace('_top', '_bot'))).convert('RGB')
        # the game is on the DS lower screen (CLAUDE.md), which nds_screens_rgba may name either way: keep the one
        # that changes more from the shot before
        frames.append((t, top, bot))
    if not frames:
        return
    def busy(i, which):
        if i == 0:
            return 0
        a, b = frames[i - 1][which].tobytes(), frames[i][which].tobytes()
        return sum(1 for p, q in zip(a, b) if p != q)
    pick = 1 if sum(busy(i, 1) for i in range(1, min(len(frames), 20))) >= \
        sum(busy(i, 2) for i in range(1, min(len(frames), 20))) else 2
    for t, top, bot in frames:
        (top if pick == 1 else bot).save(os.path.join(out_dir, 'W%05d.png' % t))
    for f in os.listdir(out_dir):
        if f.endswith('.ppm'):
            os.remove(os.path.join(out_dir, f))
    every = [fr for fr in frames if fr[0] % 2 == 0]
    for n in range(0, len(every), 40):
        part = every[n:n + 40]
        sh = Image.new('RGB', (8 * 256, 5 * 204), (20, 20, 20))
        dr = ImageDraw.Draw(sh)
        for i, (t, top, bot) in enumerate(part):
            x, y = (i % 8) * 256, (i // 8) * 204
            sh.paste(top if pick == 1 else bot, (x, y + 12))
            dr.text((x + 3, y), '%s %.2fs (t%d)' % (name, t * ROUND / 60, t), fill=(255, 255, 0))
        sh.save(os.path.join(WATCH, '%s_sheet%d.png' % (name, n // 40 + 1)))


if __name__ == '__main__':
    os.makedirs(WATCH, exist_ok=True)
    names = sys.argv[1:] or list(CASES)
    with ThreadPoolExecutor(int(os.environ.get('JOBS', '6'))) as ex:
        for o in ex.map(watch, names):
            print(o, flush=True)
