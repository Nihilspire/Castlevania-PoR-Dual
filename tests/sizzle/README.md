# tests/sizzle: the showcase ("shizzle") reel

The house reel format (`Dual Playbook\11-showcase-reel.md`): the game on a Retroid Pocket Duo's top screen,
the lower screen as the Dual draws it.

- **2026-12-03 titled reel (0.19), the current `clips.py`:** every feature in 13 clips of 10-12 s (`n`), each
  file named for what it shows, the titles in the band (`TITLES`). 11 is in Astarte's fight
  (`ASTARTE`: Sandy Grave 3:0:12, her beaten bit cleared by `setup` before the warp), where TALK plays the
  fight's own talk. 02 and 07 were there too in the first titled cut, three clips of one
  room, so now 02 is Forest of Doom 7:0:9 and 07 the Buried Chamber 0:2:16 (its DROPS list
  scrolled to the three enemies on screen). 12 turns back before Dark Academy's right end (below). New since the 12-02 reel: the launcher and SETTINGS (`launch`), the pause
  menu's save states (`pause`, `slots`), the TALK tab (`seed`), THE END card from the real ending (`src`,
  `load`, `pre`, `pokes`), and TALK in the panel's tour.
- **2026-12-03 more GIFs (0.20), `MORE` in `clips.py`:** a second round of the same features.
  The same 13 features again in other places, mostly with the other character, filmed with 0.20's driver; GIFs
  only (`reel.py gif`), with the same `TITLES`. `SIZZLE_SET=more` in the environment makes `MORE` the `CLIPS`
  every script reads (and `VERSION` 0.20); its frames go to their own work folder (`WORK=~/por-work/reel-more`
  for `film.sh`, `--work ~/por-work/reel-more` for `reel.py`). New keys there: `saveto` (01: the launcher's LOAD
  of a state saved in the clip's room), `prestate` + `pause_load` (12: the pause menu's LOAD of a state saved in
  another room before the take), slot pictures by name (`('01', 'slot3')`, the shot `game.py` took as it saved).
- **2026-12-04 0.31 GIFs, `NEW` in `clips.py`:** the features new since the set before, five of the
  eight drafted: 14 REWIND, 17 CONTROLLER BUTTONS (FAST FORWARD given R3, then
  used), 18 TAB SIZE, 19 the Europe ROM, 20 RetroAchievements' cards and the ACHIEVEMENTS page. GIFs only, the drafted
  titles (`NEW_TITLES`). `SIZZLE_SET=new` (`VERSION` 0.31), work folder `~/por-work/reel-new`. New keys (the comment
  above `NEW`): `rewind` (the driver's `rwhold`), `ff` (four game frames a film frame), `osd` and `cards` (drawn by
  `compose.py` as `ScreenView` draws them, in Roboto pulled from the Duo to `WORK/fonts`), `capture` (the key pressed
  while CONTROLLER BUTTONS waits), `tabsize` (the panel page's `Native.tabSize` and `relayout()` at that frame), `rom`
  'eu' (the Europe ROM and its root `~/por-work/eu/root`), `ra` (RA's real set 9407 from its public page,
  `WORK/ra/set9407.json` and `WORK/ra/badges`, with the made-up unlocks `RA_UNLOCKED`), `caption` as a fixed text.
- **2026-12-06 0.34 GIFs, `V34` in `clips.py`:** what 0.33 and 0.34 brought, a clip for each:
  21 save state pictures in the screen's colours (0.33), 22 HIGHLIGHT
  LAST KILL and 23 HELD DROPS IN GREEN (0.34). GIFs only, drafted titles (`V34_TITLES`). `SIZZLE_SET=v34` (`VERSION`
  0.34), work folder `~/por-work/reel-34`. New keys (the comment above `V34`): `follow` and `mark` (the panel's
  `Native.followKills()` / `markHeld()`), `items` (the clip's own made-up held counts over `ITEMS`, merged by
  `game.py`), a slot picture `(clip, frame, 'rb')` (as 0.32 stored it, red and blue swapped). With `VERSION` 0.33 or
  later `menu.py` shows every slot picture at RGB565, as `Native.stateShot` gives it. 23's take was found by a
  search: a drop is the game's random draw, so the same moves after a pre-wait of 0-15 game frames (`pre`
  `run W`) were run with the two items' nibbles and the kill counts peeked; wait 7 picks up both (`CITY_WAIT`).
- **2026-12-10 0.39 GIFs, `V39` in `clips.py`:** BOSS HELP, from its row in the menu to the fight: the HP bar
  alone, the plate that hides the hint, the hint open, and a box at the upper left that says which of the
  setting's values is on. 24 is
  the Werewolf (13th Street), 25 Dullahan (City of Haze), 20 s each, the same storyboard (the comment above `V39`).
  `SIZZLE_SET=v39` (`VERSION` 0.41, the newest build; its boss parts are 0.39's), work folder `~/por-work/reel-39`.
  New keys:
  - `pause` as a list of `(f0, f1)` (two pause menus; `clips.pauses`, and `gframe` / `gcount` / `film_of` /
    `menu_shown` over all of them, the same as before for one);
  - `bosshelp` `[(f, n)]` (SETTINGS > BOSS HELP from film frame f; `menu.py` checks its presses set the same);
  - `boss` (the bars and the panel's reading, `bossfilm.py`);
  - `caption` 'bosshelp' (the box naming BOSS HELP's value, over the menu too);
  - page event `('hit', f, name)` (a tap on `__test.hits()`'s named area: 'hint').

  The bosses' beaten bits are cleared in `setup` before the warp. Dullahan's opening scene (about 9 s) runs in `pre`
  before filming: the X switch is ignored during it. One whip at 135 sometimes hits him twice, so his presses were
  tried until he lives to the end (600 HP; `press` 160, 230, 500). The app reads the fight while the pause menu is up
  (`frameLoop` runs `bossFrame` while `running`, which `openMenu` leaves set), so `bossfilm.py` reads the paused
  game's RAM under the menus.
- **2026-12-10 all-features reel (0.42), `ALL` in `clips.py`:** the whole app in one
  reel. Every feature in 22
  clips taken from the sets above, renumbered in the order a player meets them, refilmed with 0.42's driver, menu and
  panel (the reels before 0.32 have the old 2D colours). Each clip a GIF and a still PNG (`reel.py gifstill`), the
  reel one MP4 and `00 Overview.png` (`reel.py reel`; `clips.OVERVIEW`). `SIZZLE_SET=all` (`VERSION` 0.42), work
  folder `~/por-work/reel-42`. What 0.42 changes in the old takes (the comment above `ALL`):
  - the launcher's SAVE FILE row (0.37) and SETTINGS > LINK PANEL (0.38): the menu paths of 01, 14 and 20 redone (**0.58 moves them
    again:** six rows on the launcher, SETTINGS in pages; a set filmed with 0.58 or later needs its presses changed);
  - TALK is MORE's Nation of Fools take: in Astarte's fight the panel is the boss page since 0.39 (no tabs);
  - HIGHLIGHT LAST KILL and HELD DROPS IN GREEN on (the app's defaults), HIGHLIGHT LAST KILL off in 07 and 14, where a
    finger scrolls DROPS while enemies die;
  - R2 in WIDE: the game on the lower display at 4:3 filling it (0.36, `compose.py`);
  - the boss reader in Dullahan's fight (15) and THE END (22).

  New: 19 SAVE FILE (menu only), with the key `says` (the app's `sayMenu` answers, the stand-in's info updated first;
  Android's file picker isn't filmed). `menu.py` gives 0.36's `wideShape` and 0.37's `saveFile` / `continueOld` and the
  three SAVE FILE calls for `VERSION` 0.36 / 0.37 on.
- **2026-12-11 one-screen GIF (0.43), `ONE` in `clips.py`:** 0.40's one-screen devices
  and 0.36's WIDE fitted to the screen's shape. One clip, 26, 16 s: the app on one 960 x 640 display (the Konkr's) as
  `MainActivity` lays it out there: the launcher (ONE SCREEN, SCREENS: WIDE SINGLE SCREEN 3:2), the game at WIDE 16
  (3:2) filling the screen, the drawer 512 px at page scale 2 with the tab on its edge, R2's map in the game's place.
  `SIZZLE_SET=one` (`VERSION` 0.43), work folder `~/por-work/reel-one`, `reel.py gif` only. New: the clip keys
  `device='konkr'` (one display, `clips.ONE_SCREEN`) and `wide` (the driver's width, 43 when not given), the layout
  modes `konkr` / `konkrswap`, the panel view `konkr` (512 x 640, minScale 2), the page event `('cardn', f, i)` (the
  i-th DROPS card on show, from `__test.hits()`), `compose.py` writing only `g%04d.png` at 960 x 640 and `meta.json`'s
  `one`, and `duo_reel.py`'s one-screen frame (config `one`: the screen doubled, the band under it). Filmed on the PC,
  not on the Konkr. Check sheet `..\Renders\sizzle-0.43-one`.
- **2026-12-19 0.59 GIFs, `V59` in `clips.py`:** 0.56's and 0.57's
  features: 27 Richter's RUN page with a boss split
  coming in, then ENEMIES and MAP; 28 the Sisters by right stick and R; 29 the signing field on the whole screen, in
  DOMINUS (the most growth, 4.2 times). GIFs only, 10 s each, their titles in `V59_TITLES`. `SIZZLE_SET=v59`
  (`VERSION` 0.59), work folder `~/por-work/reel-59`. The states are `tests/altmode`'s (`~/por-work/alt/root`, slots 3
  Richter and 2 the Sisters) and THE END's. New keys (the comment above `V59`):
  - `kept` (what `RunWatch` had kept: the best run and this one so far, by `kept_runs`; a best is found by mode and
    difficulty, `1h`, so it must match the state's), read by `runfilm.py`;
  - `maps` (each map's share, over a state with every map full);
  - `aim`, `rkey`, `leads` (28: where the ring should go, when R is held, who leads from when), turned into stick and
    touches by `sister.py` with the app's `SisterCursor`; `compose.py` draws the ring as `ScreenView.drawCursor` and
    the reel's own plate with the stick and R;
  - `full` and the page event `('field', f)` (29: `Native.panelFull` resizes the page to the display from the next
    frame), `dpr` (the Duo's 2.31 for that page, or the pad's pen and plates are drawn small);
  - `keep` (colours the GIF's palette must hold, below).
- **2026-12-22 0.64 patch notes, `V64` in `clips.py`:** what 0.64 has that v0.62, the release before it on GitHub, hadn't, under
  eight titles. One looping GIF of 30-37 (41.8 s, 800 x 912, under 10 MB) in the look of Secret of Mana
  Dual's `reel53.py`, put together by **`reel64.py`** instead of `reel.py`. `SIZZLE_SET=v64` (`VERSION` 0.64), work folder
  `~/por-work/reel-64` (`font`, `fonts` and `tabs` copied from `reel-59`). New keys (the comment above `V64`):
  - `plan` (TRACK as the app counts it: `panel.py` runs the app's own `TargetWatch` with `PlanFilm.java` when the page hands a target
    over, answers `Native.plan`, and writes `K/pin.json`; `compose.py`'s `with_pin` draws the box as `ScreenView.drawPin`);
  - `quests` (a clip's own quest states over `QUESTS`), the page event `('questn', f, i)` (the i-th row of QUESTS' list on show).
  - DROPS and QUESTS moved in 0.64: the older sets' `CARD` and list coordinates miss there. Tap by `('hit', f, name)`, `cardn`, `questn`.
- **2026-12-03 untitled cut:** the same with `TITLES = {}` (a blank band) and 02, 07, 11 in their earlier rooms
  (Sandy Grave's sunset, the Entrance, Dark Academy), described in that folder's README.
- **2026-12-02 reel (0.15):** nine 10 s clips with titles in the band. Its `clips.py` is gone; its titles
  are in its README.

Jonathan plays the clips with `who` 'J' (X, this save's switch button, before filming). The Screen modes and
Borders clips carry a caption naming the SCREENS mode / BORDERS style (`caption`, drawn by `compose.py`, not
by the app).

Everything runs in WSL. Frames, fonts and renders are game art: they stay in `~/por-work/reel` and in
the project folder's `Sizzle reel renders <date>\` and `Renders\`, never in chat, a page or a repo.

| File | What |
|---|---|
| `clips.py` | What happens in each clip, film frame by film frame (30 a second): room, start, keys held and pressed, SCREENS layout, border style, the panel's taps, drags, tab and L2. The made-up save values. `TITLES` (the band's words) and `SUBTITLE` |
| `game.py K` | Clip K's game in the desktop driver (`tests/roomscan/run.sh`, the DEV build: GOD and PHASE on so nothing interrupts the take): per film frame the wide picture and both DS screens, every 4th frame the RAM the panel reads. `~/por-work/reel/K/raw` |
| `panel.py K` | The real panel page (`app/assets/link`) in headless Chromium on Playwright's stepped clock, its `Native` answering from that moment's RAM and the ROM; views `low` (1100 x 960, the lower display), `dom` (DOMINUS's column, 768 x 696), `drawer` (WIDE SINGLE SCREEN, 768 x 1080) and `konkr` (the one-screen GIF's drawer, 512 x 640, scale 2). `K/panel`, `events.json` (open/shut, fingers) |
| `menu.py K` | The launcher / pause menu (`app/assets/menu`, the night castle included) at 1920 x 1080 on the stepped clock, keys as `MainActivity` sends them (`pad`), a stand-in `Host` (0.19, the clip's save slots and their pictures from other clips' game screens, a SAVE taking the paused game's screen). Checks the launcher's CONTINUE / the RESUME falls on the frame the clip expects. `K/menu/m%04d.png`, `calls.json` |
| `compose.py K` | The two displays as `MainActivity` lays them out for each SCREENS mode (and R2's swap), the panel sliding as `setPanel` does, the tab (`tests/tabpreview.html`), fingers; the menu over the top display, the lower one black before CONTINUE, the game held still under the pause menu. `frames/K/g%04d.png` (1920 x 1080), `l%04d.png` (1280 x 960), `meta.json` |
| `bossfilm.py K` (0.39 GIFs) | For a clip with `boss`: compiles the app's own `BossWatch.java` and `BossBars.java` with `BossFilm.java` and runs them on WSL's JVM over the take's RAM (every dump while the game runs, every film frame under a pause menu), with BOSS HELP from `bosshelp`. `K/boss.json`: per film frame what `Native.boss()` gives the panel and the bars as `ScreenView` draws them (name, label, HP and pale shares, alpha). `panel.py` feeds the page from it (stand-in `Native.boss/bossOpens/panelOpen/panel`); `compose.py` draws the bars (`with_bosses`, a copy of `drawBosses` in Roboto) |
| `runfilm.py K` (0.59 GIFs) | For a clip with `kept`: the app's own `RunWatch.java` with `RunFilm.java` on WSL's JVM over the take's RAM. `K/run.json`: per film frame what `Native.run()` gives the RUN page |
| `sister.py` (0.59 GIFs) | For a clip with `aim`: the app's own `SisterCursor.java` with `SisterFilm.java`, live: the stick that takes the ring there, and the touches `game.py` gives the driver (`stylus`). `K/sister.json`, a game frame each, which `compose.py` draws the ring from |
| `PlanFilm.java` (0.64) | Run by `panel.py` for a clip with `plan`: the app's own `TargetWatch.java` over the take's RAM from the moment a drop is tracked |
| `reel64.py OUT [WORK]` (0.64) | The patch notes GIF from `compose.py`'s frames: the opening, each take cut to `CUTS` with its title and kind box, a palette a clip. The game's own hard pixels (from the raw film frames), only the app's text over them smoothed: smoothing the game made each clip half as big again. A clip gives up colours only if the whole is over `MAX_BYTES`. Sheets in `WORK/check` |
| `film.sh STEP [K...]` | `game`, `boss` (`bossfilm.py`), `run` (`runfilm.py`), `panel`, `menu`, `compose` or `all`, seven clips at a time (all 13: about 6 min) |
| `font.py` | The game's 8 px font from the ROM (the panel's own `por.js`) as a sheet for the band titles |
| `reel.py STEP OUT [K...] [--work DIR]` | Writes `config.json` and runs `duo_reel.py`: `sheet` (contact sheets), `make` (MP4, GIF, still per clip; two at a time, since four x264 encodes of this frame ran WSL out of memory), `gif` (the GIF alone per clip, four at a time), `gifstill` (the GIF and the still PNG, no MP4; the all-features reel), `reel` (title card, cross-fades, overview), `all` |
| `still.py PPM W H OUT` (Dec 13) | One picture of WIDE SINGLE SCREEN on a single W x H display from a take's wide frame, laid out as `MainActivity` does there with the drawer shut: `wideFit`'s width (it refuses a take of another width), the picture as large as fits with no smoothing, the shut tab at `TabBox`'s size. Made `..\Renders\wide-single-1440p` (2560 x 1440, from 02 filmed again with 0.43's driver in `~/por-work/still-1440`) |
| `duo_reel.py` | The playbook's `templates/showcase/duo_reel.py`; clips are `[k, title, name]` here so the band can be blank before the titles are picked |

## Making it again

```
bash tests/sizzle/film.sh all            # or: game / panel / compose, and clip numbers
python3 tests/sizzle/reel.py sheet "<project>/Renders/sizzle-0.15"
python3 tests/sizzle/reel.py all "<project>/Sizzle reel renders <date>"

# the second takes (GIFs only)
SIZZLE_SET=more WORK=~/por-work/reel-more bash tests/sizzle/film.sh all
SIZZLE_SET=more python3 tests/sizzle/reel.py gif "<project>/Sizzle reel renders 2026-12-03 more GIFs" --work ~/por-work/reel-more

# 0.31 GIFs (needs WORK/fonts/Roboto-Regular.ttf from the Duo, WORK/ra from RA's public game page, WORK/font)
SIZZLE_SET=new WORK=~/por-work/reel-new bash tests/sizzle/film.sh all
SIZZLE_SET=new python3 tests/sizzle/reel.py gif "<project>/Sizzle reel renders 2026-12-04 0.31 GIFs" --work ~/por-work/reel-new


# 0.34 GIFs (needs WORK/font: font.py once)
SIZZLE_SET=v34 WORK=~/por-work/reel-34 bash tests/sizzle/film.sh all
SIZZLE_SET=v34 python3 tests/sizzle/reel.py gif "<project>/Sizzle reel renders 2026-12-06 0.34 GIFs" --work ~/por-work/reel-34

# 0.39 GIFs (needs WORK/font: font.py once; WORK/fonts/Roboto-Regular.ttf, copied from ~/por-work/reel-new/fonts;
# javac and java in WSL). About 3 min a clip
SIZZLE_SET=v39 WORK=~/por-work/reel-39 bash tests/sizzle/film.sh all
SIZZLE_SET=v39 python3 tests/sizzle/reel.py gif "<project>/Sizzle reel renders 2026-12-10 0.39 GIFs" --work ~/por-work/reel-39

# the all-features reel (0.42): GIF + still PNG per clip, then the reel MP4 and 00 Overview.png (needs WORK/font,
# WORK/fonts/Roboto-Regular.ttf, ~/por-work/reel-new/ra, javac and java)
SIZZLE_SET=all WORK=~/por-work/reel-42 bash tests/sizzle/film.sh all
SIZZLE_SET=all python3 tests/sizzle/reel.py gifstill "<project>/Sizzle reel renders 2026-12-10 0.42 all features" --work ~/por-work/reel-42
SIZZLE_SET=all python3 tests/sizzle/reel.py reel "<project>/Sizzle reel renders 2026-12-10 0.42 all features" --work ~/por-work/reel-42

# the one-screen GIF (0.43, the Konkr's 960 x 640; needs WORK/font, copied from ~/por-work/reel-42). About 1.5 min
SIZZLE_SET=one WORK=~/por-work/reel-one bash tests/sizzle/film.sh all 26
SIZZLE_SET=one python3 tests/sizzle/reel.py sheet "<project>/Renders/sizzle-0.43-one" 26 --work ~/por-work/reel-one
SIZZLE_SET=one python3 tests/sizzle/reel.py gif "<project>/Sizzle reel renders 2026-12-11 0.43 one-screen GIF" 26 --work ~/por-work/reel-one

# 0.59 GIFs (needs WORK/font and WORK/fonts as 0.39's, ~/por-work/alt/root, ~/por-work/end/dumps/root, javac and java)
SIZZLE_SET=v59 WORK=~/por-work/reel-59 bash tests/sizzle/film.sh all
SIZZLE_SET=v59 python3 tests/sizzle/reel.py sheet "<project>/Renders/sizzle-0.59" --work ~/por-work/reel-59
SIZZLE_SET=v59 python3 tests/sizzle/reel.py gif "<project>/Sizzle reel renders 2026-12-19 0.59 GIFs" --work ~/por-work/reel-59

# 0.64's patch notes (needs WORK/font, fonts and tabs as 0.59's, javac and java). About a minute, then 10 s
SIZZLE_SET=v64 WORK=~/por-work/reel-64 bash tests/sizzle/film.sh all
python3 tests/sizzle/reel64.py "<project>/Sizzle reel renders 2026-12-22 0.64 patch notes"
```

0.31's set needs, in `~/por-work/reel-new`:
- `fonts/Roboto-Regular.ttf`: `adb pull /system/fonts/Roboto-Regular.ttf`, Android's variable Roboto (weight 700 =
  DEFAULT_BOLD).
- `ra/set9407.json` and `ra/badges/`: RA's set from its public game page. RA's site turns curl and the built-in
  browser away (Cloudflare), so the page is saved by hand from an ordinary browser. The badges come from `media.retroachievements.org/Badge/`,
  as the app fetches them. Only the set's public part is kept; the page's account and player parts are never read,
  and the saved page itself goes to the Recycle Bin once the set is taken from it.
- `font/`: `font.py` once.

`compose.py` needs the band font in the work folder: `python3 tests/sizzle/font.py <work>` once for a new one.

Needs `~/por-work/rom.nds`, `~/por-work/scan/root` (the 1000% save's state, from `tests/roomscan`),
`~/por-work/dumps/save35480_keep.bin`, the DEV desktop driver, Playwright's Chromium, ffmpeg, gifsicle.

## Made-up data (say so in the reel's README)

Written over the 1000% Jonathan save before each clip (`clips.py`): Wind's quests part-way (19 of 37 done,
four accepted, one ready, four offered, nine not offered yet), the items two quests need (Long Sword, Moldy
Bread, Amanita, Spade, Heart), and SP part-way to mastery for five sub-weapons. Everything else is the save.
Not in THE END's clip (`pokes` False): the card shows the save's own numbers after the ending
`tests/endcard/mkending.py` played. The pause menu's slots 1 and 2 (dates, pictures from two other clips) are
made up; slot 3 is saved in the clip.

0.34's set: 21's slots 1-3 (dates, and pictures from 21, 22 and 23 with red and blue swapped, as 0.32 stored them)
are made up; slot 1 is saved over in the clip. 23's bag holds no Rotten Meat and no Hobo's Clothes (`items`), so
their names start white; its pre-wait (7 game frames) picks the take in which a Zombie drops both.

0.59's set: the clocks, the bosses beaten and their times, the best runs, the maps' shares and the signature are made up;
the Werewolf's HP is cut to 410 and the Vapula's raised from 420 to 600 so each falls when the clip needs it. 27 has BOSS
HELP at HP BAR ONLY, or the boss page would hide RUN.

## What bit us

- **A still page's colours can fall out of the GIF.** The palette is made from what moves (`stats_mode=diff`), so beside
  a fiery fight the RUN page's green times came out olive. `keep` in a clip gives the palette those colours.
- **SAVE does nothing if the finger never lifted.** A signature's frames round up past the `sig` event's end, and the last
  finger-up was cut off. A `full` clip's event runs on for it; in the others leave a gap and check the log's `saved`.
- **Two runs of one page differ by a few frames:** the 250 ms poll falls differently each time. To compare scripts, film
  both at once, or look at what differs before calling it a fault.
- **Never link a check's work folder to a real one.** `panel.py` empties `K/panel` before it writes: a check run through
  links redrew two of reel-42's (Dec 19). Copy what it needs.

- The driver's `where` room numbers don't change on a door; the meta pointer does.
- A shop warning longer than three lines is cut by the text box: the first dummy data (quest items for
  three more quests) did that. Real app limit, worth a fix.
- In the WIDE SINGLE drawer the DROPS hint is cut after two lines ("at your LCK." lost); DOMINUS's column
  has no back button, so the same hint fits there.
- `clock.pause_at` needs a time after the page's own `Date.now()`.
- Y is the attack in the 1000% save; B does nothing; X switches between Charlotte and Jonathan
  (`0x02111F98`, the controlled player's entity: `0x020FCBE0` Charlotte, `0x020FCA80` Jonathan).
- A hold that outlasts the walk runs the player into a wall at the room's end: stop short.
- **Room ends can show app faults.** In the first titled cut, 12 walked on to Dark Academy 8:0:3's right end and a
  black strip opened on the wide picture's right where the scenery ended.
  The game's own screen had none. Per-column matching of the game's screen against the wide picture
  (`s*_bot.ppm` against `w*.ppm`) put the floor and end wall at offset 86 (moved the full 43) and the pillars and
  walls at 43 (not moved). Keep clips mid-room unless the room end is the point, and check a take's raw frames
  for side columns over 90% black that the game's screen lacks.
- Picking a scene: enemies placed in a room come from its entity list (type 1, subtype = enemy id; meta +0x14,
  `tests/parallax/ents.py`). DROPS lists the place's enemies by id with bosses (0x81 and up) left out. Card i's
  middle is at page y 90 + 74 i less the scroll, and a drag scrolls the list by its length.
- **A drag must start inside the scroll area** (low view: page y 56 to about 239, DROPS and the shop list alike;
  where it ends doesn't matter). The second takes' first 07 and 09 started their drags at y 250-280, below it,
  and nothing scrolled.
- **TALK's speeches type out slowly** (Jonathan's three lines about 80 film frames): an A while one types may only
  finish it, so space the A's and check the last frames are back in play (11's second take needed two re-timings).
- **A LOAD into another room** (12's second take) gives one frame of black wide sides as the new room comes up
  (driver output; not seen on a device).
- **REWIND in WIDE has black sides on every held frame** (0.31's 14, first take: frames 185-244 exactly, the
  side-column check below). Each step loads a state, and a frame right after a load has no wide sides; an app fault
  since 0.24, not fixed. 14 is filmed in SWAPPED. Check a take: `w*.ppm` side columns (43 a side) over 90% black.
- **Europe and the driver:** `warp`, `where` and `settle` add `por_ram_shift` since Dec 4 (Europe's RAM is USA's +
  0x3520; the game object at 0x020F6270 + the shift), so Europe clips warp like USA's. The made-up pokes are USA
  addresses: Europe clips have `pokes=False`.
- **The driver's `peek` prints `02111c1c: 50`**, a colon after the address: a script matching the address must strip
  it (0.34's pickup search first read none and reported no pickups).
- **The ACHIEVEMENTS page's pad:** from the first row, `down` already goes into the next group, and `right` past the
  last group lands on BACK, then `down` wraps to the top. Plan the path: `right` per group, `down` within one.

0.64's set: quest 25 or 26 accepted and 11 ready where a clip needs them; the bag without the items named in each clip's `items`. No
Amanita in the clips that name it (71): with it, Poison vs. Poison has all it needs and the game's "Quest Successful!" covers the
picture.
