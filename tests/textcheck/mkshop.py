#!/usr/bin/env python3
"""mkshop.py IN.bin OUT.bin: a RAM dump standing in a shop (game state 8) holding Poison vs. Poison's
items: the Long Sword (124, weapon 28) and Moldy Bread (66), the only ones in the game, and Amanita (71).
Held counts are a block per kind (0.18; ov0 0x021E45A4): consumables 0x02111BF8, weapons 0x02111C2C."""
import sys
ram = bytearray(open(sys.argv[1], 'rb').read())
def at(a): return a - 0x02000000
ram[at(0x020F6284)] = 8
for base, i, n in ((0x02111C2C, 124 - 96, 1), (0x02111BF8, 66, 1), (0x02111BF8, 71, 2)):
    o, sh = at(base) + (i >> 1), (i & 1) * 4
    ram[o] = (ram[o] & ~(15 << sh) & 0xff) | (n << sh)
open(sys.argv[2], 'wb').write(ram)
print('ok')
