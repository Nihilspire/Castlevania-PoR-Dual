# PLANNER's tests (0.47)

The user: "Let's add the planner tab from Dawn of Sorrow and OoE to this game. Check to see interaction when a boss HP
bar is also up", then "One change in planner, let it start by tapping on a drop listed in the DROP tab instead of its
own tab". 0.52: "Let's make the TRACK auto pin to game screen. Remove the lowest menu and add the buttons needed for
tracking and reset to the large card of the monster inside. This eliminates some menuing": the planner view under the
enemy page is gone; TRACK on each drop's bar there, RESET and STOP beside BACK, and the app shows every target over
the game (no PIN).

What's tested: the count (`app/src/com/jack/pordual/TargetWatch.java`), the pin's place under the boss bars
(`BossBars.pinTop`, `pinLowest`, `osdTop(bars, pin)`), and the panel's side (`app.js` sections "DROPS' enemy page" and
"PLANNER": TRACK, RESET and STOP on the enemy page, the page's own count on the Link).

## planner.sh

Run in place: `wsl -e bash '<por-dual>/tests/planner/planner.sh'`. About a minute. `LASTKILL=`, `BOSS=`, `ROM=`,
`PICS=` (pictures, game art: `..\Renders` only).

1. `TargetWatchTest.java` on the plain JVM (no android.jar), 67 checks:
   - made-up memory: a kill counted at the read (every 4 frames), others' kills not, several at once, a count down
     or a rise over 8 in all (a load) counting nothing, 8 in all with 4 its (a spell through a crowd) counted; a copy
     got (GOT ONE AFTER n), kept through a load while still held, cleared once spent with the count going on; a load
     to fewer held taking that as the start; `loaded()` (60 frames of nothing), the title and GAME OVER (no reads, the
     jump back not counted), pause, a shop and the quest menu (counted); RESET, a restore from the preferences
     (CONTINUE's cases), `begin()`, STOP;
   - what's held: the bag, both players' gear (the sub-weapon slot is a skill, not an item), two rings, a skill owned;
   - Europe's addresses (0x3520 on), and Europe's memory read at USA's counting nothing;
   - the pin and the bars: no bars (top 4), a bar popping up (the pin slides down with it), three bars, the bottom one
     DEFEATED then fading (the pin slides up, under 1 DS px a frame, never over a bar shown whole), a top bar leaving,
     the fight over; 36,000 frames of random fights (bars coming, hit, beaten, going) where no frame has the pin over a
     bar shown whole or the OSD over the pin; the column at 256, 288, 308, 320 and 342 DS px;
   - the real dumps (`tests/lastkill`'s): enemy 71's, 68's and 67's kills each counted as the game's own count has
     them; k05, the new game's forest, k06 (two loads) counting nothing; the 71 boss fight dumps all in a game by the
     state byte.
   - Modes: `--seq G IDS DUMP...` (a count over dumps, for `plantest.py`), `--held DUMP`, `--pinframes` (for
     `pinrender.py`).
2. `plantest.py` (headless Chromium, real pointer taps; 0.52's flow):
   - a card tapped opens its enemy page (`drawEnemy`); TRACK on enemy 71's drop makes it the target at once, the page
     staying, BACK, RESET and STOP on it (no planner, no PIN), the help saying it's counted (and on the Dual shown over
     the game); the target's bar edged in gold on the page and on the cards (read from the canvas); the tracked drop
     tapped again keeps the count; the page's BACK to the cards (the card still picked, no drop areas on the cards);
   - another enemy's page while counting: TRACK, no RESET or STOP, the help naming what's counted; TRACK there: the new
     target from 0 at once; RESET; STOP (no target, the page kept, TRACK back); TRACK again; the DROPS tab: the cards;
     MASTERY and back keeps the page; a boss fight taking the panel and giving the page back;
   - the Link's (no `Native.plan`): the odds against `POR.dropPct` (avg 100 / p, nine in ten by n with
     (1 - p)^n <= 0.1, best first); its own count over 38 polls (k05-k30, a rewind, another file, the title, made-up
     kills, a copy got and spent, 9 at once, 8 with 4 its) equal to `TargetWatch`'s over the same dumps; a reload;
   - the Dual's (`Native.plan`, `planSet`, `planReset`, `planInfo` stood in for; 0.47-0.51 also `planPin`): what
     `planSet` hands over (g, name, the best odds' line, its enemies), nothing else asked of the app, the app's count
     shown and none of the page's own, the odds handed again once when LCK changes, RESET, STOP (g -1).

## pinrender.py

`python3 tests/planner/pinrender.py CLASSDIR OUT.png`: a sheet of the pin with the boss bars at 4:3, 3:2 and 16:9
through eight moments of a made-up fight played by the real `BossBars` (`--pinframes`), drawn as `ScreenView` draws
them in the Duo's Roboto, the OSD at the fight's start. The game picture is a plain stand-in: no game art.
`..\Renders\planner-0.47\pin-with-boss-bars.png`.

## Elsewhere

- `tests/linktest.py --tabs=...,enemy` (and `textcheck.sh` by default): every ordinary enemy's page, half with the
  longest-named drop tracked elsewhere (TRACK on each bar), half with one of its own drops tracked (TRACKING: KILLED
  or GOT ONE AFTER at 99999; RESET and STOP present only then); text that meets or runs past the edge fails.
  0.47-0.51's `--tabs=...,plan` (the planner view) now only prints that the view is gone.
- `tests/tabtap/tabtap.py`: each drop's tap area on the enemy page 48 dp or more, a 5 dp wobble on it tracking it,
  BACK, RESET and STOP 48 dp or more, STOP, a drag from a drop tracking nothing, the DROPS tab and BACK going back.

## Not seen on the PC

The pin as Android draws it (only its place runs here, and the render redraws it), the count on a device's frames
(and its cost: 4 JNI reads every 4 frames), the drop taps by finger, the preferences across a restart, a state loaded
from the pause menu and the launcher while counting. 0.52: the pin coming up at TRACK and going at STOP with the panel
open, and a target kept from 0.47-0.51 without PIN shown from the first start.
