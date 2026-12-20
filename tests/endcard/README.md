# THE END card (0.16): tests

The panel's end report (Dual Playbook 05, "End report"):
- it opens itself through the ending and its credits, with the game's own numbers;
- it has a signature field with the date and time beside it, SIGN and CLOSE; **since 0.54 a touch on the field opens it
  over the whole panel** (the "pad": CLEAR, BACK, SAVE), **over the whole display the panel is on since 0.57**
  (`Native.panelFull`), and SAVE or BACK folds it back into the card, the signature fitted in its own proportions;
- a CLOSE holds until that ending is over, unless the panel is opened again while it runs (0.54: the card back, ink kept);
- signed cards go to the app (`Native.saveCards`, 0.54) and show in the launcher's and pause menu's SIGNED CARDS; there is
  no THE END tab and no CARDS button. A page whose `Native` has no `saveCards` (the Link, over RetroArch) keeps both;
- a red DEV line shows when DEV GOD MODE or DEV PHASE was used in this run (the DEV APK only).

The code is in `app/assets/link/app.js`, section "THE END". The RAM it reads is in `RAM-MAP.md`, "The run's numbers
(0.16)".

## Files

| File | What |
|---|---|
| `mkending.py [OUTDIR]` | Plays the real ending in the desktop driver and dumps RAM all the way through (about 25 min under qemu). Default OUTDIR `~/por-work/end/dumps` |
| `drivefifo.py` | Drives `tools/drive.sh` live through a FIFO (`Drive(root).cmd(...)`, `peek`, `u8/u16/u32`) |
| `endtest.py ROM DUMPDIR [states] [live] [shapes]` | The panel page in headless Chromium, fed those dumps (default: all three parts) |
| `mkbadending.py [OUTDIR]` | (0.20) The bad ending in the driver: Stella and Loretta beaten without Sanctuary, RAM dumped all the way through. Default OUTDIR `~/por-work/badend/dumps` |
| `endtest.py ROM BADDUMPDIR bad` | (0.20) Those dumps in order to the page: the timeline of game state, area and the card, and the checks below |
| `badprobe.py [SAVE...]` | (0.20) Where each of the user's test saves stands: place, boss and story flags, mode, level, play time |
| `badwarp.py NAME CLEAR [BB0 BB4] [ROOM]` | (0.20) The 1000% save with boss flag bits cleared (and story flags set), warped into a room: the live entities. How the sisters' bit was found |
| `badorder.py [ROOT]` | (0.22) From `mkbadending.py`'s state 6, 2 frames at a time: which comes first in the bad ending, area 12 or story bit 15. Seen: the same frame (f1726). About 1 min |
| `tabcheck.sh` | The panel's text check (`tests/linktest.py --textcheck=1`) with THE END's tab in the row, at the four panel sizes |
| `endtest.py ROM DUMPDIR` since 0.54 | Rewritten for the pad and the launcher: the pad at six panel sizes (its area against the field's, buttons 48 px or taller, texts apart), a started stroke on the field, a second finger, CLEAR / BACK / SAVE, signing again replacing the card, the card back after a CLOSE, old cards (before 0.54) in their old proportions, and the launcher's page given the cards the panel kept. Output `..\Renders\endcard-0.54` (`OUT=` elsewhere) |
| `endtest.py ROM DUMPDIR pads` (0.57) | The pad over the whole display in nine layouts (the Duo's, the Konkr's and the Pocket S's SCREENS modes, each at its size and density): its room against the panel's, the plates 48 dp or more, no two texts meeting, the ink where the finger went, the same 200 x 45 dp of handwriting filling the card's field, and every way off it: BACK, the controller's BACK (`onPadShut`), the panel shut, SAVE. The app's side isn't run: the test resizes the page as `MainActivity` would. Output of every part: `..\Renders\endcard-0.57` |
| `endtest.py ROM DUMPDIR states` since 0.58 | Also SIGNED CARDS' DELETE, the launcher's page and the panel's together: the card asked for by its time, out of the panel's own list, still gone after the page starts again (also when it wasn't told), and a card deleted while its ending shows it, signed again. 0.59: a real double tap on SIGN AGAIN, BACK and SAVE (`Page.double`): the second tap does nothing. `PAGE=dir` runs another copy of `app/assets/link` |
| `cardsmall.py ROM DUMPDIR [CREDITSDIR]` | (0.44; 0.54: signed on the pad, output `..\Renders\endcard-small-0.54`, `OUT=` elsewhere) The card shrinking after SAVE in WIDE SINGLE SCREEN (Dual Playbook 05, "Single screen: the end card shrinks after it's signed"): the page at the drawer's and the box's sizes for the Duo's top display, the Konkr and 1440p, fed `mkending.py`'s dumps, a stand-in Native with `panelOn` / `panelCompact`. 44 checks with CREDITSDIR (whole-screen pictures and how much of the game's picture the drawer and the box cover), 41 without. About a minute. Pictures (game art) to `..\Renders\endcard-small-0.44`, with two that have no game art (the plain font, the game's picture a flat panel) |
| `creditshot.py [OUTDIR]` | (0.44) Plays the ending in the driver from `mkending.py`'s `root` (as it does, A every 3 s through state 2) and takes wide frames of the credits at 600, 1800, 4200 and 7200 frames in, at 16:9 (`_w43`) and 3:2 (`_w16`). About 12 min. Default OUTDIR `~/por-work/end/credits` |

All run in WSL with `python3`. Strip CR first if an editor added it (`sed -i 's/\r$//'`).

## The ending in the driver (mkending.py)

It starts from the 1000% Jonathan save (`~/por-work/save35480`, state 1 at a Master's Keep save statue). That
save's Dracula is still unbeaten.

1. DEV GOD and PHASE go on. The script warps to the Throne Room (0:9:1) and taps A through the talk until the global
   flags (`0x0211174C`) lose bit `0x80000000`.
2. Each boss (entity +0x132: Death `0x90`, Dracula `0x99`, True Dracula `0x9A`) is set to 1 HP (+0x128). The script
   holds the player on it and presses Y.
3. GOD and PHASE go off, then the game runs on its own:

| Frame (after the fight) | What | Game state `0x020F6284` | Area `0x02111785` |
|---|---|---|---|
| 0 | the after-battle scene, Master's Keep 0:12:0 | 2 | 0 |
| 2340 | the epilogue | 2 | 12 |
| 13860 | the boss flags (`0x021119DC`) reset: Dracula's bit cleared | 2 | 12 |
| 14100 | the credits (sub-state 1, 2, 3) | `0x0C` | 12 |
| 26880 | the logos | `0x0B` | 12 |
| 27120 | the title | 5 | 12 |

In play, A is tapped after every 3 seconds without a state change, to get through the talk.

A dump is taken every 600 frames and at each state change, 52 in all. They go to:
- `seq/NNNN_FFFFFF.bin`;
- `play_` / `epi_` / `cred_` / `after_*.bin`;
- `log.txt`.

States 5 (the fight's start) and 6 (after it) are saved in `OUTDIR/root`.

## The bad ending in the driver (mkbadending.py, 0.20)

The bad ending comes from beating Stella and Loretta without freeing them. Their fight is in the Master's Keep
dining room, 0:11:1 (Stella is enemy `0x91`, Loretta `0x92`). The script starts from the same 1000% save and puts
the fight back:
- **Boss flag bit 14** (`0x021119DC & 0x4000`, the sisters beaten) is cleared, so they're back.
- **Story flag bits 14 and 16** (`0x02111BB0`) are cleared, so the scene before the fight plays again. They are the
  room's scenes: event objects `0xA2` and `0xA4`, var_a `0x0E` and `0x10`.
- **Story bit 31** is cleared. It picks the scene after the fight:
  - set (any save past the sisters, this one too): `0xA4`, event 16, the sisters are freed and the game goes on;
  - clear: `0xA3`, event 15, the bad ending.

  Both objects' create code tests it: the special-object create table is at `0x0221D908`, `0xA4`'s create at
  `0x022E8DB4` and `0xA3`'s at `0x022E91F4` (overlay as loaded), and the word is the game struct `0x020F6270` +
  `0x1B940`. Owning Sanctuary (skill 41) doesn't decide it: two runs with Sanctuary taken away still went the good
  way. What sets bit 31 in a new game wasn't looked for (literal pools holding `0x1B940`: `0x021D13E8`,
  `0x021D1874`).
- **Sanctuary** is taken away too, as a player on the bad path wouldn't have it.

Then GOD and PHASE go on, the script warps in and taps A through the talk. Each sister is set to 1 HP and hit. After
GOD and PHASE go off, the game runs on its own, with A tapped every second while a talk runs:

| Frame (after the fight) | What | Game state `0x020F6284` | Area `0x02111785` |
|---|---|---|---|
| 0 | the scene after the fight, in the dining room | 2 | 0 |
| 1800 | the bad ending's scene; **story bit 15 set** (`0x02111BB0 & 0x8000`, event 15) | 2 | 12 |
| 5100 | GAME OVER; the story and boss flags go back to before the fight, plus story bit 22 | 6 | 12 |
| 5460 | the logos | `0x0B` | 12 |
| 5760 | the title | 5 | 12 |

**There are no credits** (state `0x0C` never comes). The frames depend on the A taps.

The run takes about 2 1/4 min. It writes 16 dumps, named as `mkending.py`'s, and the states 5 and 6 to
`OUTDIR/root`.

Pokes through the driver take hex: write `0x` on every number (`poke 0x021119DC 0x...`). A bare number is read as
hex too, so a decimal value pokes junk.

## endtest.py

(The lists below are 0.16-0.22's. Since 0.54 the tab and CARDS parts run against the Link's stand-in only, and the sizes
are the six in the file.)

A local server serves the ROM and the current RAM dump to the real page. Its `window.Native` is a stand-in with
`devUsed()`. The test polls through `__test.poll()` after each new dump.

**states:**
- In play: no card and no tab.
- The epilogue:
  - the card opens itself and the panel;
  - each number equals the game's, worked out separately from the dump;
  - Dracula is defeated, and there is no DEV mark.
- MAP shows the ten maps; BACK returns.
- CLOSE holds through the credits and lets go after them, and THE END tab appears.
- The credits alone open a card again:
  - SAVE unsigned asks for a signature;
  - a signed card is kept and goes when the credits end.
- A card signed but not saved stays open after the ending; one left blank goes with it.
- The tab's card in play shows "the run so far", and only CLOSE ends it.
- CARDS shows the kept card read-only with its signature drawn, and a finger can't change it.
- The DEV mark appears when the host says a DEV option was used.
- **The Link** (`__late`, as `linkapp/ra.js` over RetroArch): a block not in poll() comes back empty until the next
  poll. The card opens with `partial` set, and the next poll fills in the game's own numbers.

**live:** every dump of the run in order, one poll each. The card opens once, at the epilogue, stays up through the
credits and is gone after them.

**bad** (0.20, `mkbadending.py`'s dumps): every dump in order, one poll each. It prints the game state, the area
and the card at each change, and shoots the card when it opens (`..\Renders\badend-0.20`). It checks that:
- the card opens;
- it calls it the bad ending;
- the heading it draws says THE BAD ENDING, not DRACULA DEFEATED (0.22; `ART.text` hooked);
- no two texts meet on it (0.22);
- it isn't up in play before;
- it's gone at the end;
- there are no page errors.

Then the flag a poll late (0.22). The first area-12 dump with story bit 15 cleared opens the card as the good
ending, and the real dump next turns it bad. A card signed and saved in between stays as it was.

**0.20/0.21 page, Dec 3: one check failed.**
- The card opened at the bad ending's scene (dump 5, f1800), with the panel, and closed itself at GAME OVER
  (state 6).
- But it was headed DRACULA DEFEATED: `snapshot()` called any ending in area 12 good.

**The 0.22 fix (`app.js` "THE END"):**
- **The ending:** `whichEnding(r)` reads story bit 15 (`r.story[0] & 0x8000`, already polled).
  - In the bad ending it's set from its area-12 scene until GAME OVER.
  - In every epilogue dump of `mkending.py`'s good ending it's clear (`0xC03F7FFE`).
  - The game sets it on the same frame the area becomes 12 (`badorder.py`). `endWatch` still turns an open,
    unsaved card from good to bad if the flag shows a poll later.
- **The heading:** THE BAD ENDING. It was "BRAUNER DEFEATED: THE BAD ENDING", which was wrong: in the bad ending
  the sisters are beaten, not Brauner.

**Last run (Dec 3, the 0.22 page): all 11 checks pass.**

**shapes:** four sizes:
- the lower display, 1100x960;
- ORIGINAL's top display, 1651x1080;
- DOMINUS's panel at 3x, 768x540 (768x696 until 0.61), fixed;
- the WIDE SINGLE SCREEN drawer at 3x, 768x1080.

At each, on the card and the MAP view:
- the field is at least 400x150 CSS px;
- the date sits beside it;
- the field, the date and all four buttons are in view;
- no two texts meet.

Pictures go to `..\Renders\endcard-0.16` (game art: they stay there).

Last run (Dec 2, 0.16): all passed. The fields measured:

| Size | Field (CSS px) |
|---|---|
| lower display | 858x240 |
| ORIGINAL | 1328x224 |
| DOMINUS | 528x168 |
| drawer | 528x252 |

## Numbers, checked against the game's own pause screens

These were checked on the 1000% save, saves 16524 and 21719, a new game, and a partial save poked to 987.00% (the
game shows a full castle as 1000.00%):
- play time;
- level, EXP and gold;
- MAP RATE.

MAP RATE uses the game's own formula (MapGetPercentExplored `0x02032DF0`). For each of the ten maps, the tiles with
either explored bit set, ×1000 ÷ that map's tile count, rounded down. The counts are a u16 table at arm9
`0x020BF914`. The total is the sum of the ten.

BOSSES counts bits 1-16 of `0x021119DC` (Dullahan to Death). Dracula's bit 17 is cleared after the credits, so a
finished file reads 16/16, and the heading says Dracula is defeated.

## Not covered

- **The bad ending** has been played in the driver only (Dec 3, `mkbadending.py`), from a finished save with its
  flags put back, not from a file that really took that path. The card says THE BAD ENDING since 0.22 (see "bad"
  above).
  - The code's old guess (credits without area 12) never happens: the bad ending has an area-12 scene and no
    credits.
  - Its BOSSES read 16/16 because the run starts from the 1000% save. A real bad-ending file has fewer.
  - What sets story bit 31 (the freed path) in a new game wasn't found.
- **Richter, Sisters, Old Axe Armor and the boss rush** read "<MODE> CLEARED", from the mode byte `0x02111F51`.
  None of these modes has been seen ending.
- **The Link** polls only while its panel is open. With the panel shut through an ending, the card can't open itself
  there.
- **The DEV mark** covers the app's session only: it clears when a game starts, so DEV used in an earlier session of
  the same file isn't marked.
- **Nothing has been seen on a device.**
