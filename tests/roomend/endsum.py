#!/usr/bin/env python3
"""endsum.py ENDALL_OUTPUT: endall.py's output as one line per room end: the wide picture's black columns
at the stop point (ref) and at the very end (end43), end43's differing pixels against ref beside the
moving-things baseline (end0 against end1), endcol.py's columns matching and its columns black where
the game's screen isn't (a fault; * after the count: a hold stopped short of the camera asked for, so
end43 against ref means little there, but endcol.py placed each screen by its real camera). Last, the
ends with any such column."""
import sys, re

cur, rows = None, []
for line in open(sys.argv[1]):
    m = re.match(r'== (\S+)', line)
    if m:
        cur = {'name': m.group(1), 'ref': '?', 'end': '?', 'px': '?', 'base': '?', 'match': '?', 'wrong': '?'}
        rows.append(cur); continue
    if not cur: continue
    m = re.match(r'ref shift \S+, black cols (.*)', line)
    if m: cur['ref'] = m.group(1).strip(); continue
    m = re.match(r'end43 .*\|\s+(\d+) px, black cols (.*)', line)
    if m: cur['px'], cur['end'] = m.group(1), m.group(2).strip(); continue
    m = re.match(r'end0 vs end1 .*\|\s+(\d+) px', line)
    if m: cur['base'] = m.group(1); continue
    m = re.match(r'(right|left) end, wide \S+: (\d+) of (\d+) columns .*black where the game isn.t: ([-\d ]+)(.*)', line)
    if m:
        cur['match'], cur['wrong'] = '%s/%s' % (m.group(2), m.group(3)), m.group(4).strip()
        if 'cameras' in m.group(5): cur['match'] += '*'       # a hold stopped short: placed by its camera
        continue
    m = re.match(r'end43 shift (\S+): not at a room end', line)
    if m: cur['match'], cur['wrong'] = 'narrow', '-'
print('%-20s %-14s %-14s %7s %7s %8s  %s' % ('end', 'ref black', 'end43 black', 'px', 'moving', 'cols', 'black where the game isn\'t'))
for r in rows:
    print('%-20s %-14s %-14s %7s %7s %8s  %s' % (r['name'], r['ref'], r['end'], r['px'], r['base'], r['match'], r['wrong']))
bad = [r['name'] for r in rows if r['wrong'] not in ('-', '?')]
unk = [r['name'] for r in rows if r['wrong'] == '?']
print('%d ends; with black where the game isn\'t: %s; unreadable: %s' % (len(rows), ' '.join(bad) or 'none', ' '.join(unk) or 'none'))
