# Backgrounds and parallax (0.11)

The user's report: City of Haze's sky "doesn't stretch the full wide render". Found and fixed in the core
(`gpu3d/wide3d.c`); `docs/widescreen.md` "0.11". Run from WSL with the material in `~/por-work` (see
`CLAUDE.md`); copies of the scripts kept here, as run in `~/por-work/show` and `~/por-work/edge`.

**Getting into a portrait world on the PC** (no save is there): the 1000% save's save room (state 1,
area 0 sector 10 room 3) has one door, its door list in arm9 RAM at `0x020E7D68` (16 bytes a door, the
destination room's metadata pointer first). Point it at a castle portrait room, walk left through it,
then press Up along the room: the portrait takes you in. `px11.py` does it for City of Haze (portrait
room area 0 sector 1 room 0, metadata `0x020E4F88`); `px20.py TAG META` for any portrait room. A door
pointed straight into another area's room crashes the emulator or hangs on black: the area's room
overlay never loads (the game only loads it through the portrait). The states this left in the 1000%
save's root (`~/por-work/save35480`): 7 City of Haze's entry room, 8 its room 1 mid-way (768 wide).

| File | What |
|---|---|
| `rooms.py [AREA]` | Every area's sectors and rooms from the ROM's arm9 (list at `0x020DF36C`): metadata pointer and its 8 words (+0x08 layers, +0x14 entities, +0x18 doors) |
| `doors.py META` | A room's door list |
| `ents.py [AREA] [TYPE]` | Entities of a type in an area's rooms (in the sector overlays); type 2 special objects: 0x1A the portraits (var_a the area), 0x1D the save statues |
| `px11.py`, `px12.py`, `px13.py` | Into City of Haze; a walk right with the layers; state 8 mid-room with a VRAM dump and the 2D registers |
| `bgmap.py VDUMP BG` | A text BG's map from a `vdump` (BG2 there was empty: the sky isn't 2D) |
| `px16.sh` | City of Haze room 1 mid-room and on to its end, with the backdrop handling and without (`POR_WIDE_NOBACKDROP`) |
| `px17.py TAG`, `px19.sh` | The room's end in 2-frame steps (every shot from shift -3 on has the same wide camera), checked with `../edges/refcheck.py` against f30 |
| `kclip.py LOG` | From `POR_WIDE_POLY=20/20`: each perspective batch's first vertex against the camera; K = clip x per pixel of camera (the same for every batch: a camera translation) |
| `px20.py`, `px20.sh` | Three more portrait worlds walked (areas 3, 5, 7; area 3's portrait didn't take) with `sidecheck.py` (black share of each side against the middle) |
| `regress11.sh` | The n3 walk against 0.8's frames, `../edges/offcheck.sh`, the Change Cube check |
| `walk2.py`, `up2.py` | Shots with their room and layers; pictures stacked at 2x |

Debug switches (desktop build): `POR_WIDE_NOBACKDROP=1` and `POR_WIDE_NOPERSP=1` turn the two 0.11 changes
off (0.10's picture); `POR_WIDE_PERSPK=1` prints K as it's learnt; `POR_WIDE_POLY` now prints each run's
w range, `BACKDROP` on backdrop quads, and each batch's first vertex.
