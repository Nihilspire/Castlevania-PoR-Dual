# The one-display modes: DOMINUS and WIDE SINGLE SCREEN

**DOMINUS** (0.9 as SINGLE SCREEN, renamed in 0.10, resized in 0.11) puts everything on the main
display, as the Dominus Collection does: the game on the left at 4:3, the DS's other screen (the map) at the
top right, the Link panel at the bottom right, always open (L2 does nothing). `MainActivity.dominusRects`
lays it out; on the Duo's 1920 x 1080 top display that is the game 1152 x 864 (4.5x, 60% of the width),
the map 720 x 540 in the upper half of the column beside it, the panel 768 x 540 in the lower (0.61; the panel was
768 x 696 at the top, over the map at 2x, till then). With LINK PANEL off it is the collection's own layout
(`dominusThree`): the game 1280 x 960 (5x), the map and the game's status page (`tests/status`) 640 x 480 each, edge to
edge; the other modes have no such page, and the map stands alone there, halfway down. R2 swaps the game's and the map's places
(`SCREENS: DOMINUS, MAP LEFT` in SETTINGS).

**WIDE SINGLE SCREEN** (0.11): the game at 16:9 fills the main display; L2 or the pull tab slides
DOMINUS's column in from the right as a drawer, the panel over the map. R2 does nothing there.

In both the panel draws at 3x (`LinkBridge.minScale`; the user found 2x unreadable on the 1920 x 1080
display): the drawer a 256 x 360 page, DOMINUS 256 x 180, in the page's short layout (0.61: plain tab plates, a thin
frame, no text box but for a shop's warning, no back button, `LinkBridge.fixed`).

| File | What |
|---|---|
| `single1.sh [OUT]` | `tests/menutest.py` (SCREENS cycles all five, R2's swap shown and cleared, BORDERS in both WIDE modes, LINK PANEL leaves the pause menu only in DOMINUS), then `single2.sh` |
| `single2.sh [OUT]` | The panel at 768 x 540 and 3x from the 1000% save (`tests/linktest.py --minscale=3 [--fixed=1]`), then the whole display: DOMINUS with each tab and swapped, WIDE SINGLE SCREEN shut and open (game art, local only) |
| `dominusmock.py GAME.ppm MAP.ppm PANEL.png OUT.png [--swap] [--drawer=T] [--off] [--size=WxH]` (`--off`: the LINK panel off; in DOMINUS PANEL is then the status page's picture, or `none`) | The whole display as the app lays it out, from a driver shot of each DS screen (the wide shot for the drawer) and a panel screenshot (nearest-neighbour, as without SMOOTH PICTURE) |

Run from WSL; they expect `~/por-work` (see `CLAUDE.md`).
