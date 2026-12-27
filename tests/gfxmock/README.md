# Graphics mock-ups (Dec 23)

What was proposed and found: `research/graphics-modes.md` in the project folder. Nothing here is in the app. In order, from WSL (a few minutes in all):

1. `mkcore.py`, `build.sh`: a separate copy of the core and driver in `~/por-work/gfx` with `scene PATH` (one frame's whole 3D input and texture
   memory). The release tree isn't touched.
2. `shoot.py [scene...]`: captures the rooms listed in it, 64 px a side, player on the floor.
3. `layers.py SCENE...`: the frame as separate layers, checked against the game's picture (it prints how far off it is).
4. `all.sh [modes]`: `fx.py` for six rooms side by side (`now,sharp,smooth,light,3d`; quote the list in PowerShell).
5. `film.sh`: three turns of the 3D camera and the page's pictures, into `Renders/graphics-mockups` (over 3 minutes).

Output is game art: `Renders` only.
