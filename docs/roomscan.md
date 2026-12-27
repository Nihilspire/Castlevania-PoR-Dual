# The room scan: every room in WIDE (0.14 DEV, fixes in 0.15)

_2026-12-02. Does WIDE draw every room right? A DEV build with GOD and PHASE walks through all of them, so that no enemy
and no wall stops the scan._

Every room of every area was visited with the DEV build's GOD and PHASE on, in WIDE (`wide 43`,
`edges 1`, the gilded border), and panned end to end on each of its screen rows. Each wide picture was
checked against the game's own screen of the same frame. The scan found three kinds of fault, all in
the 3D side passes (`gpu3d/wide3d.c`). All three are fixed in 0.15. The scripts and how to run them are
in `tests/roomscan/README.md`.

| | Before (0.14 renderer, run 2) | After (0.15 renderer, run 3) |
|---|---|---|
| Rooms scanned | 806 | 806 |
| Shots (wide picture + game screen) | 3,709 | 3,709 |
| Shots with a black side (`black-*`, `blackcols-*`) | 425 | 83, all real dark places in the room |
| `black-left` / `black-right` | 248 / 211 | 33 / 34 |
| `blackcols` | 132 | 21 |
| `seam` | 516 | 114 |
| `stop` (wide picture not stopped at ±43 at a room's end) | 46 | 0 |
| `wrong-room` (the warp landed elsewhere: a scan fault, not a render one) | 202 | 0 |
| `middle` (shift 0, middle not equal to the game's screen) | 0 | 0 |
| `hud` (the HUD not at its DS place) | | 0 |
| Rooms with any flag | 214 | 176, each looked at: none a fault (below) |

## The DEV build

`Portrait of Ruin Dual 0.14 DEV.apk` and `Portrait of Ruin Dual 0.15 DEV.apk`:
- package `com.jack.pordual.dev`, label **PoR Dual DEV**, version name `X.Y-dev`;
- installs beside the release with its own saves, signed with the Dual's key;
- the launcher reads DUAL DEV under the title;
- SETTINGS has a DEV row with **DEV GOD MODE** and **DEV PHASE** (both off by default, kept in prefs).

Builder: `tools/build_dev_apk.sh`. It copies `app/` into the cache tree and changes only the copy
(`tools/make_dev_app.py`), builds the library with `DEV=1` (`-DPOR_DEV`, into `out/android-dev`) and
renames the package with aapt's `--rename-manifest-package`. The release sources and the release build
are never touched.

What the toggles do. This is core code in `frontend/cheats/engine.c`, under `#ifdef POR_DEV`, run from
`por_wide_patch_frame` at each frame boundary:

| Toggle | How | Effect |
|---|---|---|
| GOD | In ApplyDamageToPlayer (`0x0220837C`, overlay 0), the HP subtraction at `0x02208418` `sub r2,r2,r4` → `mov r2,r2`. HP (`0x0211216C`, shared by both players) is held at max HP (`0x0211216E`) in play | A hit still shows and knocks back but takes nothing; nothing can kill the player |
| PHASE | ApplyDamageToPlayer's first two words → `mov r0,#0; bx lr` (what it returns by itself during mercy frames or a door) | No enemy, projectile or hazard lands a hit: no damage, no knockback, no status. Enemies pass through |
| HOLD (desktop driver only) | The controlled player (`[0x02111F98]`, else player 1 at `0x020FCA80`) at a room position each frame, velocity 0 | Pans the camera through a room without walking it |

The code words are written only over the game's own words or our patched ones, then
`jit_cache_flush(arm9, 0x02000000)`, and put back when the toggle goes off. They were found from
DSVEdit's function notes (CalcDamageToPlayer's callers) and the code, using `tests/roomscan/ramdis.py`
and `blscan.py`.

**The release has none of it.**
- The release library is compiled without `POR_DEV`.
- After the DEV changes, a release library rebuilt from the same sources was byte-identical to 0.14's.
- The 0.15 release library has no `Native_dev` symbol and no `devGod` string.
- `tests/roomscan/apkcmp.py` compares two APKs entry by entry.

**Driver commands** (`native/drive.c`, desktop): `god 0/1`, `phase 0/1`, `hold X Y` / `hold off`,
`warp A S R [X Y]`, `settle [MAX] [N]`, `where`, `oam`. The warp works like this:
- It does what the game's TeleportPlayer (`0x02032D90`) and TriggerRoomTransition (`0x02032CF4`) do, as
  RAM writes between frames. Both functions only write RAM, and the game's warp-room screen calls them
  in this order.
- It loads the target area properly, the way the game's own warp rooms do. A door pointing straight at
  another area's room is what crashes or hangs.
- It retries for up to 240 frames while a transition or event bars it, then answers `REFUSED`.
- `settle` runs until the transition is over and the game is in play.

## How the scan works

1. **Room list.** `roomlist.py` reads every room from the ROM: 815 rooms in 14 areas, with their sizes,
   layers and doors. 806 were scanned. The other 9 are unused castle rooms with no layers: 0:2:18, 0:2:22,
   0:4:0-2, 0:4:14, 0:7:20, 0:8:5 and 0:8:9.
2. **Driver script.** `mkscan.py` writes one script per room. Each room starts from `load 1`: the
   1000% Jonathan save, hard mode, LV 50, at a Master's Keep save statue. The Throne Room's event bars
   transitions after it, and nothing a room does should carry into the next.
3. **Warp.** The player is warped to the room's middle. Landing at a room's very edge sends 19 rooms'
   players straight through a door into the next room. Three rooms do the opposite: landing mid-room
   sends the player on. Those three (3:0:8, 3:0:10, 4:0:10) land at the pan's start instead.
4. **Pan.** A serpentine pan over the screen rows: the player is held at x 16, then every 128 px, then
   at W−16. That covers both ends and the middle of every row. Rooms one screen wide get one sample per
   row.
5. **Each sample.** The layer structs (`room`), the frame's sprites (`oam`), the wide picture (`wshot`)
   and the game's own screen of the same frame (`shot`, one frame later).
6. **Parallel runs.** `scan.py` runs 10 drivers at once, each on its own copy of the save. A chunk is
   rerun from the room where a qemu crash stopped it. A full scan takes about 5 minutes.

The checks (`checkshots.py`, `sidetruth.py`, `hudcheck.py`):
- **middle**: at shift 0, the middle 256 columns must equal the game's screen.
- **stop**: at a room's end, the shift must be exactly ±43.
- **black / blackcols**: a side much darker than the middle's edge.
- **wrap**: a side repeating the screen's far edge. That is the old fault of a layer wrapping round.
- **seam**: a jump in the picture at the join of side and middle.
- **border-black / border-wrap**: one-screen rooms.
- **sprite**: OAM priority 1-3 sprites (pickups) where the room puts them.
- **wrong-room**: the warp landed elsewhere.
- **truth**: the ground truth for the sides. Each side's 43 columns are compared with the game's own
  screen from another shot of the room that shows those room columns, layer by layer at each layer's
  scroll rate. The same measure is taken for the middle's 43 columns beside it, and a side far below that
  baseline is flagged `truth-left/right`. It can't confirm screen-fixed pictures, things that move, or
  far layers past anything the game's screen ever shows.
- **hud**: the HUD's pixels must be at their DS place in the wide middle.

`classify.py` says, for each flagged side, which room layer runs out there. It uses the same model as
`wide3d.c`: for example, `L2<32` means layer 2 is short by 32 columns on the left, and `L3fixed` means
layer 3 is a rate-0 layer one screen wide. Every flagged shot was then looked at on the sheets.

## The faults found, and the fix

All three are in the 3D side passes. PoR draws its room layers as 3D quads (DrawTiles), and DrawTiles
puts no tiles past a layer's ends. The side passes move each layer by its own scroll rate. Wherever a
layer is narrower than the wide picture at that place, the side came out black.

| | Rooms | What it looked like | Cause |
|---|---|---|---|
| **A** | Sandy Grave sector 0: 3:0:5-10, 3:0:16-20 (the sunset). Nation of Fools: 17 rooms, 5:0:14 … 5:2:12 (the vortex). Burnt Paradise: 14 rooms, 6:0:19, 6:0:38, 6:1:1 … 6:1:20 (the vortex). Tower of Death 0:8:0, 13th Street 2:2:20 | Both sides black in the middle of the room, under the far backdrop | A rate-0 (screen-fixed) layer exactly one screen wide, drawn as tile quads. It ends at the DS screen's edge, so there is nothing to draw in the sides |
| **B** | Forgotten City sector 0: 4:0:2-4, 4:0:22, 4:0:25-27 (the sky) | The sky's sides black | A screen-fixed sky drawn as a full-width quad plus a group of smaller quads, nearer than `backdrop_run`'s far-plane test (0.11) accepted |
| **C** | Castle Entrance 0:1:2, 0:1:10-12, 0:1:18-19; Great Stairway 0:6:3, 0:6:5, 0:6:9-11; Forest of Doom 7:0:5, 7:0:9, 7:1:15-17, 7:2:0-2 | Part of a side black near a room's end, over the far sky or wall | A parallax layer (rate between 0 and 1) narrower than the room. At the room's end the wide camera looks past the layer's end |

Pictures of every one, before: `..\Renders\roomscan-0.14\before-fix\` (made by the 0.14 renderer). The
same rooms after: `..\Renders\roomscan-0.14\`. Contact sheet names are listed under "Pictures" below.

**The fix** (0.15, `gpu3d/wide3d.c`; release code, active only in WIDE):

1. **Layer extents.** At each frame's first commit, `edge_read_frame` reads each layer's width (layer
   struct +0x38) beside its x and rate. For each layer that doesn't cover the wide picture it records:
   - a rate-0 layer: which sides are short (`layer_bd`);
   - a moving layer: its two ends in screen columns and which side runs out (`layer_axis`,
     `layer_short`).

   Layers that move with the camera (rate 0x1000) are skipped: their tiles exist all along the room.
2. **A and B: mirrored like a backdrop.**
   - A short rate-0 layer's DrawTiles runs (tag 2, polygon ID matched to the layer) get the backdrop
     mark, so the side passes mirror them at the screen edge. This is the 0.11 treatment of City of
     Haze's sky.
   - `backdrop_run` now accepts a quad spanning the whole screen at any depth. A narrower one must still
     be on the far plane.
   - A full-width backdrop also takes along the sky's other pieces: single quads with the same w and
     texture, depth within w/32 of the sky, not room layers.
3. **C: a mirror pass.** After each side's normal commit, if the batch holds a short moving layer, a
   second commit draws only that layer:
   - its vertices are mirrored about the layer's own end, in the wide picture's coordinates and at the
     layer's own move: `x' = 2·axis − x`;
   - every other vertex is moved off screen and clipped.

   The part past the layer's end then shows the layer's mirror image, joined to it with no gap.
4. **Texel sampling under mirroring.** The DS rasterizer samples a texture at each pixel's left edge.
   Mirroring a quad swaps its corners, so the first pixel of each mirrored tile read one texel too far,
   and a dark line showed at every tile seam. `flip_quad` swaps the corners (positions, clip codes,
   colours, texture coordinates) of every quad in a run and moves s by one pixel's worth of the mirrored
   gradient: `g = ds·w / (dx·128)`.

The mirror is a choice, not the game's picture: the game never draws these layers past their ends.
That is why most of the remaining `truth` flags are in rooms of class A (below).

## What is still flagged, and why none is a fault

176 rooms keep a flag. Each was looked at on the sheets (`flagged_NNN.png`):

- **`truth` in Nation of Fools (90 shots), Burnt Paradise, Sandy Grave and Forgotten City (`L3fixed`,
  `L2fixed`)**: the side holds the mirrored copy of the one-screen backdrop.
  - There is no true picture to match: the game never draws one.
  - Both sides are drawn, with no garbage or gap. Example: 5:1:3 and 5:1:17 on `flagged_019.png` and
    `flagged_022.png`.
- **`truth` with `L2<32` and similar** (castle Entrance and Great Stairway, Sandy Grave sector 1,
  Forgotten City sector 1): the mirror fill of class C beside a room's end, against a "truth" built from
  screens that never show that far.
- **`truth` with `-`** (no layer runs out there): things that move between the two screens compared
  (enemies, flames, the partner), and the Throne Room's message box (0:9:1, five shots).
- **`black` / `blackcols` (83 shots, 38 rooms)**: read in 0.15 as real dark places in the room.
  - Forest of Doom sector 1's and Dark Academy's doorways and walls (7:1:5-8, 7:1:18-19, 8:0:3,
    8:2:2-25, …).
  - **Wrong for most of them, found 2026-12-03 (the showcase reel's clip 12).** At 8:0:3's
    right end the game's own screen has no black: the pillars and grey walls (3D in perspective) stayed put
    while the room moved, and 29 columns of the right side stayed empty. Rechecked column by column against
    the game's own screens, 27 of 90 room ends in these rooms had columns black where the game's screen
    isn't, among them the right ends of Forest of Doom 7:1:3, 7:2:11, 7:2:16 and 7:2:17, where a far layer
    runs out (10 columns). Both faults fixed in 0.20 (below).
  - The castle's Great Stairway colonnade beside its left end (0:3:1, 0:3:15; the side matches the
    truth at 0.96), and 0:4:6.
- **`wrap` / `seam`**: rooms that repeat or have hard vertical edges.
  - City of Haze 1:1:4 and 13th Street 2:0:1, both 12 screens of repeating street.
  - Nest of Evil's 2×1 rooms, whose pillar repeats every screen.
  - Pillars and door frames landing on the seam.

The full list of rooms flagged after the fix, with each shot's flags and the layer model's reading, is in
the appendix.

## 0.20: the black room ends, rechecked column by column

The 0.15 review judged `black` by looking at the wide picture, which can't tell a dark doorway from a
renderer fault. The check that can (`tests/roomend`, its `README.md`): hold the game's camera at exact
pixels (DEV `hold`, camera = x - 128), take the wide picture at the room's very end, and compare it column by
column with the game's own screens at the cameras that show the same room columns (the wide camera's stop
point, and the end itself), each placed by the camera the game reports. A column black in the wide picture
where the game's screen isn't is a fault (`endcol.py`).

- **Rooms:** every room of areas 7 and 8 flagged `black` or `blackcols` in run 3 or after (32), plus the rest
  of 7:2:10-17: 37 rooms, both ends, every screen row, 90 ends (`endall.py`, under 2 minutes with 10 jobs).
- **0.19** (a driver built from 0.19's `wide3d.c`): 27 ends with such columns, in 7:1:3, 7:1:6-8, 7:1:18,
  7:2:11, 7:2:16, 7:2:17, 8:0:3, 8:0:7, 8:2:2, 8:2:12, 8:2:13, 8:2:15 and 8:2:20.
- **Two faults behind them**, both fixed in 0.20 (`docs/widescreen.md` "0.20"):
  - Dark Academy's and Forest of Doom sector 1's walls and pillars are 3D in perspective, drawn in two
    batches a frame; the factor they move by at a room's end (K) was learnt from one sample a batch, needed
    three, and was never learnt, so they stayed put while the room moved.
  - Forest of Doom's far layers (rate 0.75) have tiles only for what the game's camera can show of them, so
    at a right end the side's last 10 columns had none.
- **0.20:** no end with such columns. The scan's mid-room shots flagged `black` in these rooms (12, in
  7:1:20, 8:0:2, 8:0:9, 8:2:9, 8:2:24, 8:2:25, 8:3:3, 8:3:7) checked the same way against the game's screens
  43 px either side (`spotcol.sh`): none. Those are dark places.
- **The scan, run 6 (0.20) against run 3 (0.15):** shots with `black` 83 to 38, `blackcols` 21 to 11, rooms
  with any flag 176 to 167, `truth` 226 to 227 (one shot, 8:2:20 k3), nothing else changed; HUD in place in
  all 3,709 shots. Run 5 (the K fix alone) against run 3: 35 `black` shots fewer; run 6 against run 5: the 10
  `blackcols-right` shots of the four far-layer rooms cleared, nothing else.
- **Still flagged in these rooms, and why:**
  - `black-left` at k0 in 7:1:5, 7:1:7, 7:1:18, 8:0:3, 8:2:2, 8:2:4 and 8:2:15: the scan warps the player to
    the room's left end and shoots before the camera moves, and each was the first room with walls in its
    sector in that chunk, so K wasn't known yet. Playing, that is the first room of a sector entered at its
    end, until the camera moves 8 px; any later room of the sector starts with the sector's K. The same ends
    held after a pan: clean.
  - the rest are dark places (the per-column checks above).

## 0.36: every width the app can pick (3:2, 16:10, 5:3)

WIDE took its width from the screen's shape first in Secret of Mana Dual. Since 0.36 it does here too: it
picks the widest of 43 (16:9), 32 (5:3), 26 (16:10), 16 (3:2) and 0 (4:3) px a side that fits the game's view
(`MainActivity.wideFit`); 0.6-0.35 always used 43, so every fix since 0.6 had been checked at 43 only. The code
reads the width generically; the scan proves it. Same DEV driver (0.35's library), same script but for `wide`
(`SCAN_WIDE`), tags `w16`, `w26`, `w32` and `w43` in `~/por-work/scan`, about 5 minutes each.

- **Middle, stop, HUD**: no `middle` or `stop` flag at any width (the picture stops exactly at ±16, ±26, ±32,
  ±43 at every room end reached), the HUD in place in all 3,709 shots of each.
- **The same picture, narrower** (`tests/roomscan/widthcrop.py`, then `widthnear.py`): the game runs the same
  at any width (the game's screens identical between runs), so where the view hasn't stopped (shift 0 in both
  runs, 1,002 shots in play) a narrower picture must be the 16:9 picture's middle 256 + 2e columns. At 3:2 825
  are identical; the other 177 differ only in their side columns, never the middle, and 82% of those pixels equal
  the 16:9 picture one pixel away. The rest are in the same 3D objects (Forest of Doom's trees, Dark Academy's
  walls, City of Haze's houses, a boss's body, the sky): the 3D side pass clips polygons at the picture's edge,
  which moves with the width, so the rasterizer rounds them a little differently. Looked at side by side
  (`..\Renders\wide-0.36\cmp`): the same picture to the eye. 16:10: 815 identical, 187 rounding (80.5%); 5:3:
  807 and 195 (80.9%).
- **The scan's rough flags** compare a side with the middle's columns beside it, as many as the side is wide:
  16 at 3:2, so a dark doorway or a repeating wall trips them more often. At 3:2, new against 16:9: `seam` 329,
  `black` 85, `wrap` 39 (`widthflags.py`). Every new `black`, `wrap` and `truth` flag on a shift-0 shot is on a
  picture identical to the 16:9 middle (one has rounding only; `widthflag0.py`): the room's own look through a
  narrower window. Seams (`widthnew.py`): 272 of 329 have
  the same jump at the same rows in the game's own screen (tile edges: the scan's cameras sit on whole tiles and
  16 is two tiles, 43 isn't). `truth` (each side against the room's other screens): 215 shots at 16:9, 130 at 3:2.
- **Room ends** (`tests/roomend/endall.py` with `WIDE_E=16`; 0.20's 37 rooms of Forest of Doom and Dark Academy
  plus the 32 rooms with a new flag at a room's end at 3:2, every row, both ends): 222 ends, 180 read column by
  column, **none with a column black where the game's screen isn't**. The other 42 are holds that stopped short
  of the camera asked for (two-row rooms' floors). Output `~/por-work/roomend/endall36_w16.txt`, `*_w16` folders.
- **Regressions at 3:2 and 16:9** (`tests/edges`, `tests/parallax/px17.py`, `tests/roomend/endref.sh`, all with
  `WIDE_E`): edges on and off 88 of 88 game screens identical at both; the pause pages as at 16:9; the Change
  Cube 21 of 21 in place at both; City of Haze room 1's end with K learnt (64.38) and no black side; Dark Academy
  8:0:3's right end: no black column at any step, the walls and pillars 256 of 256 columns, nothing black where
  the game isn't. The borders drawn at 3:2 (`..\Renders\wide-0.36\borders-3x2-vs-16x9.png`).

## Dec 9 (after 0.37): strips continued across batches (`side_copy`, from Order of Ecclesia Dual 0.8)

Order of Ecclesia Dual (forked from 0.36) found a fault at 3:2 in the 3D side copies, code that came from here. A strip
the game continues from the batch before (run type 6 or 7) draws its first polygon from the two vertices the previous
batch wrote to the vertex bank. Each side copies the batch (`memcpy(s, ctx, offsetof(gpu3d_t, vertex_bank))`); a
side whose copy of the previous batch dropped those two vertices (all past its own screen's edge, where the game's
screen kept them) drew that polygon from vertices that weren't there: lost or smeared (Ecclesia 8:0:3: a wedge of a
spotlight ring at 3:2; Kalidus: a rock triangle at 16:9). Its fix is ported here: `wide3d.c` `side_copy` makes each
side's copy (the main side loop, the middle at a room's end, `mirror_pass`) start such strips anew, 6 as 2 and 7 as 3,
so the two vertices are written again from the batch's own list. Ecclesia 0.8's other two changes are not ported:
`move_for` (its tag 0 is world things; here tag 0 is the 3D HUD and stays on the screen) and `strip_pass` (Kalidus'
rocks). Desktop: `POR_WIDE_OLDSTRIPS=1` the old way, `POR_WIDE_STRIPS=1` logs each strip started anew.

**Result: no picture changed, at any width, in any frame checked.** So no build: the fix is in the core worktree and
`native/seedless-dual.patch` (2,620 lines, was 2,595; applies to `ef1a4ba`) and goes out with the next build; 0.37's
library is 0.35's.

- **Portrait of Ruin does draw such strips** (`POR_WIDE_STRIPS=1` over the scan's walk at 3:2): 88 of the 806 rooms,
  34,044 runs started anew (25,356 quad strips, 8,688 triangle strips): translucent polygon ID 0 strips (tag 1) in 45
  rooms as a room fades in after the warp; opaque ID 0 (tag 0) in 11 rooms of areas 3 and 4; an effect over IDs
  21-63 in 14 rooms; a few others (IDs 19, 25, 41, 50). Room list: `~/por-work/stripscan/strip-rooms.txt`.
- **The room scan** at 16, 26, 32 and 43 (tags `f16` ... `f43`, the same script and states as 0.36's `w16` ...
  `w43`; `tests/roomscan/scancmp.py`): **3,709 of 3,709 shots identical to the pixel at each width**, every game
  screen identical too. At a room's end against the game's own screen (`tests/roomscan/endcmp.py`, after Ecclesia's;
  rows 40 down): 2,057 / 1,643 / 2,044 / 2,047 room-end shots at 43 / 16 / 26 / 32, none closer, none further.
- **Every frame, not only the shots** (`tests/roomscan/stripscan.py`, `stripcmp.py`; the driver's new `whash`): the
  scan's shots are 3,709 frames and these strips mostly last a few, so the scan's walk was run again with every
  frame's wide picture hashed (every `run N` a frame at a time, and 150 frames after each warp), the fix on and off
  (`POR_WIDE_OLDSTRIPS=1`), over the 88 rooms: **22,582 frames per width, identical at 16, 26, 32 and 43** (8,469 to
  8,579 of them right after a strip was started anew). Rooms with no such strip go through the same code either way.
  The first try at 3:2 compared a run over every room with one over the 88: 28 frames differed, each a room's first
  frame after `load 1`, whose wide picture still depends on the room before it in the chunk; over the same room list,
  none.
- **Room ends at 3:2, column by column** (0.36's `tests/roomend/endall.py` with `WIDE_E=16`, the same 69 rooms, 222
  ends): every picture and log byte-identical to 0.36's (5,967 of 5,994 files; the other 27 are `err` logs that differ
  only in qemu's start-stall retries); `endsum.py` the same lines: none black where the game isn't, the same 42 holds
  stopped short. The 0.36 folders are in `~/por-work/roomend/before-side_copy`.
- **Not covered:** what the scan's walk never meets (fights, bosses, spells and sub-weapons, cutscenes), with GOD and
  PHASE on and the player held. The fix only changes a side's copy of a continued strip, the same code Ecclesia
  checked; anything it changes there would be a polygon a side used to lose.

## 0.41: the side copy's vertex count (from Phantom Hourglass Dual 0.2)

`raster/workers.c` `wide3d_copy_list` read a polygon's packed `vertex_count` whole, so a strip triangle with bit 6 set
near the end of the frame's list was dropped from every shadow copy (both sides, and the middle at a room's end); now
it reads the low nibble (`docs/widescreen.md` "0.41"). Checked as `side_copy` was: the same scan with the old driver
(kept in `~/por-work/oldcount-build`, run with `POR_BUILD=` that folder) and the fixed one, compared shot by shot.

- **16:9** (tags `pre43v`, `fix43v`; `scancmp.py`): every game screen identical; **17 of 3,709 wide pictures
  changed**, in five rooms: City of Haze 1:0:10, 1:0:20, 1:0:22 and the Nest of Evil 9:0:24, 9:0:33. Each looked at
  (`scansheet.py`, `..\Renders\wide-0.41`): City of Haze's jellyfish tentacles drawn whole where the old picture had
  gaps or lost pieces (left side at shift 0; the middle at a room's end), the Nest of Evil's flying swords' broad
  blades and the giant sword's grip drawn where the old picture had a thin blade or none. The checker's flags the same
  in every shot (`widthflags.py pre43v fix43v`), no `middle` fault, no crash.
- **Room ends at 16:9** (`endcmp.py`): of 2,057, 6 closer to the game's screen (1:0:20, 1:0:22), 3 further (9:0:33
  shots 1, 3, 4). In those three the giant sword is drawn a shift off its place against the game's screen in both
  builds: an older fault (the sword stays with the screen at a room's end instead of moving with the room), which the
  fix makes count for more by drawing the grip there too. Not this fix's; listed in the open issues.
- **3:2** (tags `pre16v`, `fix16v`; the old driver run with `POR_BUILD=~/por-work/oldcount-build`): every game screen
  identical; **12 of 3,709 wide pictures changed**, in the same five rooms, the same kind (`..\Renders\wide-0.41\w16`);
  flags the same in every shot, no `middle` fault, no crash. Room ends: of 1,643, 5 closer, 3 further (9:0:24/4,
  9:0:33/3, 9:0:33/4: the swords a shift off, as above).
- **Not covered:** frames between the scan's shots (`stripscan.py` was not run: with the fix's changes expected
  wherever a strip ends a frame's list, a frame-by-frame diff would be all changes and say nothing on its own), and
  what the scan's walk never meets (fights, bosses, spells and sub-weapons, cutscenes).

## Dec 10 (after 0.41): the doors' bounds (from Order of Ecclesia Dual 0.11)

`cheats/engine.c` `por_door_frame` widens the two door objects' draw bounds by WIDE's reach (`docs/widescreen.md`
"Dec 10"). The scan run again with the new driver against 0.41's (tags `fix43v` / `d43`, `fix16v` / `d16`):

- **16:9**: every game screen identical; **0 of 3,709 wide pictures changed** (`scancmp.py`); room ends 2,057 the
  same (`endcmp.py`); no crash.
- **3:2**: every game screen identical; **0 of 3,709 wide pictures changed**; room ends 1,643 the same; no crash.
- **Why nothing changed**: the scan never has a door where the game's cull bites. Its shots in the rooms holding a
  door object (0x82 or 0x22, from the ROM's entity lists) are at shift 0 (the camera far from the door), 27 (the
  game's camera 16 px from the room's end: the door at screen x -16, which the game draws) or 43 (at the end); none
  at the shifts in between. So the scan shows only that nothing else changed. The door itself was checked by walks
  away from four doors, 7 shots each, old driver against new and the game's bounds (`POR_WIDE_DOORSTILL=1`), USA
  and Europe: two shots per door changed, only in the door's columns, every game screen identical
  (`..\Renders\doors-wide`).

### The pickups' bound (Dec 10, after 0.41)

`cheats/engine.c` `por_pickup_frame` widens the pickups' draw bound (-16..0x110 across) by WIDE's reach
(`docs/widescreen.md` "Pickups in WIDE's sides"). The scan was run again with the doors and pickups driver against the
doors-only scan (tags `d43` / `p43`, `d16` / `p16`):

- **16:9**: every game screen identical; **0 of 3,709 wide pictures changed**; room ends 2,057 the same; no crash.
- **3:2**: every game screen identical; **0 of 3,709 changed**; room ends 1,643 the same; no crash.
- **Why nothing changed**: the scan plays the 1000% save, which has most pickups taken. The few still lying in rooms
  (5 in the scan's shots, "Other checks" below) are never in a side more than 16 px past the game's screen. The walk
  (warp, hold, pan) doesn't fight, so there are no drops. So the scan shows only that nothing else changed.
- **The pickup itself** was checked by walks: the butcher's room 1:0:3 with its pickup's flag cleared (USA and
  Europe), and a Zombie's drops in City of Haze's square 1:0:19 (left and right side). Each walk ran with 0.41's
  driver, the new one, and the new one with `POR_WIDE_PICKUPSTILL=1`. Only the shots with the pickup in a side
  changed, only in its pixels, and every game screen was identical (`..\Renders\pickups-wide`).

### The generic draws' bound (Dec 10, after 0.42)

`cheats/engine.c` `por_gdraw_frame` and `por_gdraw_ov0_frame` widen the -64..0x140 bound of the generic draws
(0x021DB0A4, the one most enemies and objects use, and 23 of its 24 copies) by WIDE's reach (`docs/widescreen.md`
"objects drawn by the generic draws"). The butcher's room's carcasses (1:0:3) popped in at a room's end on
0.42. The scan run again against 0.42's scan (tags `gd43` / `p43`, `gd16` / `p16`).

**The first version's scan found a fault.** It widened all 25 in place. Its scan changed the game's own screen in 20
shots in 12 rooms at 16:9 and 13 shots in 10 rooms at 3:2 (`others.py`). The objects now drawn in the sides went through draws that
keep a depth count per layer and add to it, so every later object of that layer was drawn nearer than in the game.
Overlaps on the DS screen then came out in another order: in 1:0:20 the player's sprite came in front of a
translucent glow. The fix: those draws now go through a helper that puts the count back after an object only WIDE
draws. The first version was never built.

With the final driver:

- **16:9**: 408 of 3,709 wide pictures changed (`scancmp.py`), all objects and enemies now drawn whole at a side's
  outer columns (24 of them looked at on contact sheets); room ends 2,054 the same (`endcmp.py`; 3 another frame, the
  three below); no crash. **The game's own screen differs in 3 shots in 3 rooms** (`others.py`): 0:10:22 k4 (8 px),
  2:2:5 k3 (89 px), 9:0:55 k4 (8 px), each at a room's left end.
- **3:2**: 13 of 3,709 wide pictures changed; room ends 1,640 the same (3 another frame); no crash. The game's own
  screen differs in the same 3 shots (shift -16), by the same pixels.
- **What the 3 are**: a large enemy anchored in the side, past the game's bound (a dragon about 80 px left of the
  game's screen in 0:10:22 and 9:0:55; a winged armour in 2:2:5). The game skips its draw there, so the tip of its
  wing (or its wisps) is missing at the game's own screen edge. The new driver draws the whole sprite, so that tip
  shows at the game's screen's columns 0-3 (0-15 in 2:2:5) as well as in the side. Each room run again with the scan's
  own script: 0.42's driver and the new one with `POR_WIDE_GDRAWSTILL=1` byte-identical in RAM and screens; the new
  driver's RAM differs only in the drawn slots' +0x24..+0x2D, the tally and the code. So it is drawing only: the
  object drawn whole across the seam between side and middle. Without WIDE's reach (4:3, wide off) the game's bounds
  come back and the screen is the game's.

The carcasses themselves were checked by walks (the butcher's room end to end, 12 shots, USA and Europe, against
0.42's driver): only the shots at the room's ends changed, only in the sides' outer columns, every game screen
identical (`..\Renders\decor-wide`). Room 1:0:20 was checked with the scan's own script for the room: every game
screen identical to 0.42's, and the RAM differing only in drawing state.

## 0.51 (Dec 18): the mirror axis in a shake, and the darkness at a room's end

`wide3d.c` `layer_jolt` (a mirrored layer's axis follows its own tiles when a shake moves them) and `dark_pass`
(Forest of Doom's darkness grid drawn again past its far edge at a room's end), `docs/widescreen.md` "0.51". The scan
run again at all four widths against the last ones (tags `j43` / `i43`, `j16` / `i16` from 0.49's driver; `j32` /
`h32`, `j26` / `h26` from 0.48's, which 0.49 didn't change at those widths):

- **Every width**: every game screen identical; **5 of 3,709 wide pictures changed** (`scancmp.py`); no crash.
- **Four are the two wide dark rooms' ends** (7:0:7 and 7:2:10, k0 and k6), now dark to the picture's edge on the far
  side and in the middle's moved part (16:9: 5,019-6,637 px each). `endcmp.py` calls 7:2:10's right end at 16:9
  "further" (10 -> 11): the darkness differs from the game's own screen beside it more than the lit room did by a hair.
- **One is 2:1:16's first shot** (2-8 px in column 0 of the left side, rows 167-177): the scan shoots it on the first
  frame after the warp settles, when the 0.75 layer's tiles stand a pixel off its data (`POR_WIDE_JOLT=1` logs the one
  correction, frame 61, layer 1, +1). The mirror now meets the tiles, and that column continues the wall where 0.49's
  showed a pixel of the floor's green (`..\Renders\shake-0.51\s2116_crop.png`). `endcmp.py` at 5:3: 22,461 -> 22,462.
- **Every frame of the walk at 16:9** (`stripscan.py`, tags `s50old` with `-E POR_WIDE_NOJOLT=1 -E POR_WIDE_NODARK=1`,
  `s51new` with `-E POR_WIDE_JOLT=1`; `stripcmp.py`): **160 of 228,154 frames differ**, no shift differs. 144 are the
  dark rooms' ends (72 each), 1 is the frame after leaving 7:2:10 (its grid still drawn, as the next room's frame 0),
  7 are the Treant rooms' thumps (7:0:5 5, 7:1:3 2), and 8 are in four other rooms (7:1:14 4 frames in a row, 3:1:21 2,
  9:0:19 1, 9:0:43 1) where a 1 px correction changed only the picture's outermost column (column 0; replayed with
  pictures, `..\Renders\shake-0.51\walk_col0.png`: a pixel-wide strip there in both versions, its content a pixel
  over). The jolt log has 543 lines in 12 rooms; in the other six (7:0:1 by 2, 0:1:21, 9:0:8, 9:0:15, 2:2:3, 7:1:17)
  no pixel changed. So the correction never fires in ordinary walking or panning.

## 0.53 (Dec 18): 3D scenery's rate from the game's code, the sky's pieces, the rooms of paintings, 3D things

`wide3d.c` `k_object`, `persp_near` and the sky's pieces at any depth (`docs/widescreen.md` "0.53"). The scan run again
at all four widths against 0.51's (tags `k43` / `j43` and so on), with `-E POR_WIDE_PERSPK=1`:

- **16:9**: every game screen identical; **44 of 3,709 wide pictures changed**, all at a moved room end and all in rooms
  with such scenery. Eight by a lot (25,007-41,039 px): the first shot at the left end of 7:1:5, 7:1:7, 7:1:18, 8:0:3,
  8:2:2, 8:2:4, 8:2:15 and 1:0:1, where 0.52 had no rate yet. Fourteen by 404-4,708 px: the 3D things of 9:0:24,
  9:0:33, 7:0:5 and 1:2:16. Twenty-two by 1-44 px: the rate exact instead of learnt (245.266 against 245.27).
- **Against the game's own screen** (`endcmp.py`, 2,057 room-end shots): 25 closer, 1 further (7:0:5's left end, 28,144
  -> 28,147: noise), the rest the same. The walls' rooms by 2,700-5,100 px each.
- **The rate's source** in all 806 rooms: the object in the 35 rooms that have one, learnt in none.
- **The other widths**: every game screen identical at each; 17 of 3,709 changed at 3:2, 54 at 16:10, 52 at 5:3, the
  same rooms and the same kinds (more one-pixel ones where a wall's edge falls on the picture's last column).
- **After the painting rooms' backdrop was added** the four scans again (`k*`; those numbers above are the ones before
  it): against them exactly 25 pictures changed at each width, the five shots of each of the five painting rooms
  (0:11:0, 2:2:22, 4:1:7, 6:0:6, 8:0:8); every game screen identical. In all, against 0.51: 69, 42, 79 and 77 of 3,709
  at 16:9, 3:2, 16:10 and 5:3. With the view not moved (shift 0) only the sides change, where the curtain used to stop.
  `endcmp.py` calls 20 of the 25 further from the game's own screen, as it must: 0.52 moved the backdrop with the
  room, which is that screen shifted; the game slides it there, and the wide picture now holds it still.
- **What the scan can't see:** a room's walls sliding between two shots (it pans, then shoots), a moon that lets go
  after 4 seconds (it shoots within 2), and anything that depends on coming in by a door (it warps). Those were
  checked by walks (`tests/roomend/README.md` "0.53").

## Other checks

- **Middle and stop**: no shot in either run. The middle is the game's own screen at shift 0, and the
  picture stops exactly at ±43 at every room end that was reached.
- **HUD**: in place in all 3,709 shots.
- **Sprites**: the scan's shots held only 5 pickups lying in rooms (the 1000% save has most taken), and
  all were in place. The Change Cube check covers this properly (below).
- **wrong-room**: 202 shots in run 2, from landing at a door. Run 3 lands mid-room or at the pan's start,
  and has 0.

## Regressions after the core change (0.20)

`tests/roomend/regress20.sh`, outputs in `~/por-work/roomend`:
- **offcheck**: the game's own screens with `edges 0` and `edges 1` identical, 88 of 88; wide frames at shift
  0 identical, 12 of 12 (32 frames at a room's end); time 14.1 s against 13.6 s off.
- **The Entrance walk (n3)**: 90 of 90 wide frames identical to 0.19's (a driver built from 0.19's
  `wide3d.c`).
- **Change Cube**: in place in 21 of 21 shots.
- **City of Haze room 1's end**: K 64.38, learnt at the room's 10th frame; every frame against the stop-point
  frame within 110 px of 0.11's numbers.
- **The patch**: `native/seedless-dual.patch` regenerated (1,938 lines, was 1,817), applies cleanly to the
  core at `ef1a4ba`.

## Regressions after the core change (0.15)

All run on the PC; the outputs are in `~/por-work/roomscan/reg-r15`.

- **offcheck** (`tests/edges/offcheck.sh`): the game's own screens with `edges 0` and `edges 1` were
  identical, 88 of 88. The wide frames at shift 0 were also identical, 12 of 12, over 32 frames at a
  room's end.
- **Change Cube** (`tests/edges/drop7.sh` + `cubecheck.py`): the cube was in place in 21 of 21 shots.
  The still-mode control gave 14 of 21, as it should.
- **textcheck** (`tests/textcheck`): 0 runs with faults.
- **The patch**: `native/seedless-dual.patch` was regenerated (1,817 lines, was 1,579) and applies
  cleanly to the core at `ef1a4ba`.

## Pictures

Game art: these stay in `..\Renders\roomscan-0.14\`, never in a chat, a note or a page.

| Files | What |
|---|---|
| `A<area>_<Name>_<page>.png` (58 files) | Per area, 16 rooms a page. Each room is one row: its left end, middle and right end on the middle screen row, under a label (area:sector:room, area and sector, size, shots, flags). Flagged shots are framed red. A00 Dracula's Castle has 13 pages, A01 5, A02-A04 4 each, A05 6, A06 5, A07-A09 4 each, A10 2, A11-A13 1 each |
| `flagged_001.png` … `flagged_035.png` | Every flagged shot after the fix, 12 a page: the wide picture beside the game's own screen, with its numbers and the truth measure. By area: 0 on 001-007, 1 on 007-011, 2 on 011-013, 3 on 014-016, 4 on 016-018, 5 on 018-024, 6 on 025, 7 on 025-029, 8 on 029-033, 9 on 034-035, 10 on 035 |
| `before-fix\` | The same from run 2 (the 0.14 renderer): 58 area pages and `flagged_001-073.png`. By area: 0 on 001-012, 1 on 012-016, 2 on 016-020, 3 on 020-030, 4 on 030-037, 5 on 037-050, 6 on 050-062, 7 on 062-067, 8 on 067-071, 9 on 071-073, 10 on 073 |

The folder is named for the 0.14 DEV build that ran the scan. Its top-level sheets show the 0.15
renderer.

## Builds

None of these is installed on the Duo.

| File | What |
|---|---|
| `Portrait of Ruin Dual 0.15.apk` | The release with the fix: `com.jack.pordual`, versionCode 15 |
| `Portrait of Ruin Dual 0.15 source.zip` | Its GPL source |
| `Portrait of Ruin Dual 0.15 DEV.apk` | The DEV build of 0.15 |
| `Portrait of Ruin Dual 0.14 DEV.apk` | The DEV build the scan was made with (0.14 renderer) |

The release 0.14 APK was not rebuilt.

## Appendix: the scan report

From `tests/roomscan/report.py` (`~/por-work/scan/report.md`). Run 2 is "before", run 3 is "after".

| Area | Rooms | Shots | Rooms flagged before | after | Flags after (shots) |
|---|---|---|---|---|---|
| 0 Dracula's Castle | 196 | 936 | 41 | 31 | black 10, blackcols 1, seam 23, truth 44, wrap 6 |
| 1 City of Haze | 65 | 332 | 17 | 16 | seam 38, truth 8, wrap 29 |
| 2 13th Street | 52 | 267 | 11 | 10 | seam 30, truth 6, wrap 30 |
| 3 Sandy Grave | 59 | 340 | 22 | 21 | seam 5, truth 23, wrap 1 |
| 4 Forgotten City | 63 | 360 | 24 | 16 | seam 6, truth 17 |
| 5 Nation of Fools | 83 | 338 | 19 | 19 | seam 1, truth 90, wrap 1 |
| 6 Burnt Paradise | 73 | 279 | 15 | 7 | seam 1, truth 10, wrap 1 |
| 7 Forest of Doom | 58 | 279 | 23 | 18 | black 15, blackcols 11, seam 10, truth 8, wrap 1 |
| 8 Dark Academy | 53 | 218 | 21 | 21 | black 42, blackcols 9, truth 13 |
| 9 Nest of Evil | 64 | 226 | 20 | 16 | truth 6, wrap 20 |
| 10 Boss Rush | 30 | 111 | 1 | 1 | truth 1 |
| 11 Lost Gallery | 1 | 5 | 0 | 0 | - |
| 12 Epilogue | 1 | 10 | 0 | 0 | - |
| 13 Co-op Boss Rush & Shop | 8 | 8 | 0 | 0 | - |
| all | 806 | 3709 | 214 | 176 | |

### Every room visited, by area and sector

- **0 Dracula's Castle** (196 rooms): sector 0 (Entrance): 0-13; sector 1 (Entrance): 0-24; sector 2 (Buried Chamber): 0-17, 19-21, 23-29; sector 3 (Great Stairway): 0-15; sector 4 (Great Stairway): 3-13, 15-18; sector 5 (Great Stairway): 0-5; sector 6 (Great Stairway): 0-13; sector 7 (Tower of Death): 0-19, 21-27; sector 8 (Tower of Death): 0-4, 6-8, 10-16; sector 9 (The Throne Room): 0-3; sector 10 (Master's Keep): 0-24; sector 11 (Master's Keep): 0-5; sector 12 (Master's Keep): 0
- **1 City of Haze** (65 rooms): sector 0: 0-26; sector 1: 0-12; sector 2: 0-24
- **2 13th Street** (52 rooms): sector 0: 0-7; sector 1: 0-20; sector 2: 0-22
- **3 Sandy Grave** (59 rooms): sector 0: 0-24; sector 1: 0-33
- **4 Forgotten City** (63 rooms): sector 0: 0-27; sector 1: 0-34
- **5 Nation of Fools** (83 rooms): sector 0: 0-47; sector 1: 0-21; sector 2: 0-12
- **6 Burnt Paradise** (73 rooms): sector 0: 0-50; sector 1: 0-21
- **7 Forest of Doom** (58 rooms): sector 0: 0-16; sector 1: 0-21; sector 2: 0-18
- **8 Dark Academy** (53 rooms): sector 0: 0-11; sector 1: 0-6; sector 2: 0-25; sector 3: 0-7
- **9 Nest of Evil** (64 rooms): sector 0: 0-63
- **10 Boss Rush** (30 rooms): sector 0: 0-7; sector 1: 0-9; sector 2: 0-11
- **11 Lost Gallery** (1 room), **12 Epilogue** (1 room): sector 0: 0
- **13 Co-op Boss Rush & Shop** (8 rooms): sector 0: 0-7

### Rooms with a flag after the fix

For each room: its size in screens, then each flagged shot's number on the pan (`k`), the shift
(`sh`), the flags, and which layer runs out there by the model. A `-` means no layer runs out there, so
the flag comes from the room itself: dark places, repeats, things moving, the message box, or a far
layer no other screen can confirm.

- **0 Dracula's Castle**
  - 0:0:0 3x1: k2 sh 0 wrap-left; k3 sh 0 wrap-left/right; k4 sh 0 truth-right [-]
  - 0:0:1 2x3: k2 sh 0 truth-left [L3<7]; k8 sh 0 seam-left [L3<27]
  - 0:0:2 2x1: k2 sh 0 truth-right [-]
  - 0:1:4 2x2: k7 sh 0 truth-left [-]
  - 0:1:11 2x2: k0 sh 43, k1 sh 20 truth-left [L2<32]
  - 0:1:12 2x2: k8 sh 27 truth-left [L2<32]
  - 0:1:13 3x1: k2 sh 0 truth-left [L2<7]; k3 sh 0 truth-left [-]
  - 0:1:19 2x4: k1 sh 27 truth-left [L2<32]; k11 sh 28 truth-right [-]
  - 0:1:20 2x1: k2 sh 0 truth-left [L2<7]
  - 0:2:3 4x1: k3 sh 0 seam-left/right [-]; k4 sh 0 wrap-right
  - 0:2:5 4x1: k5 sh 0 wrap-left
  - 0:2:8 4x1: k1 sh 28 truth-left [-]; k3 sh 0 seam-left/right [-]
  - 0:2:16 4x1: k6 sh 0 wrap-left
  - 0:3:1 6x1: k0 sh 43, k1 sh 27 black-left [L1<11 L2<11 L3<22] (the colonnade's dark wall; truth 0.96)
  - 0:3:15 4x1: k0 sh 43, k1 sh 27 black-left [L1<11 L2<11 L3<22] (the same)
  - 0:4:6 2x1: k0, k1 black-right; k3, k4 black-left [-]
  - 0:4:13 3x2: k1 sh 27 black-left [L2<11 L3<22]
  - 0:5:2 5x4: seam-left (k3, k20, k21), truth-right (k16, k38), blackcols-right (k18)
  - 0:5:4 5x4: black-left (k2), seam-left (k3, k20, k21), truth-right (k30, k41)
  - 0:6:4 2x2: truth-right (k5, k6), seam-right (k7)
  - 0:6:5, 0:6:10 2x4: truth-left [L2<32] (k1, k11), seam-right, truth-right [-] (9 shots each)
  - 0:7:5, 0:7:12, 0:7:16 2x3: seam-right [L3fixed>43] (k8, k9)
  - 0:8:0 2x1: k1 sh 27 truth-left [L3fixed<43]
  - 0:9:1 The Throne Room 2x1: k0-k4 sh 43 truth-left [-] (the message box)
  - 0:9:3 2x4: k8, k9, k18, k19 seam-right [-]
  - 0:10:6 4x1: k2 truth-right [-]; 0:11:0 2x1: k1 truth-right [-]; 0:11:1 2x1: k1 truth-left [L2<10 L3<21]
- **1 City of Haze**
  - 1:0:1, 1:0:19 3x1: k3 truth-left [-]
  - 1:0:9 2x1: k0, k1 seam-left [L1<11 L2<11 L3<22]; k2 seam-left/right [-]
  - 1:0:10, 1:0:11 2x1: k2 seam [-]; 1:0:14 2x1: k0, k1 seam-right [-]
  - 1:1:4 12x1: 19 shots of seam/wrap [-] (12 screens of repeating street)
  - 1:1:8, 1:1:12 2x1: k0, k1 seam-left [L3<11]; 1:1:11 2x1: k2 seam-right [-]
  - 1:2:1 2x4: k0, k1 seam-left [L2<11]; k7 seam-left [-]; 1:2:8 2x4: k7 seam-left [-]
  - 1:2:2 2x1: k0, k1 truth-right [-]; 1:2:12 2x1, 1:2:18 2x2, 1:2:20 2x2: one truth-left each [-]
- **2 13th Street**
  - 2:0:1 12x1: 20 shots of seam/wrap [-] (repeating street)
  - 2:0:2 2x1: k0, k1 seam-left [L3<11]; 2:1:13 2x1: k0, k1 seam-left [L1<11 L2<11 L3<22], k2 [-]
  - 2:1:11, 2:1:12 2x1: k2 seam [-]
  - 2:2:5 2x1, 2:2:7 2x4, 2:2:8 2x1, 2:2:15 2x2: one or two truth [-]; 2:2:7 k7 seam-left [-]
  - 2:2:20 2x1: k3, k4 truth-left [L2fixed<43]
- **3 Sandy Grave**
  - 3:0:3 3x1: k2 wrap-right
  - 3:0:5-3:0:10: k1 truth-left [L3fixed<43] (the sunset, mirrored); 3:0:9 k12 seam-left [L3fixed<43]
  - 3:0:12 2x1: k3, k4 truth-right [-]
  - 3:0:16-3:0:19: one truth-right [L3fixed>43] each
  - 3:0:21, 3:1:1, 3:1:7, 3:1:25 2x1: k2 seam-left [-]; 3:0:22 3x1: k4 truth-left [-]
  - 3:1:24, 3:1:29 2x2: k2, k7 truth-left [L3<43]
  - 3:1:30, 3:1:31 3x1: k0, k1 truth-left [L3<11] (3:1:31 also truth-right [-])
- **4 Forgotten City**
  - 4:0:5 3x2: k2 truth-right [L3fixed>43]; 4:0:8 2x2: k0 truth-right [L3fixed>43]
  - 4:0:6 3x2: k5, k6 truth-left [L3fixed<43]
  - 4:0:12 2x1: k3, k4 truth-right [-]
  - 4:0:16, 4:0:17, 4:0:19, 4:0:20: truth-left [L3fixed<43] (1-3 shots each); 4:0:19 k12 seam-left
  - 4:0:21, 4:1:1, 4:1:22, 4:1:25 2x1: k2 seam-left [-]; 4:1:21 3x2: k3 seam-left [-]
  - 4:1:17, 4:1:24 2x2: truth-left [L3<43]; 4:1:31 3x1: k0, k1 truth-left [L3<11]
- **5 Nation of Fools** (the vortex mirrored, `L3fixed`; 5:2:12 `L2fixed`)
  - 5:0:5 3x1: k3 wrap-left; k5 sh -7 truth-right [L0>6]; 5:0:29 3x1: k5 sh -4 truth-right [L0>7]
  - 5:0:14 2x1: k0, k1 truth-left; 5:0:38 2x1: k3, k4 truth-right
  - 5:1:1, 5:1:20 2x2: k8 truth-left
  - 5:1:2 3x3: 7 shots; 5:1:3 2x2: 6; 5:1:6 2x2: 5; 5:1:7 3x3: 3; 5:1:8, 5:1:12 2x2: 3 each
  - 5:1:13 3x3: 3 (k4 also seam-right); 5:1:14 2x2: 7; 5:1:17 2x2: 6; 5:1:19 3x3: 4
  - 5:2:5 4x1: 3; 5:2:7 4x1: 5; 5:2:12 3x3: 18
- **6 Burnt Paradise**
  - 6:0:29 3x1: k3 wrap-left; k5 sh -4 truth-right [L0>7]
  - 6:1:2, 6:1:7, 6:1:17, 6:1:19: one truth [L3fixed] each; 6:1:3 2x2: 4 truth-left [L3fixed<43]
  - 6:1:13 3x3: k4 seam-right/truth-left [L3fixed]
- **7 Forest of Doom**
  - 7:0:5 6x1: k4, k7 truth-left [-]; 7:0:9 6x1: k9 wrap-left
  - 7:1:2 3x1: k2 truth-right [-]; 7:1:17 3x1: k2 truth-left [-]; 7:2:10 3x1: k0 truth-right [-]
  - 7:1:3 3x1: k5, k6 blackcols-right [-]
  - 7:1:5-7:1:8, 7:1:18, 7:1:19 2x1: black-left at k0 and/or black-right at k3, k4 [-] (dark
    doorways); a seam-right or truth-left at k2 in some
  - 7:1:11, 7:1:12 2x2: seam-right [-]
  - 7:1:20 3x2: k1 blackcols-left [L3<11]; k3 black-right/seam-left [-]; k7 truth-left [-]
  - 7:2:11 3x1, 7:2:16 2x2, 7:2:17 2x2: blackcols-right [L0>6 L1>6 at shift 0, else -]; seam-right
- **8 Dark Academy** (dark doorways and walls)
  - 8:0:2, 8:3:3 3x1: k5 black-right/truth-right [L0>6 L1>6]
  - 8:0:3, 8:0:7, 8:2:2, 8:2:12, 8:2:13, 8:2:15, 8:2:20 2x1: k0 black-left; k3, k4 black-right [-]
    (truth-left k2 in some)
  - 8:2:3, 8:2:4, 8:2:6, 8:2:7, 8:2:14, 8:2:19, 8:2:21 2x1: k0 black-left [-]
  - 8:0:9, 8:2:9, 8:3:7 2x2: k0, k1 black/blackcols-right [-]; k2 truth-right; k3 black-right [L0-L3>6]
  - 8:2:24 2x2: k0, k1 blackcols-right; k5, k6 black-left [-]; 8:2:25 2x2: k3, k5, k6 black-left [-]
- **9 Nest of Evil**
  - 9:0:9, 19, 23, 24, 27, 29, 33, 34, 38, 41, 55, 56, 57, 61 2x1: k2 wrap (the pillar repeating)
  - 9:0:36, 9:0:51, 9:0:61 2x1: k3, k4 truth-left [-]
- **10 Boss Rush**
  - 10:2:5 2x1: k1 sh 27 truth-right [-]

## 0.65 (Dec 23): walls and screen shakes at a room's end

All 806 rooms at 43, 26, 32 and 16 a side against the kept scans (`n43`, `n16`, `k26`, `k32`): 62, 61, 61 and 61 of 3,709 shots changed,
37 are another frame (the kept scans are older than 0.62's lines), no crash. Changed: Dark Academy 8:0 and 8:2 and Forest of Doom 7:1 at
their right ends (the walls), City of Haze 1:0:1, the Keep's bridge 0:9:3, a few pixels of 3D in 7:0:5 and 3:1:21, and one column at the
left edge of 2:1:16 and 8:2:20: a dark strip in a shake, gone. 0:10:18 and 0:11:3 are 0.62's. The new scans are kept as `q43`, `q16`, `q26`, `q32`. Two
scans can run at once (`--root` with a copy of `root`, `--jobs 9` each: 7 1/2 minutes a pair).
