# Widescreen for Portrait of Ruin

Measured on the desktop driver (2026-11-30). Pictures: `..\Renders\dev\wide*.png` (game art, local only).

## 0.65 (Dec 23): walls that jittered, and screen shakes, at a room's end

Four faults left in 0.64: the walls in Dark Academy and Forest of Doom crept and snapped back near a room's end; two more
rooms with a Treant showed seams as it stamps; the Griffon Wing against a ceiling split the frame round the portrait;
Forgotten City's moon moved at a room's very end. All in `gpu3d/wide3d.c` (and `POR_HUD_ROWS_OF` in
`gpu2d/wide.h`); the DS screens are never touched.

**The walls.** Scenery in perspective is placed by the game's camera with its fraction (0x021119FC), the room by whole
pixels. At a room's end the app moved both by the whole-pixel shift, so while the wide view stood still the walls crept
up to 0.8 px with the camera's fraction and snapped back each time a pixel was crossed: every few frames of a walk.
`persp_d` is the shift with the fraction (the wide camera's stop point less the game's fractional camera; at a right end
the stop point is held at its pixel's last 4095/4096, where a walk leaves the view, so the walls stop without a step back).
`tests/roomend`'s reference holds the game's camera at a whole pixel, so at a right end the walls now differ from it by up to
a pixel: that is this, not a fault. Walked over the stop point both ways at both ends of 8:0:3: 0 pixels a step.

**The shake.** The game keeps it at 0x020F621C (across) and 0x020F6220 (down), whole pixels, set each frame by 0x0201E9C0
from a timer and two masks (0x02111A55-57, `RAM-MAP.md`). It is in every vertex and in none of the layer data. 0.51 knew
only the Treant's, measured layer by layer. Now `shake_x` / `shake_y` are taken off wherever something is told by its
place on the screen:

- **the portrait's frame** (`hud_run`): the Griffon Wing hitting a ceiling shakes the screen up to 7 px down, which put the
  frame's lower pieces below the HUD's rows, so they stayed at the old place; `hud3d >> 2` now also says how many more rows
  to draw (`POR_HUD_ROWS_OF`);
- **skies** (`backdrop_run`): a sky one pixel off the screen's edges was not known as one, so for that frame it moved with
  the room, moon and all, by 43 px. A sky is held still under a sideways shake (`bj`): moved with it, it leaves a gap a
  shake wide at the DS screen's edge, a dark line down the wide picture;
- **the room's own layers**: the room ends at the picture's edge there, so a shake to the right pulled it off by a pixel and
  the colour behind showed down the whole edge (the Treant in 7:1:3 and 7:1:14). In such a frame they are mirrored at
  their end like the far layers (`shake_pick`).

**Which frame's shake?** Two traps. (1) When a frame's vertices arrive the game may already have set the next frame's value:
it has in 7:1:3 and 8:0:8, it hasn't in 7:0:5 and 4:0:26. `shake_pick` tells by the room's tiles, which lie on a 16 px grid.
(2) Forgotten City's and the Sandy Grave's skies stand off by the frame before's shake **less** this frame's (measured in
every frame of six shakes), so `backdrop_run` tries each value the offset can have.

**The rooms with a Treant** (enemy 0x45, from the ROM's entity lists): 7:0:5, 7:1:3, 7:1:14, 7:1:17. Seams in 0.64 in 7:1:3
and 7:1:14 at their left ends; 7:0:5's was 0.51's and 7:1:17 is clean at both ends.

**Checked** (`tests/shake/shake.py`, 0.64's driver fails all of it): walls while the view stands still, pixels changing a step,
median 8:0:3 1,297 to 0, 7:1:6 365 to 0, 8:0:7 430 to 18; the moon in the same columns in every frame of shakes up to 3 across
and 7 down at both ends and mid-room; no portrait piece refused; no strip in the Treant rooms. The same at 16, 26 and 32 a
side, on the Europe release and (moon, portrait and box, walls) on Richter's save. Skies under a shake in City of Haze and Sandy
Grave, and a painting room's floor, which had dark patches in 0.64. The DS screens identical in every frame filmed.
The room scan at all four widths against the kept scans of Dec 18-19 (3,709 shots each): 62 changed at 43 a side, 61 at each other width, no crash:
the rooms with 3D walls or houses at a right end, the Keep's bridge, and a dark strip at the left edge gone in 2:1:16 and
8:2:20. `offcheck.sh` 88 of 88, `rings.py` on both releases, `rewind/pictures.py` 26 of 26, the pause pages.

Desktop switches: `POR_WIDE_EDGELOG=1` logs each frame's shift, cameras and shake; `POR_WIDE_OLDPERSP=1` moves walls by the
whole-pixel shift, `POR_WIDE_OLDSHAKE=1` knows no shake. 0.51's `POR_WIDE_JOLT` and `POR_WIDE_NOJOLT` are gone with `layer_jolt`.

## 0.62 (Dec 20): rings, lines and the charging gauge at a room's end

Found with the Eye for Decay's rings (`tests/rings/README.md` has the main fault, quads with no thickness). The game's routines that
draw effects without a texture (ring, arc, line; USA `0x020069E0`, `0x020066D0`, `0x02006C94`) place their quads by the game's camera, as things in
the room, but tag them 0 (polygon attributes `0x80C0`) like the HUD. Two faults came of it in WIDE:

- at a room's end they stayed put with the HUD, up to 43 px off what they mark;
- a piece passing through the HUD's corner was taken for the HUD (`hud_run`) and moved over with it, which cut Charlotte's green wave.

`effect_run` (`wide3d.c`) knows them: attributes `0x80C0` in the low half, separate quads, w 4096, no texture, z -3400 or behind. `hud_run`
leaves them and `por_wide3d_commit` moves them with the room. Two traps, both caught by the every-frame scan:

- **the texture setting can come from the batch before** (`run_texture_param`): "none given in this batch" read as "no texture" moved the
  partner's portrait frame;
- **the menu layer has plain quads too:** the talk box's backing (polygon ID 20, alpha 16), the black of a fade, the fill of the gauge over a
  caster (ID 11). They stand at z -4096 to -3800, the room's effects at -2800 and behind, so depth tells them apart.

**The gauge over Charlotte as she charges a spell** is the one thing of the menu layer that stands in the room: five 8 x 8 quads of the common
sprites (attributes `001f80c0`, texture `2e403800` on both ROMs, z -3986 to -3980), the fill (polygon ID 11, no texture, z -4089 and -4096) and,
once full, the flash round it (ID 11 with alpha 0, z -4096). Tagged 0, it stayed up to 43 px off her head at a room's end. `effect_run` takes
these too, by attributes and texture, at the menu layer's depth. Nothing else in 806 rooms, 24 fights and every cast has them
(`POR_WIDE_GAUGE=1` logs every plain or gauge quad of the menu layer and what it was taken for).

**Checked:** `rings.py place` (the rings' centre on the wall at three room ends and mid-room, USA and Europe; 0.61 fails), and
`stripscan.py` at 16:9 against 0.61: 1,107 of 228,154 frames changed, in 17 rooms, each looked at: only lines,
sparks and splashes; `offcheck.sh` 88 of 88; 24 boss fights and every spell and sub-weapon against 0.61. Then, with the gauge: README "0.62".
Desktop switches: `POR_LINES=1` logs each thin quad drawn, `POR_NO_LINES=1` and `POR_WIDE_OLDRINGS=1` are the old ways.

## 0.55 (Dec 19): the sub-weapon box in the other modes

In WIDE's rooms the sub-weapon's box fell apart. Richter, Maria and Old Axe Armor have a box
under the HP bar for the sub-weapon: 3D quads like the portrait's (a 16 x 16 icon and four 8 x 8 corners, x 4-26, y
18-38), which neither the main game nor the Sisters have. 0.48 moves the HUD's rows 0-33 only: `hud_run` (`wide3d.c`)
took the top corners, refused the icon and the bottom corners for reaching below them, and the middle wasn't composed
again under row 33.

- `hud_run` answers 2 for a run in the HUD's first 40 columns, from row 12 down to row 44 at most (`POR_HUD_BOX_COLS`,
  `POR_HUD_BOX_ROWS`), and the frame's `hud3d` is 2 then.
- `POR_HUD_ROWS_OF(hud3d)` is 44 in such a frame, 34 in any other: the third shadow's polygons, the bands drawn, the
  lines handed out (`workers.c`) and the rows composed again (`line.c`).

**Checked:** the main game's scan at 16:9 and 3:2 is 0.54's, 3,709 of 3,709 pictures each. Richter's mode in every room at 16:9 (3,709 pictures) and the first two areas at 3:2, Old Axe Armor's and the Sisters' in the same two areas: the HUD and the box whole in all of them (the few the checker marked are screen shakes, where the game moves the HUD by a pixel); against 0.54 only the box's old and new places changed (rows 21-37). The Europe ROM with
Richter and Maria. Old Axe Armor's and Richter's pictures: `..\Renders\alt-modes` (game art, local only).

## 0.54 (Dec 18): the opening movie

The opening film had stray colours beside its 4:3 picture where every other page has a border. The film
(game state `0x0A`, the attract movie after the logos) is display mode 2: engine A shows a bank of
video memory as it is, no layers, no 3D. Those lines come through `gpu2d/line.c` `por_wide_plain` (every path that isn't
drawn from layers), which from the start carried the line's edge pixel out to both sides: a smear of the film's last
column. Outside play (game state not 2) with room edges on it now draws the border, as `wide_compose_line` does beside
any other page: style 4 (ROOM MIRRORED) gives stone, the engine's master brightness fades the border with the picture.

**Black moments.** A page's border shows only if the frame before was lit (so the black between screens has no frame),
but a film has black cuts: the border would blink. `por_wide_note_film` / `por_wide_film` (`wide.c`): once a run of film
frames has shown anything the border stays until the frames come from layers again.

In play nothing changes (state 2 keeps the carried edge there: one-frame cases such as a screen capture).

**Checked** with `tests/edges/movie.sh`: 601 moments over two plays of the film (USA, 43 a side, gilded), 0.53's driver
against this one: the DS screens and the film's own 256 columns identical in all, the border beside every lit frame, cuts
and fades included; black sides only in the fade between the title and the film. Then 15 moments each at 16, 26, 32 and
43 a side in the four styles, and on the Europe ROM. The whole ending, from Dracula's fall through the epilogue and the
credits to the title, never goes through these lines (logged), and the room scan at 16:9 and 3:2 is 0.53's, 3,709 of
3,709 pictures each. Desktop switches: `POR_WIDE_PLAIN=1` logs which
frames do (state, display mode), `POR_WIDE_OLDPLAIN=1` is the old way.

## 0.53 (Dec 18): Dark Academy's walls by a doorway, Forgotten City's moon, the rooms of paintings, 3D things

Backgrounds drawn in 3D that moved wrongly at a room's end: the walls of some rooms in Dark Academy near a doorway,
Forgotten City's moon, and the backdrop of the rooms of paintings, which is the Whip's Memory fight's too.
All in `gpu3d/wide3d.c`; the DS screens are never touched. Pictures `..\Renders\walls-moon-0.53` (game art,
local only). Reproduced with `tests/roomend/walk.sh` from the rooms' own ends (a frame a picture).

**The walls.** Dark Academy's walls are scenery in perspective, moved at a room's end by K (0.11, 0.20). K had to be
learnt, which needs the camera to move 8 px, and a room is entered at its end, where the camera doesn't move until the
player is half a screen in. So in the first such room of a run the walls slid with the game's camera as you walked away
from the door, then jumped into place in one frame when K came (8:0:3 from its left door: 17 px at frame 58; 8:0:7 from
its right door: 23 px at frame 54), and a black strip stood by the door until then (0.20's known leftover). K isn't a
thing to learn: each such scenery is a special object (entity type 2) whose code sets its model's x to a start minus
the camera times a constant. `k_objects` holds the six there are, `k_object` finds the one in the room's own entity
list (metadata +0x14), each frame:

| Object (Europe +0x20) | Where | K, clip x per camera px |
|---|---|---|
| 0x61 | City of Haze 1:0:0, 1:0:1, 1:0:2 (the houses) | 64.28 |
| 0x63 | Forest of Doom 7:0:5 (the trees) | 211.32 |
| 0x64 | Forest of Doom 7:1:4-9, 18, 19 | 245.27 |
| 0x65 | Dark Academy 8:2, 18 rooms | 245.27 |
| 0x67 | Master's Keep 0:9:3 (the bridge) | 41.57 |
| 0x94 | Dark Academy 8:0:3, 5, 6, 7 | 245.27 |

Not by the sector and room bytes (0x02111A32 / 33): those are a warp's and don't follow doors, so the first version of
this fix, keyed by them, was right after a warp and wrong after any door. **Test a per-room rule by walking through
doors, not only by warping.** Sandy Grave's and Forgotten City's pyramids (0x62, 0x8B) turn with the camera but stay in
place: K 0, as before. `persp_learn` is left for anything the survey didn't see; what it learns is now taken up only
while the view isn't moved, so it can't jump.

**The moon.** Forgotten City's sky is one screen-wide quad with the moon and stars as quads of the same texture just in
front (0.15), all fixed to the screen. 0.15 took a quad for a piece of the sky if it stood within w/32 (128) of it. But
that sky sinks back as you stay in the room (z 2960 on entering, 3083 after 5 seconds, 3850 after 150) while the moon
stays at 2946 and the stars at 2924-2944: after 4-5 seconds the stars, then the moon, no longer counted and moved with
the room at its ends, up to 43 px, even with the player standing still (4:0:26: at 4.3 s). A piece is now known by the
sky's w, texture and polygon attributes, at any depth.

**The rooms of paintings** (0:11:0, 2:2:22, 4:1:7, 6:0:6, 8:0:8) **and the Whip's Memory fight** (0:11:1): the backdrop
is flat 3D, one special object (0x5F, Europe 0x7F, create 0x02069534) that makes a live object per piece, each with a
rate of its own against the camera. All of it is tagged 1 like things standing in the room, so at a room's end the app
moved it by the whole shift: up to 38 px too far for the curtain, 27 for the branches, and the far floor 43. It slid as
you walked, and stopped short of the picture's edge with a black strip beside it.

| Piece | Update routine (USA, Europe) | Moves per camera px |
|---|---|---|
| Curtain, 288 px wide, centre 128 + 16 - camera / 8 | 0x020694CC, 0x0206A2B8 | 1/8 (0x20 at the slot's +0xD0) |
| Branches, 384 px wide, centre 128 + 48 - camera * 3/8 | the same | 3/8 (0x60) |
| Floor, 5 rows of 40 see-through quads, lines at y 146, 148, 152, 158, 166, 176 | 0x0206846C, 0x02069258 | 0, .2, .4, .6, .8, 1: a line each |
| Black behind it all, the DS screen's size | 0x020693A0, 0x0206A18C | 0 |
| Two mist sprites, the paintings | | 1, as before |

`pr_read` looks for the live objects (slots 0x81-0xEF of 0x020FC500, by update routine) every frame, so it needs no
list of rooms: the fight's room has no 0x5F in its entity list and is found all the same. `pr_piece` then knows each
quad by the object's polygon ID (dynamic, +0x20) and its place, and each piece moves by its own rate, the floor's a
vertex at a time. Past the pieces' own ends (the DS never shows them) `pr_mirror` draws the curtain and the branches
again mirrored there, and the black quad is mirrored like a screen-wide backdrop. **Do the sum the game's way:** the
curtain's rate takes the fractional camera (0x021119FC, 20.12) but it's drawn against the whole-pixel one (0x02111A08);
the first version used one camera for both and the curtain shook by a pixel at a room's end. The survey of flat 3D
scenery in all 806 rooms (each quad's steady rate against the camera) found no other room with this fault: the rest
is fixed to the screen, moves with the room, or is Sandy Grave's dunes (1/4), which already stand still at a room's end.

**3D things standing in a room** (found with the survey; 0.41 had noted the first as "found, not fixed"): the giant
and flying swords of the Nest of Evil's knights (9:0:24, 9:0:33), the stone enemy's flame in City of Haze 1:2:16 and
Forest of Doom's gravestones (7:0:5, 7:0:9) are in perspective and tagged 0 like scenery, so at a room's end they
stayed put, or moved by a K learnt from the sword's own swing, while the room and the enemy holding them moved.
They stand at the room's own depth (w 6827-11400; the nearest scenery is Forgotten City's pyramid at 15816):
`persp_near` (w under 12800) moves them with the room, and they're no longer samples for K.

**The survey**: every one of the 806 rooms with a scratch core that logged each perspective run's w, tag and K. 56 rooms
have such runs, 38 of them two screens wide or more; each is in the table above, near, or a pyramid.

Desktop switches: `POR_WIDE_PERSPK=1` says where K came from (`object`, `learnt`, `room`, `sector`, `none`),
`POR_WIDE_NOKTABLE=1` learns K as 0.20-0.52 did, `POR_WIDE_OLDSKY=1` is 0.15's depth test, `POR_WIDE_PR=1` logs where
each of the painting backdrop's pictures is drawn against the sum (`off 0`), `POR_WIDE_OLDPR=1` moves it as 0.52 did.

Checked on the PC, 0.52's driver against 0.53's:
- 11 walks from a room's end at 16:9, every frame (8:0:3, 8:0:7, 8:2:12, 7:1:6, 7:0:5, 7:0:9, 1:0:1, 1:2:16, 0:9:3,
  4:0:2, 9:0:33): every DS picture identical (5,240), the wide pictures changed only while the view is moved.
- The walls followed frame by frame in 8:0:3, 8:0:7 and 8:2:12: 0 or 1 px against the room at both ends.
- 4:0:2 and 4:0:26 at their left ends, standing still for 15 seconds: the moon where it was at the start.
- The painting rooms, all five, one of them both ways, and the Whip's Memory fight, 250 frames each: every DS picture
  identical (1,750); every picture of the backdrop on its sum in every frame (`off 0`); no black strip. What changes
  from one frame to the next while the camera moves at a room's end (rows 17-125): the fight a median of 12,717 px in
  0.52, 0 now; the painting rooms 7,100-10,350, now 1,655-1,984 (the paintings' own shimmer, the mist, the player). The
  same on the Europe ROM. The 11 walks above drawn again after it: 7,860 pictures, 0 different.
- Through doors, not warps, 10 runs (and 4 on the Europe ROM): K from the object in every room entered that has one
  (all of Dark Academy's and Forest of Doom 7:1's on the way), and nothing left to learn in the others.
- The Europe ROM: 7 of the walks, the DS pictures identical, the same frames changed as on the USA one.
- `tests/edges/offcheck.sh`: 88 of 88 DS pictures, 12 of 12 wide pictures at shift 0.
- The room scan at all four widths: `docs/roomscan.md` "0.53".

## 0.51 (Dec 18): the Treant's thump and the dark rooms at a room's end (Forest of Doom)

Two rooms of Forest of Doom: where the Treant stands, its stamp tore the background and left brown seams at the ruins;
in another the darkness ended before the picture did, by the way out. Both are in `gpu3d/wide3d.c`; the DS screens are never
touched. Pictures `..\Renders\shake-0.51` (game art, local only).

**The thump.** The Treant (enemy 0x45, Forest of Doom 7:0:5 and 7:1:3) shakes the screen about every 76 frames when it
stamps: for six or seven frames every vertex moves 4 px up or down and, in some frames, 1 px sideways. The shake is in
the geometry only; the room's layer structs (x at +0x08) don't move. Away from a room's end nothing is mirrored and the
whole wide picture shakes alike. At 7:0:5's left end (shift 43) the two far layers (L2, rate 0.625, the ruined wall;
L3, 0.125, the sky) run out in the left side and are mirrored about their ends (`mirror_pass`, 0.15), where
`layer_axis` puts them from the layer data: without the shake's pixel. So in the frames with a sideways pixel the layer
moved and its mirror image didn't, and 1-2 px of the brown colour behind showed at each axis (wide x 16 and 37). Fix:
`layer_jolt` measures, per mirrored layer, how far the batch's own tile quads stand off the layer's 16 px grid (each
quad's left edge, game x, against the layer's whole-pixel x; all must agree, 4 px at most, screen-fixed quads on whole
pixels only), and `mirror_pass` moves that layer's axis by it. Off the shake it is 0. `POR_WIDE_JOLT=1` logs each
correction, `POR_WIDE_NOJOLT=1` is 0.50's way (desktop only). (**0.65 replaced `layer_jolt` and its switches:** the game's own
shake value, above.) Checked: 7:0:5's left end filmed frame by frame through a
thump (the Treant poked near, `seams.py`: one-to-two-column seams at wide x 16 and 37 in frames 9, 10 and 12 before,
none after; the other 27 frames and all 30 DS screen pairs byte-identical with and without), its right end through a
thump (no seams either way, identical: the capped right end already takes the layer's own quads, 0.20).

**The darkness.** Forest of Doom's dark rooms (special object type 2, sub 0x19: 7:0:7 three screens wide, 7:2:10
three, 7:0:10, 7:2:7 and 7:2:18 one each) draw their dark as a grid of 8 x 7 see-through quads, 64 px each, polygon ID
11, tag 1 (world), alpha 28, every quad the same 64-texel block of one texture, centred on the light around the player
(x -28..484 with the player at DS x 228; the light's own glow is 4 quads each of alpha 20 and 12). That reaches 256 px
either side of the player: the DS screen wherever the player stands, but not the wide picture at a room's end, which
runs 2 x extra past the screen on the far side. With the player near the end the grid stopped short and the room showed
lit there (7:0:7's right end at 16:9: the picture's left 58 columns). Only the two wide dark rooms are affected; the
one-screen rooms have the border at the sides. Fix: at a room's end (shift not 0) each side and the room-end middle
draw the grid's quads once more, 512 px (the grid's width) toward the far side, after the batch (`dark_pass`: the
batch copied with `side_copy`, every other vertex pushed past the clip edge). A quad is the grid's (`dark_quad`) if it
is tag 1, polygon ID 11, translucent, w 4096, 64 px across, 60-68 rows down and 64 x 64 texels. Wherever the player stands
on the DS screen, the glow's copies land 192 px or more past its edge, out of sight (the wide picture reaches 86 px
past it at most), and the copied grid, 256-768 px from the player, meets the grid and covers the rest of the far side.
`POR_WIDE_NODARK=1` is 0.50's way (desktop only). Checked: 7:0:7 and 7:2:10 at both ends at 16:9 and 3:2 (`darkall.sh` in the session's scratch: the far
side's columns averaged 15-21 brightness before at 16:9 (4-15 at 3:2, narrower lit strips) and 0.7-1.7 after, the near side unchanged, both DS screens
byte-identical in all eight).

`POR_WIDE_POLYTEX=1` (desktop, with `POR_WIDE_POLY`) also prints each quad's texture coordinates and vertex colours.

## 0.48 (Dec 17): the HUD at the picture's left edge (from Order of Ecclesia Dual 0.6)

Through 0.47 the HUD stayed at its place
on the DS screen, so in WIDE it sat `extra` columns in from the picture's left edge (43 at 16:9) with the room showing
beside it. Order of Ecclesia Dual 0.6 moved its HUD to the edge, where a 4:3 picture has it; this is that change, with
Portrait of Ruin's HUD.

**What the HUD is here** (Forest of Doom 7:0:9, the 1000% save, the driver's `oam` and 3D logs):
- **Sprites:** one run of 27 OAM entries, all priority 0, all inside the screen's top-left 116 x 24: the HP bar (8x8
  tiles at y 2 from x 36), the MP bar (y 10), the HP digits (y 5, x 11-26), then the frame (32x16 at x 4, 36, 68 and a
  16x16 at 100, y 0; 32x8 at x 4, 36, 68, y 16). Entries 0-26 when nothing else is drawn; **damage numbers come first**
  (two 8x8 digits at y 136 while walking after a hit, 1000 to 934 HP), so the run doesn't always start at entry 0.
- **3D:** the partner's portrait and its frame, nine quads tagged 0 (attribute 0x001f80c0), every vertex screen-fixed
  (w 4096), at x 154-182, y -3 to 28. City of Haze's houses are tagged 0 too, but in perspective (w 10624-10952), and
  further down.

So the HUD's corner is **192 x 34** (`POR_HUD_COLS`, `POR_HUD_ROWS` in `gpu2d/wide.h`).

**How far:** `hud = clamp(out_l, 0, extra) - extra`, worked out with the room's edges in `edge_read_frame`
(`gpu3d/wide3d.c`, `por_edge_t.hud`), in play only (game state 2): `-extra` in a room wider than the picture (the
middle of a room and both its ends alike), 0 beside a room one screen wide, where the HUD keeps to the room's left end
by the border. Not in play (pages, menus, the title) nothing moves.

**How it's drawn:**
- **Sprites** (`gpu2d/obj.c` `hud_run`, `gpu2d_obj_scan_hud`): the first run that starts at the HP bar's first tile
  (8x8 at 36, 2) and ends at the frame's last piece (32x8 at 68, 16), every entry between them priority 0 and inside the
  corner (hidden ones skipped), at least 16, moves by `hud`. A first try took any run of 16 or more priority-0 sprites
  in the corner from entry 0: it missed the HUD whenever a damage number came first (the walk after a hit), and a
  damage number in the corner just before the HUD would have moved with it. Message boxes, damage numbers and
  everything else stay where they were.
- **3D** (`gpu3d/wide3d.c` `hud_run`): a run tagged 0 whose every vertex is at w 4096 inside the corner (a 16 px margin;
  0.48 had it left and top only, 0.49 right too, see below) moves by `hud` in the side copies and the middle. While the HUD is moved the third shadow (the middle) is fed every
  batch, not only at a room's end, and `edge.hud3d` marks a frame that drew such a run.
- **The middle rows** (`gpu2d/line.c`): with no room-end middle, rows 0-33 get a middle pass of their own: the game's
  line composed again with the HUD's sprites moved, its 3D from the third shadow when the frame has HUD quads (the
  portrait), else the game's own 3D line. `raster/workers.c` draws that shadow only for the polygons reaching rows 0-33
  and only its first three 16-row bands (`bands.c` `por_wide3d_band_stop`), a quarter of a frame; `wide3d_middle` 2
  marks it, and `wide3d_line` gives it for those rows only. At a room's end the middle is drawn whole as before, with
  the HUD moved in it.
- **Touches** (`ScreenView.onTouchEvent`): the frame's `hud` goes to the app with the shift (`por_wide_frame_hud`,
  `Native.frame`'s `info[2]`); a touch in the HUD's corner of the picture maps to the HUD's own place on the DS screen,
  elsewhere as before.
- **Desktop only:** `POR_WIDE_HUDSTILL=1` keeps 0.47's place.

**Checked on the PC** (the driver; pictures `..\Renders\hud-0.48`, game art, local only):
- 0.47's driver against 0.48's over the same walks: mid-room, both room ends, walking after a hit, the pause menu,
  Master's Keep (a room one screen wide), HP at 5, Charlotte leading, and the Europe build. **Every DS screen
  identical**; the wide pictures differ only inside the HUD's box (picture columns 4-222, rows 0-23), and not at all in
  Master's Keep or the pause menu.
- `POR_WIDE_HUDSTILL=1` on 0.48's driver gives 0.47's pictures exactly, wide and DS, in every one of those frames.
- Through a door into a room one screen wide: the game stays in state 2, and the HUD goes from the picture's edge to
  the room's left end with the room.
- A state load and REWIND held (the forest, mid-room): the HUD is at the edge from the first frame after the load and
  on every held and let-go frame (its frame's gold pixels at column 0, none at the DS place).
- The driver with the touch change built in gives the same pictures as the one scanned, every frame of those walks.
- **The room scan** (`tests/roomscan`, 3,709 shots a width, 16:9, 5:3, 16:10, 3:2):
  - 16:9 and 3:2 against 0.43's scans (the core's last change before this), shot by shot: 670 pictures the same
    (rooms one screen wide, frames outside play) and 3,039 changed, every changed pixel inside the HUD's box (rows
    0-23; columns 4-222 at 16:9, 4-199 at 3:2) (`hudcmp.py`, new, and `scancmp.py`); every game screen identical;
    every checker flag but `hud` the same. 16:10 and 5:3 against Dec 9's scans: every flag but `hud` the same.
  - The HUD found in 3,689 shots a width: 3,039 at the picture's edge, 650 beside a border.
  - `checkshots.py`'s `hud`: Order of Ecclesia's rule flagged 599 good shots at 16:9, as this HUD's frame pieces are
    more than half see-through (a HUD in place scores 0.40-1.00). Retuned to "the score at the HUD's column at least
    0.35 and no other column 0.85 or more", tried on 400 shots each of 0.43's and 0.48's 16:9 scans first (0.48's all
    pass; 0.43's, checked for the edge, fail 285, the rest rooms one screen wide or a room's end where the room
    behind lines up at the new column too). On all four 0.48 scans: 0 flagged.
  - `hudcheck.py` (the HUD's own colours, the precise check): 2 flagged at each width, the same two shots (0:10:6 k4,
    2:1:16 k0), both false: in those frames the game draws the partner's portrait 2-4 rows lower than usual, so the
    check's mask rows 0-3 show the room there; the wide picture's portrait is the game's to the pixel. Its power: 0.43's
    scan checked for the edge flags 3,669 shots, 0.48's checked for the DS place 3,033.

**Only a device shows:** the HUD at the edge in play (the Duo at 16:9, the Konkr at 3:2), the cost (rows 0-33
composed a third time and a quarter of a 3D frame each frame in play), touches on the HUD's corner.

**0.49 (Dec 17): the partner's small portrait.** On the Duo the HUD sat at the edge, but with
the partner called out (A) the right half of the small partner portrait's frame stayed at the old place. The game
draws that small portrait beside the big one only while the partner is out: four more quads, the frame's right two at
x 181-193, y 2-24 (`POR_WIDE_POLY`). 0.48's box ended at x 192 exactly, so those two failed `hud_run`. 0.49 allows 16 px
past `POR_HUD_COLS` on the right (x up to 208), as on the left and top; the bottom stays at `POR_HUD_ROWS`. The 2D rule
(`obj.c`) and the middle pass's rows are unchanged. Checked: 0.48's driver against 0.49's with the partner out
(mid-room, Jonathan leading, a room's right end): the DS screens identical, the wide pictures only at the small
portrait (columns 181-235, rows 2-22), now drawn whole as the game draws it (`..\Renders\hud-0.49`); with the partner
sent away, and in all of 0.48's walks, identical. The room scan at 16:9 and 3:2 against 0.48's: 3,709 of 3,709
pictures identical at each (the scan has one hero, so no partner portrait).

## Dec 10 (after 0.42, in 0.43): objects drawn by the generic draws in WIDE's sides

In 0.42 the carcasses in City of Haze's butcher's room, 1:0:3, still appeared late in the sides: about 30 hanging carcasses,
sausages and racks. They aren't pickups. They are static room
objects (updates 0x022E969C, 0x022E9AA0, 0x022E9C98) whose draw (+4) is 0x021DB0A4, the routine most enemies and
objects use.

**The cull**: before drawing, the routine calls the on-screen test 0x021DA800 with -64..0x140 across and -64..0x100
down, and returns when the object is outside. In the middle of a room 64 px is more than WIDE's 43, but at a room's
end with room edges on, the far side reaches 2 x 43 = 86 px past the DS screen. So from the room's left end the
carcasses at x 350 and 387 were missing from the right side's outer 22 columns, and from its right end the ones at
x 151 and 185 from the left side's (`..\Renders\decor-wide`, game art, local only). They appeared once the camera
brought their anchor within 64 px.

**The class**: 25 routines start with the same 12 words (bounds, test, return):
- the arm9 (2), overlay 0 (5), overlay 4 (12), and overlays 54, 56, 60, 61 (2) and 79;
- Europe has the same 25, in its own overlays (arm9 0xD78 on, overlay 5, overlay 22, 72, 74, 78, 79, 97).

After the test each one only writes the slot's screen place (+0x24, +0x28, +0x2C) and draws it: 0x0200E464 (20 of
them), 0x0200EF40 (3, 0x021DB0A4 among them), 0x0200CF30 and 0x0207CD44. One (0x021DB014) also skips the draw when
+0x21 is 0. No caller reads what they return; the object list calls them through the slot's +4. Their sprites are 3D quads (the geometry engine: MTX_PUSH,
MTX_TRANS, POLYGON_ATTR, TEXIMAGE_PARAM), which WIDE's 3D already draws past the screen's edges. So the side passes'
OAM scan, and the 9-bit x that limits the pickups' widening, don't come into it.

**The fix**: `cheats/engine.c`, run from `por_wide_patch_frame` after the pickups, in two ways by what the routine
draws with.

*The 20 that draw with 0x0200E464* (`por_gdraw_frame`; the arm9, overlay 0, overlay 4 and the area overlays). In
each, three words change:
- +0x08 `mvn r1,#0x3F` (left -64) becomes `mvn r1,#0x3F+add`;
- +0x10 `mov r2,r1` (top = left) becomes `mvn r2,#0x3F`, so the top stays -64;
- +0x14 `mov r3,#0x140` (right) becomes `mov r3,#0x140+add`.

`add` is the reach rounded up to 4, as for the doors and pickups: 88 at 16:9 with room edges, 44 without, 32 at 3:2.
It is at most 0xC0 (the mvn's 8 bits). With `extra` 0 the game's words go back. A routine is written only when:
- its other nine head words are the game's;
- its `bl` goes to the test (0x021DA800, Europe 0x021E1F60);
- the three words are the game's or ours;
- the rest of it hashes as listed (FNV-1a over the words up to its `pop {r4, pc}`, each `bl` as its target).

So another overlay loaded at the same place is left alone. The words are written by `por_code_write32` and flushed
with the rest (`jit_cache_flush`).

*The four in overlay 0 whose draw keeps a depth count* (`por_gdraw_ov0_frame`): 0x021DAD70 (draws with 0x0200CF30),
and 0x021DAF48, 0x021DB014 and 0x021DB0A4 (0x0200EF40, the carcasses'). These draws give each sprite its depth from a
count per layer (G + 0x5528 + 4 x layer, layer = (z - 0x1000) / 384; 0x0200CF30 always uses the count at G + 0x5628)
and add 6 per part to it, so each object is drawn a little nearer than the one before it in its layer. 0x0200E464
keeps no count.

The first version widened these four in place like the others. More objects drawn pushed every later object of their
layer nearer, and the room scan found game screens that differed from 0.42's: 20 shots in 12 rooms at 16:9, 13 in 10
rooms at 3:2. In 1:0:20 the player's sprite came in front of a translucent glow, which has its own draw. So these four now go
through a helper written over 0x021DB014 and 0x021DB0A4 (65 of their 68 words). 0x021DAF48 is the same routine as
0x021DB0A4 and becomes a branch to it; 0x021DAD70 becomes a three-word stub. The helper:
- calls the test with the game's bound, then with the wider one, and returns as the game's routine does when both
  fail;
- writes the slot's place on screen (+0x24, +0x28, +0x2C) as the game's routine does;
- inside the game's bound, calls the draw as the game does;
- outside it (an object only WIDE draws), keeps the depth count the draw adds to and +0x1E (0x0200EF40's blink step,
  which the game takes only for objects it draws), calls the draw, and puts both back.

So every object the game draws gets the same depth as in the game, and the game's state stays the same. An object
only WIDE draws takes the depth the game will give it once inside its bound: in front of the objects of its layer
drawn before it, level with the next one.

A first try set the draws' own "no count" bit (+0x74 & 0x200) for those objects instead. The state stayed the same,
but they were drawn at the back of their layer (the butcher's carcasses behind their rack's rods) and would have
jumped forward at the game's bound.

The three places (132 words) are read every frame and written only when all of them hold the game's words (built
from the routine's layout and its `bl` targets, so checked word for word) or all hold ours. Without WIDE's reach the
game's words go back.

*0x0207E6BC* (draws with 0x0207CD44, which keeps a count too) keeps the game's bound. It is in the arm9, which has no
room for the helper, and a branch from the arm9 into overlay 0 could run in the frame the overlay comes back, before
the helper is written again.

**Drawing only**: the bound decides only whether the object is drawn. Patched against 0.42's driver, the RAM in the
butcher's room and in 1:0:20 differs only in:
- the code words;
- the newly drawn slots' +0x24..+0x2D (the screen place);
- the per-frame 0x02122BF4 tally (EU 0x02126114), as with the doors and pickups.

No depth count and no blink step differ: the helper puts them back.

**The game's own screen can gain the part of a newly drawn object that reaches into it.** An object is skipped by
its anchor, not by its sprite. A large enemy anchored 64-88 px out has a sprite that may reach a few columns into the
game's screen, and the game leaves that piece out until the anchor is inside its bound. Drawn now, the sprite shows
whole, in the side and in those few columns. The scan found 3 such shots at each width (dragons' wing tips and an
armour's wisps at a room's left end: 8, 89 and 8 px at the game's screen's left edge). So in WIDE the game's screen is
no longer byte-identical to the game's when such an object stands there. The difference is the object drawn whole
across the seam between side and middle, which is what WIDE should show: keeping the game's screen the same would
cut the sprite at the seam. Without WIDE's reach (4:3, wide off) the game's bounds come back and the screen is the
game's. None of `offcheck.sh`'s 88 shots or the butcher's room's walks has such an object.

**Left as they are**:
- callers of the test with other bounds or other uses: the candles (0x021DB4F4, the test gates their hitbox), the
  activation tests inside the screen (16..240), and the `bne` sites that call 0x02012CBC when the test fails;
- 0x0207E6BC (above);
- 22 other draw routines with the same -64..0x140 bounds but their own code after the test (a survey of every call
  to the test in the arm9 and all overlays: 245 calls with these bounds, 47 of them draw-like, the 25 above among
  them). Each would need its own check. Not seen to pop; not checked one by one.

**Checked** (`docs/roomscan.md` "The generic draws' bound"), with the final driver:
- The helper's words were made by an assembler script and checked with capstone. The code in RAM after the patch
  equals the script's words, USA and Europe, and the game's own routines equal the template the core builds them
  from.
- The butcher's room walked end to end (player x 60 to 480, 12 shots), USA and Europe, 0.42's driver against the new
  one:
  - the game's screens are identical in every shot (24 of 24 each);
  - the wide pictures change only at a room's end: the right side's columns 326-341 with the camera at the left
    end (3 shots), and the left side's columns 0-38 at the right end (4 shots). The middle shots are identical;
  - the RAM differs only as listed under "Drawing only".
- Room 1:0:20, where the first version moved the player in front of the glow (the scan's own script for the room,
  with a dump after each of its 10 shots), with 0.42's driver, the new one, and the new one with
  `POR_WIDE_GDRAWSTILL=1`:
  - every game screen identical;
  - the RAM as under "Drawing only";
  - the held run byte-identical to 0.42's, code included.
- The new driver with wide off against wide on: the game's screens identical in all 24.
- The width changed with the carcasses in the side (43, 16, 0, 43, edges off, edges on), USA and Europe. The words
  follow (`0x3F+add` 0x97, 0x5F, the game's, 0x97, 0x6B, 0x97): the helper written whole (70 words) at the first
  43, its two bound words at each change after, and the game's 70 words back at 0.
- `tests/edges/offcheck.sh` at 16:9 and 3:2: the game's screens 88 of 88 identical with room edges on and off, and
  the wide frames at shift 0 identical (12 and 13).
- The room scan at 16:9 and 3:2 against 0.42's (`docs/roomscan.md` "The generic draws' bound"): 408 and 13 of 3,709
  wide pictures changed, objects and enemies now drawn whole at the sides' outer columns; room ends the same; no
  crash. The game's own screen differs in 3 shots at each width (below).
- An Android compile of `engine.c` (`-Wall -Wextra`): no warnings in this code, no desktop strings.
- The patch regenerated: 2,997 lines (0.42's 2,756), only `engine.c`'s part changed, and it applies to `ef1a4ba`.

Desktop only: `POR_WIDE_GDRAWSTILL=1` keeps the game's bounds and code; `POR_WIDE_DOORDBG=1` also prints each
routine's words as they are written. Only a device shows: the butcher's room at both ends in WIDE, and the frame cost
of the few more 3D objects drawn at room ends.

## Dec 10 (after 0.41, in 0.42): pickups in WIDE's sides

Some drops vanished past the DS screen's own 256 columns, most of all in City of Haze's
butcher's room (1:0:3, with the pickup lying at x 64). Every pickup is drawn by one routine,
0x021E60A0 in overlay 0. That covers entity type 4: hearts, money, items and skills, whether lying in a room or
dropped by an enemy. Every creator of a pickup sets it as the slot's draw (+4).

Before adding its 16 x 16 sprite, the routine calls the on-screen test 0x021DA800 with the bounds -16..0x110 across
and -16..0xD0 down (0x021E61A0-0x021E61B8), and returns when the pickup is outside. So a pickup more than 16 px past
the game's screen wasn't drawn while the side still showed that spot. The side reaches 43 px at 16:9, and up to 86 at
a room's end with room edges on. In the butcher's room the pickup went missing from the left side once the camera was
16 px past it (`..\Renders\pickups-wide`, game art, local only).

**The fix**: `cheats/engine.c` `por_pickup_frame`, run from `por_wide_patch_frame` after the doors. Three of the
call's seven words change:
- `mvn r1,#0xF` (left -16) becomes `mvn r1,#0xF+add`;
- `mov r2,r1` (top = left) becomes `mvn r2,#0xF`, so the top stays -16;
- `mov r3,#0x110` (right) becomes `mov r3,#0x110+add`, a rotated immediate.

`add` is the patch's reach (`2*extra` with room edges, else `extra`) rounded up to 4: 88 at 16:9 with edges. It is at
most `228 - reach`, because further left a sprite's 9-bit x would land where `gpu2d/obj.c`'s side scan takes it as
right of the screen. With `extra` 0 the game's words go back. The words change only if the other four are the game's
and the three are the game's or ours. Europe's site is 0x7760 further on (0x021ED900; not `por_ov0_shift`'s 0x7774).
They are written by `por_code_write32` and flushed with the rest (`jit_cache_flush`).

**Drawing only**: the bound decides only whether the sprite is added. The draw stores the screen position (+0x24,
+0x28, +0x2C) after the test. Falling, the pickup itself and the timeout are the update's (0x021E5BB4 and the like).
Patched against the game's bound (`POR_WIDE_PICKUPSTILL=1`), RAM differs only in:
- the code words;
- the pickup slots' +0x24..+0x2A;
- the OAM buffer (0x020FBC60..);
- the per-frame OAM counts 0x02133BE0 / 0x02133BF8;
- once a walk, 0x02122BF4 (EU 0x02126114), the per-frame tally the door fix also moves. It is one more in a single
  dump and equal again in the next.

A pickup drawn in the side, then walked to and picked up, is picked up alike, and the RAM after is identical but for
the code words.

**Left as they are**:
- The candles (0x021DB4F4): their -16..0x110 test also gates their hitbox (0x02013B10), which is game logic.
- 0x021EBD48: its test is in an update.
- The draw most enemies and objects use (0x021DB0A4): its bounds are -64..0x140. It may still drop something 64-86 px
  past the game's screen at a room's end. Not seen; not checked. (It did, seen in 0.42: the butcher's room's
  carcasses. Widened since, with 23 of its 24 copies: the section above.)

**Checked** (`docs/roomscan.md` "Dec 10"):
- The butcher's room walked away from its pickup (USA and Europe): 0.41's driver, the new one, and the new one with
  `POR_WIDE_PICKUPSTILL=1`.
  - The game's screens are identical in every shot.
  - The control equals 0.41's byte for byte.
  - The new wide pictures differ only in the two shots where the pickup is in the side, and only in its own pixels.
- City of Haze's square 1:0:19, with the Zombie's drop chances raised for the test: its drops (Rotten Meat among
  them) walked into the left side and the right one. The game's screens are identical, and the pictures differ only
  where a drop sits in a side.
- The width changed with the pickup in the side (43, 26, 32, 0, 43, 16): the words are rewritten at each change
  (`0xF+add` 0x67, 0x43, 0x4F, the game's, 0x67, 0x2F), and the game's screens equal the control's at every width.
- `offcheck.sh` at 43 and 16: 88 of 88 game screens identical each, and the wide frames at shift 0 identical.
- The room scan at 43 and 16 against the doors-only scan: 0 of 3,709 pictures changed each, room ends the same, no
  crash. The scan's save has few pickups left, none in a side.
- An Android compile of `engine.c`: the constants are in, and there are no desktop strings.
- The patch regenerated: 2,756 lines (0.41's 2,624), only `engine.c`'s part changed, and it applies to `ef1a4ba`.

Desktop only: `POR_WIDE_PICKUPSTILL=1` keeps the game's bound; `POR_WIDE_DOORDBG=1` also prints the pickup words.
Only a device shows: drops and pickups in WIDE's sides (the butcher's room, enemy drops), and the frame cost of the
few more sprites.

## Dec 10 (after 0.41, in 0.42): doors in WIDE's sides (from Order of Ecclesia Dual 0.11)

Order of Ecclesia Dual 0.11 found its 3D doors vanishing from WIDE's sides: the door's draw routine skips a door
outside screen columns -16..0x110 of the game's camera, so a door the side picture shows wasn't drawn. Portrait of
Ruin has the same check in two door objects, both in the ARM9 (always loaded; Ecclesia's are in overlays):

| Object | Draw routine | Door x | Camera x read | Low bound | High bound |
|---|---|---|---|---|---|
| 0x82, the door at a room's edge | 0x02072544 | slot +0xD0 | 0x02072568 `ldr r3,[r0,#0x78c]` | 0x02072590 `mvn r0,#0xf` (-16) | 0x020725A4 `cmp r2,#0x110` |
| 0x22, the boss door | 0x02071E44 | slot +0x30 | 0x02071E60 | 0x02071E88 `mvn r0,#7` (-8) | 0x02071EA0 `cmp r2,#0x108` |

The camera x is G+0x1B78C (0x021119FC, 20.12); the routine takes the door's screen column and returns before queuing
its draw when it's below the low bound or above the high one. Europe: the same code 0xD78 further on. Two scans of
the ARM9 and every overlay (each read of the camera x followed by a compare against a constant near the screen's
width) found no other such cull. In WIDE (43 a side) a door 24 px past the game's screen was in the side but not
drawn: the side showed an empty doorway (`..\Renders\doors-wide`, game art, local only).

**The fix**: `cheats/engine.c` `por_door_frame`, run from `por_wide_patch_frame` each frame before the tile words.
Both bounds widen by `add` = the tile patch's own reach (`2*extra` with room edges on, else `extra`) rounded up to 4
(the `cmp` immediate is rotated: `0xF00 | (hi + add) >> 2`), at most 160: `mvn` gets `0xF + add` (or `7 + add`), the
`cmp` `0x110 + add` (or `0x108 + add`). With `extra` 0 the game's own words go back. A site is changed only if its
camera load, the `cmp r2,r0` after the `mvn`, the two conditional words after the `cmp` and both opcodes are the
game's; Europe's sites are found the same way at +0xD78 (`POR_EU_DOOR_SHIFT`). Written by `por_code_write32` and
flushed with the tile words (`jit_cache_flush`); an unknown tile word now skips only the tile words, not the doors.

**Drawing only**: the bounds decide only whether the door's draw is queued; its update (collision, opening) is
another routine. Patched against the game's bounds (`POR_WIDE_DOORSTILL=1`) over the door walks and about 400 frames
of Keremet's fight, RAM differs only in the code words, the door slot's draw fields (+0x25..0x27, +0x8A),
0x020FB844 (0x0C while a door is drawn in the side) and 0x02122BF4 (a per-frame tally, one more while it is).

**Checked** (`docs/roomscan.md` "Dec 10"):
- Door walks (0:6:0 and 0:2:3 for 0x82, Keremet's 0:4:10 with his fight set up again for 0x22; the player held at
  7 places walking away from each door; USA, and Europe for 0x82): the old driver, the new one and the new one with
  `POR_WIDE_DOORSTILL=1`. The game's screens identical in every shot; the control the old driver's byte for byte;
  the new wide pictures differ only in the two shots per door where it is past the screen but in the side, and only
  in the door's own columns.
- WIDE 43 against WIDE off: the game's screens identical (84 of 84).
- The width changed mid-room by the door (43, 26, 32, 0, 43, 16): the words rewritten at each change (0 puts the
  game's back), the game's screens equal to the control run's at every width, the wide pictures different only in
  the door's columns (at 16 the door is past the side), no crash.
- The room scan at 43 and 16 against 0.41's: no picture changed (the scan's door rooms are shot only where the door
  is in the game's screen or past the side), the room ends the same, no crash. `offcheck.sh` at 43 and 16 passes (the
  game's screens and the wide frames at shift 0 identical).

Desktop only: `POR_WIDE_DOORSTILL=1` keeps the game's bounds, `POR_WIDE_DOORDBG=1` prints each write.
Only a device shows: doors at a room's edge and boss doors in WIDE's sides, and the frame cost of the one or two
more door draws there.

## 0.41: the side copies read a polygon's vertex count as the rasterizer does (from Phantom Hourglass Dual 0.2)

Phantom Hourglass Dual (forked from Order of Ecclesia Dual 0.10, itself from here) found its sea showing through the
sand at WIDE's sides on the Duo. The cause was in code from here: `raster/workers.c` `wide3d_copy_list`, which copies
the frame's polygon list for a side (and, at a room's end, for the middle), keeping the polygons that reach the band.
It read `vertex_count` whole, but that word is packed: the count is its low nibble, the geometry sets bit 6 on every
other triangle of a strip (0x43 = 3 vertices), and pattern bits sit above. Read whole (67), such a triangle near the
end of the frame's list failed `f + c > vc` ("runs past the bank") and was dropped from the copy; elsewhere its box
was taken over too many vertices, which only kept a polygon a side didn't need. Now `c = vertex_count & 0xf`, as
`span.c` and `bands.c` read it.

Here it shows on strips the game draws as 3D near the end of a frame's list: City of Haze's jellyfish tentacles (gaps,
missing pieces) and the Nest of Evil's flying swords (most of the broad blade, the giant sword's grip). At a room's end
the middle is one of these copies too, so a missing tentacle could show in the middle of the picture. The game's own
screen never went through it. Checked by the room scan, old driver against new (`docs/roomscan.md` "0.41").

## Dec 9 (after 0.37, in 0.38): continued strips in the side copies (`side_copy`)

Order of Ecclesia Dual 0.8 found that a side's copy of a batch could lose the first polygon of a strip the game
continues from the batch before (type 6 or 7), when the side's copy of that batch had dropped its last two vertices
(all past the side's own edge): a wedge of a spotlight ring at 3:2 there. `wide3d.c` `side_copy` (every side copy,
`mirror_pass` too) now starts such strips anew in the copy (6 as 2, 7 as 3), as Ecclesia's does. Portrait of Ruin
draws continued strips in 88 rooms (a room's fade-in, effects), but **no picture changed**: every room scan shot at
16, 26, 32 and 43, every frame of the scan's walk in those 88 rooms at each width, and 0.36's 222 room ends at 3:2
are identical with and without it (`docs/roomscan.md` "Dec 9"). In the core and the patch, not in an APK yet.
Desktop: `POR_WIDE_OLDSTRIPS=1` the old way, `POR_WIDE_STRIPS=1` logs each strip started anew.

## 0.36: the width fits the screen

WIDE at 3:2 and the shapes between, by the screen it's on. Secret of Mana Dual
0.39 picks its width from the shape of the view the game is drawn in (`wideFit`, `wideFitNow`, `applyWide`,
`gameSized`, `wideShape` in its `MainActivity`); 0.36 does the same here.

- **App only.** The core always took any `extra` to 64 and every part of the wide code reads it
  (`extra_now` per frame; the game patch from `2*extra`; the side passes, borders, room ends, sprites and
  backdrops by it); the app's frame loop and touch take the width from each frame (`info[0]`). Width changes
  mid-game were proven safe in 0.3. Library unchanged from 0.35.
- `MainActivity.wideFit(w, h)`: the DS pixels a side that would fill a w x h view, `(192 w / h - 256) / 2`, then
  the widest of `WIDE_FITS` = 43 (16:9), 32 (5:3), 26 (16:10), 16 (3:2), 0 (4:3) no more than 2 over it (a
  screen a hair short of a shape keeps it, with a thin bar above and below). Only scanned widths are used.
- `wideFitNow()`: the `game` view's size once laid out, before that the display's (landscape).
  `applyWide()` (from `applySettings`, where 0.6-0.35 called `Native.wide(43 or 0, 1)`) and `gameSized()`, from an
  `OnLayoutChangeListener` on the game view: when the fit changes (R2 moves the game to the other display, a mode
  change, a window change), `Native.wide` again and the menu's `refresh()` if it's open.
- What it picks: the Duo's top display 1920 x 1080 43; its lower display 1280 x 960 (WIDE with R2's swap) 0, where
  0.6-0.35 drew 16:9 with bars; the Konkr's 960 x 640: WIDE SINGLE SCREEN 16 (288 x 192), WIDE 0 (the game's
  pane there is 640 x 640: one display, the game beside the map).
- SETTINGS: `Host.info().wideShape` ("16:9", "5:3", "16:10", "3:2" or "4:3", `wideShape()`, the nearest to
  (256 + 2e) / 192) in WIDE and WIDE SINGLE SCREEN; the row reads "SCREENS: WIDE 3:2" (and ", GAME BELOW" after).
- **Checked (Dec 9):** every room at 16, 26, 32 and 43 and the wide regressions at 16 and 43
  (`docs/roomscan.md` "0.36"); `menutest.py` (the label at five shapes, the five modes, with and without the
  swap, `refresh()`, the page at five window sizes); `wideFit` from the source on the PC's JVM at 30 sizes.
  Not on a device yet.

## 0.20: Dark Academy's walls, and far layers, at a room's end

Seen in the 0.19 showcase reel's clip 12. At
Dark Academy 8:0:3's right end the floor and the wooden end wall moved the full shift (43 px) but the grey
walls and pillars stayed where the game's camera put them, so wide columns 297-325 were black. The game's
own screen has none. Reproduced on the PC (`tests/roomend/walk.sh`), read pixel by pixel against the game's
screen (`pixmap.py`).

- **The walls and pillars are 3D models in perspective** (polygon ID 0, tag 0, w 32768-45738), like City of
  Haze's houses (0.11), drawn in two batches a frame. The room itself is one 512-wide layer at rate 1.
- **K was never learnt there.** `persp_learn` took one sample per batch (its first vertex) and needs three
  that agree, so in 8:0:3 it had two and K stayed 0; until K is known, perspective runs stay put at a room's
  end (0.11). The game's frames give K 245.3 there (clip x per pixel of camera; City of Haze 64.4).
- **Fix (`wide3d.c`):** a sample from every perspective run's first vertex (13 a frame in 8:0:3). K is
  kept per room (the last 32) and per sector, and a room comes in with its own K from before, else its
  sector's (`k_recall`), from its first frame. A room entered at its end has a camera that doesn't move
  until the player is half a screen in, so it couldn't learn its own K before the end showed.
  - A sector is the rooms whose metadata (the pointer at `0x02111768`) has the same word at +0xC, the
    sector's graphics list: 8:0 rooms `020f0748`, 8:2 `020f0cd8`, 7:0 `020ec140`, 7:1 `020ec638`. The
    sector byte the driver's `where` prints is the warp's and doesn't follow doors.
  - Not per area: Forest of Doom's 7:0 rooms (7:0:9 83, 7:0:5 211) differ from its 7:1 rooms (245.27,
    the same walls as Dark Academy). Every room of Dark Academy and Forest of Doom sector 1 that learns
    one has K 245.26-245.31.
  - A sector lends none once a K learnt there differs from its first by more than 2%. 7:0:5 draws its
    scenery at several rates (batches at 211, 100, 83 and 0 for the same camera move), so what it learns
    drifts (211 to 127) as the camera pans; no single K is right there.
  - Still: the first room of a sector entered at its end shows the strip until the camera has moved 8 px
    (8:0:3 entered from 8:2:12: columns 297-325 black at the end; from 8:0:7: none).
- **A second fault, found by the per-column recheck: far layers running out at a right end** (Forest of
  Doom 7:1:3, 7:2:11, 7:2:16, 7:2:17: the room's last 10 columns black in the wide picture at the stop
  point and at the end, not on the game's screen). Their far layer (rate 0.75) says it is as wide as the
  room (+0x38: 512), but its tiles stop at what the game's camera can ever show of it, rate x (room width
  - 256) + 256 = 448. The side at the right end wants (1 - rate) x 43 = 10 px more. 0.15's mirror at a
  layer's own end (`layer_axis`, `mirror_pass`) only knew the left ends of such layers.
  - **Fix:** a layer of rate between 0 and 1 ends at that width when its own is more
    (`layer_capped`), and is mirrored there like at its left end; but the mirror starts where the layer's
    quads in the batch end, if further (`mirror_pass`). The castle Entrance's rate-0.25 layer has tiles past
    it, and a mirror at the formula filled 13 of their transparent pixels in the n3 walk; with the quads'
    end, the n3 walk is identical to 0.19's.

**Checked on the PC** (`tests/roomend/`):
- 8:0:3's right end, the player held so the game's camera stands exactly where the wide camera stops
  (213), then 1-43 px nearer the end (`endref.sh`, `endcmp.py`): every picture at the end equals the stop
  point's wide picture in columns 224-341 (the side and the middle's edge); the pixels that differ are where
  things move, the same bands as between two pictures a pixel apart (the player, zombies, a HUD readout).
  No black columns. 0.19's way (`POR_WIDE_NOPERSP=1`): 45,313 px differ, columns 297-325 black.
- Per column (`colcheck.py`): the game's own frame at the stop point against the wide picture at the
  end, rows 20-79 (the walls and pillars, above the player and the zombies): 256 of 256 columns match in
  every row (0.19's way: 0 of 256).
- City of Haze room 1's end (`tests/parallax/px17.py`): K 64.38, learnt at the room's 10th frame; every
  frame against the stop-point frame within 110 px of 0.11's numbers.
- Entering 8:0:3 at its right end straight from 8:0:7 (same sector, `PRE=`): K from the first frame, 256 of
  256 wall columns; from 8:2:12 (another sector): the strip until the camera moves, as noted above.
- Every room the scans flagged `black` (37 rooms of Forest of Doom and Dark Academy, both ends, every row:
  90 ends), the wide picture at the very end per column against the game's own screens that show those room
  columns (`endall.py`, `endcol.py`): columns black where the game's screen isn't at 27 ends with a driver
  built from 0.19's `wide3d.c`, at none with 0.20. `docs/roomscan.md` "0.20".
- Forest of Doom 7:0:5 and 7:0:9 (scenery at several rates; not flagged): 7:0:9's ends identical with and
  without the perspective move; 7:0:5's left end 191 of 256 columns matching the game's stop-point frame
  against 162 without it, its right end 149 against 149 (measured with the K change alone).
- Regressions (`tests/roomend/regress20.sh`): the game's screens with room edges on and off 88 of 88
  identical; the Entrance walk 90 of 90 wide frames identical to 0.19's; the Change Cube in place 21 of 21;
  the room scan's flags changed only where these faults were.

## 0.11: skies fixed to the screen, and 3D scenery at a room's end

City of Haze's red sky stopped at the DS screen's edges. Reproduced on the PC in
City of Haze's room 1 (768 wide; reached through the castle's portrait, `tests/parallax/README.md`).
- **The sky is four 128 x 128 textured quads tiling exactly the DS screen** at the far plane (z 4091 of
  w 4096), tagged 1 (light bits) like the world. Not a room layer and not a 2D BG (BG2's map was empty).
  The side passes move the view, so past the screen's edges there was no sky: black above the houses
  in both sides mid-room. At a room's end it moved with the room by `-shift`, uncovering a corner.
- **Fix (`wide3d.c` `backdrop_run`):** a quad with every vertex at the same w, axis aligned, at least
  64 px each way, z within w/8 of w, not tagged 0, is a backdrop. It never moves with the room; in the
  left side pass the backdrop quads on the screen's left edge are mirrored at it (x' = -2w - x, the 2nd
  and 4th corners swapped to keep the facing), in the right pass those on the right edge, so each side
  shows what the screen shows just inside the edge, mirrored, seamless at the seam. Only shadow geometry
  changes; the middle is never touched (the left pass only uses DS columns -43..-1, where the quads
  weren't). The game's sprites are screen-fixed quads too but drawn in front (z under a third of w).
- **City of Haze's houses are 3D models in perspective** (w 23000-103000), tagged 0 like the HUD, so at a
  room's end they stayed where the game's camera put them while the room stood still: the house slid
  and turned. A camera moved sideways moves every vertex by the same clip-space amount whatever its
  depth (measured: all 13 batches -2813 clip units for 44 px of camera). So at a room's end a run whose
  w isn't 4096 moves by x' = x - K * shift (clip units), with K learnt per room from the game's own
  frames (`persp_learn`: each batch's first vertex against an anchor frame 8+ px of camera away, the
  median when 3/4 of the samples agree within 2%; reset on a room change). City of Haze: K 64.3-64.5.
  Until K is known in a room (the camera hasn't moved 8 px there yet) such runs stay as before. (0.20: a
  sample per run, not per batch, and a room starts with the K it had or its sector's: see "0.20".)

**Checked on the PC** (`tests/parallax/`): the sky fills both sides mid-room and at the room's end. The
room's end in 2-frame steps (every shot from shift -3 to -43 has the same wide camera, so all should
match the last): 0.10's way 32,500-41,600 px differ from it per shot (the sky and the house sliding), now
9,100-14,700, the same order as the shots where the camera has stopped (5,700-7,000: the player, the
enemy, a lamp's glow, the HP bar) plus sub-pixel texel changes in the house from the game's own rounding
of its 3D camera. Regression: the Entrance walk (n3) 90 of 90 wide shots identical to 0.8's, the game's
screens with room edges on and off 88 of 88 identical, wide shots at shift 0 12 of 12, time as before
(13.45 s against 13.21 s off), the Change Cube in place 21 of 21. Areas 5 and 7 walked: their skies and
backdrops fill the sides. Not covered: other portrait worlds' rooms (area 3's portrait didn't take in the
test), 2D BG skies narrower than the picture (none seen), fades drawn as screen quads in front.
Pictures: `..\Renders\parallax-0.11\` (game art, local only).

## 0.4: room edges and borders

Since 2026-11-30: what WIDE shows at a room's start and end, and beside a room narrower than the picture.

**Room ends: the picture stops at the room's edge, as a wide game's camera would.** The game clamps its
camera to [0, room width - 256]; a wide view would clamp `extra` pixels sooner. Near an end the whole
wide picture is drawn from the view a wide game would have (`wcam = clamp(cam, extra, width - 256 -
extra)`, shift = wcam - cam, up to `extra` either way). Every room layer moves by its own amount, so
the far layers stand still with the room instead of sliding back; the player, enemies and effects move
with the room; the HUD stays put (since 0.48 at the picture's left edge: "0.48" above). Nothing past a room's end
shows any more.

- **Where it comes from:** the room's layer structs in RAM (`0x02112458`, 0x70 each, `RAM-MAP.md`):
  each layer's x (20.12, minus its scroll), scroll rate, width and the polygon ID `DrawTiles` gives its
  quads. Read at the first 3D commit of each frame (`gpu3d/wide3d.c`), so the camera is the one the
  frame was drawn with; only in play (game state 2).
- **Each layer to the whole pixel:** a layer's move is where `DrawTiles` would put it with the camera at
  `wcam` (its x moved by the camera's change times its rate, rounded as `DrawTiles` rounds) minus where
  it is. A fractional move made the quarter-speed sky waver a pixel; whole pixels stand still exactly.
- **What moves, from the polygon attribute's light bits** (the game draws no lit polygons and uses them
  as tags): 2 the room layers, 1 the player, enemies and effects, 0 the HUD drawn in 3D (the sub-weapon
  icon). Found by logging every 3D run over a walk (`tests/edges/polystat.py`). The game's sprites (OAM)
  of priority 0 are the HUD and message boxes and stay put; **priority 1-3 are pickups lying in the
  room** (the Change Cube on its pedestal; 0.4-0.7 left them put too, so at a room's end the cube slid
  off its pedestal by the shift, fixed in 0.8). In play (game state 2) those move
  with the room (`obj.c`, `gpu2d_obj_scan_world`). The 2D layers never move.
- **How it's drawn:** a third shadow 3D state, the middle, fed only in frames with a shift, drawn whole
  after the game's frame (`raster/workers.c`); the 2D line composed a third time with that 3D line,
  2D layers and HUD sprites unmoved, room sprites moved by `-shift` (`gpu2d/line.c`). A room sprite's
  9-bit x past 255 counts as right of the screen up to `256 + extra - move` (left of it otherwise). The sides as before, from their shadows moved by
  `extra` plus each layer's move. With room edges on the game patch sends twice `extra` of tile columns
  each side (a moved view needs up to `2*extra` past the DS screen's edge).
- **Touches** at a room's end: picture column x is DS column `x - extra + shift` (for the room; the
  HUD's top 32 rows without the shift). `Native.frame` gives the shift in `info[1]`.

**Rooms narrower than the picture** (one screen, 256 wide: save and warp rooms, shafts) sit in the
middle with a border either side, and so do the **pages drawn outside play** (the title, file select,
the pause, shop and quest menus: game state not 2), whose sides showed their 2D layers wrapping round.
A page's sides are always the border or black, never its own art: the border when its previous frame
had something lit, black otherwise, so black screens between pages stay black and a page fading in
from black (the pause menu) starts with black sides for one frame (0.5; in 0.4 that frame still
showed the menu wrapping round); a room change in play keeps its 3D layer on and draws no room, so it stays black too. The
border fades with the game's master brightness. Three looks, SETTINGS > BORDERS, all drawn by the core
(no game art): GILDED FRAME (the default for now), STONE (dark stone with a gold edge), ROOM MIRRORED
(the room alone, without HUD, mirrored at its edge and dimmed; on a page, STONE). Renders:
`..\Renders\edges-0.4\` (game art, local only).

**Checked on the PC** (`tests/edges/`, 16:9 unless said):
- At the stop point, frame by frame: from the frame the game itself drew with its camera exactly at
  `wcam` (213 in the Entrance's 512-wide room), every frame after it, shift -1 to -43, is identical to
  it but for the walking player (15 of 15). Before whole-pixel layer moves, the sky wavered.
- Both ends, and a room change (the forest's 768-wide room's right end, black, the next room at its left
  end): the room stops at its edge, no black past it.
- The game's own screens with room edges on and off, a 616-frame walk: 88 of 88 byte-identical at 16:9
  and at 3:2; wide frames away from the ends identical to 0.3 (12 of 12, 13 of 13). Time under qemu
  13.53 s against 13.28 s off (16:9), 13.34 against 13.15 (3:2), with 32 of 44 shots at a room's end.
- Pausing at a room's end: the pause menu gets its border, the room's view comes back on resume.
- The pause menu, every page (0.5, `tests/edges/pausecheck.sh`): opened, each page entered and left,
  closed, at 16:9 and 3:2 in the 1000% save and 16:9 in a new game; no side shows the page wrapping
  round in any of 378 frames.
- Pickups at a room's end (0.8, `tests/edges/drop7.sh`, `cubecheck.py`, `regress.sh`): in the Change
  Cube room, walking right, left and right with the camera between the room's start and 43 px in, each
  priority 1-3 sprite on the DS screen found in the wide picture exactly where the room puts it
  (`x + extra - shift`) in 21 of 21 shots; 0.7's way (`POR_WIDE_OAM_STILL=1`) off by the shift in the 7
  shots with one. The `n3` walk again: 70 of 90 wide shots byte-identical to 0.7's, the other 20
  differing only in the cube's box (its old place and its new). `offcheck.sh` as before: 88 of 88 game
  screens identical, 12 of 12 wide shots at shift 0, 13.52 s against 13.30 s off.

## Where it stood in 0.3: 3:2 by default, 16:9 as a setting (0.6-0.35: 16:9 only; 0.36: fitted)

The play screen (DS lower screen) at 288 x 192 (3:2, 16 px a side) or 342 x 192 (16:9, 43 px a side):
the DS's 256 in the middle exactly as the game draws it, the rest from the game's own picture. 3:2 came
first (2026-11-30); 16:9 was built alongside and is SETTINGS >
WIDESCREEN 16:9 until it's made the default.

**16:9 on the PC:** the same 640-frame walk: both sides fully drawn in all 16 frames, the middle
identical, the game's screens identical with 16:9 on and off, 11.7 s against 11.4 s off. Switching
16:9, 3:2, off, 16:9 mid-walk: the game's screens identical to never-on (12 of 12), the patch words
changing with the setting.

**Checked on the PC** (`tests/widecheck.py`, the driver's `wshot`): a 640-frame walk from the new game
through the forest and the castle entrance, 16 frames captured: both sides 100% drawn in all of them,
the wide middle identical to the game's screen (one frame later in the driver: its screen snapshot
lags the finished frame by one), and the game's own screens byte-identical with wide on and off. Black
appears only where the camera is held at the end of a room (the side past the room's end).

## How it works (`native/seedless-dual.patch`)

1. **2D side passes** (`gpu2d/line.c` `por_wide_bands`, `gpu2d/obj.c`, `gpu2d/wide.c`): after each line
   of the play engine, the line is composed twice more on a shadow copy of the engine with the view moved
   16 px (43 at 16:9) left and right (text BG scroll, affine reference point, windows carried out from the edge), with
   sprites from a second OAM scan at that offset. The real engine is never written.
2. **The rooms are 3D.** Engine A's DISPCNT in play is `0x00011708`: BG0 is the 3D layer; every room
   layer is drawn as 3D quads by the game's `DrawTiles` (0x02002FA8 / 0x02003314, ARM9).
3. **3D side passes** (`gpu3d/wide3d.c`, `gpu3d/raster/workers.c`): two shadow 3D states follow the game's
   geometry. At every batch commit the batch is copied into each shadow with x moved by +/-16 px
   (`x' = x +/- w*16/128`, the x clip bits redone) and the core's own commit clips it into the shadow's
   banks (reset at each swap, as the real banks are). After the game's frame is drawn, each shadow bank
   is swapped in, **only the polygons reaching that side's 16 columns** are kept, and it is drawn
   single-threaded into a side buffer; the real bank is put back. The 2D side passes read their 3D line
   from those buffers (`por_wide3d_side`). Keeping only the band's polygons took the extra cost from
   about 3x to about 2% under qemu.
4. **Drawing-only game patch** (`frontend/cheats/engine.c` `por_patch_words`, `por_wide_patch_frame`):
   the game draws its tiles 0-16 px past each edge (17 or 18 columns from the camera). With wide on, six
   ARM9 words are set at each frame boundary so both `DrawTiles` variants send enough columns for the
   width (since 0.4, for twice the width: room edges); the extra quads land off the DS screen. The table
   below is for `extra` itself (0.3); 0.4 passes `2*extra` (32 or 86 px: 2 columns before the first visible and 3 past the
   last, or 6 and 7). `DrawTiles` covers m + 16k px past the left edge (k
   columns before the first visible one, m = camera mod 16) and 16*(count - k - 16) - m past the right,
   so for `extra` px: k = ceil(extra/16), count - k - 16 = ceil((extra + 15)/16). Written to RAM, the
   recompiler told (`jit_watch_write32`) **and its blocks flushed** (`jit_cache_flush(arm9, 0x02000000)`,
   as the cheat engine and scripts do); without the flush the old code kept running. Put back when wide
   is off. Only when all six original (or patched) words are there.

   | Address | Original | 3:2 (16 px) | 16:9 (43 px) | What |
   |---|---|---|---|---|
   | 0x02003080 | `sub r0, r0, #1` (E2400001) | `#1` | `#3` | variant 1: columns before the first visible |
   | 0x020030B8 | `add r8, r2, #0x12` (E2828012) | `#0x13` | `#0x17` | variant 1: column count |
   | 0x02003320 | `mov r5, #0` (E3A05000) | `#1` | `#3` | variant 2: columns before the first visible |
   | 0x02003348 | `mov r4, r5` (E1A04005) | `mov r4, #0` | `mov r4, #0` | variant 2: rows as they were |
   | 0x0200338C | `movne r5, #1` (13A05001) | `#1` | `#3` | variant 2: the same in its flag case |
   | 0x0200343C | `add r1, r1, #0x11` (E2811011) | `#0x12` | `#0x14` | variant 2: last column |

   Proven to be the room renderer: with the count patched to 5 the room drew only its left part.
   Variant 1 (autoscrolling layers) hasn't been seen in a test yet.

## Measurements

The game's room vertices per frame by x/w (counters behind `POR_HOST` in `gpu3d/poly.c`,
`POR_WIDE_INFO=1`), walking through the Entrance forest:

| x/w | unpatched | patched |
|---|---|---|
| on screen | ~1,800 | ~1,800 |
| 1..1.34 or -1.34..-1 | ~53 each side | ~155 each side |
| beyond 1.34 | ~0 | ~0 |

Layers in the forest room (`0x02112458`, 0x70 each): three, at full, half and quarter scroll speed,
768 / 512 / 512 px wide, 16-colour textures, autoscroll 0 (so `DrawTiles` variant 2).

## Next steps

1. **On a device:** speed (two extra small 3D passes and 384 extra line composes a frame; at a room's
   end a whole extra 3D frame and 192 more), and a look; then make 16:9 the default if it holds up,
   and keep one of the borders.
2. **Sprites:** enemies the game hides or freezes off-screen; check enemies at the edge.
3. **Rooms with their own camera rules:** boss rooms that lock the camera inside a wider room (the view
   then shows the room past the lock, which is real room), rooms with autoscroll layers (variant 1, not
   seen yet), screen shake at a room's end (the clamp holds the view still, so shake is lost there).
4. Other screens: the title, menus, cutscenes are 2D-only (fine), but check rooms with autoscroll
   (variant 1), boss rooms and painting worlds.

## The desktop driver under qemu

About 1 start in 7 stalls right after the core's memory-mirror setup (many MAP_FIXED remaps of a shared
memfd across threads); the emulation thread goes silent. It looks like qemu-user, not the core, but
watch for a stuck black screen at start on a device. `drive.c` exits 3 after 20 s and `tools/drive.sh`
starts again.
