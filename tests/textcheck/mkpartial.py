#!/usr/bin/env python3
"""mkpartial.py IN.bin OUT.bin: a RAM dump like the one 0.11's overlaps showed with (MASTERY: Knife and Axe owned,
Knife 6 SP, Axe 0), from the new game's dump: the owned nibbles of skills 10 (Knife) and 11 (Axe) and
their SP."""
import sys
ram = bytearray(open(sys.argv[1], 'rb').read())
base = 0x02000000
def at(a): return a - base
ram[at(0x02111A6C) + 5] = 0x11                 # skills 10 and 11 owned (a nibble each, low first)
ram[at(0x02111CB8) + 20:at(0x02111CB8) + 24] = bytes([6, 0, 0, 0])   # SP: Knife 6, Axe 0
open(sys.argv[2], 'wb').write(ram)
print('ok')
