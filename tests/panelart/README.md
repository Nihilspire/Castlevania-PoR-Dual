# Finding the panel's art in the ROM (0.7)

How the pieces in `docs/panel-art.md` were found. Work folder: `~/por-work/theme` (copy these there).
Run Python that reads the ROM with `python3 -I`.

1. `fslist.py rom.nds > fs.txt`: the ROM's file list (the other scripts read `~/por-work/theme/fs.txt`).
2. `menus.txt`, `menus2.txt` (driver scripts, 1000% save): open the pause menu's pages and `vdump` each
   (play screen registers, palette, OAM, BG VRAM) with a screenshot.
3. `vdump.py dump.bin prefix`: each BG layer rendered; `mapdump.py dump.bin 1`: the BG1 tile map.
4. `match.py rom.nds dump.bin 1`: which ROM files hold the layer's tiles; where its palettes are.
   `where.py rom.nds OFFSET`: the overlay and RAM address of a ROM offset.
5. `sheet.py`: a sheet drawn with the dump's palettes; `swatch.py`: overlay 8's palettes;
   `fitpal.py`: the palette that best reproduces a screenshot (showed the 3D layer tints the menus).
6. `textpos.py dump.bin 3-19`: where the game's text layer writes (for the card's numbers).
7. `fonts.py`, `glyphs.py`: the 8 px font; `plate.py`: the title plate's blank columns.
8. `findref.py`, `ovdis.py`: references to `0x02111A6C` and the code that sets and reads owned skills;
   `owned2.py`: owned counts against mastered sub-weapons in two RAM dumps.
