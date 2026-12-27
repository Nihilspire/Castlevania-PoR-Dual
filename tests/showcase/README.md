# The 0.7 showcase (Renders/showcase-0.7)

Work folder `~/por-work/show` (copy these there; the 1000% save's states are `~/por-work/save35480`).

1. `capture.sh`: the game screens from the desktop driver (`mkshots.py` writes the driver scripts: the
   save room, then the walk west that `explore2.py` found to the dining hall and the gallery; the game's
   pause menu and enemy guide; the title).
2. `pages.py`: the launcher, settings, pause and save-states pages (1920x1080, a stand-in Host with the
   captured screens as slot pictures) and the pull tab at both displays' sizes.
   `panels.sh`: the panel's pages at the lower display's panel size (1100x960) and the top display's
   (1651x1080), and a title retake.
3. `compose.py OUTDIR`: each shot laid out as the Duo shows it (top 1920x1080 above lower 1280x960).
4. `sheet.py out.png N...`: a small sheet of shots for checking.
