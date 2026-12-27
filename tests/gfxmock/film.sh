s="$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
O="$(realpath ~/pd)/../Renders/graphics-mockups"; mkdir -p "$O"
which ffmpeg || exit 1
for n in haze school pyramid; do for p in 0 1 2 3; do python3 "$s/film.py" $n $p 4 2>&1 | tail -2 & done; done; wait
python3 "$s/film.py" join "$O"
python3 - "$O" <<'E'
import os, sys
from PIL import Image
G = os.path.expanduser('~/por-work/gfx/s/')
for n in ('haze', 'school', 'pyramid', 'moon', 'burnt', 'forest'):
    for m in ('now', 'sharp', 'smooth', 'light', '3d'):
        f = G + n + '/m_%s.png' % m
        if os.path.exists(f): Image.open(f).save('%s/%s-%s.jpg' % (sys.argv[1], n, m), quality=93, subsampling=0)
E
ls -la "$O"; free -m | sed -n 2p
