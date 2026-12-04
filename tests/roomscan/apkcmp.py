#!/usr/bin/env python3
"""apkcmp.py A.apk B.apk [--lib LIB.so]: entries of two APKs side by side (size, CRC), which differ;
with --lib, whether B's lib/arm64-v8a/libpordual.so is byte-identical to LIB."""
import sys
import zipfile

a, b = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
ia = {i.filename: i for i in a.infolist()}
ib = {i.filename: i for i in b.infolist()}
for n in sorted(set(ia) | set(ib)):
    x, y = ia.get(n), ib.get(n)
    same = x and y and x.CRC == y.CRC and x.file_size == y.file_size
    if not same:
        print('%-50s %10s %10s  %s' % (n, x and x.file_size, y and y.file_size,
                                       'only in A' if not y else 'only in B' if not x else 'DIFFERS'))
print('entries: A %d, B %d, differing %d' % (len(ia), len(ib), sum(
    1 for n in set(ia) | set(ib) if not (n in ia and n in ib and ia[n].CRC == ib[n].CRC))))
if '--lib' in sys.argv:
    lib = open(sys.argv[sys.argv.index('--lib') + 1], 'rb').read()
    inb = b.read('lib/arm64-v8a/libpordual.so')
    print('B lib identical to', sys.argv[sys.argv.index('--lib') + 1], ':', lib == inb)
