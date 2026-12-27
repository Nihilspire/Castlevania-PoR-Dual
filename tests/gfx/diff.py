"""mine | the game's | what differs, for frames written by DIFF=dir gltest check: python3 diff.py OUT.png DIR NAME... """
import sys, numpy as np
from PIL import Image
out, d, rows = sys.argv[1], sys.argv[2], []
for n in sys.argv[3:]:
    a, b = [np.asarray(Image.open('%s/%s.frm_%s.ppm' % (d, n, k)).convert('RGB')).astype(int) for k in ('mine', 'game')]
    e = np.abs(a - b).max(2); e = np.where(e > 24, 255, e * 4); rows.append(np.concatenate([a, b, np.repeat(e[..., None], 3, 2)], 1))
w = max(r.shape[1] for r in rows); im = np.concatenate([np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]).clip(0, 255).astype(np.uint8)
im = Image.fromarray(im); im.resize((im.width * 3 // 2, im.height * 3 // 2), 0).save(out)
