# The Eye for Decay's rings (Dec 20, for 0.62)

The Eye for Decay (headgear, head item 1) marks a breakable wall: three rings, white, blue and red, grow from it and
close again, every 128 frames. Nothing showed through 0.61, nor in DraStic, which the core is rebuilt from.

```
wsl -e bash -c "python3 '<por-dual>/tests/rings/rings.py'"            # all of it, USA and Europe, about 6 minutes
python3 rings.py usa place                                            # one region, one part (walls, place, gauge)
POR_BUILD=~/por-work/b61 python3 rings.py usa place                   # an older driver (0.61's fails all four)
```

- `walls`: both players wear the Eye (head slots `0x02112182`, `0x021121EE`), each of the 36 breakable walls (special
  object 0x3B) is entered by warp with the walls' broken marks cleared (`0x02111BA0`-`AB`), and the core must draw
  pieces of ring there (`POR_LINES=1` logs each line it draws). **With the marks left as the 1000% save has them, seven
  walls show no rings: they are broken already, not a fault.**
- `place`: in WIDE, three walls at a room's end and one in the middle of a room, filmed with the rings and without
  (`POR_NO_LINES=1`). The same walk gives the same frames, so what differs is the rings; their centre must be the
  wall's place, 3 px either way.
- `gauge`: Charlotte charges a spell (number 46 in her second slot, MP to spare) in 0:1:4, at its left and right end, in the middle and high
  up at the left end. The gauge's frame must stand over her, 4 px either way, and its outline turn white and red once it's full. 0.61
  fails all four: 43 px off at the ends, and no flash anywhere.

Needs the desktop driver (`make -f native/Makefile TARGET=host host`), `~/por-work/scan/root` (USA, the room scan's) and
`~/por-work/eu` (the Europe ROM and its root). Pictures and logs go to `~/por-work/rings` (game art, local only).

## What was wrong

The game draws a ring as 32 quads with no thickness: corners A, B, B, A. The DS draws a polygon like that as a line
one pixel wide. DraStic's rasterizer (`raster/span.c`, `bands.c`) makes each row right - left pixels wide, so 0, and
draws nothing. The geometry was right all along: place, colour, alpha, timing.

`gpu3d/poly.c` `thicken_line` gives such a quad one DS pixel of thickness across its longer direction, after its
screen positions are worked out. Only quads with no texture and corners of their own. Left alone: all four corners on
one point, and a quad lying along the picture's edge (a textured or plain quad just outside, flattened by the clipper:
the first try thickened 7,000 of those in one pass over the walls).

The game draws its plain-coloured effects in three routines (USA): the ring `0x020069E0`, the arc `0x020066D0` and the
line `0x02006C94`. So the same fault hid more than the Eye's rings:

- rings round Charlotte as she casts most spells, and lines in some sub-weapons and spells;
- the threads that join the sparks round the orb a beaten boss leaves;
- rings in the Whip's Memory and Doppelganger fights, and small sparks in most others;
- the red aiming lines of enemies with rifles.

In WIDE at a room's end the rings also stood up to 43 px off their wall, with the HUD: `docs/widescreen.md` "0.62".

The gauge's flash is the other kind of shape DraStic leaves out: a quad with alpha 0, which the DS draws as its outline alone.
`gauge_outline` (`poly.c`) draws it whole, just behind the fill that covers its inside. Only that quad: the game gives alpha 0 to parts of its
3D models too (Dracula's, and some spells'), which nobody has checked against a DS.
