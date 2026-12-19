# The other modes (0.56)

The user: "The alt modes unlocked after beating the game with certain requirements all don't have items drops, talk
mechanic, mastery, etc. Would it be possible to switch over LINK to a timer and maybe some other things for those modes?
Also Sisters requires touch controls. Would it be possible, ONLY in sisters mode to have DUEL draw a cursor on game screen
that can be controlled with right stick, that would simulate touch when R is press?" (the study:
`..\research\alt-modes.md`), then "Go ahead with alt modes".

What it is in the app:
- `RunWatch.java` reads the mode and the run on the game's frames: when each boss fell, the best run of each mode. Kept in
  the preferences (`runs`). Its class comment has the rules.
- The panel (`app/assets/link/app.js`, "RUN", "ENEMIES", "MAP") gets it through `Native.run()`. In Richter & Maria's, the
  Sisters' and Old Axe Armor's modes its tabs are RUN, ENEMIES and MAP, in Boss Rush RUN alone. Without `Native.run` (the
  Link) RUN shows the clock and the bosses beaten, with no splits.
- `SisterCursor.java` moves the Sisters' cursor with the right stick and makes the touch R stands for. `MainActivity`
  `cursorFrame()` feeds it and gives its touch to the core; `ScreenView.drawCursor` draws it.

## Files

| File | What |
|---|---|
| `altmode.sh` | The two JVM tests, then the page. Run in place: `wsl -e bash '<por-dual>/tests/altmode/altmode.sh'`, about two minutes; `JVM_ONLY=1` a few seconds |
| `RunWatchTest.java` | RunWatch over made-up memory on both ROMs' addresses (a run from its first second to the end, loads, rewinds, the title, other slots, new files, every boss's bit, DEV options, a best kept and beaten, Boss Rush's three courses as each party, prefs there and back, bad prefs), then the dumps. `--json DUMP [EU]` prints what the app would say of one; `--seq DIR...` runs a real ending dump by dump |
| `SisterCursorTest.java` | The cursor's speed at any frame rate, the screen's edges, taps, holds and strokes for both sisters, the gap between two touches, which axes are a pad's right stick. `--track WHO X Y MS` prints the touch a press of R makes, a line a frame |
| `sistouch.py [eu]` | Those very touches given to the game in the driver, aimed at Astarte, 12 times each. Stella: no touch 0 hits, a touch held still 0, the stroke a tap of R makes 12. Loretta: no touch 0, a tap's touch 12. The same on the Europe ROM. A minute and a half |
| `altpage.py ROM DUMPDIR [PICS]` | The panel in headless Chromium: the tabs per mode, the clock, splits and gaps, a new best, ENEMIES and an enemy's page without drops, MAP, Boss Rush as each party, the boss page's clock and each party's own hints, five panel sizes; then the three real endings (`ENDS=`): the card opens as the epilogue starts, with the run's own time and best, and stays through the credits |
| `mkend.py` | Plays those endings in the driver and dumps the RAM along the way: `~/por-work/altmode/end`, about 10 minutes |
| `nestbits.py` | Which bit of 0x021119DC each of the Nest of Evil's bosses sets, by winning each fight |
| `altfilm.py` | The fights whose hints name Jonathan or Charlotte, filmed as the others: `app.js` `ALT_TIPS` says only what these showed. Sheets in `..\Renders\alt-modes` (game art, local only) |

`linktest.py --tabs=run,foes,map,boss,enemy` with one of the dumps checks the pages' text, the widest times there are among
it; `DUMPS=~/por-work/alt RAMS="richter sisters axe rush" TABS=run,foes,map,boss,enemy textcheck.sh` at every size.

## What they need (`~/por-work`, never in the tree)

- `alt/root`: the 1000% save (`save35480`), whose SELECT DATA holds a finished Sisters file (slot 3), Richter (4) and Old Axe
  Armor (5), with states 1 Jonathan, 2 the Sisters, 3 Richter, 4 Old Axe Armor, 7 Boss Rush's first room. `alt/eu_root`: the
  same file for the Europe ROM, no states (walk: the title, SELECT DATA, down twice, A; `run 120` between the A presses).
- `alt/jon.bin`, `richter.bin`, `sisters.bin`, `axe.bin`, `rush.bin`: 4 MB RAM dumps from those.
- `POR_BUILD=`: the driver's build, with `stylus` (0.55 on).

## What they taught

- **The other modes' epilogue is not area 12.** It's a room of the castle's own, area 0 sector 12 (the main game's: area 12).
  About 1,400 frames after True Dracula falls it clears his bit and the pair's, so the card counts those two as beaten.
- **Story bit 15, which means the bad ending in the main game, is set all through these modes.** They have one ending.
- **The Nest of Evil's bosses come back with their bit set**, all but the Doppelganger, so setting a bit first doesn't show
  whose it is: only winning does. Balore to Abaddon 19-23, the Doppelganger 25, the trio and the second Creature pair none.
- **The Nest's Doppelganger has 2000 HP + twice the player's max HP** (4000 at the 1000% save's 1000), so Richter's had a
  wrong full bar. It fights as Maria in Richter's mode, as an Old Axe Armor in his, and is Stella and Loretta in theirs.
- **Boss Rush takes any file**, so it can be played as any of the four: bests are kept for each.
- The driver's `poke` takes hex: `0x%x`, never `%d`.

**Only a device shows:** the right stick's axes and feel, R as the touch, the cursor over the game, the pages on the lower
display, bests kept over a restart.
