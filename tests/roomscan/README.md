# The room scan (0.14 DEV, 0.15)

Every room of every area visited in WIDE (`wide 43`, `edges 1`, the gilded border) with the DEV
build's GOD and PHASE on, panned end to end on each screen row, and each wide picture checked against
the game's own screen. Results and the faults it found: `docs/roomscan.md`. Run from WSL (scripts
with LF endings); the desktop driver is the DEV one (`make -f native/Makefile TARGET=host`, which
always builds with `-DPOR_DEV`).

## Setup (once)

```bash
ln -s "/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual" ~/pd   # no spaces
bash ~/pd/tests/roomscan/setup.sh                                     # ~/por-work/scan/root from the 1000% save
python3 ~/pd/tests/roomscan/roomlist.py ~/por-work/rom.nds ~/por-work/scan/rooms.json   # 815 rooms
```

## A scan

```bash
cd ~/pd/tests/roomscan
python3 scan.py --jobs 10 --tag run3            # all rooms (about 5 min); --areas 3,4 or --rooms 3:0:5,4:0:2
python3 sidetruth.py ~/por-work/scan/run3       # the sides against the room's other screens
python3 hudcheck.py ~/por-work/scan/run3        # the HUD at its DS place
python3 summary.py ~/por-work/scan/run3 ~/por-work/scan/rooms.json      # per room, the flags
python3 classify.py ~/por-work/scan/run3 --truth                        # which layer runs out where
python3 sheets.py ~/por-work/scan/run3 ~/por-work/scan/rooms.json "<Renders>/roomscan-0.14"
```

Run `scan.py` from a terminal or a background task that stays open: a process started with `nohup ...
&` inside `wsl -e bash -c` dies when that call returns.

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

## Driver commands (DEV build only, `native/drive.c`)

`god 0/1`, `phase 0/1`, `hold X Y` / `hold off` (the controlled player held at a room position, velocity
0), `warp A S R [X Y]` (the game's TeleportPlayer + TriggerRoomTransition as RAM writes; retries for up
to 240 frames while a transition or event bars it, then `REFUSED`), `settle [MAX] [N]` (runs until the
transition is over and the game is in play), `where` (area, sector, room, metadata, player, state, HP,
dev toggles), `oam` (the frame's sprites, once).

## Notes

- Warp lands mid-room: landing at a room's very edge sends 19 rooms' players straight through a door
  into the next room. `load 1` before every room: an event (the Throne Room's) bars transitions after it.
- `shot` lags the finished frame by one; `wshot` is the newest. `mkscan.py` takes `shot` a frame after
  `wshot`.
- Flags are hints; the faults are in the pictures. Most `black` flags are rooms dark at that place
  (doorways, gaps between pillars), most `wrap`/`seam` flags are rooms that repeat or have hard edges.
