#!/usr/bin/env python3
"""game.py K [WORK]: films clip K's game in the desktop driver (the DEV build: GOD and PHASE on, so
nothing interrupts the take). Per film frame (two game frames): the wide picture (w%04d.ppm, as WIDE
draws it), both DS screens a frame later (s%04d_top.ppm = the map, _bot.ppm = the game's own 4:3
screen); every 4th film frame the RAM the panel reads (d%04d.bin, 0x020F0000-0x0212FFFF).
WORK defaults to ~/por-work/reel; frames go to WORK/K/raw (game art: they stay in WSL)."""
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
for q, v in clips.QUESTS.items():
    pokes.append('poke 0x%08X 0x%02X 1' % (0x02111EAC + q, v))
# held counts: a block per kind from 0x02111BF8 (0.18, app.js HELD): [first global id, count, offset]
HELD = [(0, 96, 0x00), (96, 73, 0x34), (169, 58, 0x5C), (227, 38, 0x7C), (265, 29, 0x90), (294, 42, 0xA0)]
items = bytearray(base[0x111BF8:0x111BF8 + 0xC0])
for g, n in clips.ITEMS.items():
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
G = clips.gcount(c)        # game frames filmed (fewer than the clip's film frames where a menu covers the game)


def keys_at(gf):
    """the keys held in game frame gf (holds and presses are given in the clip's film frames)"""
    g = gf // 2
    f = clips.film_of(c, g)
    ks = set()
    for f0, f1, keys in c['hold']:
        if f0 <= f < f1:
            ks.update(keys)
    for fp, key in c['press']:
        gp = clips.gframe(c, fp)
        if gp is not None and 0 <= gf - 2 * gp < 4:
            ks.add(key)
    return ''.join(sorted(ks))


room = c['room']
L = ['wide 43', 'edges 1', 'border 3', 'load %d' % c.get('load', 1), 'run 4', 'god 1', 'phase 1', 'run 2'] + pokes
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
borders = {clips.gframe(c, f): b for f, b in c.get('border', [])}
for f in range(G):
    if f in borders:
        L.append('border %d' % borders[f])
    if c.get('pause_load') and f == c['pause'][0]:   # the menu's LOAD as it shuts: on from that state
        L += ['load %d' % c['pause_load'], 'where']
    for half in (0, 1):
        ks = keys_at(2 * f + half)
        L.append('run 1 %s' % ks if ks else 'run 1')
        if half == 0:
            L.append('wshot %s/w%04d.ppm' % (raw, f))
        else:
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
if not os.path.exists(os.path.join(root, 'User', 'savestates', 'rom_%d.dss' % slot)):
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
n = len([f for f in os.listdir(raw) if f.startswith('w')])
print('%s: %d game frames filmed, exit %d' % (k, n, pr.returncode))
sys.exit(0 if n == G else 1)
