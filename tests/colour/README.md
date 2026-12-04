# 3D colours (0.13)

Through 0.12 every 3D-drawn picture had red and blue swapped (the user saw it on the players: Jonathan's
red coat and blond hair blue, Charlotte's blue outfit red, the HUD portraits grey-blue; the rooms too, the
forest orange where the game's palettes are blue). The texture palettes in VRAM were right; the core's
native 3D rasterizer writes red in the low byte, as display capture reads it, but `gpu2d/compose.c`
composed that line into the screen's blue-first pixels as it was. 0.13 gives the display a red/blue-swapped
copy of each 3D line (capture keeps the rasterizer's own). Upstream SeedlessDS has hires 3D on by default
and rarely takes this path.

| File | What |
|---|---|
| `tint7.sh` | Jonathan's palette as the 3D engine reads it from texture palette VRAM (`POR_TEXPAL=1`, a print in `raster/texture.c`) against the ROM's: identical but for the outline colour the game sets |
| `tint5.py IMG BOX` | The drawn pixels in a box (Jonathan) against his ROM palette as is and with red and blue swapped: 0.12 7 / 414 of 799, 0.13 414 / 7 |
| `tint8.py IMG BOX WORDS...` | The same for any palette (the forest's top strip: 0.12 87 / 864, 0.13 951 / 0) |
| `tint9.sh` | The forest shot after the fix and both checks; `POR_3D_RGB_AS_IS=1` (desktop build) shows the old swap |

Before/after pictures (game art, local only): `..\..\..\Renders\colour-0.13`. Run from WSL; they expect
`~/por-work` (see `CLAUDE.md`) and the reference sprite decoder in `~/por-work/sprites`.
