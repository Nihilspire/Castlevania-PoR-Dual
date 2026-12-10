#!/usr/bin/env python3
"""stripcmp.py A B [N]: two stripscan.py runs (tags under ~/por-work/stripscan) frame by frame: the frames hashed in
both, those whose wide picture differs (by room, with the continued strips logged near them, from whichever run has
strips.json filled), and frames only in one (a run that stopped). The game is deterministic, so with the same width
a differing frame is the difference between the two runs' switches."""
import json
import os
import sys
from collections import defaultdict

W = os.path.expanduser('~/por-work/stripscan')
a, b = sys.argv[1], sys.argv[2]
top = int(sys.argv[3]) if len(sys.argv) > 3 else 40
A = json.load(open(os.path.join(W, a, 'frames.json')))
B = json.load(open(os.path.join(W, b, 'frames.json')))
S = {}
for t in (a, b):
    S.update(json.load(open(os.path.join(W, t, 'strips.json'))))
both = set(A) & set(B)
diff = sorted((k for k in both if A[k][0] != B[k][0]),
              key=lambda k: (tuple(int(v) for v in k.split(':')[0].split('_')), int(k.split(':')[1])))
shiftd = [k for k in both if A[k][1] != B[k][1]]
rooms = defaultdict(list)
for k in diff:
    rooms[k.split(':')[0]].append(int(k.split(':')[1]))
sroom = defaultdict(int)
for k, n in S.items():
    sroom[k.split(':')[0]] += n
print('frames in both %d: identical %d, differ %d (shift differs %d); only in %s %d, only in %s %d'
      % (len(both), len(both) - len(diff), len(diff), len(shiftd), a, len(set(A) - set(B)), b, len(set(B) - set(A))))
print('rooms with continued strips started anew: %d (%d frames with any)' % (len(sroom), len(S)))
print('rooms with a differing frame: %d' % len(rooms))
for r, fs in sorted(rooms.items(), key=lambda kv: -len(kv[1]))[:top]:
    near = sum(1 for f in fs if any(S.get('%s:%d' % (r, f - d)) for d in range(0, 3)))
    print('  %-9s %4d frames (%d-%d), %d with strips in that frame or the 2 before; strip runs in the room %d'
          % (r.replace('_', ':'), len(fs), fs[0], fs[-1], near, sroom.get(r, 0)))
json.dump(diff, open(os.path.join(W, b, 'diff-%s.json' % a), 'w'))
