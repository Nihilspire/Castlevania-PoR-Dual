# tests/launcher

The launcher and pause menu (`app/assets/menu`: `index.html` over `scene.js`'s night castle) in headless Chromium
with a stand-in for the app's `Host` bridge. Run in WSL from `por-dual`.

| File | What |
|---|---|
| `launchertest.py OUTDIR` (0.14) | The night-castle backdrop at 16:9 and 4:3: it moves, it stops while the menu sleeps, no page errors. The pictures are the app's own drawing |
| `renderpages.py OUTDIR [--apk APK]` (Dec 9, at 0.35) | A PNG of each page at the Duo's top display, 1920 x 1080 (below), and `OUTDIR/README.md` listing them |

## renderpages.py

```
python3 tests/launcher/renderpages.py "<project>/Renders/launcher-0.35" --apk "<project>/Portrait of Ruin Dual 0.35.apk"
```

- **The page:** with `--apk`, the APK's own `assets/menu`, unpacked to `~/por-work/launcher/menu-X.Y`. Without it,
  the source tree's `app/assets/menu`. It prints whether each file matches the source tree. The footer's version is
  the APK name's, or `MainActivity`'s `VERSION`; `--version` overrides it.
- **Moving between pages:** the page's own keys (`window.pad`, as `MainActivity` sends them). A row is picked by
  pressing down until it is selected.
- **The thirteen pages** (since 0.54 two with SIGNED CARDS; since 0.58 twenty: SETTINGS' pages and DELETE's SURE? too; since 0.60 twenty-two: LINK PANEL: OFF and the pause menu then):
  - the launcher: first run with no ROM; with a ROM; SAVE STATES; LOAD's SURE?;
  - SETTINGS; CONTROLLER BUTTONS, idle and waiting for a key; RETROACHIEVEMENTS off;
  - the pause menu; its SAVE STATES; ACHIEVEMENTS at the top and at the UNLOCKED group; RETROACHIEVEMENTS on and
    logged in.
- **Stand-ins, never a player's own data:**
  - the Europe ROM;
  - three save states with made-up dates. Their pictures are frames of the 0.34 GIFs (`~/por-work/reel-34`, clips
    21-23), cut to RGB565 as `Native.stateShot` keeps them;
  - RetroAchievements logged in as `PLAYER`, with RA's public set 9407 and the reels' made-up unlocks
    (`tests/sizzle/clips.py`; the set and badges in `~/por-work/reel-new/ra`);
  - the default buttons, as `tests/menutest.py` has them.
- **Font:** Roboto, the Duo's sans-serif. The page names Trebuchet MS and DejaVu Sans, which Android doesn't have,
  so the script maps Trebuchet MS to `~/por-work/reel-new/fonts/Roboto-Regular.ttf` (pulled from the Duo for the
  reels). Without that file it says so and the PC's sans-serif is used. At 0.35 the launcher render matched the
  Duo's own screenshot (`Renders\device-0.35`).
- **The same each run:** Playwright's clock is stepped and `Math.random` seeded, so the night castle is drawn the same
  way every time.
- **It fails on:** a page error; a picture that didn't load; a page without the text it should show; the footer
  without the version; a picked achievement out of the list's view.
- **Not covered:**
  - the app's LOG IN box (an Android dialog);
  - PICTURE's rows in the other SCREEN LAYOUTs (no BORDERS outside the WIDE modes);
  - a login that is running or has failed;
  - the menus on a 4:3 or single screen (the Konkr).
- **About 20 s.** The pictures hold game art and RA's badges, so OUTDIR goes under `..\Renders` only.

Last run (Dec 9): 0.35, 13 of 13 pages, PASS, to `..\Renders\launcher-0.35`. A second run to `~/por-work/launcher/again`
gave byte-identical pictures, all 13. The clock is paused before the page loads: pausing it after a real-time wait
let the castle run a varying number of frames.
