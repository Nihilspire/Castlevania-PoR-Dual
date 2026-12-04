#!/usr/bin/env python3
"""splice.py file new.js START_MARK END_MARK: replace from the line starting with START_MARK up to
(not including) the line starting with END_MARK by new.js."""
import sys
path, new, a, b = sys.argv[1:5]
src = open(path, encoding='utf-8').read().split('\n')
i = next(k for k, l in enumerate(src) if l.startswith(a))
j = next(k for k, l in enumerate(src) if k > i and l.startswith(b))
out = src[:i] + open(new, encoding='utf-8').read().rstrip('\n').split('\n') + [''] + src[j:]
open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('replaced lines %d-%d' % (i + 1, j))
