#!/usr/bin/env python3
"""SELECT in the real game (0.61), in the driver: the app's own press (StatusPage.HOLD frames) puts a game that is on its
status page back on the map; what StatusPage would do over the game's memory, frame by frame, agrees; and the other modes
have no page.

python3 selectcheck.py CLASSES [usa|eu]      CLASSES: StatusPageTest compiled (status.sh does both)

Work in ~/por-work/status/select; game memory, local only."""
import os, re, subprocess, sys
W = os.path.expanduser('~/por-work'); HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, '..', '..')
CLS = sys.argv[1]; eu = len(sys.argv) > 2 and sys.argv[2] == 'eu'
OUT = os.path.join(W, 'status', 'select' + ('_eu' if eu else '')); os.makedirs(OUT, exist_ok=True)
ROOT = os.path.join(W, 'eu/root' if eu else 'alt/root'); D = 0x3520 if eu else 0
PAGE, NOW = 0x02111F4C + D, 0x0211AB30 + D
bad = []
def ok(c, what):
    print(('ok   ' if c else 'FAIL ') + what)
    if not c: bad.append(what)
def drive(name, lines):
    p = os.path.join(OUT, name + '.txt'); open(p, 'w').write('\n'.join(lines + ['quit']) + '\n')
    env = dict(os.environ)
    if eu: env['POR_ROM'] = os.path.join(W, 'eu/eu.nds')
    return subprocess.run(['bash', os.path.join(PD, 'tools/drive.sh'), p, ROOT], env=env, capture_output=True, text=True).stdout
def mem(f): return open(os.path.join(OUT, f + '.bin'), 'rb').read()
def page(f): b = mem(f); return b[PAGE - 0x02000000], b[NOW - 0x02000000]
def seq(files):
    return subprocess.run(['java', '-cp', CLS, 'com.jack.pordual.StatusPageTest', '--seq', hex(D)] + [os.path.join(OUT, f + '.bin') for f in files],
                          capture_output=True, text=True).stdout.split()

# the player's SELECT, as a state saved on the status page would leave it, then the app's
L = ['load 1', 'run 30', 'dump %s/map.bin' % OUT, 'tap E 4']
for i in range(0, 60, 2): L += ['run 2', 'dump %s/go%02d.bin' % (OUT, i)]
L += ['dump %s/status.bin' % OUT, 'tap E 4']
for i in range(0, 60, 2): L += ['run 2', 'dump %s/back%02d.bin' % (OUT, i)]
L += ['dump %s/again.bin' % OUT]
drive('select', L)
ok(page('map') == (0, 0) and page('status') == (1, 1), 'SELECT brings the status page: %s %s' % (page('map'), page('status')))
ok(page('again') == (0, 0), "the app's press (4 frames) brings the map back: %s" % (page('again'),))
n = next(i for i in range(0, 60, 2) if page('back%02d' % i) == (0, 0))
ok(n < 60, 'in %d frames or fewer' % (n + 2))
k = seq(['map'] + ['go%02d' % i for i in range(0, 60, 2)])
ok(k[1] == 'page' and 'S' in k[0] and k[0][0] == '-', 'StatusPage over that memory presses as the page turns: %s' % k)
k = seq(['back%02d' % i for i in range(n, 60, 2)])
ok(k == ['-' * len(range(n, 60, 2)), 'page'], 'and not once the map is back: %s' % k)
if not eu:
    # the pause menu (START), and the other modes' states
    drive('modes', ['load 1', 'run 30', 'tap T 4', 'run 90', 'dump %s/pause.bin' % OUT]
          + sum([['load %d' % s, 'run 30', 'tap E 4', 'run 60', 'dump %s/mode%d.bin' % (OUT, s)] for s in (2, 3, 4, 7)], []))
    st = mem('pause')[0xF6284]
    ok(st == 7 and seq(['map', 'pause']) == ['--', 'page'], 'the pause menu (state %d) keeps the page' % st)
    for s, who in ((2, 'the Sisters'), (3, 'Richter'), (4, 'Old Axe Armor'), (7, 'Boss Rush')):
        ok(page('mode%d' % s) == (0, 0) and seq(['mode%d' % s]) == ['-', 'none'], '%s: SELECT turns no page there, and none is shown' % who)
print('%d failed' % len(bad)); sys.exit(1 if bad else 0)
