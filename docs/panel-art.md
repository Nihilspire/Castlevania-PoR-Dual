# The panel in the game's own art (0.7)

The user's ask (2026-12-01): theme the slide-out menu "more like it's an in game menu and not just
tacked on", from a screenshot of the pause menu's CONFIG page ("ornate silver, maroon, and dark with
white text"); the game's enemy pages with their sprites; the MASTERY tab with each sub-weapon's
sprite, only the owned ones; a smaller, brown and gilded pull tab. Then: no separate enemy tab;
DROPS shows a card for each enemy in the area, with everything the game's enemy card shows and the
sprite, themed rather than copied, and the cards "rotate out" when the area changes.

Nothing from the game ships: every piece below is read from the player's ROM by `app/assets/link/por.js`
and drawn by `art.js`. The panel keeps only tile numbers and layouts.

## Where the pieces are

Found by dumping the play screen's VRAM in the pause menu's GUIDES pages (desktop driver `vdump`,
`native/drive.c`; the dump has the registers, palette, OAM and the 512 KiB BG VRAM window) and
matching the tiles against the ROM's files (`tests/panelart/`).

| Piece | ROM | Notes |
|---|---|---|
| The ENEMIES list's ornate frame, title plate, text box with the back button | `/bc/f_zuenesel.dat` | 8 KiB: one 128x128 sheet, 4 bits a pixel, 16 tiles a row. The layout is built from 16x16 blocks (the BG1 tile map in the dump) |
| The enemy page's card (header "NO.", sprite box, element boxes, drop bars 1 and 2, HP, EXP, SP, ENEMIES KILLED) | `/bc/f_zuenecont.dat` | Same format. The CONFIG page's is `/bc/f_gconfig.dat`, relics `f_relics.dat`, items `f_zuitem.dat`, skills `f_zusoul.dat` |
| Palettes | Overlay 8: `0x022D7168` frame (silver, dark purple fill at index 14), `0x022D7188` text box, `0x022D72B8` card | 16 colours each, found word for word in the ROM from the dumped palette RAM |
| Font | `/font/LD_font_u8.DAT` | 10-byte records: a big-endian id, 8 rows of 1 bit a pixel. The first 192 (id = place) are in the text's own byte order: ids 0x00-0x5E are ASCII from 0x20, 0x5F-0xBE the characters of the text table (`por.js` `SPECIAL`, DSVEdit's `NDS_SPECIAL_CHARACTERS`) in its order, 0xBF none of the text's. 0.46: through 0.45 `POR.font8` keyed them as Latin-1 (id + 0x20), so past ASCII a character drew with another's glyph or none (`tests/textenc`; Order of Ecclesia Dual 0.17 found it). A second block of 33 reuses ids 0-0x20 (other glyphs): ignore it. Spacing: lit columns + 1 |
| Enemy descriptions | Text `0x349 + enemy id` | "An animated corpse." for the Zombie |
| Enemy pictures | The bestiary's own: `/sc/f_rireNN.dat` (NN = id / 4), palettes `0x022C16F8 + NN*0x84` in overlay 7 | 64x64, 4 a file, one palette each; all 155 enemies, the 3D-only ones included (`research/por-sprites.md` 2) |
| Weaknesses, resistances | Enemy DNA `+0x18`, `+0x1C`, bits 0-10 | Strike, Whip, Slash, Fire, Ice, Lightning, Dark, Holy, Poison, Curse, Stone: the 11 element boxes on the game's card |

On the core's screen the pause menu's card showed blue-grey while its BG1 art is tan and brown. 0.7 put
that down to a translucent 3D layer over BG1; 0.13 found the real cause: the core showed every 3D
picture with red and blue swapped (`tests/colour`). The panel uses the art as BG1 holds it, which was
right all along.

## Layout (art.js)

- **Frame:** 9-sliced in tiles: the top-left curl (6 x 2 tiles), the left edge's curl (2 x 4), a 2-tile
  repeating edge on each side, the bottom-right curl (6 x 2), a 2 x 2 fill.
- **Title plate:** the scroll ends (tiles 0x46-0x49 / 0x56-0x59, mirrored on the right) round a middle
  made of the plate's blank pixel column (sheet x 0, y 96-111), the title in the game's font. Used for
  the four tabs; the page's own plate is lit, the others at 55%. The tabs use the plain plate (the middle
  alone) since 0.19, at the user's word: the scroll ends fit only the shorter titles at ORIGINAL's width, so
  the row was half ornate, half plain. A row of plates should take one look for all of them (`endButtons`
  decides it for the row; the Guide's tabs too).
- **Text box:** sheet tile rows 6-11; the right four columns hold the game's back button (back to the
  enemy list, or back to the game).
- **DROPS cards** (`app.js` `drawCard`): one per enemy placed in the area, 68 px tall, two columns
  where the panel is wide (the Duo's lower display) and one where it isn't (ORIGINAL mode puts the
  panel on the top display): the bestiary picture at 1:1 in a dark box (dimmed if never killed), a
  header strip in the game card's header colour with NO., name and KILLED, HP / EXP / SP, the two
  drops on bars in the game card's bar colour (numbered 1 and 2 as the game numbers them) with the
  chance at your LCK, then WEAK and RESISTS. Tap a card for its description in the text box. A new
  place turns the cards over (each scales to nothing and back as the next, 45 ms apart).
- The game's full card (32 x 10 tiles, rows 4-13 of the enemy page) and where its text goes were
  worked out for 0.7's first try (an ENEMIES tab, dropped at the user's word): number right to x 52,
  name at 64 (y 8), drops at 88 (y 32, 40), HP and EXP right to 150, SP to 236, kills to 230
  (`tests/panelart/textpos.py`).

## Dialogue portraits (0.18, the TALK tab)

- **Where:** the text's `{PORTRAIT p}` code (byte `E3 p`, right after `{NAME n}`) indexes a table at arm9 `0x020E03DC`,
  12 bytes an entry: the picture's wrapper in overlay 7 (`00 02 10 00`), a pointer to its name in arm9 ("fjona00"),
  its asset number. The loader (arm9 `0x0204ED4C`) makes the path from the format string at `0x020E0670`:
  `/sc/f_<name>.dat`.
- **Entries:** 0x00-0x09 Jonathan (`fjona00-09`), 0x0A-0x0F Charlotte (`fchlt00-05`), 0x10-0x15 Wind / Eric, 0x16-0x1A
  Vincent, 0x1B-0x23 Stella, 0x24-0x29 Loretta, 0x2A-0x2F Brauner, 0x30 Death, 0x31-0x32 Dracula, 0x33-0x36 Charlotte
  (`fchlt06-09`). The talks use Jonathan 0x00-0x04 and 0x07-0x09, Charlotte 0x0A-0x0E, 0x33 and 0x34.
- **Format:** each file is 16384 bytes, 128 x 128 at a byte a pixel, **row by row** (byte y * 128 + x; not 8 x 8
  tiles: a tiled read comes out scrambled), 0 transparent. One palette for all: overlay 7 `0x022C5860`, header
  `00 01 10 00` (16 rows), then 256 BGR555 colours (the loader passes it to `0x0200E91C` with 0x8A).
- **Drawn** (`por.js` `POR.portrait`, `art.js` `ART.portrait`, `app.js` `drawTalk`): the top 100 x 100 from (14, 2)
  (head and collar), in 40 page pixels, smoothed. Every face looks to the viewer's left, so the ones on the left
  (Charlotte's) are mirrored to look at the text; Jonathan's, on the right, are as the game has them.
- **The back button alone:** TALK has no text box, so `ART.backButton` draws the box's button by itself: its corner
  tiles (rows 9-11, columns 13-15) hold the box's fill and bits of its border too, so only the 19 x 18 pixels from
  (3, 5) are drawn.

## Sub-weapon pictures

The game's menus give every sub-weapon the same icon, so each is a frame of its in-game effect
sprite, picked by hand: `por.js` `SUBWEAPON_PIC` (skill -> skill GFX entry, frame, mastered frame,
crop), drawn from the sprite file and page named by the skill GFX list (`0x0221ED18`, overlay 0)
through the asset list (`0x020CDAFC`). Rocket Slash draws nothing of its own: Jonathan's dash frame.
Picks, the game's own frame rules and the format: `research/por-sprites.md` 4.6; the reference
renderer is `tests/sprites/render_subweapon.py`. Checked: all 23 pictures, normal and mastered,
pixel-identical to it (`tests/panelart/probe3.js` and `picsum.py`).

## Owned sub-weapons

`0x02111A6C`: a 4-bit count per skill (index 0-107, the skill table's order), 8 to a 32-bit word,
low nibble first (overlay 0 `0x02215B2C` sets, `0x02215B88` reads; arm9 `0x02048810` gives a skill:
a sub-weapon not yet owned gets 1, an owned one gives SP instead). Non-zero = owned. Checked: all 23
masterable sub-weapons read as owned in the 1000% save, none in a new game.
