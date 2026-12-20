# tests/status

The game's status page beside its map (0.61: DOMINUS with the LINK panel off). How the game draws it: `research/select-page.md`.

```
wsl -e bash '<por-dual>/tests/status/status.sh'          # about 2 minutes; MAKE=1 captures the game's pages anew
```

| File | What |
|---|---|
| `StatusPageTest.java` | `StatusPage.java` on the PC's JVM, made-up memory on USA and Europe: when there's a page to show (in a game, main mode only), SELECT kept from the game in play and left to it in menus, the app's own SELECT when the game is on its status page, never while the game wouldn't take it. `--seq SHIFT DUMP...`: what it does over the driver's dumps |
| `selectcheck.py` | The real game in the driver, USA and Europe: the app's press brings the map back; `StatusPage` over that memory presses at the right frame and then leaves it alone; the pause menu keeps the page; the Sisters', Richter's, Old Axe Armor's modes and the Boss Rush have none |
| `mkstates.py [usa\|eu] [N]` | The game's own page in N states (who leads, gear, stats, ailments, the last enemy and what's known of it), the screen beside its memory, to `~/por-work/status` |
| `statustest.py [usa\|eu] [SHEET.png]` | `status.js` draws each state from that memory and the ROM: the same as the game's screen, pixel for pixel |
| `statuspage.py [OUTDIR]` | The panel's page in headless Chromium with the status page in its place, at the Duo's, the Pocket S's and the Konkr's sizes: it fills its rectangle, follows the memory, is drawn again only when something changed, asks the app for nothing else, smooths with the DS screens, and gives the panel back |

Last run (Dec 19): all passed; 60 of 60 USA and 24 of 24 Europe states the same to the pixel.

Game memory and pictures: local only. Where the page goes on the display: `tests/layout`.
