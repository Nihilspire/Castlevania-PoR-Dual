# Portrait of Ruin Dual: notes for the next session

Read `..\Claude Handoff\WHERE WE LEFT OFF.md` first, then this, `README.md`, `docs/widescreen.md` and
`RAM-MAP.md`. Playbook: `C:\Users\Jackson\Desktop\Claude\Dual Playbook\README.md`. The first DS project.

## What this is
One APK: *Castlevania: Portrait of Ruin* (USA, `ACBE`, SHA-1 `382602e3...`) on **SeedlessDS-Core**
(GPL-3.0-or-later, reconstructed from DraStic r2.6.0.4a), the play screen on the top display, the DS
upper screen with a slide-out Link panel (MASTERY / QUESTS / DROPS / TALK since 0.18) on the second display. The user
asked for: 1) widescreen of the play screen, 2) the slide-out panel with hidden info (mastery tracker,
quest checklist, drops by area).

## Layout
| Path | What |
|---|---|
| `RELEASE.md` (Dec 3) | The page for players, from the playbook's release README template; a draft, not published. Its top comment lists what's open before a release (which version, the quest hints' sources, the scan). Keep it in step with what the app does |
| `app/src/com/jack/pordual/` | `MainActivity` (host: screens, Presentation, input, menu `Host`, panel `LinkBridge` = `window.Native`), `Native` (JNI), `ScreenView`, `Ds` (keys, config bits), `Keymap` (0.21: which key does which of the 17 functions; plain Java, tested on the PC's JVM) |
| `app/assets/link/` | The panel: `por.js` (decodes the ROM: text, items, DNA, skills, quests, room entity lists; files by path; palettes; the 8 px font; bestiary pictures; sub-weapon sprite frames; conversations and dialogue portraits, 0.18), `art.js` (the game's menu pieces: frame, plates, text box and its back button, font; the portraits as canvases), `app.js` (the canvas UI). Look and sources: `docs/panel-art.md` |
| `app/assets/menu/` | Launcher and pause menu (plain HTML) |
| `native/` | `porjni.c` (JNI), `rom_plain.c` (the core's ROM reader, plain `.nds` only), `nowifi.c`, `host_stubs.c` + `host_libandroid.c` (desktop only), `drive.c` (desktop driver), `Makefile`, `jni.map`, `seedless-dual.patch` |
| `tools/` | `setup_toolchain.sh`, `build_native.sh`, `build_apk.sh`, `mkstubs_extra.py`, `make_icon.py`, `romcheck_apk.py`, `make_source_zip.py`, `drive.sh`, `gdbrun.sh`, `hangcheck.sh`, `ppm2png.py`, `armdis.py` (ARM9 disassembly from the ROM, capstone; run with `python3 -I`) |
| `tests/linktest.py` | The panel in headless Chromium from the real ROM and a RAM dump |
| `tests/widecheck.py` | Wide frames against the game's screen: middle identical, how much of each side is drawn, a contact sheet |
| `tests/linktest.py` (0.7) | Serves ROM ranges and RAM from a local server, so the page reads any file; `--card`, `--flip`, `--eval` |
| `tests/panelart/`, `tests/sprites/` | How the panel's art was found (VRAM dumps, matching, palettes, font) and the reference sprite decoders (`research/por-sprites.md`) |
| `tests/launcher/launchertest.py` (0.14) | The launcher's night-castle backdrop (`app/assets/menu/scene.js`, drawn in code, the family standard since 0.14) at 16:9 and 4:3: moving, asleep when hidden, no errors |
| `tests/textcheck/` shop scripts (0.14) | `mkshop.py` makes a RAM dump standing in a shop (state 8) holding the Long Sword and Moldy Bread; `items6.sh` checks the shop view at the four panel sizes (it runs copies in `~/por-work/show`; `items7.sh` runs the fixed one here). Owned item counts: from `0x02111BF8`, a nibble per item, low first, a block per kind since 0.18 (`RAM-MAP.md`) |
| `tools/make_icon.py` (0.14) | The adaptive icon in the family format (54-pixel grid, a gilded painting round a moonlit castle, DUAL or LINK): `app/res` and `linkapp/res`; Pixel Icon Lab projects in `tools/icon` |
| `tests/colour/` (0.13) | 3D colours: the core composed its native 3D line (red in the low byte) into the blue-first screen as it was, so every 3D texel had red and blue swapped through 0.12; fixed in `gpu2d/compose.c` (a swapped copy for display, capture keeps the original). Checks: drawn pixels against ROM palettes as is / swapped |
| `tests/textcheck/`, `linktest.py --textcheck=1` (0.12) | No two texts on the panel may meet: every text drawn, at the four panel sizes, three RAM dumps, every tab and quest (the user found MASTERY's overlapping on the Duo) |
| `tests/menutest.py` | The launcher's SETTINGS page in headless Chromium with a stand-in Host: SCREENS cycles, BORDERS only in WIDE; CONTROLLER BUTTONS (0.21): the 17 rows, pad moves, waiting, swap and cancel messages, reset, back, and the layout at four window sizes |
| `tests/keymap/` (0.21) | `keymap.sh` compiles `Keymap.java` + `Ds.java` + `KeymapTest.java` against `android.jar` (`--release 8`), runs them on the plain JVM (the KeyEvent constants are inlined), then `menutest.py`. Run it in place (it finds the project from its own path): `wsl -e bash '<por-dual>/tests/keymap/keymap.sh'`. Checks: defaults = 0.20's keys, swaps, refusals (BACK), pref round trip and bad prefs, an older pref growing new functions, a 20000-step fuzz |
| `tests/edges/` | Room edges and borders (0.4): walks, the stop-point and on/off checks, the border renders (`README.md`) |
| `tests/roomscan/` (0.15) | Every room of every area in WIDE with the DEV build (warp, hold, pan; 806 rooms, about 5 min on the PC), each wide picture checked against the game's screen and against the room's other screens (`sidetruth.py`), contact sheets to `..\Renders\roomscan-0.14`. `README.md`; results and faults: `docs/roomscan.md`. Rerun after any change to `wide3d.c`, `line.c` or `obj.c` |
| `tests/sizzle/` (0.15, 0.19) | The showcase reel (`Dual Playbook\11-showcase-reel.md`): `clips.py` (what each clip does, its length, the made-up save values; the band blank since the 12-03 reel, the files named by `name`), `game.py` (the DEV driver; THE END from `tests/endcard`'s state 6), `panel.py` (the real page from that moment's RAM; names any read outside the dumps), `menu.py` (the launcher / pause menu page with a stand-in Host), `compose.py` (the Duo's displays per SCREENS mode and R2 swap, the menus over the top display), `reel.py` + `duo_reel.py`. `film.sh all` about 6 min for 13 clips, `reel.py all` about 4 more; frames in `~/por-work/reel`; output `..\Sizzle reel renders <date>`. A second set, `MORE` (0.20, GIFs only): `SIZZLE_SET=more`, frames in `~/por-work/reel-more`, `reel.py gif`. `README.md` |
| `tools/build_dev_apk.sh`, `tools/make_dev_app.py` (0.15) | `Portrait of Ruin Dual X.Y DEV.apk`: `com.jack.pordual.dev`, "PoR Dual DEV", beside the release with its own saves; SETTINGS > DEV GOD MODE / DEV PHASE. The app copied and changed at build time, the library with `DEV=1` (`-DPOR_DEV`, `out/android-dev`); the release sources and build untouched. The desktop driver is always built with `-DPOR_DEV` |
| `docs/roomscan.md` | The DEV build (GOD/PHASE addresses, warp), the scan, the three side-pass faults it found and the 0.15 fix |
| `tests/roomend/` (0.20) | Room ends with 3D scenery in perspective (Dark Academy's walls; the showcase reel's clip 12): `walk.sh` (the fault as found), `endref.sh` (the game's camera held exactly at the wide camera's stop point, then 0-43 px nearer the end; `PRE=` enters from another room), `endcmp.py`, `colcheck.py` (per column, the game's frame against the wide picture), `endall.py` (both ends of many rooms in parallel), `kscan.py` (K per room and sector from a scan), `regress20.sh`. `README.md` |
| `tests/talk/` (0.18) | The TALK tab (`app.js` section "TALK", `POR.speeches`, `POR.portrait`): the game's rule for what TALK plays (arm9 0x02038D20, `README.md` there). The user's layout: the talk alone (no heard list, no text box, the back button in the page's corner), each speech with its portrait, Jonathan right, Charlotte left (mirrored); a random pick held until the room changes, the panel opens or TALK is tapped. `talk.sh` runs six cases in the driver (a dump, then TALK in the pause menu's fifth row); the page's pick must be the talk whose heard bit the game set, and the portraits must load on the right lines (`PAGE_ONLY=1`: the page alone, a minute). `textcheck.sh` checks the tab at four sizes (`linktest.py --textcheck` also fails a text meeting a portrait). ~4 min. Portrait format: `docs/panel-art.md` |
| `tests/textcheck/items7.sh` (0.18) | Held items are a block per kind (consumables 0x02111BF8, weapons 0x02111C2C, ... `RAM-MAP.md`); 0.14-0.17 read one run by global id, wrong for equipment. The shop dump (`mkshop.py`, fixed) lists the Long Sword held; the 1000% save's kinds per sort match the blocks |
| `tests/restart/restart.sh` (0.17) | QUIT TO TITLE then CONTINUE in one process (the user's crash on 0.16): the driver's `restart N [old]` quits the game, waits for the core's teardown, creates the core again (or not, as 0.16) and starts the game with state slot N; `vctx` prints the video context. Checks the context is live again, CONTINUE is where QUIT left off, both screens drawn; the old way crashes the driver too. ~5 min |
| `tests/endcard/` (0.16) | THE END card (`app.js` section "THE END", the playbook's end report). `mkending.py` plays the real ending in the driver from the 1000% save (fight automated with GOD/PHASE, then the epilogue, credits, logos and title), 52 dumps in `~/por-work/end/dumps`, about 25 min. `endtest.py` feeds them to the page: states, live, shapes, and the Link's late answer. `tabcheck.sh` runs the text check with THE END's tab. The bad ending (0.20 / 0.22): `mkbadending.py` (the sisters' flags put back, story bit 31 cleared; 16 dumps in `~/por-work/badend/dumps`, about 2 1/4 min), `endtest.py ROM BADDUMPDIR bad`, `badorder.py`. `README.md`. Run numbers and the map formula: `RAM-MAP.md` "The run's numbers" |
| `docs/widescreen.md` | The wide-render study: what's built, the 3D finding, the plan |
| `guideapp/` | **Portrait of Ruin Guide** (Dec 2): the panel's data over any running game (overlay like the Link, 0.2), no RAM (search, all enemies, places, quest ticks). The panel takes focus only while SEARCH / LCK is typed in. `guideapp/README.md`; build `tools/build_guide_apk.sh`; test `tests/guide/guidetest.py`. Uses `app/assets/link/por.js`, `art.js` and `app.js`'s `QUEST_HINTS` at build time |
| `linkapp/` | **Portrait of Ruin Link** (Dec 1): the panel alone over RetroArch (network commands, overlay permission). `linkapp/README.md`; build `tools/build_link_apk.sh`; test `tests/link/linkapp_test.py`. Change the panel in `app/assets/link` only: the Link copies it at build time |

## Build and paths
- WSL, user `nihilspire`. Scripts with LF endings, run as `wsl -e bash '<path>/script.sh'`.
- Core: `~/src/seedless-core-por`, a git worktree of `~/src/seedlessds/core` @ `ef1a4ba` with our patch.
  Regenerate the patch after any core change: `cd ~/src/seedless-core-por && git add -N src/gpu/gpu2d/wide.* && git diff -- src > <por-dual>/native/seedless-dual.patch`.
  Don't run `git diff` without `-- src`: `third_party/lua` is a copied submodule.
- Cache tree `~/.cache/por-dual-build` (`native`, `tools` symlinked). `make -f native/Makefile TARGET=host|android`, never `-C` (it follows the link to the spaced path).
- **No header dependencies in the Makefile:** after changing a core header or `gpu2d/wide.h`, delete the affected objects in `out/<target>/core/`.
- Android: clang `--target=aarch64-linux-android23` against Soul Blazer's sysroot copy, plus stub `libz`, `libOpenSLES`, `libGLESv2` (`tools/mkstubs_extra.py`). Plain C only: the core's C++ (Wi-Fi) is left out.
- Desktop driver: zig `aarch64-linux-gnu`, run under `qemu-aarch64 -L /usr/aarch64-linux-gnu` with our `libandroid.so` (ASharedMemory on memfd) on `LD_LIBRARY_PATH`: `tools/drive.sh`.
- Signing: `tools/pordual.keystore`, password in `tools/pordual.keystore.pass` (made 2026-11-30). Never print it. Back both up: a new key forces an uninstall that loses saves.
- **Don't set `android:extractNativeLibs="false"`** in the manifest: 0.2 failed to install with it (INSTALL_FAILED_INVALID_APK, "Failed to extract native libraries"; the phone only said "not a valid package"). Install with `adb install -r` to see the real error.
- Device: Retroid Pocket Duo, adb serial `4fec05c6`, `C:\platform-tools\adb.exe`. Screenshots: `adb shell screencap -p -d <id> /sdcard/x.png` then `adb pull` (PowerShell's `>` breaks binary output); top display `4630947039571902866`, lower `4630946671160541331`. Screenshots hold game art: `..\Renders\` only.

## Test material (`~/por-work`)
- `rom.nds`; `root/` (fresh), `ng/root/` (new game: state 1 name entry, 2 emblem, 3 forest in play, 4 a little further), `save<id>/` for each of the user's Action Replay saves (64 KiB + DeSmuME footer as `User/backup/rom.dsv`; `save35480` is a 1000% Jonathan save, hard mode, LV 50; state 1 at a Master's Keep save statue). `dumps/*.bin` are 4 MiB main RAM dumps.
- The title: 600 frames of logos, then Start x6, then A x3 loads file 1. New game: A types the name, Start, then draw a dot in the emblem (`touch 120 70 20`) and tap OK (`touch 124 131 8`), then A/Start through.
- Driver buttons: U D L R A B X Y T(start) E(select) Q(L) W(R). In the 1000% save B does nothing (custom controls?), L backdashes.
- Pictures hold game art: `..\Renders\` only.

## Architecture notes worth knowing before editing
- **The core runs its own loop**: `Native.run` blocks in `nds_load_rom` on the "core" thread until `Native.quit`; it paces itself (audio through the core's own OpenSL code). The UI thread pulls the finished screens each vsync (`Native.frame` -> `nds_screens_rgba` + the wide frame).
- **A quit tears the core down** (`mirror_fatal_reset_longjmp`): the main RAM unmapped, and the video context's
  picture pages freed and its mutex and condition variable destroyed (`gpu2d_worker_shutdown`). Only `nds_create`
  builds the video context (`video_out_gl_context_init`).
  - So every game after the first in a process needs `nds_create` again, as SeedlessDS does before each game
    (`attachSurface`).
  - `porjni.c` does it since 0.17. 0.1-0.16 crashed on CONTINUE / START GAME after QUIT TO TITLE (bionic:
    "FORTIFY: pthread_mutex_lock called on a destroyed mutex").
  - `Native.quit` clears `live` under a lock before asking the core to stop, and `frame` and `ram` read only while
    `live` is set.
  - The driver's `restart N` runs this sequence (`tests/restart`).
- **Gameplay is on the DS lower screen** (engine A, POWCNT1 swap clear); the map/status is the upper screen. The app shows the lower screen on top.
- **Files**: the core's posix layer (`SEEDLESS_ROOT` = `filesDir`): `system/` BIOS replacements, `game_database.xml` (ACB* entries only), `User/backup/rom.dsv` (battery), `User/savestates/rom_N.dss` (slots 1-4 the player's, 7 quick, 8 CONTINUE, 9 the core's autosave). Our patch makes the posix rename/delete real (they were stubs: states never left `_savestate_temp.dss`).
- **ROM reads for the panel**: `Native.rom(off,len)` base64 from `filesDir/rom.nds`; `por.js` translates RAM addresses (arm9: `0x4000 + addr - 0x02000000`; overlays through y9 + FAT). Text: pointer table in overlay 0 at `0x0221BA50`, strings in overlay 1 (2 for character names and events).
- **SCREENS (0.6, the `screenMode` pref): 0 ORIGINAL (map on the top display, the game on the lower, 4:3), 1 SWAPPED (game on top, 4:3), 2 WIDE (game on top, 16:9, the default), 4 WIDE SINGLE SCREEN (0.11: all on the top display, the 16:9 game filling it, a drawer DOMINUS's column wide that slides with `panelT` (Pane.drawer()), the tab on its edge; 0.12, the user's: the drawer is the panel alone, full height, and R2 (`swap` pref) shows the map full-screen in the game's place), 3 DOMINUS (0.9 as SINGLE SCREEN, renamed 0.10: all on the top display, the game left at 4:3 (4.5x since 0.11, 60% of the width), the panel always open top right, the map below it at 2x, by `dominusRects`; the panel page at 3x in both one-display modes (`LinkBridge.minScale`, the page's compact layout under 300 x 280 page pixels: plain tab plates, a 2-line text box, no back button where `fixed()`); `lowPane` empty: black on a second display, GONE on one; `setPanel` does nothing there (L2 dead, the user's rule) and the tab is hidden; the panel page draws at 2x in its 640-px column, `app.js` `resize`; this is the user's Dominus-style layout, not the playbook's slide-in SINGLE SCREEN). R2 = `swapScreens` (0.10, the user's; was fast forward, now unbound): ORIGINAL <-> SWAPPED by `screenMode`, WIDE and DOMINUS by the `swap` pref (WIDE: game on the lower display at 16:9; DOMINUS: game and map trade rectangles); `Host.setInt("screenMode")` clears `swap`. Since 0.21 every key goes through `Keymap` (pref `keyBinds`, "code:function,..."; SETTINGS > CONTROLLER BUTTONS): `dispatchKeyEvent` looks up the function and `act` does it; the trigger axes count as the L2/R2 keycodes; the five one-shot functions (PAUSE MENU, LINK PANEL, SWAP SCREENS, QUICK SAVE, QUICK LOAD) drop a second press within 250 ms (`shotAt`, a pad sending the trigger as key and axis; 0.10-0.20 had `l2Press`/`r2Press`). BACK is never bound: it always opens the menu (closing the panel first) and cancels a wait. A captured key's repeats and its release are swallowed (`swallow`). New functions go at the end of `Keymap`'s list: the index is stored in the pref.** `MainActivity.arrangeViews` moves the `game` and `map` ScreenViews and the Link panel + tab (always with the map) between `topPane` (the Activity window, with the menu over it) and `lowPane` (the Presentation, or beside on one display, where ORIGINAL = SWAPPED). Keys go through the Activity to the menu by JS, so no view needs focus. Moving views between the two windows is untested on a device (0.6).
- **Widescreen (WIDE: `MainActivity.WIDE_EXTRA` = 43 px a side, `Native.wide(extra, 1)`; 0.3-0.5 had OFF / 3:2 / 16:9)**: `docs/widescreen.md`. The core takes any `extra` up to 64 (`POR_WIDE_MAX_EXTRA`); the game patch's six words are worked out from it (`por_patch_words`, given `2*extra` since 0.4).
- **Room edges and borders (0.4)**: `docs/widescreen.md` "0.4". `gpu3d/wide3d.c` reads the room's layer structs (`RAM-MAP.md`) at the first 3D commit of each frame, works out the shift (wide camera minus the game's) and each layer's move in whole pixels, and feeds a third shadow (the middle) in frames with a shift; polygons move by their tag (attribute light bits: 2 layer, 1 world, 0 HUD stays); sprites (OAM) by priority since 0.8: 0 HUD and message boxes stay, 1-3 pickups lying in the room (the Change Cube) move with the room in play (`obj.c` `gpu2d_obj_scan_world`; 0.4-0.7 left them put, so they slid off their spot at room ends; check: `tests/edges/drop7.sh` + `cubecheck.py`). Backdrops (0.11, `docs/widescreen.md` "0.11", `tests/parallax/`): a far-plane 3D quad covering the DS screen (City of Haze's sky; `backdrop_run`) is mirrored into the side passes and never moves with the room; perspective runs (w != 4096, the 3D houses, tagged 0) move at room ends by a per-room factor learned from the game's frames (`persp_learn`: a sample per perspective run since 0.20; until learned they stay put); 0.20 keeps it per room and per sector (the word at +0xC of the room's metadata), and a room starts with its own or its sector's (`k_recall`; `docs/widescreen.md` "0.20", `tests/roomend`). Debug: `POR_WIDE_NOBACKDROP`, `POR_WIDE_NOPERSP`, `POR_WIDE_PERSPK`. `raster/workers.c` draws the middle whole and keeps the edge per destination frame (`por_wide3d_frame_edge`); `gpu2d/line.c` composes the middle line a third time, then the border on `out_l`/`out_r` columns (narrow rooms) or both sides on pages (game state not 2: the border if the previous frame was lit, else black; never the page's own art). Border styles (`por_wide_set_border`, app pref `borderMode`): 3 gilded, 1 stone, 4 room mirrored (2 edge carried on, 0 black: test only). Driver: `edges 0/1`, `border N`, `room` (layers), `wshot` prints the shift. Tests: `tests/edges/README.md`.
- **Short layers (0.15, `docs/roomscan.md`)**: DrawTiles puts no tiles past a layer's ends, so any layer narrower than
  the wide picture left the side black.
  - `edge_read_frame` reads each layer's width (+0x38) and marks the short ones.
  - A rate-0 layer one screen wide (Sandy Grave's sunset, the Nation of Fools / Burnt Paradise vortex) is mirrored at
    the screen edge like a backdrop.
  - `backdrop_run` takes a quad spanning the whole screen at any depth, plus the sky's other quads (Forgotten City's
    sky).
  - A moving layer that runs out at a room's end gets a `mirror_pass`: a second commit per side with only that layer,
    mirrored about its own end.
  - 0.20: a far layer (rate between 0 and 1) has tiles only to rate x (room width - 256) + 256, what the game's
    camera can show of it, not its declared width (Forest of Doom's 0.75 layers): `layer_capped` takes that as
    the right end, and `mirror_pass` moves the axis out to where the layer's own quads in the batch end, if
    further, so the mirror (drawn after, same depth) never fills the layer's transparent pixels (the Entrance's
    0.25 layer; check: `tests/roomend/regress20.sh`, n3 against 0.19).
  - `flip_quad` swaps the corners of a mirrored quad and moves s by one pixel's worth of the gradient: the DS samples at
    the pixel's left edge, so without it every tile seam shows a dark line.
  - Rerun `tests/roomscan` after a change here.
- **The core state for edges is per frame, not per line**: the edge read at the first commit after a swap; `por_wide3d_swap` files it with the finished bank; the 2D side finds it through the 3D frame it reads. Prove both: the game's own screens identical with `edges 0`/`1` (`offcheck.sh`) and the stop point exact (`refcheck.py`). Three parts in the patch: 2D side passes (`gpu2d/line.c`, `obj.c`, `wide.c`), 3D side passes from shadow geometry (`gpu3d/wide3d.c`, hooks in `poly.c` and `gxfifo.c`, drawing in `raster/workers.c`), and the drawing-only game patch (`frontend/cheats/engine.c` `por_wide_patch_frame`, called from `frontend/input.c` at each frame boundary). **Any code patch must be followed by `jit_cache_flush(arm9, 0x02000000)`**, or the recompiler keeps running the old code. Prove "off = unchanged" after any change: the game's screens with wide on and off must be byte-identical (`tests/widecheck.py` plus `cmp` of `shot` files).
- The driver's `shot` lags the finished frame by one; `wshot` is the newest. Compare a `wshot` with the `shot` taken one frame later.
- **Debug code** in the patch is behind `POR_HOST` (desktop only): `POR_WIDE_INFO`, `POR_WIDE_D0`, `POR_WIDE_NOWIN`, `POR_WIDE_REAL`, `POR_WIDE_FULLCOPY`, `POR_WIDE_FADE`, `POR_WIDE_POLY=from/every`, `POR_WIDE_OAM` env switches and the vertex counters. The driver's `peek` reaches main RAM only (OAM and I/O read as 0): print those from the core.
- **DEV code** is behind `POR_DEV` (the DEV APK and the desktop driver, never the release):
  - in `cheats/engine.c` `por_dev_frame`: GOD (`0x02208418` `sub r2,r2,r4` → `mov r2,r2`, HP `0x0211216C` held at max
    `0x0211216E`), PHASE (ApplyDamageToPlayer `0x0220837C` → `mov r0,#0; bx lr`) and HOLD;
  - `porjni.c` `Native.dev`;
  - the driver's `god`, `phase`, `hold`, `warp`, `settle`, `where` and `oam`.

  Check after any change: a release library rebuilt from the same sources has no `Native_dev` symbol and no `devGod`
  string (`tests/roomscan/apkcmp.py`).
- **qemu stall**: ~1 desktop start in 7 stalls after the memory-mirror setup; `drive.c` exits 3, `drive.sh` retries. Watch for a black screen at start on a device.

## Standing rules
- Bump `VERSION` in `MainActivity.java` on every delivered build; deliver `Portrait of Ruin Dual X.Y.apk` and `... source.zip` to the project folder.
- GPL core: the source zip goes with any APK shared beyond the user's devices.
- Game art never in chat or on a published page; renders in `..\Renders`. No tcrf.net.
- Not a git repo; no commits or pushes without the user's go-ahead.

## Open issues / next steps
00000000. **0.22 (THE END card in the bad ending says THE BAD ENDING; the user's "Yes, fix it") is built, not
   installed** (Dec 3; 0.19 is on the Duo).
   - **What it has:** 0.21 and 0.20. Only `app.js` "THE END" changed:
     - `whichEnding(r)`: story bit 15 (`r.story[0] & 0x8000`) means bad, else good. 0.16-0.21 took any area-12
       ending for good.
     - The bad heading is THE BAD ENDING (was "BRAUNER DEFEATED: THE BAD ENDING", never shown, and wrong).
     - `endWatch` turns an open, unsaved card bad if the flag shows a poll later.
   - **PC:**
     - `endtest.py ... bad` passes 11 of 11, and the good ending's full test passes;
     - the libraries are byte-identical to 0.21's.
   - **On the Duo:** nothing yet. The bad ending needs a file at the sisters' fight that doesn't free them.
0000000. **0.21 (SETTINGS > CONTROLLER BUTTONS: remap the buttons, the user's request) is built, not installed**
   (Dec 3; 0.19 is on the Duo). It includes 0.20's WIDE fix. In the launcher's SETTINGS and the pause menu's: 17
   rows (the 12 DS buttons, PAUSE MENU, LINK PANEL, SWAP SCREENS, QUICK SAVE, QUICK LOAD), pick one, press its new
   button; a button already in use swaps; BACK TO DEFAULTS. Defaults are exactly 0.20's keys. PC: `tests/keymap`
   (KeymapTest and menutest pass, layout at four sizes). On the Duo: that pressing a button while a row waits sets
   it (a pad's key, L2/R2 as trigger axes), that the menus follow the new buttons (A/START = choose, B/PAUSE MENU =
   back), that BACK cancels, and that the binding survives a restart.
000000. **0.20 (WIDE: no black at Dark Academy's and Forest of Doom's room ends) is built, not installed** (Dec 3;
   0.19 is on the Duo). The user's report from the 0.19 reel's clip 12. Two faults, both in `gpu3d/wide3d.c`:
   the walls and pillars (3D in perspective, two batches a frame) never had their K learnt (`persp_learn` now
   samples every perspective run; K kept per room and per sector, `k_recall`), and far layers' tiles stop at what
   the game's camera shows (`layer_capped`, mirrored at that end). PC: 90 room ends in 37 flagged rooms per column
   against the game's screens, 27 bad in 0.19, none now (`tests/roomend`); the scan, offcheck, n3, the Change Cube
   and City of Haze pass (`docs/roomscan.md` "0.20"). On the Duo: Dark Academy's room ends (through doors both
   ways), Forest of Doom 7:2:16's right end, and the speed there (one more 3D commit per side at those ends).
   Left as is: the first room of a sector entered at its very end shows the strip until the camera moves 8 px;
   Forest of Doom 7:0:5's scenery moves at several rates, so one K can't be right there. The showcase reel's
   clip 12 still steps around 8:0:3's end (refilm it with 0.20 if wanted).
00000. **0.19 (the tab row all plain plates; the user's report from ORIGINAL on the Duo) is on the Duo** (installed
   Dec 2 over 0.18, started with no crash, not seen on screen). At ORIGINAL's page width the scroll ends fit DROPS and TALK but not MASTERY and QUESTS;
   the tabs now always ask `ART.plate` for the plain plate. The Link gets it at its next build; the Guide's tabs
   already decide one look for the row.
0000. **0.18 (the TALK tab with portraits; held equipment read right) was on the Duo until 0.19** (installed Dec 2
   over 0.16, started with no crash, not seen on screen). It has 0.17's fix. On the Duo: the TALK tab against the pause menu's TALK (a new talk, then the next; a boss fight's own talk), the
   portraits' size and smoothing at 3x, the corner back button, and the shop view with weapons or armour held.
   Untested in the other modes (Richter, Sisters, Old Axe Armor), which may have no TALK. The Link (0.1 on the Duo,
   the 0.13 panel) and the Guide don't have the tab: the Link gets it at its next build.
   The tab's rule is a copy of the game's (`tests/talk/README.md`): if a later finding changes it, rerun
   `tests/talk/talk.sh`.
000. **0.17 (CONTINUE after QUIT TO TITLE fixed) was never installed; its fix is in 0.18 on the Duo** (0.16
   crashed there: the user's report). On the Duo: in a game, pause > QUIT TO TITLE, then CONTINUE, START GAME and a state load,
   each without restarting the app.
00. **0.16 (THE END card) was on the Duo until 0.18** (installed Dec 2 over 0.15; started with no crash, not seen on screen);
   its DEV APK is not installed. Untested anywhere:
   - the bad ending on a device. It was played in the driver on Dec 3 (`tests/endcard/mkbadending.py`): the card
     opens at its area-12 scene and closes at GAME OVER (state 6; no credits). Through 0.21 it was headed DRACULA
     DEFEATED. 0.22 reads story bit 15 (`whichEnding`) and says THE BAD ENDING;
   - the other modes' endings;
   - the card on a device: the signature by finger, the panel opening itself on the lower display, CLOSE held.

   Keep `poll()`'s RAM reads in step with `linkapp/ra.js` BLOCKS (`tools/build_link_apk.sh` stops otherwise; 0.16
   added the items block, missing since 0.14). The card's own reads (`snapshot()`) are outside poll on purpose: the
   Link answers them a poll late and the card reads again (`partial`).
0. **0.15 (room scan fixes, in 0.16 on the Duo); its DEV APK is not installed.** On the device:
   - the sunset, the vortex, Forgotten City's sky and the castle Entrance's left ends should fill both wide sides;
   - check the speed in rooms with a short parallax layer (one more 3D commit per side).
1. **Device check** (0.3 installed on the Retroid Pocket Duo `4fec05c6` Nov 30, ROM in `/sdcard/ROMs/NDS`; the user is playtesting 3:2 and reported the pause menu repeating at the sides, fixed in 0.5; 0.6 adds SCREENS ORIGINAL / SWAPPED / WIDE; 0.6 installed on the Duo Dec 1, opens and switches SCREENS in the launcher with no crash, not yet seen in play; 0.7, the panel in the game's art, installed Dec 1 (launched with no errors while the Duo slept; not seen on it yet); 0.8, pickups moving with the room at its ends (the user's Change Cube report), installed Dec 1 over 0.7, same (no crash, Duo dozing); 0.10 (DOMINUS, R2 swap) installed Dec 1 over 0.8, launcher seen on the top display, no crash; 0.11 (DOMINUS at 3x, WIDE SINGLE SCREEN, backdrops) installed Dec 1 over 0.10, same; 0.12 (no overlapping text, the drawer the panel alone, R2 the map there) installed Dec 1 over 0.11, same; 0.13 (3D colours: red/blue swap fixed in compose.c) installed Dec 1 over 0.12, no crash, Duo dozing; 0.9 never installed; 0.4 and 0.5 never installed). First on the device: each SCREENS mode, switching modes in the menu, the panel in ORIGINAL on the top display, touch on the game in ORIGINAL: sound, speed (0.4: a whole extra 3D frame at room ends), both displays, the panel's slide and touch, save states, CONTINUE, controller mapping (B didn't jump in the 1000% save under the driver: check the game's own button config). Then 16:9 as the default if wanted (`wideMode()` in `MainActivity`).
2. **Borders**: the user picks from `..\Renders\edges-0.4` (or on the device: SETTINGS > BORDERS); make that the default (`BORDER_STYLE` order in `MainActivity`). Then widescreen's remaining items (`docs/widescreen.md` "Next steps").
3. **The family's look**: the panel is in the game's own art since 0.7 (`docs/panel-art.md`); still to do: the launcher and pause menu (plain HTML), a quiet screen with the game's logo, and the element icons the game's enemy card shows (0.7 writes WEAK/RESISTS as words).
4. Panel: which character is controlled (for LCK), bestiary "drop seen" bits (item counts: done, a block per kind
   from `0x02111BF8`, 0.18). Owned skills are known since 0.7 (`0x02111A6C`, a 4-bit count per skill, `RAM-MAP.md`).
5. Playbook standards not in 0.1: SINGLE SCREEN layout setting, crash report, touch pad, NO SLOWDOWN. (Controller
   rebinding: done in 0.21, SETTINGS > CONTROLLER BUTTONS.)
