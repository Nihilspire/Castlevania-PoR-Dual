#!/usr/bin/env python3
"""game.py K [WORK]: films clip K's game in the desktop driver (the DEV build: GOD and PHASE on, so
nothing interrupts the take). Per film frame (two game frames): the wide picture (w%04d.ppm, as WIDE
draws it), both DS screens a frame later (s%04d_top.ppm = the map, _bot.ppm = the game's own 4:3
screen); every 4th film frame the RAM the panel reads (d%04d.bin, 0x020F0000-0x0212FFFF).
WORK defaults to ~/por-work/reel; frames go to WORK/K/raw (game art: they stay in WSL).
0.31's clips (SIZZLE_SET=new): REWIND held (rwhold) where the clip says, fast forward as four game frames a film
frame, the Europe ROM and its own root (rom 'eu').
0.59's 28 (`aim`): the Sisters' touches, from the app's SisterCursor (sister.py), given with the driver's `stylus`; the
cursor a game frame is kept in WORK/K/sister.json for compose.py."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

k = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel')
c = clips.by_key(k)
raw = os.path.join(W, k, 'raw')
os.makedirs(raw, exist_ok=True)
for f in os.listdir(raw):
    os.remove(os.path.join(raw, f))
P = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RAM_LO, RAM_HI = 0x020F0000, 0x02130000   # past 0x02122BE6 too: the room's own talk (TALK, 0.18)

# the made-up values (clips.py), as pokes over the save's own
base = open(os.path.expanduser('~/por-work/dumps/save35480_keep.bin'), 'rb').read()
pokes = []
for q, v in {**clips.QUESTS, **c.get('quests', {})}.items():   # 0.64's patch notes: a clip's own quest states
    pokes.append('poke 0x%08X 0x%02X 1' % (0x02111EAC + q, v))
# held counts: a block per kind from 0x02111BF8 (0.18, app.js HELD): [first global id, count, offset]
HELD = [(0, 96, 0x00), (96, 73, 0x34), (169, 58, 0x5C), (227, 38, 0x7C), (265, 29, 0x90), (294, 42, 0xA0)]
items = bytearray(base[0x111BF8:0x111BF8 + 0xC0])
ITEMS = dict(clips.ITEMS)
ITEMS.update(c.get('items', {}))   # a clip's own made-up counts (0.34's 23: the Zombie's drops not held)
for g, n in ITEMS.items():
    first, _, off = next(h for h in HELD if h[0] <= g < h[0] + h[1])
    i, sh = off + ((g - first) >> 1), ((g - first) & 1) * 4
    items[i] = (items[i] & ~(15 << sh) & 0xFF) | (n << sh)
for i, b in enumerate(items):
    if b != base[0x111BF8 + i]:
        pokes.append('poke 0x%08X 0x%02X 1' % (0x02111BF8 + i, b))
for s, sp in clips.SP.items():
    pokes.append('poke 0x%08X 0x%04X 2' % (0x02111CB8 + 2 * s, 0x4000 | sp))


if c.get('pokes') is False:
    pokes = []
if c.get('maps'):   # 0.59's: made-up map shares, over a state with every map full (2 bits a tile, 8 tiles a halfword)
    arm9 = open(os.path.expanduser('~/por-work/rom.nds'), 'rb').read(0x200000)
    for a, (base_a, share) in enumerate(zip((0x02111794, 0x021118AC, 0x021118D6, 0x021118F8, 0x02111922, 0x02111812, 0x02111844,
                                             0x0211186C, 0x02111890, 0x0211194E), c['maps'])):
        o = 0x4000 + 0xBF914 + 2 * a   # the map's number of tiles (tests/endcard/endtest.py)
        words = -(-(arm9[o] | arm9[o + 1] << 8) // 8)
        for j in range(round(words * share / 100), words):
            pokes.append('poke 0x%08X 0 2' % (base_a + 2 * j))
G = clips.gcount(c)        # game frames filmed (fewer than the clip's film frames where a menu covers the game)
# game frames run per filmed frame: two, four under fast forward (the app's x2 shows every other frame)
STEPS = [4 if clips.in_ff(c, clips.film_of(c, g)) else 2 for g in range(G)]
START = [0]
for s in STEPS:
    START.append(START[-1] + s)
PRESSED = {}               # a press holds its key 4 game frames from the first of its film frame
for fp, key in c['press']:
    gp = clips.gframe(c, fp)
    if gp is not None:
        for i in range(4):
            PRESSED.setdefault(START[gp] + i, set()).add(key)


def keys_at(g, i):
    """the keys held in the i-th game frame of filmed frame g (holds and presses are given in film frames)"""
    f = clips.film_of(c, g)
    ks = set(PRESSED.get(START[g] + i, ()))
    for f0, f1, keys in c['hold']:
        if f0 <= f < f1:
            ks.update(keys)
    return ''.join(sorted(ks))


room = c['room']
# WIDE's width a side: 43 (16:9) unless the clip says (the one-screen GIF: 16, MainActivity.wideFit's 3:2 for 960 x 640)
L = ['wide %d' % c.get('wide', 43), 'edges 1', 'border 3', 'load %d' % c.get('load', 1), 'run 4', 'god 1', 'phase 1', 'run 2'] + pokes
L += c.get('setup', [])    # before the warp: e.g. a boss's beaten bit cleared, so the room loads with the fight
ps = c.get('prestate')
if ps:   # a state saved in another room first, for the pause menu's LOAD; its picture the game's screen as saved
    L += ['warp %d %d %d %d %d' % (ps['room'] + ps['at']), 'settle 600 40', 'run 30', 'where',
          'save %d' % ps['slot'], 'shot %s/slot%d' % (raw, ps['slot'])]
if room:
    L += ['warp %d %d %d %d %d' % (room + c['at']), 'settle 600 40']
L += c.get('pre', []) + ['where', 'peek 0x02111785 1']
if c.get('who') == 'J':
    # the save comes up with Charlotte; X (this save's switch button) hands over to Jonathan before filming
    L += ['tap X 4', 'run 90', 'peek 0x02111F98 4']
if c.get('saveto'):   # the launcher's LOAD: this state saved, its picture shot, and loaded as the app starts it
    L += ['save %d' % c['saveto'], 'shot %s/slot%d' % (raw, c['saveto']), 'load %d' % c['saveto'], 'where']
if c.get('rewind'):   # REWIND on (the app's default), its history from the first filmed frame
    L += ['rewind 1 2 64']
borders = {clips.gframe(c, f): b for f, b in c.get('border', [])}
rw = {}
for f0, f1 in c.get('rewind', []):
    rw[clips.gframe(c, f0)] = 'rwhold 1'
    rw[clips.gframe(c, f1)] = 'rwhold 0'
SIS = None
if c.get('aim'):
    import sister
    SIS = sister.schedule(c, G, os.path.join(W, k, 'javac'))
    json.dump(SIS, open(os.path.join(W, k, 'sister.json'), 'w'))
for f in range(G):
    if f in borders:
        L.append('border %d' % borders[f])
    if f in rw:
        L += [rw[f], 'rwinfo']
    if c.get('pause_load') and f == c['pause'][0]:   # the menu's LOAD as it shuts: on from that state
        L += ['load %d' % c['pause_load'], 'where']
    n = STEPS[f]
    for i in range(n):
        ks = keys_at(f, i)
        s = SIS[START[f] + i] if SIS else None
        if s and s['down']:   # the touch there for this frame; the keys held stay as the last `run` had them
            L.append('stylus %d %d 1' % (s['tx'], s['ty']))
        else:
            L.append('run 1 %s' % ks if ks else 'run 1')
        if i == n - 2:
            L.append('wshot %s/w%04d.ppm' % (raw, f))
        elif i == n - 1:
            L.append('shot %s/s%04d' % (raw, f))
    if f % 4 == 0:
        L.append('dump %s/full%04d.bin' % (raw, f))
    if f % 60 == 0:
        L.append('where')
        L.append('peek 0x02111785 1')
L += ['where', 'quit']
script = os.path.join(W, k, 'game.txt')
open(script, 'w').write('\n'.join(L) + '\n')

# run, cutting each RAM dump to the panel's range as it's written
env = dict(os.environ, ROOT=os.path.join(W, 'root%s' % k))
root = env['ROOT']
slot = c.get('load', 1)
src = c.get('src', '~/por-work/scan/root')
if c.get('rom') == 'eu':   # Europe: its ROM, and the 1000% file's own root (eu.dsv, eu_1.dss at Master's Keep)
    env['POR_ROM'] = os.path.expanduser('~/por-work/eu/eu.nds')
    if not os.path.exists(os.path.join(root, 'User', 'savestates', 'eu_%d.dss' % slot)):
        subprocess.check_call(['bash', '-c', 'mkdir -p "%s" && cp -r ~/por-work/eu/root/. "%s/"' % (root, root)])
elif not os.path.exists(os.path.join(root, 'User', 'savestates', 'rom_%d.dss' % slot)):
    subprocess.check_call(['bash', '-c', 'mkdir -p "%s/User/savestates" "%s/User/backup" && cp -r ~/por-work/scan/root/system "%s/" && '
                           'cp ~/por-work/scan/root/User/backup/* "%s/User/backup/" && cp %s/User/savestates/rom_%d.dss "%s/User/savestates/"'
                           % (root, root, root, root, src, slot, root)])
log = open(os.path.join(W, k, 'game.log'), 'w')
pr = subprocess.Popen(['bash', 'tests/roomscan/run.sh', script], cwd=P, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in pr.stdout:
    log.write(line)
    if line.startswith('where') or line.startswith('02111f98') or line.startswith('02111785'):
        print(k, line.strip(), flush=True)
pr.wait()
log.close()
for name in sorted(os.listdir(raw)):
    if name.startswith('full'):
        full = open(os.path.join(raw, name), 'rb').read()
        open(os.path.join(raw, 'd' + name[4:]), 'wb').write(full[RAM_LO - 0x02000000:RAM_HI - 0x02000000])
        os.remove(os.path.join(raw, name))
if SIS:   # who leads, by the take's RAM, against the clip's `leads`
    for g in range(0, G, 4):
        who = open(os.path.join(raw, 'd%04d.bin' % g), 'rb').read()[0x02111F56 - RAM_LO]
        if who != SIS[min(len(SIS) - 1, START[g] + 2)]['lead']:   # the dump is the frame's end: the next one's lead
            print('%s: after film frame %d the RAM has %d in the lead, the clip %d' % (k, g, who, SIS[START[g] + 2]['lead']))
n = len([f for f in os.listdir(raw) if f.startswith('w')])
print('%s: %d game frames filmed, exit %d' % (k, n, pr.returncode))
sys.exit(0 if n == G else 1)
