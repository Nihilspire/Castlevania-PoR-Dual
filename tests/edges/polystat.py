import re, sys, collections
# Group a POR_WIDE_POLY log's runs by (polygon ID, attribute low byte): count, z range, screen x/y range.
pat = re.compile(r'poly id\s+(\d+) attr ([0-9a-f]{8}) type (\d) n\s+(\d+) x\s+(-?\d+)\.\.\s*(-?\d+) y\s+(-?\d+)\.\.\s*(-?\d+) z (-?\d+)\.\.(-?\d+) tex ([0-9a-f]{8})')
g = collections.defaultdict(lambda: [0, 1 << 40, -(1 << 40), 1 << 40, -(1 << 40), 1 << 40, -(1 << 40), set()])
frame = None
for line in open(sys.argv[1]):
    if line.startswith('poly frame'):
        frame = line.split()[2]
        continue
    m = pat.match(line)
    if not m or m.group(4) == '0':
        continue
    pid, attr = int(m.group(1)), m.group(2)
    key = (pid, attr[6:], attr[:2] != '00' and attr[2:4])
    s = g[(pid, attr[6:])]
    s[0] += 1
    z0, z1 = int(m.group(9)), int(m.group(10))
    x0, x1, y0, y1 = (int(m.group(k)) for k in (5, 6, 7, 8))
    s[1] = min(s[1], z0); s[2] = max(s[2], z1)
    s[3] = min(s[3], x0); s[4] = max(s[4], x1)
    s[5] = min(s[5], y0); s[6] = max(s[6], y1)
    s[7].add(attr[2:6])
for k in sorted(g):
    s = g[k]
    print('id %2d low %s runs %5d z %6d..%6d x %5d..%5d y %5d..%5d alpha/mode %s' % (k[0], k[1], s[0], s[1], s[2], s[3], s[4], s[5], s[6], ','.join(sorted(s[7]))[:60]))
