# tests/gfx: the graphics modes on the PC

`docs/gfx-modes.md` says what they are. Run in WSL; frames and pictures hold game art, so they stay in `~/por-work/tb`.

| File | What |
|---|---|
| `build.sh` | Makes `glsl.h` and the test, `~/por-work/tb/gltest` (the app's own `por_gl.c` on Mesa's OpenGL ES, no window) |
| `shoot.py OUT EXTRA [name=area:sector:room:x:y ... \| all]` | Frames from the desktop driver (its `cap 1` and `frm FILE`), `EXTRA` pixels a side (43 is 16:9, 0 is 4:3). `MARGIN=` (64) is how far past the edge the game draws, as in LOW. `all`: every room of the scan's list, about 13 minutes with `JOBS=6`; run again, it goes on where it stopped. More processes than that can hang WSL |
| `rewind.py` | REWIND with a mode on: the frames handed over while held against the same ones going forward; on midway, off again |
| `gltest check 192 FILES` | With every mode off, the renderer's picture against the game's |
| `gltest stat MODES H FILES` | Every mode in every room: brightness and black holes against the game's picture; `LOOK` on odd ones |
| `gltest life MODES H FILE` | A lost context, another size, turned over for a window: the same picture |
| `gltest shot MODES H OUT FILES`, `sheet.py` | Pictures to look at |
| `gltest time MODES H FILE` | Milliseconds a frame, on the PC's processor: only good against each other |
| `pairs.sh A S R X Y [EXTRA]` | Frame after frame while walking: the right polygons with the right textures |
| `frm.py`, `diff.py` | A frame's polygons in words; what differs between two pictures |

`gltest` takes `LP_NUM_THREADS=3` or so to leave the PC usable.

What the flat check leaves is the DS's own rounding on turned and perspective art (the clock tower's gears 4-9%).

After a change to `native/porcap.h` delete `drive.o`, `gfxjni.o`, `por_gl.o`, `porcap*.o` and `gpu2d_line*.o` under
`~/.cache/por-dual-build/out` (no header dependencies). A stale `drive.o` writes frames without the new fields and `gltest` then reads
every margin as 0: check the last 96 bytes of a `.frm` (margin, layers, ids, ends, rows).

`steady.py` (with `steady.c`): HD-2D LIGHT over frames in a row, standing still and moving, in two rooms a sector. A lamp's light must keep its place in
the room and come and go softly. About 1.5 minutes; needs the room pass's frames (`~/por-work/pass/f`). Run it after any change to how lamps are gathered.

`light/` (after 0.68): HD-2D LIGHT in play. Pictures and takes go to `~/por-work/takes`; at most 8 emulators at once.

| File | What |
|---|---|
| `flash.c` | A take frame by frame: how far the light lifts or drops a block, near-white, blacks, and `pop` (a jump where the game's picture stood still). Built to `~/por-work/look/flash` (gcc line as `build.sh`'s, with `-Itests/gfx`) |
| `take.py`, `fights.py`, `skills.py` | The driver played live through `flash`: 24 boss fights (about 15 min, name some to run fewer), all 82 skills (5 min) |
| `rooms3.py film`, `draw`; `paint.py` | Doors, the statue, state loads; paintings: running light against settled light. Needs `flash_new` and `gltest` beside each other in `~/por-work/look` |
| `setups4.py all` | 48 rooms on Europe, 3:2, 4:3 and the other modes against the USA game, then both CRT looks (6 min) |
| `measure.py`, `lcd.c`, `r25.py` | The pass over all 1760 kept frames (4 min; they run from `~/por-work/pass69`), and the rooms over a limit |
