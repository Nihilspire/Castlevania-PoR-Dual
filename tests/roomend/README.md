# Room ends with 3D scenery in perspective (0.20)

The showcase reel's clip 12 (2026-12-03) showed a black strip where the scenery ends: at
Dark Academy 8:0:3's right end, WIDE moved the floor and the wooden end wall the full shift (43 px) but left
the grey walls and pillars where the game's camera put them, so about 29 columns of the right side were
black. The game's own screen has none. Results and the fix: `docs/widescreen.md` "0.20" and
`docs/roomscan.md`.

**The cause.** Dark Academy's walls and pillars are 3D models in perspective (tag 0, w 32768-45738), like
City of Haze's houses (0.11), drawn in **two** batches a frame. `persp_learn` (`gpu3d/wide3d.c`) took one
sample per batch, each batch's first vertex, and needs three that agree to learn K (the scenery's clip x
per pixel of camera): it never learnt K there, and until K is known such runs stay put at a room's end.

**The fix.** A sample per perspective run (13 a frame in 8:0:3; K 245.27 there and in Forest of Doom's
7:1 rooms, City of Haze about 64), and K kept: per room (32 rooms), and per sector, so a room entered at
its end, where the camera doesn't move until the player is half a screen in, starts with K learnt in
another room of its sector (`k_recall`). A sector is the rooms sharing the word at +0xC of the room's
metadata (its graphics list; the driver's `where` sector byte is the warp's, not updated by doors). Not
the area: Forest of Doom's 7:0 rooms (83, 211) differ from its 7:1 rooms (245). A sector whose rooms
have learnt values more than 2% apart lends none (7:0:5 draws scenery at several rates: 211, 100, 83 and
0, so what it learns drifts as the camera pans).

Still (until 0.53): the first room of a sector entered at its end showed the old strip until the camera had moved 8 px
(8:0:3 entered from 8:2:12: black columns 297-325 at `end43`; from 8:0:7: none), and the walls slid until K came, then
jumped.

**0.53 (2026-12-18)**: K isn't learnt any more where the game's own code has it: the scenery's special object, looked
up in the room's entity list (`k_object`; `docs/widescreen.md` "0.53"). `walk.sh` is the test that shows the jump: start
at the room's end (`walk.sh 8 0 3 24 110 280 R`, `8 0 7 480 110 200 L`) and compare every frame with the last build's
(`POR_BUILD=<an old build tree>`), the DS pictures (`s<i>_bot.ppm`, the game's screen) to the byte. **Also enter the
rooms by doors**: a `warp` sets the sector and room bytes, a door doesn't. The Europe ROM:
`POR_ROM=~/por-work/eu/eu.nds ROOT=<a copy of ~/por-work/eu/root>`.

**The rooms of paintings (0.53)**: `walk.sh 8 0 8 60 150 250 R` (and 0 11 0, 2 2 22, 4 1 7, 6 0 6) with `-E
POR_WIDE_PR=1`: each line ends in `off 0` while the backdrop stands where the game's sum puts it; `-E POR_WIDE_OLDPR=1`
is 0.52's way. The Whip's Memory fight has the same backdrop: in the script, after `god 1`, `poke 0x021119DC 0xf9effe 4`
(he's unbeaten) and `poke 0x02111BB4 0x1 4` (event 32: his place in the room's list waits for it), then `warp 0 11 1 100
150`. A backdrop that stands still in the wide picture is the test: count the pixels that change from one frame to the
next while the shift moves (0 in the fight).

**A second fault the recheck found** (`endcol.py`): Forest of Doom 7:1:3, 7:2:11, 7:2:16 and 7:2:17 had
the room's last 10 columns black at their right ends (the stop point too). Their far layer (rate 0.75)
claims the room's width but its tiles stop at what the game's camera can show of it, rate x (room width -
256) + 256; the side wants (1 - rate) x 43 px more. Fixed in `wide3d.c` (`layer_capped`, `mirror_pass`):
mirrored at that end like 0.15's left ends, from where the layer's quads end if they go further.

**Results (2026-12-03), 37 rooms, 90 ends** (Forest of Doom 7:1:3-8, 7:1:18-20, 7:2:10-17; Dark Academy
8:0:2-8:3:7, every room the scans flagged `black`): ends with columns black where the game's screen isn't,
0.19 27, 0.20 none. Outputs in `~/por-work/roomend/e19` (a driver built from 0.19's `wide3d.c`) and `e20`.

**Other widths (0.36):** `WIDE_E=16` (3:2; 26 16:10, 32 5:3) before any of these runs them at that width: `endref.sh`
asks the driver for it, steps 16 15 11 8 3 1 0 px (the 43 list scaled) and writes to `..._w16` folders (`endall.py`
too), `endcmp.py` takes the steps from the files, `endcol.py` and `colcheck.py` place the columns by it. Unset is 43,
as before. Dark Academy 8:0:3's right end at 3:2 (Dec 9): no black column at any step, walls and pillars 256 of 256
columns, nothing black where the game isn't (`~/por-work/roomend/reg36_8_0_3r_16`).

Run from WSL with `~/pd` linked to `por-dual` and the room scan's root (`tests/roomscan/setup.sh`). The
scripts use `ROOT` (default `~/por-work/roomend/root`, a copy of `~/por-work/scan/root`); `endall.py`
makes its own copies. Pictures are game art: they stay in `~/por-work/roomend`.

| Script | What |
|---|---|
| `walk.sh [A S R X Y] [N] [KEY]` | The fault as found: warp, settle, hold KEY for N frames with `wshot` and `shot` every frame (default 8:0:3 from x 60, R, 300 frames: its right end at frames ~151-213) |
| `pixmap.py OUT i` | A walk frame pixel by pixel: the game's screen against the wide picture at offset 43 (scenery left put) and 43 - shift (moved with the room), and the wide picture's black pixels. How the fault was read: floor and end wall moved, walls and pillars not, columns 297-325 black |
| `kclip2.py ERR` | From a run with `-E POR_WIDE_POLY=FROM/EVERY`: the perspective batches' first vertices against the camera, K between frames, and what the frame draws in 3D by polygon ID and tag |
| `endref.sh A S R WIDTH r\|l [Y] [OUT]` | The stop point at a room's end: the player held so the game's camera is exactly where the wide camera stops (`ref`, shift 0), then 0-43 px nearer the end (`end43` ... `end0`). `PRE="A S R"`: another room first (panned, so it learns K), then into this one at its end before it can learn its own |
| `endcmp.py OUT` | Each end picture against `ref`, differing pixels per 16-column band and black columns; `end0` against `end1` for what moves anyway (the player, enemies, a HUD readout). The scenery must match: the bands beside the end (the side and the middle's edge) must be clean |
| `colcheck.py OUT [NAME] [Y0 Y1]` | Per column, the game's own frame at the stop point against the wide picture at the end (DS column c at wide column c + 43): the per-column offsets, all one |
| `endcol.py OUT [Y0 Y1]` | The picture at the very end (`wend43`) per wide column against the game's screens that show those room columns: at the stop point (the middle) and at the end (the 43 columns on the end's side). Prints columns matching, and **columns black where the game's screen isn't** (the fault: 8:0:3's right end in 0.19, 297-325). 3D walls in perspective can't match on the end's side (another camera angle), so a share under 50% there isn't a fault by itself |
| `endall.py [--pre] A:S:R[:ROW] ...` | `endref.sh` at both ends (each screen row) of many rooms in parallel, then `endcmp.py` and `endcol.py` on each (37 rooms, 90 ends: under 2 minutes with 10 jobs) |
| `spotcol.sh A S R WIDTH X [Y] [OUT]` | A wide picture anywhere in a room (the player held at X) and the game's screens 43 px left and right of it; check with `endcol.py OUT --wide mid --games mid,left,right`. For the scan's mid-room shots flagged `black`: 12 in 7:1:20, 8:0:2, 8:0:9, 8:2:9, 8:2:24, 8:2:25, 8:3:3, 8:3:7, none black where the game isn't (dark places) |
| `endsum.py OUT.txt` | `endall.py`'s output as a line per end, and the ends with any column black where the game isn't. `*`: a hold stopped short of the camera asked for (a wall, a two-row room's floor), so `end43` against `ref` means little there; `endcol.py` placed each screen by its real camera |
| `kscan.py WORK` | K per room from a room scan run with `--env "-E POR_WIDE_PERSPK=1"`: which rooms have perspective scenery, how far apart a sector's values are (what the sector fallback rests on) |
| `regress20.sh` | The 0.20 regression: the n3 walk against 0.19's frames (`~/por-work/edge/n3_19`, made with a driver built from 0.19's `wide3d.c`), `offcheck.sh`, the Change Cube, City of Haze room 1's end, 8:0:3's right end |

`POR_WIDE_PERSPK=1` prints K whenever it changes or the room does: `persp K 245.275 learnt room 020f0aa0
area 8 sector 020f0748`; the second word says where it came from (`object` since 0.53, `learnt`, `room` its own from
before, `sector` its sector's, `none`). `POR_WIDE_NOKTABLE=1` learns it as 0.20-0.52 did.
`POR_WIDE_NOPERSP=1` turns the perspective move off (0.19's picture where K wasn't known).

**Since 0.65** the walls at a right end rest at the last fraction of the stop pixel (`docs/widescreen.md` "0.65"), while `endref.sh`
holds the game's camera at its start: `endcmp.py` and `colcheck.py` show up to a pixel's difference all over the walls there. For the
walls standing still use `../shake/shake.py`.
