#!/bin/bash
# pairs.sh AREA SECTOR ROOM X Y [EXTRA]: ten frames in a row, each of mine against the game's own neighbours; the diagonal must be lowest
P="$(cd "$(dirname "$0")/../.." && pwd)"; W=~/por-work/tb; R=$W/root_pairs_$$; D=$W/pairs_$$; mkdir -p $D; cp -r ~/por-work/scan/root $R
{ echo "wide ${6:-43}"; printf 'edges 1\nborder 3\ncap 1\nload 1\nrun 4\ngod 1\nphase 1\nrun 2\n'; echo "warp $1 $2 $3 $4 $5"; printf "settle 600 6\nhold $4 $5\nrun 40\nhold off\nrun 50\nhold R\n" | grep -v 'hold R'
  for k in 0 1 2 3 4 5 6 7 8 9; do echo "frm $D/$k.frm"; echo "tap R 1"; done; echo quit; } > $D/x.txt
nice bash "$P/tools/drive.sh" $D/x.txt $R 2>&1 | grep -v ok
LP_NUM_THREADS=3 DIFF=$D $W/gltest check 192 $D/?.frm > $D/log 2>/dev/null
python3 - $D <<'E'
import sys, numpy as np
from PIL import Image
g = lambda k, m: np.asarray(Image.open('%s/%d.frm_%s.ppm' % (sys.argv[1], k, m))).astype(int)[40:]
M, G = [[g(k, m) for k in range(10)] for m in ('mine', 'game')]
for i in range(10): print('mine %d against the game\'s' % i, ' '.join('%5.2f%s' % (100 * (abs(M[i] - G[j]).max(2) > 24).mean(), '*' if i == j else ' ') for j in range(10)))
E
rm -r $R $D
