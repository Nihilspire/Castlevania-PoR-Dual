# Room edges and borders: the tests (0.4)

Desktop driver walks (qemu-aarch64) and the checks made on them. Run from WSL. They expect the test
material in `~/por-work` (see `CLAUDE.md`) and work in `~/por-work/edge`: copy this folder there first
(`cp -r tests/edges ~/por-work/edge`, then `sed -i 's/\r$//' ~/por-work/edge/*.sh`).

| Script | What |
|---|---|
| `rebuild.sh host\|android` | Drops the objects that depend on `gpu2d/wide.h` (the Makefile has no header dependencies), then builds |
| `run.sh script.txt [qemu -E ...]` | Runs a driver script; `ROOT=` picks the states folder (default `~/por-work/ng/root`) |
| `mkwalk.py` | Writes a walk: `--plan "R:300,L:200"`, `--every N` (a `room` line and a `wshot` each N frames), `--edges 0/1`, `--border N`, `--shots-too` (the game's own screen a frame later), `--start "tap A 4;run 20"` |
| `go.sh NAME [mkwalk args]` | mkwalk + run + the log |
| `walklist.py walk.log` | Each wide shot with its shift and the room's camera, width and layers |
| `stillcheck.py walk.log --sign -1` | At a room's end every frame must show the room from the same place: differences only where things move |
| `refcheck.py dir REF N1 N2` | Frames N1..N2 against frame REF (the game's own picture with its camera exactly at the wide stop point) |
| `offcheck.sh NAME EXTRA` | The long walk with room edges on and off: the game's own screens byte-identical, wide frames at shift 0 too, and the time |
| `middlecheck.py walk.log` | The wide middle against the game's screen moved by the shift (only right for rooms whose layers all scroll at the camera's rate) |
| `borders.sh`, `renders.py OUT` | Each border style in the 1000% save's save room; the device-size renders in `..\Renders\edges-0.4` |
| `pairsheet.py`, `diffpair.py` | Contact sheets: wide frames beside the game's screen; two frames and their difference |
| `pausecheck.sh` | The pause menu's pages (`mkpause.py`: open, each page in and out, close) at 16:9 and 3:2, checked by `pagecheck.py` (a side repeating the page's far edge is the fault); `pagesheet.py` shows a frame of each page |
| `polystat.py log` | With `POR_WIDE_POLY=FROM/EVERY`: the 3D runs grouped by polygon ID and attribute (how the HUD tag was found) |
| `oamshow.sh log` | With `POR_WIDE_OAM=1`: the play screen's sprites (priority 0: HUD and message boxes; 1-3: pickups in the room) |
| `oamall.py log...`, `oamscan.py log` (0.8) | Every distinct sprite kind seen (tile, size, palette, priority) with a sample; each dump's sprites outside the first dumps' HUD set |
| `drop7.py`, `drop7.sh` (0.8) | The Change Cube room (new game): state 5 from the forest's end (state 6, `REDO_STATE=1`), then a walk right, left, right in 4-frame steps with the game's screen after each wide shot, with room sprites moving (`fix`) and as 0.7 (`still`, `POR_WIDE_OAM_STILL=1`) |
| `cubecheck.py log` (0.8) | Each room sprite (priority 1-3) on the DS screen: where its 16x16 block best matches in the wide picture against where the room puts it (`x + extra - shift`) |
| `cubepair.py OUT` (0.8) | The cube at shifts 6/13/20/0, 0.7 above the fix (game art: scratchpad or Renders only) |
| `regress.sh` (0.8) | The `n3` walk again against its earlier frames (differences only where a room sprite moved), then `offcheck.sh` |

**Other widths (0.36):** `offcheck.sh NAME 16`, `pausecheck.sh` and `borders.sh` already take 3:2; `WIDE_E=16 python3
drop7.py` (and `../parallax/px17.py`) write their scripts at that width (unset: 43). At 3:2 on Dec 9: `offcheck` 88 of
88 game screens and 13 of 13 shift-0 wide frames identical, the pause pages as at 16:9, the Change Cube 21 of 21 in
place, City of Haze's end with K learnt (64.38) and no black side; renders of the borders at both widths in
`..\Renders\wide-0.36` (game art, local only).

Debug switches (desktop build only): `POR_WIDE_FADE=1` prints master brightness and blend registers per
frame; `POR_WIDE_POLY=100/60` prints the 3D runs of frame 100 and every 60th after; `POR_WIDE_OAM=1`
prints OAM every 30 frames (`=N` every N, `=all` every frame); `POR_WIDE_OAM_STILL=1` leaves room
sprites put at a room's end, as 0.4-0.7 did.

Results for 0.4 (2026-11-30) are in `docs/widescreen.md`.
