# Colours (0.13, 0.32, 0.33)

## 0.33: the save states' pictures

The user on 0.32: "Savestates images still show the inverted coloring". A state's picture (the launcher's and the
pause menu's LOAD list) isn't the screen at the time you look: the core packs both screens into RGB565 when it
saves (`state_save_slot_with_screens` → `video_out_dump_screen_rgb565`, `frontend/video_out.c` `a565`), and the app
reads them back red on top (`porjni.c` stateShot). `a565` took red from the third byte, as upstream's did: through
0.31 that matched the 3D (0.13 had turned it around) and swapped the 2D, as the screen did then; with 0.32's
red-first screens it swapped everything. 0.33 takes red from the low byte. `POR_OLD_COLOURS=1` packs the old way.

| File | What |
|---|---|
| `check33.sh` | The forest and the name entry loaded, shot, saved to slots 5 and 6, shot again, each slot's picture read as the app reads it (driver `stshot`), as built and with `POR_OLD_COLOURS=1`. Under a minute. Run in place |

0.33: every picture equal to its screen (cut to 5-6-5 bits), both screens, 0 of 49,152 pixels different before and
after the save; 0.32's packer would have stored the screen with red and blue swapped (25,734 to 49,007 of 49,152
pixels different). The 0.13-0.31 way also matches its own screen, so states saved then show their 2D swapped as that
build's screen did. A state's picture is only made again when the slot is saved over: states saved before 0.33 keep
the picture they were saved with.

## 0.32: every 2D colour was swapped, and 0.13 had only half the story

The user on 0.31: "The ui colors are still swapped. e.g. health bar is blue instead of read. the gilded picture on
second screen when startng a new game menu should be golden not blue, and cbes are blue not red" (the Change Cube
is blue; 0.31 drew it orange-red).

0.13 checked only 3D pixels against their palettes and took the screen buffer to be blue-first. Checked against
palette RAM (the driver's `vdump`), the 2D layers and sprites came out with red and blue swapped too: the HP bar's
pixels matched its OBJ palette only swapped (its red drawn blue), and the name entry's red marble drawn blue. The
composed line is red in the low byte for 2D and for the native 3D alike (as display capture reads it); the swap
was on the way out, in `nds_screens_rgba` (`core/nds_api_video.c`, upstream's `from_bgra`) and our wide rows
(`gpu2d/line.c` `wide_rgba`). 0.13's swapped 3D copy in `gpu2d/compose.c` put the 3D right on top of that wrong
swap. 0.32 drops both: pixels leave the core as they are, and the 3D is composed as it is. The 3D pixels are byte
for byte what 0.13-0.31 showed; every 2D pixel changes (the HUD, menus, the map screen, the name entry, pickups).
`POR_OLD_COLOURS=1` (desktop build only, `wide.h`) draws the 0.13-0.31 way.

| File | What |
|---|---|
| `check32.sh` | The new game's name entry and forest, as built and with `POR_OLD_COLOURS=1`: the HP bar and the name entry against palette RAM (`palcheck.py`), Jonathan and the forest below the HUD against their ROM palettes, the wide middle against the game's screen. A few minutes. Run in place |
| `palcheck.py VDUMP IMG BOX LABEL` | A box's pixels against the play engine's palette RAM from `vdump`, as is and swapped |

0.31 / 0.32: HP bar 66 / 191 of 1024 explained as is (swapped 191 / 66); the name entry 9,547 / 27,565 of 49,152;
Jonathan 414 of 799 both; the forest below the HUD 1,271 of 2,550 both; the wide middle 0 pixels from the game's
screen. Pictures (game art): `..\..\..\Renders\colour-0.32`.

## 0.13: the 3D colours

Through 0.12 every 3D-drawn picture had red and blue swapped (the user saw it on the players: Jonathan's
red coat and blond hair blue, Charlotte's blue outfit red, the HUD portraits grey-blue; the rooms too, the
forest orange where the game's palettes are blue). The texture palettes in VRAM were right; the core's
native 3D rasterizer writes red in the low byte, as display capture reads it, but `gpu2d/compose.c`
composed that line into the screen's blue-first pixels as it was. 0.13 gives the display a red/blue-swapped
copy of each 3D line (capture keeps the rasterizer's own). Upstream SeedlessDS has hires 3D on by default
and rarely takes this path. (0.32: wrong in part. The screen isn't blue-first: the swap was on the way out of
the core, so every 2D colour stayed wrong; see above. `POR_3D_RGB_AS_IS` is gone; `POR_OLD_COLOURS` replaces it.)

| File | What |
|---|---|
| `tint7.sh` | Jonathan's palette as the 3D engine reads it from texture palette VRAM (`POR_TEXPAL=1`, a print in `raster/texture.c`) against the ROM's: identical but for the outline colour the game sets |
| `tint5.py IMG BOX` | The drawn pixels in a box (Jonathan) against his ROM palette as is and with red and blue swapped: 0.12 7 / 414 of 799, 0.13 414 / 7 |
| `tint8.py IMG BOX WORDS...` | The same for any palette (the forest's top strip: 0.12 87 / 864, 0.13 951 / 0) |
| `tint9.sh` | The forest shot after the fix and both checks; `POR_3D_RGB_AS_IS=1` (desktop build) shows the old swap |

Before/after pictures (game art, local only): `..\..\..\Renders\colour-0.13`. Run from WSL; they expect
`~/por-work` (see `CLAUDE.md`) and the reference sprite decoder in `~/por-work/sprites`.
