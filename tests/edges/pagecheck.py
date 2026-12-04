#!/usr/bin/env python3
"""pagecheck.py walk.log: for each wide shot, what each side shows.
  repeat  the side is the far edge of the same picture wrapping round (the 0.3 fault)
  border  the side is the same on every row pattern as the border styles draw (dark/gold, no wrap)
  room    neither (the room carried on, or something else)
A side counts as a repeat when it matches the opposite edge of the middle in most pixels."""
import re, sys
from PIL import Image

log = sys.argv[1]
state = '?'
counts = {}
for line in open(log):
    m = re.match(r'room \S+ state (\w+)', line)
    if m:
        state = m.group(1)
        continue
    m = re.match(r'wshot (\S+) shift (-?\d+)', line)
    if not m:
        continue
    im = Image.open(m.group(1)).convert('RGB')
    W, H = im.size
    E = (W - 256) // 2
    px = im.load()
    def same(x0, x1, n):
        hit = tot = 0
        for y in range(H):
            for k in range(n):
                a, b = px[x0 + k, y], px[x1 + k, y]
                if a != (0, 0, 0) or b != (0, 0, 0):
                    tot += 1
                    hit += a == b
        return hit / tot if tot else 1.0
    # left side wrapping: shows DS columns 256-E..255, which sit at wide 256..256+E-1
    lrep = same(0, 256, E)
    rrep = same(256 + E, E, E)
    lit = sum(1 for y in range(H) for x in range(E, E + 256) if px[x, y] != (0, 0, 0)) > 0
    def kind(r):
        return 'black' if not lit else 'REPEAT' if r > 0.9 else 'ok'
    k = (kind(lrep), kind(rrep))
    counts[(state, k)] = counts.get((state, k), 0) + 1
    print('%-12s state %s  left %-6s (%.2f)  right %-6s (%.2f)%s' % (m.group(1).split('/')[-1], state,
          k[0], lrep, k[1], rrep, '' if lit else '  [black]'))
print('summary:', ', '.join('state %s %s/%s: %d' % (s, a, b, n) for (s, (a, b)), n in sorted(counts.items())))
