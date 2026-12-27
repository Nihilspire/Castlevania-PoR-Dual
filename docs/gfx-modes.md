# The graphics modes and SCREEN LOOK (0.66)

First a test branch (builds 1-4, Dec 22-23), in the main app since 0.66 without its 3D view. The screen filters and the HD-2D
graphics are switches in SETTINGS there.

**3D VIEW (TILT, LOW) is benched.** No row; the saved `gfxView` is never read; `PGL_VIEW3` 0 in `por_gl.c` ignores the view, leaves its
shaders out and keeps the slot pictures at 512 x 192. Its code stays (`walls`, `turned`, `por_cap_set_margin`). What the core draws
past the picture for it (`por_cap_rows`, the margin in `cheats/engine.c`) is only in the test tree, `por-dual-test`. What's said of it
below is for when it comes back.

**In SETTINGS for everyone since 0.69**.
0.67 and 0.68 hid them behind a code on the launcher; the code and its pref `devUnlock` are gone.

**SMOOTH ART is gone since 0.69**: its row, pref (`gfxSmooth`, never read now), xBR shaders and a texture a slot. Where it's named below, that's 0.66-0.68.
Without it 320 pictures (80 rooms; no mode, SHARP 3D, HD-2D LIGHT, both) are the same as before, to the bit. The old code: `~/por-work/before69b`.

SETTINGS > PICTURE > GRAPHICS, each on its own or together, off at first:

| Row | Pref | What |
|---|---|---|
| SHARP 3D | `gfxSharp` | The game's 3D scenery (houses, walls, skies in perspective) drawn at the screen's resolution, not the DS's |
| HD-2D LIGHT | `gfxLight` | Light by place: lamps, candles and effects light the room, relief on walls and people, fog, dust, glow, light shafts |

With both and SCREEN LOOK off nothing of this runs: no capture, no thread, the same pictures as 0.65.

## SCREEN LOOK

SETTINGS > PICTURE > SCREEN LOOK, the pref `screen`: `off`, `lcd` (LCD GRID), `crt` (CRT CURVED), `crtflat` (CRT FLAT). The same row,
values and picture as our other Dual and Link apps (the playbook's Screen look). On everything at once: both DS screens, the LINK
panel, the launcher and the pause menu, live as the row is pressed.

- **One shader**, `BODY` in `app/assets/link/screen.js`. `tools/mkglsl.py` copies it into `native/gfx/look_glsl.h` for the DS screens.
- **DS screens:** `native/gfx/look.c`, on `Gfx.java`'s thread, a surface for each screen at its own size on the display (not 1080 rows:
  the pattern belongs to the display's pixels, and `ScreenView` draws it one to one). With no graphics mode on it takes the finished
  DS pixels and the core hands over nothing; with one on it goes over that picture. A hidden screen and a frame like the last one
  aren't drawn.
- **LINK panel:** `PorScreen` on a WebGL canvas over the page's, a page pixel to a cell. The game's own status page (DOMINUS) gets the
  look at its 256 x 192.
- **Menus** are HTML, which a shader can't take: the same shader draws its pattern on plain grey and the page is multiplied by it. Under
  CRT CURVED the lines, the shade and the corners are curved there; the words and the taps stay straight.
- **CRT CURVED bends the picture up to 4%**, so touches go through the same bend (`Look.fromX`, `PorScreen.from`: the signature too) and
  the Sisters' cursor is drawn where its place is seen (`Look.seen`). Boss bars, the pin, cards and messages stay plain and sharp.
- The CRT looks sample the picture once per DS row, so SHARP 3D's finer edges mostly don't show under them; under LCD GRID they do.
- The pattern fades out under 3 screen pixels to a DS pixel and is gone at 1.5. LCD: near 3 the dark line is the cell's first column
  and row; as our other apps have it, no screen pixel lies on it there (the panel on the Duo is at 3).

## How it works

1. **The core draws every frame as before.** With `por_cap_set(1)` it also hands over what the frame was made of
   (`native/porcap.h`; core `src/gpu/gpu3d/porcap.c`, hooks in `wide3d.c`, `raster/workers.c`, `gpu2d/wide.c`,
   `gpu2d/line.c`): the 3D polygons after WIDE's moves, texture and palette memory, the 2D over the 3D with its own
   coverage, and the finished picture.
2. **`native/gfx/por_gl.c`** (OpenGL ES 3.0, shaders in `shaders.glsl`, `tools/mkglsl.py` makes `glsl.h`) sorts the
   polygons into slots: sky, room layers (flat, polygon IDs 14-17), things between them, 3D scenery, the HUD. Each is
   drawn at the DS's size, then all are put together at the screen's size, straight on or as sheets under a camera.
3. **`Gfx.java`** has the thread and the context. It draws into an `ImageReader`'s surface (1080 rows at most), and
   each picture goes to `ScreenView` as a hardware bitmap, in the place of the core's own. Boss bars, the pin, the
   OSD and touches are as ever. `native/gfxjni.c` is the JNI.
4. **Pages, films and menus** (game state not 2) are the core's own picture.
5. **If it can't run** (Android 9 or older, no OpenGL ES 3, a shader refused) the game is drawn as ever, the OSD says
   GRAPHICS CAN'T RUN HERE and the rows are grey (SCREEN LOOK stays when only the modes' shaders are refused). The reason is in `adb logcat -s PorDual`.

## Things learned

- Corners of flat polygons sit on whole DS pixels (`floor(x + .04)`); without it layers show seams.
- Polygon attribute bit 14 draws only where the depth is equal (candle and lamp effects): `GL_EQUAL`.
- A strip's triangles alternate their winding, across batches too.
- Textures must be copied when the picture is drawn, not at the swap: the player's next pose is uploaded between them.
- A texture bank can be away for an upload: read it where it was mapped last.
- Where the sheets of the 3D view part, the room itself shows behind them, straight on and dark, so there's no hole.
- **Past the picture's edges (test build 2).** LOW looks 26 to 66 DS pixels
  past the left edge, TILT 8 past both. Build 1 filled that with the room mirrored at the edge, and cut scenery and enemies off 48 out.
  Now the game draws on there (`por_cap_set_margin`: LOW 64, TILT 16 on the left, 16 on the right, 0 with the 3D view off; core
  `engine.c`, on top of WIDE's own reach) and a layer is mirrored only where it really ends (`por_wide3d_layers` -> `lay_lo` / `lay_hi`).
  2D sprites (pickups) still stop at the picture's edge.
- **Frames not drawn from layers (test build 3).** The opening movie is one: no line asks for a frame (`por_cap_frame`), so builds 1 and 2
  kept the last page on screen, faded to black, for the whole movie. `por_cap_flip` now takes one itself and hands over the finished picture.
- **Past the top and bottom (test build 4).** LOW sees up to 42 rows over the
  picture and TILT up to 30 under it. Builds 1-3 filled those with the room mirrored, which goes the wrong way as the view moves up or
  down. Now the game draws rows there too (`por_cap_rows`: LOW 48 up and 16 down, TILT 16 and 32; four more words of DrawTiles in
  `engine.c`, the doors' upper bound), slot pictures are 512 x 272 with row 0 at `V0` 48, and a layer is mirrored only past its real top
  and bottom (`lay_top` / `lay_bot`). `uRows` keeps blurs and outlines inside the rows that were drawn.
- **Dust and fog go with the picture's own camera (test build 4).** `camx` / `camy` come from the room layer and WIDE's shift
  (`cap_layers`), not from the game's camera, which goes on after the wide view has stopped at a room's end.
- **Scenery in perspective turns about its own point**, so by depth alone it came through the room's layers (1:0:2, a brick house over the
  hall). The slots are in order already: depth is cleared after each one (test build 4).
- A room can be one object with pieces on both sides of its layer's depth (0:10:0): in the 3D view opaque polygons of ID 0 near a layer
  go in front of it, whole. A room whose only layer is trim in front (1:2:0) has its object as the plane of play.
- Each area's light counts on lamps; with few in sight it is raised toward an even .80. Area 8's forest is sector 1, its other sectors
  are indoors. The rainy forest's fog is dark: a bright one shows the black tiles in its near layers.

## The light put right (after 0.68, 2026-12-24; in the source, not built)

The lamps, the fog, the colour effects cast, and a wall that flashed as Jonathan landed. Every cause in the two passes
below, measured again on the same 1760 frames (775 rooms). Pictures: `Renders/hd2d-light-fix-0.69`.

| Rooms over a limit | Light alone: 0.68, now | Light + LCD GRID: 0.68, now |
|---|---|---|
| a part up by over 60 of 255 | 188, 0 | 212, 1 |
| a part up by over 85 | 31, 0 | 38, 0 |
| darkest parts up by over 12 | 99, 2 | 110, 0 |
| a part down by over 60 | 61, 0 | 37, 0 |
| near-white area up by over 2% | 27, 0 | 37, 0 |
| any of them | 275, 2 | 295, 1 |

- **Lamps** (`capped` in `shaders.glsl`): their sum has a ceiling; half on people, less on what is bright already. The Tower's clocks have a mood of
  their own (`M_CLOCK`) with hardly any light.
- **Fog** (`fogged`): what is black stays nearly black; less in a dark room, and in areas 1 and 2 where neither sky nor street is in sight. Moods for
  the Forgotten City outdoors (`M_REDMOON`) and Forest of Doom's golden sky (`M_GOLDEN`).
- **Light from effects** (`glow_add`, `glow_ease`): the colour comes from the effect's own texels, up to three lights, each eased. Bright texels
  count most, so smoke gives next to none. **The flash on landing was the dive kick's dust**, taken for a fire: a block of wall went up by 70 for
  over half a second in 0.68, 8 at most now (the drifting dust specks). A whip hit did the same.
- **Lamps in motion** (`lamp_piece`, `lamps_settle`; no still picture shows it): a lamp's sprite is one piece on some frames and several on others, and the light
  followed the first piece, so it hopped up to 16 px several times a second; it also went out at once when the game stopped drawing a lamp just past the
  picture's top or foot. Now a lamp's whole box is remembered in the room, and its light comes and goes over a few frames.
  `tests/gfx/steady.py` (57 rooms, about 1.5 min): 21 steady before, 57 now. Each lamp flickers by its own place, not its number in the list.
- **The rest:** moon and lit windows far off keep their own colour; sunbeams and dust only show over something; white stone keeps its brightness; the
  picture's edges darken half as much; tints are weaker.

- **Too white** (30 rooms with LCD GRID, 5 without; 3 and 0 now). Not the grid: the light took the
  colour out of what is bright, and the grid's own squeeze did the rest. What went over 0.8 was eased down **a channel at a time**, so pale blue
  (204, 252, 252) lost its blue and came out grey; the last pass clipped the same way. Now a colour is eased down whole. The room's tint and the
  glow keep off bright stone and the moon, and the sky gets half the fog.

- **The last 25 rooms:** lamps a little lower, pale stone never lit past its own brightness, the glow kept off pale walls
  and off black. Left: 0:3:0 with LCD GRID (60.2, the limit is 60), and the blacks of 1:1:10 and 8:2:16 with the light alone (just over 12;
  11.6-11.9 with the grid). LCD GRID pales the moon by itself, with no light on.

**Checked in play before 0.69** (scripts in `tests/gfx/light`):

- **24 boss fights**, 40 s each, every second frame measured: no light flashes or pops. Twenty bosses fell; Dullahan, Keremet, Medusa and Dracula didn't,
  so their deaths weren't seen. Near-white frames are the dual crush's own white-out.
  Darker spots were pieces missing, see "Things in perspective".
- **82 sub-weapons, spells and dual crushes**, in one room: no flash.
- **Room changes:** 7 doors, 9 paintings, the save statue, 4 states loaded from another room; each frame against the same frame with its light settled. No lamp
  carries over. A new room's evening-out used to ease in over a second (2-3 levels dark); it now starts settled (`inroom` in `por_gl.c`), and effect lights are cleared.
- **48 rooms each** on the Europe ROM, at 3:2 and 4:3, as Richter, the Sisters and Old Axe Armor: the right mood in every room, light within 0.3% of the USA game
  at 16:9 on average (three rooms of the Sisters' 9-14% off). CRT and CRT FLAT add nothing but a little white in 0:1:1.
- **Things in perspective** (a fault of the renderer in every GRAPHICS mode, since 0.66): what isn't flat was always drawn behind the room's things, as scenery is, so
  the Bible's pages hid behind its cover and the ring round a character swap lost parts on a dimmed screen. Pieces near the plane of play (w under 3.125, `near3`)
  now go among the things in the game's order. 3592 frames with the modes off: 35 nearer the game, none further.
- **Not fixed:** a faint circle one pixel wide during the cross dual crush isn't drawn with a mode on.

Not judged: a device, and its speed: the PC takes about 8% longer than 0.68 for a 1080-line picture (three runs, 0 to 17%).
`tests/look/look.sh` marks LCD GRID `LOOK` on very bright frames (its lines 0.81-0.83, the test wants under 0.80): 0.68's code does the same.

## Every room with the effects on (0.67, 2026-12-23)

What comes out too bright, and which effect sits in the wrong place. 775 rooms (USA, WIDE, all three
modes on), up to 4 spots each, 1760 still frames, all measured; one spot a room looked at, the most changed. Pictures and numbers:
`Renders/hd2d-room-pass-0.67`. Stills only: flicker and movement weren't judged. **Fixed since: the section above.** Typical light is 0.94 of
the game's own (middle 90% of spots: 0.78 to 1.26). 242 rooms are over one of the two limits below. Causes 1, 2 and 4 were
confirmed by switching each part off in a copy of the renderer and measuring 29 of the worst spots again.

1. **Lamps too strong, worst where they stand together** (part of the picture up by over 60 of 255: 214 rooms; over 85: 64). Every opaque polygon of
   ID 13 is a lamp, and that is all breakable light holders: the Tower's grandfather clocks too. Each adds 1.75 x its colour with nothing
   holding the sum. 0:7:10 (four clocks) rises 133, 14 without lamps; 0:7:8 113 / 11; 1:2:24 131 / 18; 6:1:8 106 / 7. Players and enemies
   beside one go nearly white (1:2:24, 6:0:17). To do: a ceiling on the sum, less on sprites, less for clocks.
2. **Fog greys what should be black** (darkest parts up by over 12: 94 rooms). M_HAZE and M_STREET are street fogs but cover areas 1 and 2 whole, shops and
   stations too: 1:0:24 1.71 -> 0.94 without fog, 1:0:11 1.57 -> 1.10, 1:1:1 1.23 -> 0.97. The Forgotten City's night sky turns
   from deep blue to brown (4:0:3 1.50 -> 0.87, 4:0:22): M_DESERT is area 3's sunset. Also 1:2:11 (the dark doors), 7:0 (black trees go blue-grey),
   4:0:9. To do: indoor moods for areas 1 and 2, a night one for 4:0.
3. **Colours pushed to one tint** (by eye). Areas 5 and 6 go purple: olive tents, and 6's teal moonlit sky turns blue-violet. Green windows turn orange in 0:3 and 0:5.
   0:10's white marble turns pink and 0:7's stone violet.
4. **Sunbeams in pitch-dark rooms**: 7:0:7, 7:2:10, 7:2:18 (`shaft` goes by the area). 7:0:7 1.45 -> 0.84 without.
5. **Too dark in places**: a bright part down by over 60 in 64 rooms, mostly white stone and windows: 0:1 (9 rooms), 0:7 (8), 0:10 (12).
6. **Dust over nothing**: the empty black rooms (0:2:18, 0:2:22, 0:4:0-2, 0:4:14, 0:7:20, 0:8:5, 0:8:9) show specks on black.
7. **The room's lamps still glow behind a talk scene** (0:9:1-3, 0:10:0-1): the backdrop's middle flares orange beside the portrait.

Over no limit at all: 9:0 (64 rooms). Good by eye apart from their lamps: 0:6 (5 of 14 rooms over the lamp limit), 0:2 (7 of 30), area 8 (11 of
53), the outdoor sunset desert in 3:0 (indoors there, lamps and haze go over in many rooms).

### Again without SMOOTH ART, under LCD GRID (0.68, 2026-12-24)

What the light or the grid washes out, and where either is too strong. The same 1760 frames (775 rooms) with SHARP 3D and
HD-2D LIGHT, drawn at the Duo's 1920 x 1078 and averaged in light
over whole DS pixels; every spot measured, every room's most changed spot looked at. Pictures and numbers: `Renders/hd2d-room-pass-0.68-lcd`; scripts and
work: `~/por-work/pass-lcd`. Stills on the PC only: no flicker, movement or real screen. **Fixed since: the section above.** The causes marked (proved) were
switched off one at a time in a copy of the renderer (524 spots). Limits as in the first pass; the averaging differs, so compare the columns here with each
other, not with the first pass's counts.

| Rooms over a limit | Light alone | Light + LCD GRID | What it means |
|---|---|---|---|
| a part up by over 60 of 255 | 188 | 212 | lamps too strong |
| a part up by over 85 | 31 | 38 | the worst of them |
| darkest parts up by over 12 | 99 | 110 | washed out |
| a part down by over 60 | 61 | 37 | too dark |
| near-white area up by over 2% | 27 | 37 | glare |
| any of the four | 275 | 295 | |

**LCD GRID itself is sound.** On the plain game it washes nothing out: x1.05 on every grey up to 180, then less (210 -> 215, 255 -> 241). So it lifts the light a
little (typical light 0.95 of the game's, 0.91 without), which helps the too-dark rooms and pushes lamps and fog a little further over. From 195 up it squeezes
what is bright (a third of the colour channels are at full by 225), so a spot a lamp has already burnt out loses its last detail: in 0:7:10 Charlotte nearly
vanishes against the clocks. The grid is even at 5.6 pixels to a DS pixel, and SHARP 3D's finer edges still show through it.
**SMOOTH ART makes no difference to the light:** 189 rooms over 60 with it, 188 without; light within 1% in the middle 90% of spots.

1. **Lamps too strong** (proved: 185 of the 212 rooms are under the limit without them). Tower of Death's clocks 0:7:10 +122 (12 without lamps), 0:7:8 +106 (5);
   City of Haze 1:2:24 +120 (22), 1:2:19 +101 (37); 13th Street 2:2:16 +112 (44), 2:1:12 +109 (35), 2:2:14 +101 (10); also 4:0:16, 6:1:8, 6:0:41. People beside
   one go pink-white.
2. **Fog greys the blacks** (proved: without it none of the 110 rooms is over). City of Haze indoors, shops and stations: 1:1:1 +34, 1:0:10 +34, 1:0:9 +34, 1:1:5 +33
   (36 of the 65 rooms there); 13th Street 20 of 52 (2:0:5, 2:1:12); Sandy Grave indoors 15 of 59 (3:0:11, 3:0:13, 3:0:21); Forgotten City 9; Forest of Doom 7:0:5 +33, 7:0:9 +32.
   Forgotten City's night sky still goes brown: 4:0:3 1.51 -> 0.87 without fog, 4:0:22 1.50 -> 0.85, 4:0:25-27 the same.
3. **New: light from effects is always orange** (proved). `por_gl.c` gives every effect the colour 1, .6, .24 whatever it is, so the blue save statues, a blue
   whirlwind (0:10:13), green swords (0:10:9, 9:0:37) and green gas (6:0:19) all throw firelight: about +60 red, +43 green, +15 blue on a statue's wall. 203 rooms have an effect
   in one of their spots; in 170 it adds over 20. There is also one light for all effects together, at the middle of them: in 0:11:3 it lights a pillar between two swords. To do: take the colour
   from the effect's own pixels, one light an effect, weaker.
4. **New: Burnt Paradise's pale blue moon and sky turn white** (proved: "what is nearly white far off shines by itself" in `face_fs`). 12 of 22 rooms of 6:1 and 9 of 51 of
   6:0, up to a fifth of the picture (6:1:3, 6:1:11, 6:1:14). To do: a smaller push there, and its own colour kept (the 1.15, 1.10, 1.0 is warm).
5. **Sunbeams in the dark** (proved): 7:0:7 1.75 -> 1.02, 7:2:18 1.78 -> 0.92, 7:2:10 1.35 -> 0.72, 7:2:7 1.16 -> 0.76. New: also in the Entrance's caves, 0:0:3-6 (0:0:4 1.28 -> 1.16; the fog is the larger
   part there, 0.97 without).
6. **Too dark** (proved: the darkened picture edges and the base light together; without the edges 1 of 37 rooms is over, with an even base light none): 0:10 (8 rooms), 0:7 (7), 0:1 (5), Sandy
   Grave's and Forgotten City's pyramids 3:1 and 4:1 (9), 7:2:11.
7. **Tints** (by eye, with the measured colour balance): 5 and 6 purple, 0:7 and 0:8 violet, 0:3 and 0:5 orange windows, 0:10 pink marble, as in the first pass; Forest of Doom's golden sky 7:0 goes greenish and
   its black trees blue.
8. **Dust on black** (0:2:18, 0:2:22, 0:4:0-2, 0:4:14, 0:7:20, 0:8:5, 0:8:9) and **lamps behind a talk scene** (0:9:1-3, 0:10:0-1, +90 to +93): as before (by eye).

Best by eye: Nest of Evil 9:0 (64 rooms, only 9:0:37 touches a limit; a little dim), Dark Academy's classrooms 8:0 and 8:2 away from lamps, Buried Chamber 0:2, Great Stairway 0:6,
Sandy Grave's sunset outdoors, the pyramid corridors.

**REWIND with a mode on (fixed in 0.68; found by the Ecclesia session).** A step back restored the machine and WIDE's banks but not `porcap.c`'s
frames, so the picture stood still until it was let go. `por_cap_history` (called from `ooe_wide_history`) keeps the two banks' frames and the
one being filled with each state, and what a strip or texture carries between batches; `por_cap_forget` drops them at a slot load or reset. States from
before a mode went on have none: the core's own picture is shown there. The cost: about twice the bytes a step with a mode on, so 64 MB covers about half
the time. SCREEN LOOK alone takes no copies. Test: `tests/gfx/rewind.py` (0.67's core: 14 of 75 held frames right; 0.68: 75).

## Checking it

`tests/gfx/README.md`; SCREEN LOOK: `tests/look`. Never judged on the PC: speed (the PC draws these on its processor) and a phone's own shader
compiler.
