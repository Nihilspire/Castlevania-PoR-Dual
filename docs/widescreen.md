# Widescreen for Portrait of Ruin

Measured on the desktop driver (2026-11-30). Pictures: `..\Renders\dev\wide*.png` (game art, local only).

## 0.36: the width fits the screen

The user (Dec 9): "Can we adapt the Wide screen rendering to suppor 3:2 as well, without issues? Kinda of like how
Secret of Mana will auto select widescreen rednering aspect based on used screen when toggled". Secret of Mana Dual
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

The user saw it in the 0.19 showcase reel's clip 12: "the background runs out and its black background". At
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

The user's report: City of Haze's red sky "doesn't stretch the full wide render". Reproduced on the PC in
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

The user's ask (2026-11-30): "Work on room starts and ends. In narrow rooms, let's have borders."

**Room ends: the picture stops at the room's edge, as a wide game's camera would.** The game clamps its
camera to [0, room width - 256]; a wide view would clamp `extra` pixels sooner. Near an end the whole
wide picture is drawn from the view a wide game would have (`wcam = clamp(cam, extra, width - 256 -
extra)`, shift = wcam - cam, up to `extra` either way). Every room layer moves by its own amount, so
the far layers stand still with the room instead of sliding back; the player, enemies and effects move
with the room; the HUD stays put. Nothing past a room's end shows any more.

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
  off its pedestal by the shift: the user's report, fixed in 0.8). In play (game state 2) those move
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
the DS's 256 in the middle exactly as the game draws it, the rest from the game's own picture. The user
picked 3:2 first (2026-11-30) and is playtesting it; 16:9 was built alongside and is SETTINGS >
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
   end a whole extra 3D frame and 192 more), and a look; then make 16:9 the default if the user likes
   it, and keep the border the user picks.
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
