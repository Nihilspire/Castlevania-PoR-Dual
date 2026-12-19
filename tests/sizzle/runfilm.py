#!/usr/bin/env python3
"""runfilm.py K [WORK]: the panel's RUN page for clip K (a clip with `kept`, 0.59's GIFs), as the app makes it: the app's own
RunWatch on the PC's JVM (RunFilm.java), given the clip's `kept` as what it had stored and then game.py's RAM, every 4th
film frame (the app reads every other game frame, so a split comes in up to about a tenth of a second later here).
Writes WORK/K/run.json: what Native.run() gives at each film frame. A clip without `kept`: nothing to do."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402

k = sys.argv[1]
W = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/por-work/reel')
c = clips.by_key(k)
if not c.get('kept'):
    print('%s: no run in this clip' % k)
    sys.exit(0)
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.path.join(HERE, '..', '..'))
raw, cls = os.path.join(W, k, 'raw'), os.path.join(W, k, 'javac')
os.makedirs(cls, exist_ok=True)
subprocess.check_call(['javac', '-nowarn', '--release', '8', '-encoding', 'UTF-8', '-d', cls,
                       os.path.join(P, 'app', 'src', 'com', 'jack', 'pordual', 'RunWatch.java'), os.path.join(HERE, 'RunFilm.java')])
lines = []
for f in range(clips.n_of(c)):
    g = clips.gframe(c, f)
    new = g is not None and g % 4 == 0 and not clips.menu_shown(c, f)
    lines.append('%d %s' % (f, 'd%04d.bin' % g if new else '-'))
sched, kept, out = (os.path.join(W, k, n) for n in ('run_sched.txt', 'run_kept.txt', 'run.json'))
open(sched, 'w').write('\n'.join(lines) + '\n')
open(kept, 'w').write(c['kept'])
subprocess.check_call(['java', '-cp', cls, 'com.jack.pordual.RunFilm', raw, sched, kept, out])
R = json.load(open(out))
was = None
for f, r in enumerate(R):   # a line whenever a split comes in or goes
    s = r and r['s']
    if s != was:
        print('%s %3d clock %s splits %s' % (k, f, r and r['time'], s))
    was = s
