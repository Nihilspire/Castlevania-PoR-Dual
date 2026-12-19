#!/bin/bash
# movie.sh: the opening movie in WIDE (0.54). A fresh start left alone: the logos, the title, then the film (game state
# 0x0A), twice over. The same run with the old way (POR_WIDE_OLDPLAIN=1, the film's edge pixels carried out) and as
# built, a picture every 12 frames. Passes when the DS screens and the film's own 256 columns are the same in both, and
# every lit frame of the film has a border beside it. About 4 minutes; pictures (game art) in ~/por-work/movie.
#   [WIDE_E=43] [BORDER=3] [ROM=...] [N=600] bash tests/edges/movie.sh
P=$(cd "$(dirname "$0")/../.." && pwd); cd "$P"
W=~/por-work/movie; E=${WIDE_E:-43}; B=${BORDER:-3}; N=${N:-600}
one() { local n=$1; shift; rm -rf $W/$n $W/root_$n; mkdir -p $W/$n; cp -r ~/por-work/root $W/root_$n
  { echo "wide $E"; echo "edges 1"; echo "border $B"; echo "run 2300"
    for i in $(seq 0 $N); do echo "run 12"; echo "wshot $W/$n/w$i.ppm"; echo "shot $W/$n/s$i"; done; } > $W/$n/script.txt
  ROOT=$W/root_$n bash tests/roomscan/run.sh $W/$n/script.txt -E POR_WIDE_PLAIN=1 "$@" > $W/$n/log 2> $W/$n/err; rm -rf $W/root_$n; }
one old -E POR_WIDE_OLDPLAIN=1 & one new & wait
grep -a "^plain" $W/new/err
E=$E N=$N python3 - <<'EOF'
import os, sys
import numpy as np
from PIL import Image
W, E, N = os.path.expanduser('~/por-work/movie/'), int(os.environ['E']), int(os.environ['N'])
rd = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(int)
ds = mid = bare = film = 0
for i in range(N + 1):
    ds += open(W + 'old/s%d_bot.ppm' % i, 'rb').read() != open(W + 'new/s%d_bot.ppm' % i, 'rb').read()
    a, b = rd(W + 'old/w%d.ppm' % i), rd(W + 'new/w%d.ppm' % i)
    m = b[:, E:E + 256]
    mid += bool((a[:, E:E + 256] != m).any())
    if (a != b).any():                      # a frame of the film: its sides are the border's now
        film += 1
        bare += bool(m.max() > 60 and max(b[:, :E].max(), b[:, E + 256:].max()) < 20)
print('moments %d, of the film %d | DS screens differing %d | the film itself differing %d | lit with no border %d' % (N + 1, film, ds, mid, bare))
ok = film > 0 and not (ds or mid or bare)
print('PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
EOF
