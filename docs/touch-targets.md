# Touch targets: a review (Dec 18, the source at 0.49)

The user: "Do a review of touch targets sizes". Every tap area of the Link panel, the launcher and pause menu, and the
pull tab, measured at each device's real size and density, against Android's 48 dp. Review only: nothing was
changed for it, and nothing was run on a device. **0.50 made fixes 2, 5 and part of 6 and 10; 0.52 fix 4** ("Fixes"
below).

## In short

- **On the Pocket S nearly everything on the panel is smaller than on the other two.** `panelScale()` stops at 3
  (`MainActivity.java:185`), which at the Pocket S's density 3.0 is 1 dp per page pixel; the Duo's drawer and the
  Konkr's get 1.30 and 1.33. Its tab bands are 42 dp (48 at TAB SIZE LARGE), quest rows 11, THE END's buttons 20.
- **Small on every device:** QUESTS rows (14-19 dp), THE END's buttons (26-35), DROPS' drop taps (27-42), PLANNER's
  RESET / STOP (34-45 tall), the two back buttons (40-46 on the Duo's drawer, the Duo's WIDE and the Konkr).
- **THE END: CLEAR sits 1.3-3.5 dp under the signature field and wipes the signature on one tap** (`app.js:656`, no
  second press).
- **The menus:** no row reaches 48 dp on any device (29-33 dp; SETTINGS' 9 rows 22-25, CONTROLLER BUTTONS 21-23, SAVE /
  LOAD 22-24). They're made for the controller first, but every row takes a tap.
- **ORIGINAL / SWAPPED / WIDE picked by hand on a one-screen device** (Konkr, Pocket S): the panel draws at 0.67 dp per
  page pixel, so everything on it is 7-28 dp, and the open pull tab is 30 / 40 dp wide.
- **Fine:** the pull tab (64-67 x 93-100 dp everywhere but that last case), the PLANNER plates, the BOSS HINT plate,
  the signature field, THE END's small box. No two of the panel's tap areas overlap.

## How it was measured

| What | How |
|---|---|
| The Link panel (`app/assets/link`) | Headless Chromium (WSL Playwright) at each layout's WebView size with the display's density as `device_scale_factor` (so CSS px = dp), the real ROM and the 1000% save's RAM, a stand-in `window.Native` taken from `tabtap.py`, `bosspage.py` and `plantest.py`. Every state's tap areas read from `__test.hits()` and clipped to the page: MASTERY, QUESTS, DROPS, TALK, PLANNER, BOSS with its HINT plate, five tabs, THE END (unsigned, saved, the hall, the small box), at TAB SIZE NORMAL, LARGE and LARGER. 184 states, no page errors |
| The launcher and pause menu (`app/assets/menu/index.html`) | Headless Chromium at each device's menu size and density, a stand-in `window.Host` cut down from `tests/launcher/renderpages.py`, moved with `window.pad`; every element with a click handler measured. 50 pages |
| The pull tab | The app's own `TabBox.place` on WSL's Java for each pane, shut and open. The Pocket S's tab comes out 202 x 301 px, as read off that device Dec 16 |
| Pane sizes, the game's touch scale | Worked out from `panelScale`, `dominusRects`, `Pane.rectOf`, `layoutScreens`, `compactSize`, `ScreenView` |

The key numbers were checked against the code on Dec 18: the scale's cap (`MainActivity.java:185`), quest rows 11
page px (`app.js:832`), drop taps 24 / 21 (`:1047`), RESET / STOP at most 26 (`:1176`), the back buttons 24 + 4 a side
(`:1517`, `:1530`), THE END's tap areas 20 (`:592`), the tab bands (`:1483`).

Scripts, data and full tables: `~/por-work/touch` (local; `report.md` is the first write-up, `out/panel_tables.md`
and `out/menu_tables.md` every number). Pictures with the tap areas drawn on: `..\Renders\touch-0.49\panel` (game art,
keep them local) and `..\Renders\touch-0.49\menu` (the menu over its drawn backdrop). Rerun:
`wsl -e python3 ~/por-work/touch/panel_measure.py ~/por-work/rom.nds ~/por-work/dumps/save35480_keep.bin OUT` (about 4
minutes), `wsl -e python3 ~/por-work/touch/menu_measure.py OUT` (a minute), `wsl -e bash ~/por-work/touch/tab_measure.sh`.

## The layouts

| Layout | Device | Panel WebView (px) | Density | Page scale | Page (page px) | dp per page px |
|---|---|---|---|---|---|---|
| WIDE / SWAPPED, lower display (the Duo's default) | Duo | 1100 x 960 | 2.0 | 3 | 366 x 320 | 1.50 |
| ORIGINAL, or WIDE with R2, top display | Duo | 1651 x 1080 | 2.306 | 4 | 412 x 269 | 1.73 |
| WIDE SINGLE SCREEN drawer | Duo | 768 x 1080 | 2.306 | 3 | 255 x 359 | 1.30 |
| DOMINUS | Duo | 768 x 696 | 2.306 | 3 | 255 x 232 | 1.30 |
| WIDE SINGLE SCREEN drawer (default) | Konkr | 512 x 640 | 1.5 | 2 | 255 x 320 | 1.33 |
| DOMINUS | Konkr | 384 x 448 | 1.5 | 2 | 192 x 224 | 1.33 |
| ORIGINAL / SWAPPED / WIDE picked by hand | Konkr | 275 x 640 | 1.5 | 1 | 274 x 640 | **0.67** |
| WIDE SINGLE SCREEN drawer (default) | Pocket S | 1024 x 1440 | 3.0 | 3 | 341 x 480 | **1.00** |
| DOMINUS | Pocket S | 1024 x 1056 | 3.0 | 3 | 341 x 352 | **1.00** |
| ORIGINAL / SWAPPED / WIDE picked by hand | Pocket S | 733 x 1440 | 3.0 | 2 | 366 x 720 | **0.67** |

Every panel target is a fixed number of page pixels, so its size in dp is that number times the last column.

## Everything under 48 dp, worst first

The defaults are the Duo's WIDE (panel on the lower display), the Konkr's drawer and the Pocket S's drawer. "By hand"
is ORIGINAL, SWAPPED or WIDE picked on a one-screen device.

| # | Target (code) | Smallest | Duo WIDE / Konkr drawer / Pocket S drawer (w x h dp) | Notes |
|---|---|---|---|---|
| 1 | QUESTS row (`app.js:832`, 11 page px) | 7 by hand; 11 Pocket S | 190 x 16 / 113 x 15 / 118 x 11 | Rows touch (no gap). The pick is where the finger lifts, and up to 8 dp of movement still counts as a tap, so a wobble can pick the next quest |
| 2 | THE END CLEAR / SAVE / CARDS / CLOSE, the hall's < BACK > (`app.js:592`, 20 page px) | 13 by hand; 20 Pocket S | 130 x 30 / 79 x 27 / 81 x 20 | 2-5 dp dead gaps between them; CLEAR under the signature field (Overlaps) |
| 3 | DROPS drop 2 (`app.js:1047`, 21 page px) | 14 by hand; 21 Pocket S | 386 x 32 / 193 x 28 / 233 x 21 | Duo drawer 27, Duo ORIGINAL 36 |
| 4 | DROPS drop 1 (`app.js:1047`, 24 page px) | 16 by hand; 24 Pocket S | 386 x 36 / 193 x 32 / 233 x 24 | Duo drawer 31, Duo ORIGINAL 42 |
| 5 | PLANNER STOP / RESET (`app.js:1176`, at most 26 page px tall) | 17 tall by hand; 26 Pocket S | 52 x 39, 62 x 39 / 47 x 35, 55 x 35 / 35 x 26, 41 x 26 | They touch. Duo ORIGINAL 45 tall |
| 6 | Text box back button, shuts the panel (`app.js:1530`, 32 x 32 page px) | 21 x 20 by hand; 31 x 30 Pocket S | 46 x 45 / 43 x 40 / 31 x 30 | Duo drawer 42 x 40; Duo ORIGINAL 52 x 54 (fine). Part of its area is past the page's edge on most layouts. None in DOMINUS |
| 7 | TALK's back button (`app.js:1517`) | 21 by hand; 32 Pocket S | 48 x 48 / 43 x 43 / 32 x 32 | Duo drawer 42; none in DOMINUS |
| 8 | THE END MAP tile (`app.js:675`, 16-32 page px) | 21 by hand and Konkr DOMINUS | 243 x 40 / 141 x 36 / 150 x 32 | Duo DOMINUS 23 |
| 9 | Tab band (`app.js:1483`: 48 dp wanted, but no lower than the frame's top + 14 page px) | 28 tall by hand; 42 Pocket S | 134-142 x 54 / 81-91 x 48 / 83-88 x 42 | Pocket S 48 at TAB SIZE LARGE or LARGER. Every other default layout 48 or more at every TAB SIZE |
| 10 | DROPS card (`app.js:1040`, 68 page px) | 45 tall by hand | 486 x 102 / 283 x 91 / 300 x 68 | Fine elsewhere. Its right part belongs to the drop taps (on purpose, 0.47) |
| 11 | Menu: CONTROLLER BUTTONS rows (24) | 21.4 Konkr | 23.0 / 21.4 / 23.2 tall | 3.4-3.8 dp dead gaps |
| 12 | Menu: SAVE STATES' SAVE / LOAD | 21.8 Konkr | 68 x 22.5 / 62 x 21.8 / 70 x 23.7 | The page has no BACK to tap ("B: BACK" is text): leaving needs a key or Android's back |
| 13 | Menu: SETTINGS with 9 rows (in WIDE and WIDE SINGLE SCREEN, `.list.dense`) | 22.4 Konkr (its default) | 25.0 / 22.4 / 25.2 tall | With 8 rows 29-32 dp |
| 14 | Menu: BACK TO DEFAULTS / BACK, ACHIEVEMENTS' BACK | 23.5 Konkr | 25.3 / 23.5 / 26.6 tall | |
| 15 | Menu: launcher and pause menu rows, LINK PANEL, RETROACHIEVEMENTS, SAVE FILE, SETTINGS with 8 rows | 29.1 Konkr | 32.2 / 29.1 / 32.5 tall | 5-6 dp dead gaps; 179-389 dp wide |
| 16 | Pull tab, panel open, by hand (`TabBox.java:35` stops it at the pane's edge) | 30 wide Konkr, 40 Pocket S | (64-67 x 93-100 everywhere else) | |

Menu sizes are in `vh`, so they follow only the screen's height: a row is 6.9vh (5.35vh dense), and 48 dp would take
10-11.3vh on these screens.

## Full table: the panel (dp, w x h, TAB SIZE NORMAL; bold under 48)

| Target | Duo WIDE | Duo ORIGINAL | Duo drawer | Duo DOMINUS | Konkr drawer | Konkr DOMINUS | Konkr by hand | Pocket S drawer | Pocket S DOMINUS | Pocket S by hand |
|---|---|---|---|---|---|---|---|---|---|---|
| Tab band, 4 tabs | 134-142 x 54 | 175-182 x 62 | 79-88 x 48 | 79-88 x 48 | 81-91 x 48 | 61-67 x 48 | **44-48 x 28** | **83-88 x 42** | **83-88 x 42** | **59-63 x 28** |
| Tab band, 5 tabs (after an ending) | 106-117 x 54 | 139-153 x 62 | 64-72 x 48 | 64-72 x 48 | 65-73 x 48 | 48-59 x 48 | **35-39 x 28** | **66-73 x 42** | **66-73 x 42** | **47-52 x 28** |
| Text box back button | **46 x 45** | 52 x 54 | **42 x 40** | - | **43 x 40** | - | **21 x 20** | **31 x 30** | - | **21 x 20** |
| TALK back button | 48 x 48 | 56 x 56 | **42 x 42** | - | **43 x 43** | - | **21 x 21** | **32 x 32** | - | **21 x 21** |
| QUESTS row | **190 x 16** | **252 x 19** | **111 x 14** | **111 x 14** | **113 x 15** | **80 x 15** | **61 x 7** | **118 x 11** | **118 x 11** | **85 x 7** |
| DROPS card | 486 x 102 | 645 x 118 | 276 x 88 | 276 x 88 | 283 x 91 | 197 x 91 | **152 x 45** | 300 x 68 | 300 x 68 | **216 x 45** |
| DROPS drop 1 | **386 x 36** | **529 x 42** | **189 x 31** | **189 x 31** | **193 x 32** | **108 x 32** | **107 x 16** | **233 x 24** | **233 x 24** | **171 x 16** |
| DROPS drop 2 | **386 x 32** | **529 x 36** | **189 x 27** | **189 x 27** | **193 x 28** | **108 x 28** | **107 x 14** | **233 x 21** | **233 x 21** | **171 x 14** |
| PLANNER STOP | **52 x 39** | **61 x 45** | **46 x 34** | **46 x 34** | **47 x 35** | **47 x 35** | **23 x 17** | **35 x 26** | **35 x 26** | **23 x 17** |
| PLANNER RESET | **62 x 39** | **71 x 45** | **53 x 34** | **53 x 34** | **55 x 35** | **55 x 35** | **27 x 17** | **41 x 26** | **41 x 26** | **27 x 17** |
| PLANNER BACK | 165 x 48 | 218 x 49 | 95 x 48 | 95 x 48 | 97 x 48 | 69 x 48 | 52 x 48 | 102 x 48 | 102 x 48 | 73 x 48 |
| PLANNER PIN TO GAME / TRACK THIS | 327 x 48 | 434 x 49 | 186 x 48 | 186 x 48 | 191 x 48 | 133 x 48 | 103 x 48 | 202 x 48 | 202 x 48 | 145 x 48 |
| BOSS HINT plate | 492 x 48 | 652 x 49 | 281 x 48 | 281 x 48 | 288 x 48 | 203 x 48 | 155 x 48 | 304 x 48 | 304 x 48 | 219 x 48 |
| THE END signature field | 434 x 120 | 581 x 97 | 232 x 109 | 232 x 73 | 237 x 107 | 153 x 75 | 131 x 56 | 264 x 84 | 264 x 84 | 193 x 56 |
| THE END MAP tile | **243 x 40** | **323 x 38** | **138 x 42** | **138 x 23** | **141 x 36** | **99 x 21** | **76 x 21** | **150 x 32** | **150 x 32** | **108 x 21** |
| THE END CLEAR / SAVE / CARDS / CLOSE | **130 x 30** | **170 x 35** | **77 x 26** | **77 x 26** | **79 x 27** | **57 x 27** | **43 x 13** | **81 x 20** | **81 x 20** | **58 x 13** |
| THE END hall < / BACK / > | **176 x 30** | **229 x 35** | **104 x 26** | **104 x 26** | **107 x 27** | **79 x 27** | **57 x 13** | **109 x 20** | **109 x 20** | **78 x 13** |
| THE END small box | - | - | 186 x 139 | - | 171 x 128 | - | - | 192 x 144 | - | - |

TAB SIZE LARGE / LARGER change only the bands (Duo WIDE 63 / 72, Duo drawer 55 / 62, Konkr drawer 56 / 64, Pocket S
48 / 48, by hand 32 / 36 dp tall) and the plates. Drop 1 on the Duo ORIGINAL, Duo DOMINUS and Konkr DOMINUS is worked
out from code (no whole card with a drop 1 was in view in the dump).

## The menus (dp; gap = to the nearest other target)

| Page: element (count) | Duo | Konkr | Pocket S |
|---|---|---|---|
| Launcher rows (7), pause menu rows (6) | **197 x 32.2** (5.6) | **179 x 29.1** (5.1) | **202 x 32.5** (5.8) |
| SETTINGS, 9 rows | **250 x 25.0** (3.3) | **235 x 22.4** (3.0) | **258 x 25.2** (3.4) |
| SETTINGS, 8 rows | **275 x 32.2** (5.6) | **248 x 29.1** (5.1) | **291 x 32.5** (5.8) |
| LINK PANEL, RETROACHIEVEMENTS, SAVE FILE (4 each) | **235-367 x 32.2** | **213-334 x 29.1** | **248-389 x 32.5** |
| SAVE STATES: SAVE / LOAD (8) | **68 x 22.5** (4.7) | **62 x 21.8** (4.3) | **70 x 23.7** (4.8) |
| CONTROLLER BUTTONS rows (24) | **173-187 x 23.0** (3.7) | **157-171 x 21.4** (3.4) | **173-192 x 23.2** (3.8) |
| CONTROLLER BUTTONS: BACK TO DEFAULTS / BACK | **61-150 x 25.3** | **57-141 x 23.5** | **64-154 x 26.6** |
| ACHIEVEMENTS rows (one-line description) | 687 x 52.6 | 588 x 48.5 | 705 x 52.9 |
| ACHIEVEMENTS: BACK | **61 x 25.3** | **57 x 23.5** | **64 x 26.6** |

By hand on a one-screen device the menu takes the left two thirds; its heights, so its rows, are the same.

## The pull tab (dp)

| Pane | Shut | Open | Drawn |
|---|---|---|---|
| Duo WIDE / SWAPPED (lower display) | 67.0 x 100.5 | 67.0 x 100.5 | 27.0 x 68.5 |
| Duo ORIGINAL, WIDE with R2, WIDE SINGLE SCREEN | 66.3 x 98.9 | 66.3 x 98.9 | 26.4 x 66.8 |
| Konkr WIDE SINGLE SCREEN | 64.0 x 92.7 | 64.0 x 92.7 | 24.0 x 60.7 |
| Konkr by hand | 64.0 x 92.7 | **30.0 x 92.7** | 24.0 x 60.7 |
| Pocket S WIDE SINGLE SCREEN | 67.3 x 100.3 | 67.3 x 100.3 | 27.3 x 68.3 |
| Pocket S by hand | 67.3 x 100.3 | **40.0 x 100.3** | 27.3 x 68.3 |

Hidden in DOMINUS.

## Overlaps and tight gaps

- No two panel tap areas overlap, but for each drop's area over its own card (on purpose: found first). The tab bands
  act on the finger going down and are searched first.
- **THE END: the signature field ends 2 page px above the buttons** (1.3 dp by hand, 2.0 Pocket S, 2.6-2.7 Duo drawer
  and Konkr, 3.0-3.5 Duo WIDE / ORIGINAL), **and CLEAR, under the field's left part, wipes the signature at once.**
- Touching, no gap: the tab bands; RESET and STOP; BACK and PIN TO GAME / TRACK THIS; the quest rows.
- **The pull tab over the game's touch screen:** on the Konkr in WIDE SINGLE SCREEN, shut, the tab's area reaches 28 dp
  into the DS picture's right edge (the 3:2 picture leaves a 53 px margin there). With the drawer open, on all three,
  it lies over the visible game. Portrait of Ruin uses the touch screen little in play, so this is minor.
- The menus: no overlaps; 3-6 dp dead gaps between rows.

For scale, a DS pixel is about 1.5 dp on a real DS. Here: 2.43 dp in WIDE on the Duo, 2.22 on the Konkr in WIDE
SINGLE SCREEN, 2.5 on the Pocket S (worked out, not measured).

## Fixes, smallest change first

**Made in 0.50** (the user's "For the DROPS, we can make it nested so tapping on the card opens it full panel, then
you can tap the drop there to start tracking. Quest LOG we can increase the sizing a little bit to help. Let the panel
scale up one more step"): 2 (the cap 4), 5 in another way (a card opens its enemy page, where each drop is a bar 48 dp
or more), 6 in part (rows 15 page px; a tap acts where the finger went down), and 10's `tabtap.py` layouts (the
Konkr's and the Pocket S's drawers and DOMINUS). The rest stand. The numbers above are 0.49's.

**Made in 0.52** (the user's "Let's make the TRACK auto pin to game screen. Remove the lowest menu and add the buttons
needed for tracking and reset to the large card of the monster inside"): 4 the second way. The PLANNER view is gone:
RESET and STOP are plates beside BACK on the enemy page (TAB SIZE's height, tap areas 48 dp or more, `tabtap.py`), and
TRACK is the drop's whole bar (48 dp or more, as 0.50's). The PLANNER rows in the table above no longer exist.

1. **Back buttons** (`app.js:1517`, `:1530`): a tap area of `max(32, ceil(48 * dpr / S))` page px from the page's
   right edge down to its foot. There is room on every default layout, and it meets the PLANNER / HINT plates'
   areas without overlapping them.
2. **The Pocket S's scale:** `panelScale()`'s cap 3 -> 4 (`MainActivity.java:185`). Only displays 1280+ rows tall
   change; the Pocket S page becomes the Duo drawer's 255 x 360 (DOMINUS 255 x 264, compact). Measured with the mock
   at 4: every Pocket S panel target a third bigger, the Konkr drawer's numbers (bands 48, quest rows 15, drops 32 /
   28, RESET / STOP 35 tall, THE END's buttons 27). Needs the text check at 1024 x 1440 and 1024 x 1056 at 4x.
3. **THE END's buttons:** 48 dp tall (`app.js:592`, `:622`, the row moved up to fit), and a second press for CLEAR
   (as SAVE STATES' SURE?), or CLEAR away from under the signature field.
4. **PLANNER RESET / STOP:** drop the 26 page px cap (`app.js:1176`), or move them into the plate row with BACK and PIN
   (48 dp already).
5. **DROPS' drops** (`app.js:1047`): the card's whole right side shared between the two drops, split midway between
   the bars (Duo drawer 47 / 42 dp, Konkr 48 / 43).
6. **QUESTS rows** (`app.js:832`): taller rows (16-18 page px: 21-31 dp; 48 dp would triple the list), PREV / NEXT
   plates, and the pick where the finger went down, so a wobble can't move to the next quest.
7. **The menus** (`index.html`): a tap in a gap goes to the nearest row; taller rows where they fit (the 4-7 row pages
   can take about 44 dp on the Konkr and 48 on the Duo and Pocket S; SETTINGS' 9 and CONTROLLER BUTTONS' 24 can't in
   one column on the Konkr); SAVE / LOAD taller, and a BACK to tap.
8. **By hand on one screen** (ORIGINAL / SWAPPED / WIDE on the Konkr and Pocket S): the drawer there, or those modes
   left out of SCREENS on one display (`layoutScreens`, `arrangeViews`).
9. **The pull tab over the DS picture** (Konkr, shut): stop its left margin at the picture's edge, or leave it.
10. **Tests:** the Konkr's and the Pocket S's drawers in `tests/tabtap/tabtap.py`'s `LAYOUTS` (it checks only the
    Duo's; its 48 dp band check would fail on the Pocket S at TAB SIZE NORMAL), and a `device_scale_factor` in
    `tests/boss/bosspage.py` (its HINT plate check runs at device pixel ratio 1).

## 0.61: DOMINUS is shorter

The panel there is 768 x 540 on the Duo, 384 x 320 on the Konkr and 1024 x 720 on the Pocket S since 0.61, at the same scale: every
target is as large as in the DOMINUS rows above, with fewer of them in view. The text box's back button is gone there with the box.

## Not measured

- Nothing on a device: finger accuracy, the WebView's own rounding of its size, the devices' fonts in the menus
  (Roboto stood in).
- The RetroAchievements LOG IN box and Android's file pickers (system UI).
- The Link and Guide apps (other APKs, the panel at other sizes).
