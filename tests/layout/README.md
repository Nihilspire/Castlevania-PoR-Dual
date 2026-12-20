# tests/layout

Where everything goes on the screens: the game, the map, the LINK panel, the pull tab and the menu, in every SCREEN LAYOUT (0.60).

```
wsl -e bash '<por-dual>/tests/layout/layout.sh'
BASE=~/por-work/src60/MainActivity.java bash tests/layout/layout.sh     # and against an older release
```

- `mkharness.py` copies the layout code out of `MainActivity.java` as it is, by name (`MEMBERS`; a name with `?` may be missing in an
  older release), into a class `Act`. `Fakes.java` is just enough of Android's views for it: rectangles, visibility, order, layout passes.
  So the test runs the app's own code, not a copy of its rules. `TabBox.java` is the app's.
- `LayoutTest.java` opens it on the Duo (two displays and one), the Konkr, the Pocket S, a 4:3 and a square screen; no layout picked and each of
  the five; R2; the drawer slid in five steps; BACK; the pause menu; a second display added and taken away.
  - **LINK PANEL: OFF:** the panel never shows and its page hears nothing; in WIDE SINGLE SCREEN the other DS screen is in the drawer, over the
    one that fills the display and under the tab and the menu, at a whole number of pixels, its touches its own; elsewhere both DS screens
    show and nothing slides; turned on again, all is as if it had never been off.
  - **DOMINUS** (0.61): the map and the panel in the column's halves, the map above; with the panel off the game and two pictures of half its size,
    edge to edge, the status page below; with no status page the map alone, halfway down; R2 in each.
  - **LINK PANEL: ON** (`dump`, with `BASE=`): a line per state, the same as the older release's. DOMINUS is left out against a release
    from before 0.61, which had it the other way round.
- `MA=<file>` tests another copy of `MainActivity.java`: break something on purpose and see the test fail.
- **Not here:** drawing (the gold edge, the tab), touches, the WebView, real slides in time.
