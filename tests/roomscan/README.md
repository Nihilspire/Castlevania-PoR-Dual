# The room scan (0.14 DEV, 0.15)

Every room of every area visited in WIDE (`wide 43`, `edges 1`, the gilded border) with the DEV
build's GOD and PHASE on, panned end to end on each screen row, and each wide picture checked against
the game's own screen. Results and the faults it found: `docs/roomscan.md`. Run from WSL (scripts
with LF endings); the desktop driver is the DEV one (`make -f native/Makefile TARGET=host`, which
always builds with `-DPOR_DEV`).

## Setup (once)

```bash
ln -s "/path/to/por-dual" ~/pd   # no spaces
bash ~/pd/tests/roomscan/setup.sh                                     # ~/por-work/scan/root from the 1000% save
python3 ~/pd/tests/roomscan/roomlist.py ~/por-work/rom.nds ~/por-work/scan/rooms.json   # 815 rooms
```

## A scan

```bash
cd ~/pd/tests/roomscan
python3 scan.py --jobs 10 --tag run3            # all rooms (about 5 min); --areas 3,4 or --rooms 3:0:5,4:0:2
python3 sidetruth.py ~/por-work/scan/run3       # the sides against the room's other screens
python3 hudcheck.py ~/por-work/scan/run3        # the HUD where it belongs (0.48: the picture's edge; --still: its DS place, 0.47 and before)
python3 summary.py ~/por-work/scan/run3 ~/por-work/scan/rooms.json      # per room, the flags
python3 classify.py ~/por-work/scan/run3 --truth                        # which layer runs out where
python3 sheets.py ~/por-work/scan/run3 ~/por-work/scan/rooms.json "<Renders>/roomscan-0.14"
```

Run `scan.py` from a terminal or a background task that stays open: a process started with `nohup ...
&` inside `wsl -e bash -c` dies when that call returns.

**The other modes (0.55):** `--root rootric` starts every room from another folder under `~/por-work/scan` whose state 1
is the mode to scan (Richter, Old Axe Armor, the Sisters: the 1000% save's other files). `hudcheck.py` then checks the
whole HUD, but flags most of them for the LV number, which stays at its DS place; `hudwhere.py WORK` (0.55) counts the
moved part, the box and that right part apart. 0.54's driver beside 0.55's: `POR_BUILD=~/por-work/b54`.

**Other widths (0.36, the app's WIDE fits the screen):** `SCAN_WIDE=16 python3 scan.py ... --tag w16` scans at
that width (`mkscan.py`; 16 is 3:2, 26 16:10, 32 5:3, 43 16:9 and the default); set it for `classify.py` too. The
other checks take the width from the pictures. Every width the app can pick (`MainActivity.WIDE_FITS`) is scanned
and compared room by room with a 43 scan from the same driver (`docs/roomscan.md` "0.36"); scan any width added
there before shipping it. The comparison, run from the scan folder (`~/por-work/scan`, with the tags as folders):

```bash
python3 ~/pd/tests/roomscan/widthflags.py w43 w16     # flags per shot: new and gone
python3 ~/pd/tests/roomscan/widthcrop.py w43 w16      # shift 0: the 3:2 picture = the 16:9 middle? (writes w16/cropdiff.json)
python3 ~/pd/tests/roomscan/widthnear.py w43 w16      # of the pixels that differ, how many are one pixel off (rounding)
python3 ~/pd/tests/roomscan/widthflag0.py w43 w16     # new flags on shift-0 shots: on pictures identical to 16:9?
python3 ~/pd/tests/roomscan/widthnew.py w43 w16       # the rest against the room (seams against the game's screen)
python3 ~/pd/tests/roomscan/widthsheet.py w43 w16 "<Renders>/wide-0.36/cmp" 7:1:17:4   # look at one (game art)
```
Room ends at that width: `WIDE_E=16 python3 ../roomend/endall.py ...` (`../roomend/README.md`).

**Two builds at one width (Dec 9, the `side_copy` port from Order of Ecclesia Dual 0.8):** the scan is deterministic,
so a core change is checked by scanning again with the same width and comparing pixel for pixel. From the scan
folder:

```bash
python3 ~/pd/tests/roomscan/scancmp.py w16 f16       # every shot: game screens must match; wide pictures changed, where
python3 ~/pd/tests/roomscan/endcmp.py w16 f16        # room ends against the game's own screen: closer / further
python3 ~/pd/tests/roomscan/scansheet.py w16 f16 "<Renders>/<name>"   # old / new / changed in red / game (game art)
```

**Every frame, not only the shots** (`stripscan.py`, `stripcmp.py`): the scan shoots 3,709 frames; an effect a few
frames long is seldom in one. `stripscan.py` runs the same walk with every frame's wide picture hashed (the driver's
`whash`), no pictures; two runs of one width with a desktop switch on and off are compared frame by frame:

```bash
SCAN_WIDE=16 python3 stripscan.py --tag new16 --env "-E POR_WIDE_STRIPS=1"        # every room, ~13 min; strips logged
SCAN_WIDE=16 python3 stripscan.py --tag old16 --rooms "$(cat ~/por-work/stripscan/strip-rooms.txt)" --env "-E POR_WIDE_OLDSTRIPS=1"
SCAN_WIDE=16 python3 stripscan.py --tag new16b --rooms "$(cat ~/por-work/stripscan/strip-rooms.txt)" --env "-E POR_WIDE_STRIPS=1"
python3 stripcmp.py old16 new16b                     # frames that differ, by room, with the strips near them
```
Compare runs over the **same room list**: a room's first frame after `load 1` still carries the room before it in
the chunk (28 such frames differed between a run over every room and one over 88; none with the same list).
Output in `~/por-work/stripscan/<tag>` (`frames.json`, `strips.json`, logs). Don't run it beside `scan.py` (the
same `rootN` folders).

## Scripts

| Script | What |
|---|---|
| `setup.sh` | The scan's own copy of the 1000% save's root (battery + state 1 at a Master's Keep save statue): the scan never writes other tests' states |
| `roomlist.py ROM OUT.json` | Every room from the ROM: area, sector, room, metadata pointer, area and sector names, size in screens, layers (z, scroll, size), doors, map place. Areas 9-13 keep their layer lists in arm9 |
| `mkscan.py ROOMS OUTDIR SCRIPT KEYS...` | A driver script for the given rooms: per room `load 1`, `warp` to the room's middle, `settle`, then a serpentine pan (`hold` the player at x 16, every 128 px, W-16 on each screen row), and per sample `oam`, `room`, `wshot` and the game's `shot` a frame later |
| `run.sh SCRIPT [qemu -E ...]` | `tools/drive.sh` on the scan root (`ROOT=` another) |
| `scan.py` | The whole scan: chunks of about 2600 frames, `--jobs` drivers in parallel each on its own root copy, `checkshots.py` per chunk, reruns a chunk from the room after a crash (`crashes.txt`) |
| `checkshots.py LOG OUT.json --png DIR` | Per shot: `middle` (at shift 0 the middle must equal the game's screen), `black`/`blackcols` (a side much blacker than the middle's edge; also real dark rooms), `wrap` (a side repeating the screen's far edge; also rooms that repeat), `seam` (a jump at the side/middle seam; also pillars), `stop` (at a room's end the shift must be +-43), `border-black`/`border-wrap` (one-screen rooms), `sprite` (OAM priority 1-3 sprites where the room puts them), `wrong-room` (the warp landed elsewhere). Every shot's wide picture and game screen to PNG (game art: `~/por-work` only) |
| `sidetruth.py WORK` | The ground truth for the sides: each side's pixels against the screen of another shot of the room on the same row that shows those room columns, per layer at its scroll rate, beside the same measure for the middle's 43 columns next to it; a side far below its baseline is `truth-left/right`. Can't confirm screen-fixed pictures, things that move, or far layers past anything the game's screen ever shows (beside a room's end) |
| `hudcheck.py WORK` | The HUD's pixels (rows 0-39 that keep one colour in 90% of 600 game screens) in the wide middle against the game's screen: `hud` |
| `summary.py WORK [ROOMS] [--md]` | Per room: shots, flags (with `truth.json`, `hud.json`) |
| `classify.py WORK [--truth]` | For each flagged side, which room layer runs out there by the model of `gpu3d/wide3d.c` (`L2<32`: layer 2 short by 32 columns; `fixed`: a rate-0 layer one screen wide) |
| `sheets.py WORK ROOMS OUTDIR [--per 16]` | Contact sheets per area (each room: left end, middle, right end of its middle row; flagged shots framed red) and every flagged shot beside the game's screen. Game art: `..\Renders` only |
| `showres.py RES.json... [--room A:S:R] [--flagged]` | The checker's numbers, a line per shot |
| `ramdis.py DUMP ADDR [n]`, `blscan.py DUMP TARGET` | ARM disassembly from a main-RAM dump (overlays included) and the BL callers of a function: how GOD / PHASE / warp were found (`docs/roomscan.md`) |
| `apkcmp.py A.apk B.apk [--lib SO]` | Two APKs entry by entry; whether B's library is byte-identical to SO (the release/DEV proof) |
| `scancmp.py OLD NEW [N]` (Dec 9) | Two scans of one width, shot by shot: game screens that differ (another frame, only counted), wide pictures changed (pixels in the left side, middle, right side; rows and columns); writes `NEW/changed.json` |
| `endcmp.py OLD NEW [N]` (Dec 9) | Two scans of one width at a room's end, each picture's columns over the game's own screen (column e - shift; rows 40 down, the HUD left out) against it: shots closer, further, the same. After Order of Ecclesia Dual 0.8's; not `../roomend/endcmp.py` |
| `scansheet.py OLD NEW OUTDIR [KEY/K ...]` (Dec 9) | Per changed shot, at 2x: old, new, new greyed with the changed pixels red, the game's screen at its place. Game art |
| `stripscan.py --tag T [...]`, `stripcmp.py A B` (Dec 9) | The scan's walk with every frame hashed (`whash`), and two such runs compared frame by frame (above) |

## Driver commands (DEV build only, `native/drive.c`)

`god 0/1`, `phase 0/1`, `hold X Y` / `hold off` (the controlled player held at a room position, velocity
0), `warp A S R [X Y]` (the game's TeleportPlayer + TriggerRoomTransition as RAM writes; retries for up
to 240 frames while a transition or event bars it, then `REFUSED`), `settle [MAX] [N]` (runs until the
transition is over and the game is in play), `where` (area, sector, room, metadata, player, state, HP,
dev toggles), `oam` (the frame's sprites, once). Any build: `whash LABEL` (Dec 9) prints `whash LABEL <FNV-1a of the
newest wide picture> WxH shift S` on stderr.

## Notes

- Warp lands mid-room: landing at a room's very edge sends 19 rooms' players straight through a door
  into the next room. `load 1` before every room: an event (the Throne Room's) bars transitions after it.
- `shot` lags the finished frame by one; `wshot` is the newest. `mkscan.py` takes `shot` a frame after
  `wshot`.
- Flags are hints; the faults are in the pictures. Most `black` flags are rooms dark at that place
  (doorways, gaps between pillars), most `wrap`/`seam` flags are rooms that repeat or have hard edges.
