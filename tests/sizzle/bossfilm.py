#!/usr/bin/env python3
"""bossfilm.py K [WORK]: the boss bars and the panel's boss reading for clip K (a clip with `boss`, 0.39's GIF), from
game.py's RAM, as the app makes them: the real BossWatch reads the fight and the real BossBars times the bars, on the
PC's JVM (BossFilm.java). MainActivity.bossFrame reads every other UI frame; here at each RAM dump, every 4th film
frame (8 game frames), so a hit reaches the bar up to about a tenth of a second later than in the app. Under a pause
menu it reads every film frame, the paused game's RAM: frameLoop runs bossFrame while `running`, which openMenu
leaves set (Native.pause stops only the core), so BOSS HELP changed in the menu acts at once (OFF clears all, as
bossReset; back on, the bars pop in and fill again, the game still paused). SETTINGS > BOSS HELP is the clip's
`bosshelp`. The bars tick every film frame, as ScreenView draws them.
Writes WORK/K/boss.json: a film frame each, {"p": what Native.boss() gives the panel under HP BAR AND HINTS, "b":
the bars as drawn: [name, label, HP share, pale share, alpha]}. A clip without `boss`: nothing to do."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

k = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel')
c = clips.by_key(k)
if not c.get('boss'):
    print('%s: no boss in this clip' % k)
    sys.exit(0)
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.path.join(HERE, '..', '..'))
raw = os.path.join(W, k, 'raw')
cls = os.path.join(W, k, 'javac')   # a folder per clip: film.sh runs clips at once
os.makedirs(cls, exist_ok=True)
src = os.path.join(P, 'app', 'src', 'com', 'jack', 'pordual')
subprocess.check_call(['javac', '-nowarn', '--release', '8', '-encoding', 'UTF-8', '-d', cls,
                       os.path.join(src, 'BossWatch.java'), os.path.join(src, 'BossBars.java'),
                       os.path.join(HERE, 'BossFilm.java')])
lines, done = [], set()
for f in range(clips.n_of(c)):
    g = clips.gframe(c, f)
    dump = '-'
    if g is not None and clips.menu_shown(c, f):   # the paused game's RAM: the dump at or before its frame
        h = g - g % 4
        while h > 0 and not os.path.exists(os.path.join(raw, 'd%04d.bin' % h)):
            h -= 4
        if os.path.exists(os.path.join(raw, 'd%04d.bin' % h)):
            dump = 'd%04d.bin' % h
    elif g is not None and g % 4 == 0 and g not in done:
        if os.path.exists(os.path.join(raw, 'd%04d.bin' % g)):
            dump = 'd%04d.bin' % g
            done.add(g)
    lines.append('%d %d %s' % (f, clips.bosshelp_at(c, f), dump))
sched = os.path.join(W, k, 'boss_sched.txt')
open(sched, 'w').write('\n'.join(lines) + '\n')
out = os.path.join(W, k, 'boss.json')
subprocess.check_call(['java', '-cp', cls, 'com.jack.pordual.BossFilm', raw, sched, out])
B = json.load(open(out))
# a line a second: the bars and the panel's reading
for f in range(0, len(B), 30):
    print('%s %3d help %d | bars %s | panel %s' % (k, f, clips.bosshelp_at(c, f),
          ' '.join('%s %s %.2f/%.2f a%.2f' % tuple(b) for b in B[f]['b']) or '-',
          ' '.join('%d:%d/%d' % (p['id'], p['hp'], p['max']) for p in B[f]['p']) or '-'))
