# Portrait of Ruin Dual: notes for the next session

Read `..\Claude Handoff\WHERE WE LEFT OFF.md` first, then this, `README.md`, `docs/widescreen.md` and
`RAM-MAP.md`. Playbook: `C:\Users\Jackson\Desktop\Claude\Dual Playbook\README.md`. The first DS project.

## What this is
One APK: *Castlevania: Portrait of Ruin* (USA, `ACBE`, SHA-1 `382602e3...`; since 0.27 also Europe, `ACBP`, SHA-1
`26fe05fa...`) on **SeedlessDS-Core**
(GPL-3.0-or-later, reconstructed from DraStic r2.6.0.4a), the play screen on the top display, the DS
upper screen with a slide-out Link panel (MASTERY / QUESTS / DROPS / TALK since 0.18) on the second display. The user
asked for: 1) widescreen of the play screen, 2) the slide-out panel with hidden info (mastery tracker,
quest checklist, drops by area).

## Layout
| Path | What |
|---|---|
| `RELEASE.md` (Dec 3) | The page for players, from the playbook's release README template, in the user's words (keep them; spelling fixed at the release). Published Dec 3 as the GitHub repo's `README.md` and the v0.22 release's text. Keep it in step with what the app does; its version, file names (GitHub's, with dots) and source line change with each release |
| GitHub (Dec 3) | **`Nihilspire/Castlevania-PoR-Dual`**, public, the Dual only (the user: "Only include DUAL for now"). Release `v0.22` "Portrait of Ruin Dual 0.22 - Initial Release": `Portrait.of.Ruin.Dual.0.22.apk` and `.source.zip`. `main` is one commit per release of the public tree, author `Nihilspire <105610416+Nihilspire@users.noreply.github.com>`; never push this folder itself. **v0.24 (Dec 4, the user's "Push as a new release on github. Trim the release notes to only include new features")**: "Portrait of Ruin Dual 0.24", the body only the new features since 0.22 (`..\GitHub release notes 0.24.md`), assets `Portrait.of.Ruin.Dual.0.24.apk` and `.source.zip`, checked by download. **v0.26 (Dec 4, the user's "Push 0.26 to git hub release. Relase notes only include whats changed from last release")**: "Portrait of Ruin Dual 0.26", Latest, commit `fb94829`, notes = only what changed since v0.24 (`..\GitHub release notes 0.26.md`), the tree from the 0.26 source zip as built (not remade, so the day's later notes stayed out), checked by download. **v0.31 (Dec 4, the user's "Push to github. Follow release note, listing only what changed from last release build")**: "Portrait of Ruin Dual 0.31", Latest, commit `955a44a`, notes = only what changed since v0.26 (`..\GitHub release notes 0.31.md`: the Europe ROM, softcore RA, ACHIEVEMENTS, badges, progress with states, the internet permission), the tree from the 0.31 source zip as built (README = `RELEASE.md` as it was at the push), the same APK as on the Duo, both assets checked by download. **v0.32 (Dec 5, the user's "Push 0.32 to github, with release notes stating color bug fixed for 2d and 3d")**: "Portrait of Ruin Dual 0.32", Latest, commit `de9362d`, notes = only the colour fix since v0.31 under "Fixes" (`..\GitHub release notes 0.32.md`), the source zip made again after `RELEASE.md` went to 0.32, the same APK as on the Duo, both assets checked by download. **v0.35 (Dec 6, the user's "Publsih newest apk, follow release note structure of just listing whats changed since last public release")**: "Portrait of Ruin Dual 0.35", Latest, commit `8f1fa31`, notes = only what changed since v0.32 (`..\GitHub release notes 0.35.md`: New features HIGHLIGHT LAST KILL and HELD DROPS IN GREEN, Fixes the save state pictures), `RELEASE.md` at 0.35 (the DROPS line, the two SETTINGS rows, a known issue for pre-0.33 state pictures) and the source zip made again after it, the same APK as on the Duo, both assets checked by download. **v0.37 (Dec 9, the user's "Update GitHub release")**: "Portrait of Ruin Dual 0.37", Latest, commit `528ec9e`, notes = only what changed since v0.35 (`..\GitHub release notes 0.37.md`: New features SAVE FILE import and export, save states after an import, WIDE fitting the screen's shape), `RELEASE.md` at 0.37 (title, file names, RetroArch's `.srm` in the SAVE FILE line) and the source zip made again after it, the same APK as on the Duo (`5d9a34e8...`), both assets checked by download; the tree scanned against v0.35 (personal paths, serials, names: the same counts). **v0.42 (Dec 10, the user's "Yes build, then push to github")**: "Portrait of Ruin Dual 0.42", Latest, commit `9ddd5eb`, notes = only what changed since v0.37 (`..\GitHub release notes 0.42.md`: boss HP bars, the boss page and its checked hints, BOSS HELP, LINK PANEL, one-screen devices; fixes doors and drops in WIDE, 3D enemies in WIDE), `RELEASE.md` at 0.42 (title, file names), the APK as built (`78ceac51...`, on no device), both assets checked by download; the tree scanned against v0.37 (the same counts). Next release: bump, build, `make_source_zip.py --force`, update `RELEASE.md` (title, the two file names), `bash tools/make_public_tree.sh X.Y ~/por-release/tree-X.Y` (a new folder: the script deletes its out-dir, and `~/por-release/tree` is the git checkout), then in `~/por-release/tree`: delete all but `.git`, copy the new tree in, `git add -A`, commit with `-c user.name=Nihilspire -c user.email=...` (no git identity is set in WSL), a lightweight tag `vX.Y`, push `main` and the tag, `gh release create vX.Y --verify-tag --notes-file` with the APK and `tree-X.Y.zip` under GitHub's names (dots). Release bodies show every line break: one line per bullet. `gh` is signed in under WSL only; push with `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push` |
| `app/src/com/jack/pordual/` | `MainActivity` (host: screens, Presentation, input, menu `Host`, panel `LinkBridge` = `window.Native`), `Native` (JNI), `ScreenView`, `Ds` (keys, config bits), `Keymap` (0.21: which key does which of the functions, 18 since 0.23 with FAST FORWARD, 19 since 0.24 with REWIND; 0.23: the COMBO KEY and the combos, 4 since 0.24; plain Java, tested on the PC's JVM), `Ra` (0.28: RetroAchievements' Java side, plain Java behind three small interfaces (`Core` = the `Native.ra*` calls, `Store` = prefs, `Ui` = cards and the menu): the login, the set per game, the event cards, the `ra-net` thread and `send()` (HTTPS); tested on the PC's JVM by `tests/ra/jvm`), `BossWatch` + `BossBars` (0.38: BOSS HP's reading and its bars' timing and place, plain Java, `tests/boss`) |
| `app/assets/link/` | The panel: `por.js` (decodes the ROM: text, items, DNA, skills, quests, room entity lists; files by path; palettes; the 8 px font; bestiary pictures; sub-weapon sprite frames; conversations and dialogue portraits, 0.18), `art.js` (the game's menu pieces: frame, plates, text box and its back button, font; the portraits as canvases), `app.js` (the canvas UI). Look and sources: `docs/panel-art.md` |
| `app/assets/menu/` | Launcher and pause menu (plain HTML) |
| `native/` | `porjni.c` (JNI), `rom_plain.c` (the core's ROM reader, plain `.nds` only), `nowifi.c`, `host_stubs.c` + `host_libandroid.c` (desktop only), `drive.c` (desktop driver), `Makefile`, `jni.map`, `seedless-dual.patch`; since 0.28: `ra.c` + `ra.h` (RetroAchievements, softcore), `rajni.c` (its JNI, apart from `porjni.c` so the PC's JVM test builds it) and `rcheevos/` (v12.3.0, MIT, the parts `rc_client` needs) |
| `tools/` | `setup_toolchain.sh`, `build_native.sh`, `build_apk.sh`, `mkstubs_extra.py`, `make_icon.py`, `romcheck_apk.py`, `make_source_zip.py`, `make_public_tree.sh` (Dec 3: the GitHub copy from a source zip, Dual only, README = RELEASE.md, DEVELOPMENT.md = README.md, LICENSE; refuses keys, ROM files and pictures outside the icons), `drive.sh`, `gdbrun.sh`, `hangcheck.sh`, `ppm2png.py`, `armdis.py` (ARM9 disassembly from the ROM, capstone; run with `python3 -I`) |
| `tests/linktest.py` | The panel in headless Chromium from the real ROM and a RAM dump |
| `tests/widecheck.py` | Wide frames against the game's screen: middle identical, how much of each side is drawn, a contact sheet |
| `tests/linktest.py` (0.7) | Serves ROM ranges and RAM from a local server, so the page reads any file; `--card`, `--flip`, `--eval` |
| `tests/panelart/`, `tests/sprites/` | How the panel's art was found (VRAM dumps, matching, palettes, font) and the reference sprite decoders (`research/por-sprites.md`) |
| `tests/launcher/launchertest.py` (0.14) | The launcher's night-castle backdrop (`app/assets/menu/scene.js`, drawn in code, the family standard since 0.14) at 16:9 and 4:3: moving, asleep when hidden, no errors |
| `tests/launcher/renderpages.py` (Dec 9, at 0.35) | A PNG of every launcher and pause menu page (13) at the Duo's 1920 x 1080, from an APK's own `assets/menu` (`--apk`) or the source tree's, moved with `window.pad`, a stand-in Host (Europe ROM, made-up states with 0.34 GIF frames, RA as PLAYER with set 9407), Roboto from `~/por-work/reel-new/fonts`; fails on page errors, unloaded pictures, a page missing its text. ~20 s. Output `..\Renders\launcher-X.Y` with a README. `tests/launcher/README.md` |
| `tests/textcheck/` shop scripts (0.14) | `mkshop.py` makes a RAM dump standing in a shop (state 8) holding the Long Sword and Moldy Bread; `items6.sh` checks the shop view at the four panel sizes (it runs copies in `~/por-work/show`; `items7.sh` runs the fixed one here). Owned item counts: from `0x02111BF8`, a nibble per item, low first, a block per kind since 0.18 (`RAM-MAP.md`) |
| `tools/make_icon.py` (0.14) | The adaptive icon in the family format (54-pixel grid, a gilded painting round a moonlit castle, DUAL or LINK): `app/res` and `linkapp/res`; Pixel Icon Lab projects in `tools/icon` |
| `tests/colour/` (0.13, 0.32, 0.33) | Colours. **0.33: save state pictures are packed by the core at the save (`frontend/video_out.c` `a565`, RGB565 red on top as `porjni.c` stateShot reads it), red from the low byte; through 0.32 from the third (`check33.sh`, the driver's `stshot`).** Any new path that turns screen pixels into colours needs the same check. **0.32: the composed screens are red in the low byte, 2D and 3D alike; `nds_screens_rgba` (`core/nds_api_video.c` `from_screen`, upstream's `from_bgra`) and `gpu2d/line.c` `wide_rgba` hand them out as they are, and the 3D is composed as it is.** Through 0.31 both swapped red and blue on the way out, so every 2D colour was wrong (the HP bar blue, the name entry's gold frame blue, the Change Cube orange); 0.13 had swapped only the 3D back in `compose.c`. `POR_OLD_COLOURS=1` (desktop) draws the 0.13-0.31 way. `check32.sh`: 2D against palette RAM (`vdump`, `palcheck.py`), 3D against ROM palettes (`tint5.py`, `tint8.py`). Check any colour change against both, and pictures made before 0.32 (renders, the showcase reels and GIFs) have 2D colours swapped |
| `tests/textcheck/`, `linktest.py --textcheck=1` (0.12) | No two texts on the panel may meet: every text drawn, at the four panel sizes, three RAM dumps, every tab and quest (the user found MASTERY's overlapping on the Duo). 0.27: `ROM=~/por-work/eu/eu.nds DUMPS=~/por-work/eu/dumps RAMS="eu_keep eu_newgame eu_play"` for Europe. 0.40: a fifth size, the Konkr's drawer, `512x640 --minscale=2`; `SIZES="spec;spec"` runs only those (e.g. `SIZES="384x448 --minscale=2 --fixed=1"`, DOMINUS on the Konkr) |
| `tests/menutest.py` | The launcher's SETTINGS page in headless Chromium with a stand-in Host: SCREENS cycles, BORDERS only in WIDE; CONTROLLER BUTTONS (0.21): the rows, pad moves, waiting, swap and cancel messages, reset, back, and the layout at four window sizes; 0.23: 22 rows, the COMBOS column (moves, wait message, refused key, new COMBO KEY), the layout while a combo waits at five sizes; 0.24: SETTINGS > REWIND ON / OFF and its pref, 24 rows (REWIND NONE, the L3 & X combo); 0.28 RETROACHIEVEMENTS; 0.29 ACHIEVEMENTS (88 made-up rows, made-up PNG badges in a temp folder; prints the path of a screenshot of the page); 0.34 HIGHLIGHT LAST KILL and HELD DROPS IN GREEN; 0.37 SAVE FILE (the page, CONTINUE's and LOAD's questions for states older than the save; the stub's `__canContinue`, `__continueOld`, `__slots`, `__saveFile`, `__calls`); 0.38 SETTINGS > LINK PANEL (the page `panel`: TAB SIZE, HIGHLIGHT LAST KILL, HELD DROPS IN GREEN, BACK; `to_panel()`) and BOSS HELP (pref `bossHelp` 0-2; HP BAR AND HINTS since 0.39), SETTINGS 9 rows in WIDE, 8 elsewhere |
| `tests/boss/` (0.38) | BOSS HP: `boss.sh` (about a minute) runs `BossWatchTest.java` (the reader over 68 USA fight dumps, 3 Europe, 68 ending dumps; `--json DUMP...` prints readings), `BossBarsTest.java` (the bars' timing and place) on the plain JVM, then `bosspage.py` (the panel's boss page in headless Chromium, stand-in `Native.boss/bossOpens/panelOpen/panel`, fed the reader's readings of the dumps; 0.39: the takeover and the HINT plate, `__minScale` / `__tabSize`). `mkdumps.py` makes the dumps in the driver (`~/por-work/boss/dumps`, game memory, local only; ~1.5 min a fight, `DUMPS=` elsewhere). `linktest.py --tabs=...,boss` and `textcheck.sh` (BOSS in its tabs) check the page's text through 32 fights. Dec 10: `watch.py` films each fight in the driver (GOD only, the player beside the boss attacking, HP cut to 60% and 25%) to check the tips against what the boss does; `BOSS_TIPS` since then say only what the takes showed (README "The tips"). `README.md` |
| `tests/keymap/` (0.21) | `keymap.sh` compiles `Keymap.java` + `Ds.java` + `KeymapTest.java` against `android.jar` (`--release 8`), runs them on the plain JVM (the KeyEvent constants are inlined), then `menutest.py`. Run it in place (it finds the project from its own path): `wsl -e bash '<por-dual>/tests/keymap/keymap.sh'`. Checks: defaults = 0.20's keys, swaps, refusals (BACK), pref round trip and bad prefs, an older pref growing new functions, a 20000-step fuzz; 0.23: keyless FAST FORWARD, the combos' swaps, refusals and pref, the fuzz over every row |
| `tests/fastforward/ff.sh` (0.23) | Fast forward on and off mid-game in the driver (`ff 0|1` = `nds_apply_config` with bit 29) from the 1000% save, against a plain run of the same walk: memory at three points, the pictures after, frame counts. About 30 s. Run in place |
| `tests/tabtap/tabtap.sh` (0.26) | The panel's tabs under real pointer events (`tabtap.py`, linktest's mock with `Native.tabSize`): the Duo's densities (2.0 lower, 2.31 top), four layouts' panel sizes, three TAB SIZEs, two saves; DROPS scrolled to its end; grid taps over each band, wobbles, drags, a card picked with a 5 dp wobble, nothing between the bands and the lists. Screenshots (game art) to `~/por-work/tabtap`. About 2 minutes. Hooks: `__test.hits()`, `state()`, `scroll(key, v)` |
| `tests/lastkill/` (0.34; skill drops 0.35: a drop id 0x150 + s is held when skill s is owned, 0x02111A6C) | DROPS' HIGHLIGHT LAST KILL (`app.js` `killWatch`: kill counts at 0x02111D76 against the last poll's; 1-3 enemies up by 8 or less in all = a kill, anything else a load or rewind; bosses left out) and HELD DROPS IN GREEN (`holds`: the bag, or either player's gear: P1 0x0211217C, P2 0x021121E8, u16 x 7 = weapon, sub-weapon, body, head, legs, acc1, acc2, each the index within its kind, 0 = none, global id = kind base 96 / 169 / 227 / 265 / 294 + value). `mkdumps.sh` (driver, ~1 min, dumps in `~/por-work/lastkill`), `killtest.py` (headless Chromium, mock `Native` with `__follow` / `__mark` / `__playing`, the page's polls stopped). `README.md` |
| `tests/region/region.sh` (0.27) | The releases (`Ds.region`) and each release's own save states (`Ds.swapStates`) on the plain JVM (`RegionStatesTest.java`): slots aside and back exactly, Europe starting empty, the battery save untouched, the same release moving nothing. A second. Run in place |
| `tests/savefile/` (0.37) | SAVE FILE. `savefile.sh`: `SaveFile.java` + `SaveFileTest.java` on the plain JVM (formats taken and refused, `dsv()` against the core's own files, the slots with a game against SELECT DATA for five saves, the store: nothing lost, export following the game's writes; modes `convert IN DIR`, `export DIR OUT`, `slots FILE`), a second. `boot.sh`: imported saves in the driver against the core's own file (SELECT DATA, file 1's memory, a statue save into the imported file, booted again, EXPORT); `DUO_SAV=~/por-work/import/duo.sav` adds the user's real `.sav` (never in the tree), ~4 min, pictures in `~/por-work/savefile` (game art). Title to file 1: `run 700`, Start, `run 100`, Start, `run 60`, Start, `run 60`, A, `run 60`, A, `run 120` (SELECT DATA), A, `run 240`, A, `run 60`, A, `run 300` (in play). The statue (state 1's spot after file 1): Up, D-pad left (`tap L`: the Yes/No box starts on No), A |
| `tests/ra/ra.sh` (Dec 4, for 0.28) | RetroAchievements in the driver against its mock server (`drive.c` `ra ...`, answers from `tests/ra/mock/*.json`, never RA's server; a made-up set on Europe addresses): A password login, set by the Europe hash, unlocks by walking (a pointer) and an HP poke, a measured count kept beside state 2 and restored by its load (unlock on the exact frame), all `h=0`; B a state saved with no set has no progress file; C USA "Unknown game"; D offline unlock, DISCONNECTED, retries, RECONNECTED; E token login, `restart` with RA on; F (0.31) a state with progress loaded after `ra unload`, its count going on once the set loads again. `racheck.py` checks. ~30 s. Run in place |
| `tests/ra/jvm/jvm.sh` (0.28) | The app's own `Ra.java` + `Native.java` on the PC's Java (WSL's OpenJDK 25, `java -Xcheck:jni`; any JNI warning fails it) over a PC `libpordual.so` (gcc: `rajni.c`, `ra.c`, rcheevos, `testlib.c` = the core's hooks, 4 MB of RAM and the test's `RaJniTest.host/clock/live/pending/frames/poke`), HTTP to `mockserver.py` (127.0.0.1; switches offline, badtoken, status503; remembers awards). `RaJniTest.java`: 14 sections, 51 checks (password and token logins, an expired token's 401, the set by the real ROMs' hashes, unlocks, offline and back, USA, a failed fetch retried, LOG OUT, never `h=1`, the password only in the login request). 0.29: 84 checks with the ACHIEVEMENTS list at each step and RA's pictures (the mock serves made-up PNGs at `/Badge/` and `/Images/`; switch `imagesbad`); jvm.sh then parses the saved page JSON. 0.30: 88 checks, RA's warning entry (and a title-only second) in the mock set, kept out of the list, counts and cards. 0.31: 96 checks, section 5b (a state loaded before its set; `RaJniTest.state` calls the core's state hook). A few seconds; work in `~/por-work/ra/jvm`. Run in place |
| `tests/tabhit/tabhit.sh` (0.25) | The pull tab's tap area: `TabBox.java` + `TabHitTest.java` on the plain JVM (no android.jar). Checks the tab drawn exactly as 0.24 did, the tap area holding it, 48 dp or more, short of the panel's edge, inside the pane, over the Duo's measured displays, the slide's steps and a sweep of sizes and densities. A second. Run in place: `wsl -e bash '<por-dual>/tests/tabhit/tabhit.sh'` |
| `tests/rewind/rewind.sh` (0.24) | REWIND in the driver (`rewind on every mb`, `rwhold 0\|1`, `rwinfo`; `POR_RW_VERIFY=1` makes the core check each step's rebuilt state against the one taken, `POR_RW_WHERE=1` prints `rwdiff` lines for a load-then-save that differs; both `POR_HOST` only) from the 1000% save: runs A/B rewound past different walks must replay alike (memory, then memory and pictures 200 frames on), C inside its walk must differ, REWIND ON idle = a plain run, D an 8 MB budget (drops, the oldest, a slot load clears, OFF frees). About 15 minutes, work in `~/por-work/rewind`. Run in place |
| `tests/edges/` | Room edges and borders (0.4): walks, the stop-point and on/off checks, the border renders (`README.md`) |
| `tests/roomscan/` (0.15) | Every room of every area in WIDE with the DEV build (warp, hold, pan; 806 rooms, about 5 min on the PC), each wide picture checked against the game's screen and against the room's other screens (`sidetruth.py`), contact sheets to `..\Renders\roomscan-0.14`. `README.md`; results and faults: `docs/roomscan.md`. Rerun after any change to `wide3d.c`, `line.c` or `obj.c`, at every width in `WIDE_FITS` (0.36: `SCAN_WIDE=16|26|32|43`, then `width*.py` against the 43 scan). Dec 9: a core change against the scan before it at the same width, `scancmp.py` (every shot to the pixel), `endcmp.py` (room ends against the game's screen, closer / further), `scansheet.py` (pictures of changed shots); and **every frame**, `stripscan.py` + `stripcmp.py` (the walk with each frame's wide picture hashed by the driver's `whash`, a desktop switch on and off, over the same room list) |
| `tests/sizzle/` (0.15, 0.19) | The showcase reel (`Dual Playbook\11-showcase-reel.md`): `clips.py` (what each clip does, its length, the made-up save values; the band blank since the 12-03 reel, the files named by `name`), `game.py` (the DEV driver; THE END from `tests/endcard`'s state 6), `panel.py` (the real page from that moment's RAM; names any read outside the dumps), `menu.py` (the launcher / pause menu page with a stand-in Host), `compose.py` (the Duo's displays per SCREENS mode and R2 swap, the menus over the top display), `reel.py` + `duo_reel.py`. `film.sh all` about 6 min for 13 clips, `reel.py all` about 4 more; frames in `~/por-work/reel`; output `..\Sizzle reel renders <date>`. A second set, `MORE` (0.20, GIFs only): `SIZZLE_SET=more`, frames in `~/por-work/reel-more`, `reel.py gif`. A third, `NEW` (Dec 4, 0.31's GIFs: rewind, remap, TAB SIZE, Europe, RetroAchievements): `SIZZLE_SET=new`, `~/por-work/reel-new` (Roboto from the Duo, RA's set 9407 and badges from its public page), output `..\Sizzle reel renders 2026-12-04 0.31 GIFs`. A fourth, `V34` (Dec 6, 0.33's save state pictures and 0.34's two DROPS settings): `SIZZLE_SET=v34`, `~/por-work/reel-34`, output `..\Sizzle reel renders 2026-12-06 0.34 GIFs` (23's take found by a search over pre-waits: a drop is the game's random draw). A fifth, `V39` (Dec 10, boss help: 24 the Werewolf, 25 Dullahan, 20 s each): `SIZZLE_SET=v39`, `~/por-work/reel-39`, output `..\Sizzle reel renders 2026-12-10 0.39 GIFs`; two pause menus a clip, `bossfilm.py` (the app's `BossWatch` + `BossBars` on WSL's JVM over the take's RAM, also under the pause menu, as `frameLoop` reads it there), the bars redrawn as `ScreenView` does, the BOSS HELP box. A sixth, `ALL` (Dec 10, every feature of 0.42 in 22 clips taken from the sets above and refilmed with 0.42; the user: "Include png and gif, no mp4 file, except for the combination reel"): `SIZZLE_SET=all`, `~/por-work/reel-42`, `reel.py gifstill` (each clip's GIF and still PNG, no MP4) then `reel.py reel` (the one MP4 and `00 Overview.png`), output `..\Sizzle reel renders 2026-12-10 0.42 all features`; new clip key `says` (the app's `sayMenu` answers to the menu at a frame, for 19's SAVE FILE); check sheets `..\Renders\sizzle-0.42`. `README.md` |
| `tools/build_dev_apk.sh`, `tools/make_dev_app.py` (0.15) | `Portrait of Ruin Dual X.Y DEV.apk`: `com.jack.pordual.dev`, "PoR Dual DEV", beside the release with its own saves; SETTINGS > DEV GOD MODE / DEV PHASE. The app copied and changed at build time, the library with `DEV=1` (`-DPOR_DEV`, `out/android-dev`); the release sources and build untouched. The desktop driver is always built with `-DPOR_DEV` |
| `docs/roomscan.md` | The DEV build (GOD/PHASE addresses, warp), the scan, the three side-pass faults it found and the 0.15 fix |
| `tests/roomend/` (0.20) | Room ends with 3D scenery in perspective (Dark Academy's walls; the showcase reel's clip 12): `walk.sh` (the fault as found), `endref.sh` (the game's camera held exactly at the wide camera's stop point, then 0-43 px nearer the end; `PRE=` enters from another room), `endcmp.py`, `colcheck.py` (per column, the game's frame against the wide picture), `endall.py` (both ends of many rooms in parallel), `kscan.py` (K per room and sector from a scan), `regress20.sh`; 0.36: `WIDE_E=16` runs them at another width. `README.md` |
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
  Regenerate the patch after any core change: `cd ~/src/seedless-core-por && git add -N src/gpu/gpu2d/wide.* src/core/rewind.c && git diff -- src > <por-dual>/native/seedless-dual.patch` (0.24 added `src/core/rewind.c`, a new file: without `add -N` it drops out of the patch).
  Don't run `git diff` without `-- src`: `third_party/lua` is a copied submodule.
- Cache tree `~/.cache/por-dual-build` (`native`, `tools` symlinked). `make -f native/Makefile TARGET=host|android`, never `-C` (it follows the link to the spaced path).
- **No header dependencies in the Makefile:** after changing a core header or `gpu2d/wide.h`, delete the affected objects in `out/<target>/core/`.
- Android: clang `--target=aarch64-linux-android23` against Soul Blazer's sysroot copy, plus stub `libz`, `libOpenSLES`, `libGLESv2` (`tools/mkstubs_extra.py`). Plain C only: the core's C++ (Wi-Fi) is left out.
- Desktop driver: zig `aarch64-linux-gnu`, run under `qemu-aarch64 -L /usr/aarch64-linux-gnu` with our `libandroid.so` (ASharedMemory on memfd) on `LD_LIBRARY_PATH`: `tools/drive.sh`.
- Signing: `tools/pordual.keystore`, password in `tools/pordual.keystore.pass` (made 2026-11-30). Never print it. Back both up: a new key forces an uninstall that loses saves.
- **Don't set `android:extractNativeLibs="false"`** in the manifest: 0.2 failed to install with it (INSTALL_FAILED_INVALID_APK, "Failed to extract native libraries"; the phone only said "not a valid package"). Install with `adb install -r` to see the real error.
- Second device (Dec 4): the user's Konkr, adb's ARBOR GT78-VN `BW0309C250006117`, Android 12, one 960 x 640 screen
  (WIDE SINGLE SCREEN there, the default on one display since 0.40; DOMINUS works); the ROM in `/sdcard/ROMs/NDS`
  since Dec 4; 0.22 from Dec 4, 0.39 Dec 10 05:49 (`adb install -r` over 0.22), 0.40 Dec 10 06:41, 0.43 since Dec 11 00:32.
  **Installing there:** force-stop `com.jack.pordual` first (Ecclesia's install over its running app left its WebView
  renderer dead, and it loses an unsaved game), then check the first start: 0.40's first start after the install was
  black **with the app closed during the install** (`dumpsys activity services com.jack.pordual`:
  `SandboxedProcessService1:0` pending, `app=null`, no `am_proc_start` for it). `am force-stop` and start again: the
  renderer came up as `SandboxedProcessService0:0` and the launcher drew. Screenshots: `screencap -p` (one display).
- Device: Retroid Pocket Duo, adb serial `4fec05c6`, `C:\platform-tools\adb.exe`. ROMs in `/sdcard/ROMs/NDS` (USA,
  and the Europe one since Dec 4). Screenshots: `adb shell screencap -p -d <id> /sdcard/x.png` then `adb pull` (PowerShell's `>` breaks binary output); top display `4630947039571902866`, lower `4630946671160541331`. Screenshots hold game art: `..\Renders\` only.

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
- **The battery save and SAVE FILE (0.37, `SaveFile.java`, plain Java):** `rom.dsv` is 64 KiB of EEPROM plus
  DeSmuME's 122-byte footer (`SaveFile.dsv` writes it byte for byte as the core does; the core also takes a raw
  64 KiB file and adds the footer at its first write). The core reads it once as a game starts, writes dirty 512-byte
  sectors while running and flushes at quit before `Native.run` returns, so it may be touched only while
  `!started && !running` (`saveIdle`). Every save SAVE FILE replaces is kept in `User/backup/replaced/rom-<ms>.dsv`
  (PUT BACK swaps the newest back). Save states carry the battery save (`Ds.config` bit 25; a state load copies it in
  without marking sectors dirty, so the game's next save writes old sectors): pref `saveChangedAt` makes CONTINUE and
  LOAD of an older state ask first. Every Portrait of Ruin save starts `64 75 a3 08`; bytes 8-13 are SELECT DATA's
  six slots (non-zero = a game; a save never saved in has none).
- **ROM reads for the panel**: `Native.rom(off,len)` base64 from `filesDir/rom.nds`; `por.js` translates RAM addresses (arm9: `0x4000 + addr - 0x02000000`; overlays through y9 + FAT). Text: pointer table in overlay 0 at `0x0221BA50`, strings in overlay 1 (2 for character names and events). These are USA's: since 0.27 every address and overlay number comes from `por.js` `REGIONS` (Europe: the table in overlay 6 at `0x02225280`, strings in 11 and 12).
- **SCREENS (0.6, the `screenMode` pref): 0 ORIGINAL (map on the top display, the game on the lower, 4:3), 1 SWAPPED (game on top, 4:3), 2 WIDE (game on top, 16:9, the default with a second display; 0.1-0.39 the default always), 4 WIDE SINGLE SCREEN (0.11: all on the top display, the 16:9 game filling it, a drawer DOMINUS's column wide that slides with `panelT` (Pane.drawer()), the tab on its edge; 0.12, the user's: the drawer is the panel alone, full height, and R2 (`swap` pref) shows the map full-screen in the game's place), 3 DOMINUS (0.9 as SINGLE SCREEN, renamed 0.10: all on the top display, the game left at 4:3 (4.5x since 0.11, 60% of the width), the panel always open top right, the map below it at 2x, by `dominusRects`; the panel page at 3x in both one-display modes (`LinkBridge.minScale`, the page's compact layout under 300 x 280 page pixels: plain tab plates, a 2-line text box, no back button where `fixed()`); **0.40 (Order of Ecclesia Dual 0.9's, from the user on the Konkr there: "Yes, make it default" and "text is too cramped on the konkr screen in the link panel. Can't really read as it cuts off"): with no `screenMode` pref (and no old `wideMode` 0) `screenMode()` is WIDE SINGLE SCREEN when `secondDisplay()` (a presentation display not this window's, also what `layoutScreens` uses) is null, WIDE when there is one, following displays as they come and go; the one-display panel scale is `panelScale()` = the top pane's height (or the display's short side before layout) / 320, clamped 1-3 (`minScale` returns it), and the drawer (`Pane.rectOf`) is `min(w, max(DOMINUS's column, PANEL_COLS 256 * panelScale()))` wide: the Duo 3x and 768 px as before, the Konkr's 960 x 640 2x and 512 px (256 x 320 page pixels; read back there from `dumpsys activity top`). DOMINUS's own rectangles are unchanged (384 x 448 on the Konkr, 192 x 224 page pixels at 2x: still cramped there, not the default)**; `lowPane` empty: black on a second display, GONE on one; `setPanel` does nothing there (L2 dead, the user's rule) and the tab is hidden; the panel page draws at 2x in its 640-px column, `app.js` `resize`; this is the user's Dominus-style layout, not the playbook's slide-in SINGLE SCREEN). R2 = `swapScreens` (0.10, the user's; was fast forward, now unbound): ORIGINAL <-> SWAPPED by `screenMode`, WIDE and DOMINUS by the `swap` pref (WIDE: game on the lower display at 16:9; DOMINUS: game and map trade rectangles); `Host.setInt("screenMode")` clears `swap`. Since 0.21 every key goes through `Keymap` (pref `keyBinds`, "code:function,..."; SETTINGS > CONTROLLER BUTTONS): `dispatchKeyEvent` looks up the function and `act` does it; the trigger axes count as the L2/R2 keycodes; the five one-shot functions (PAUSE MENU, LINK PANEL, SWAP SCREENS, QUICK SAVE, QUICK LOAD) drop a second press within 250 ms (`shotAt`, a pad sending the trigger as key and axis; 0.10-0.20 had `l2Press`/`r2Press`). BACK is never bound: it always opens the menu (closing the panel first) and cancels a wait. A captured key's repeats and its release are swallowed (`swallow`). New functions go at the end of `Keymap`'s list: the index is stored in the pref. **Combos (0.23, Secret of Mana Dual's, Dual Playbook 05 "Combos")**: `comboKey(code, down, repeat)` runs before the menu's keys for every key and trigger edge (`trigger()` for the axes): the COMBO KEY held (`comboHeld`), a combo's key does only `combo(c)` until let go (`comboDown` swallows its up anywhere), the COMBO KEY's own function runs on its release if no combo was made (`comboUsed`), a DS button as COMBO KEY goes to the game as ever; only in play; `openMenu` and `onPause` clear the hold; a combo made again within 250 ms is ignored (`comboAt`). Combos: SAVE SLOT 1 (`saveSlot`, the OSD once the file's time changes and `stateBusy` is false, SAVE FAILED after 4 s), LOAD SLOT 1, FAST FORWARD (`toggleFast`: `ffOn`, `Native.applyConfig(Ds.config(ffOn, threads3d()))`, which changes only bit 29 and its speed; volume level and texture format stay as at start). Pref `comboBinds` "comboKey\|code:combo,..." (`Keymap.loadCombos`, after `load`); rows past the functions are `COMBO_KEY` and `COMBO_FIRST + C_*` for `Host.rebind`; `capture` uses `assignRow` and answers `onRebind(-2)` for a refused key. OSD: `ScreenView.showOsd` (1.5 s, the launcher's gold on night blue, 36 DS px from the top of the game picture).** `MainActivity.arrangeViews` moves the `game` and `map` ScreenViews and the Link panel + tab (always with the map) between `topPane` (the Activity window, with the menu over it) and `lowPane` (the Presentation, or beside on one display, where ORIGINAL = SWAPPED). Keys go through the Activity to the menu by JS, so no view needs focus. Moving views between the two windows is untested on a device (0.6).
- **Widescreen (WIDE: `Native.wide(extra, 1)`; 0.3-0.5 had OFF / 3:2 / 16:9, 0.6-0.35 43 px a side always; since
  0.36 `MainActivity.wideFit` picks from `WIDE_FITS` 43 / 32 / 26 / 16 / 0 (16:9, 5:3, 16:10, 3:2, 4:3) by the game
  view's shape, `applyWide` / `gameSized` on a layout change, `Host.info().wideShape` for SETTINGS; only scanned
  widths: scan a new one first, `docs/roomscan.md` "0.36")**: `docs/widescreen.md`. The core takes any `extra` up to 64 (`POR_WIDE_MAX_EXTRA`); the game patch's six words are worked out from it (`por_patch_words`, given `2*extra` since 0.4).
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
- **Side copies start continued strips anew (Dec 9, after 0.37; `wide3d.c` `side_copy`, from Order of Ecclesia Dual
  0.8)**: every shadow copy of a batch (the sides, the middle at a room's end, `mirror_pass`) goes through
  `side_copy`, which keeps the shadow's `polygon_count` and turns run type 6 into 2 and 7 into 3: a strip continued
  from the batch before takes its first two vertices from the bank, which a side's copy of that batch may have
  dropped (all past its own edge). Here it changed no picture in any frame checked (`docs/roomscan.md` "Dec 9");
  Ecclesia lost a spotlight wedge without it. In 0.38 and later. Never copy a batch into a shadow any other way.
- **A polygon's `vertex_count` is a packed word (0.41, `raster/workers.c` `wide3d_copy_list`, from Phantom Hourglass
  Dual 0.2)**: the count is the low nibble (`& 0xf`, as `span.c` and `bands.c` read it); the geometry sets bit 6 on
  every other triangle of a strip (0x43 = 3 vertices) and pattern bits sit above. Through 0.40 the shadow copies'
  band filter read it whole, so a strip triangle near the end of a frame's list "ran past the bank" and was dropped
  from both sides and the room-end middle: City of Haze's jellyfish tentacles, the Nest of Evil's swords
  (`docs/roomscan.md` "0.41"). Any new code reading polygons from a bank must mask it the same way.
- **The core state for edges is per frame, not per line**: the edge read at the first commit after a swap; `por_wide3d_swap` files it with the finished bank; the 2D side finds it through the 3D frame it reads. Prove both: the game's own screens identical with `edges 0`/`1` (`offcheck.sh`) and the stop point exact (`refcheck.py`). Three parts in the patch: 2D side passes (`gpu2d/line.c`, `obj.c`, `wide.c`), 3D side passes from shadow geometry (`gpu3d/wide3d.c`, hooks in `poly.c` and `gxfifo.c`, drawing in `raster/workers.c`), and the drawing-only game patch (`frontend/cheats/engine.c` `por_wide_patch_frame`, called from `frontend/input.c` at each frame boundary). **Any code patch must be followed by `jit_cache_flush(arm9, 0x02000000)`**, or the recompiler keeps running the old code. Prove "off = unchanged" after any change: the game's screens with wide on and off must be byte-identical (`tests/widecheck.py` plus `cmp` of `shot` files).
- The driver's `shot` lags the finished frame by one; `wshot` is the newest. Compare a `wshot` with the `shot` taken one frame later.
- **Debug code** in the patch is behind `POR_HOST` (desktop only): `POR_WIDE_INFO`, `POR_WIDE_D0`, `POR_WIDE_NOWIN`, `POR_WIDE_REAL`, `POR_WIDE_FULLCOPY`, `POR_WIDE_FADE`, `POR_WIDE_POLY=from/every`, `POR_WIDE_OAM`, `POR_WIDE_OLDSTRIPS` (Dec 9: side copies keep continued strips, the
old way), `POR_WIDE_STRIPS` (Dec 9: log each strip a side copy starts anew) env switches and the vertex counters. The driver's `peek` reaches main RAM only (OAM and I/O read as 0): print those from the core.
- **REWIND (0.24, `src/core/rewind.c`, the user's "Yes, build rewind")**: the DS core had none; built on Secret of
  Mana Dual's `somrewind.inc` pattern.
  - `por_rewind_frame(machine, dst)` runs in `frontend/input.c` `input_poll_and_pause` before the quit check (the
    frame boundary where slot saves and loads happen). Not held: every `rw_every` frames it writes the machine with
    `state_write_machine_blocks` into a memory stream (buffer `RW_CAP` 0x680000), keeps the newest whole and turns the
    one before into an XOR delta against it (varint skip/length runs), and drops the oldest past `rw_budget_mb`. Held:
    it pops a delta, rebuilds and loads it (`state_read_machine_blocks`, then the JIT flush the load does), zeroes the
    frame's input (`dst`: buttons, touch) and mutes the sound; no state is taken right after a step.
  - The rewind state leaves out the screens and the SPI backup memory (the battery save isn't undone), and skips the
    sections' CRC (`state.c` `state_write_skip_crc`).
  - Cleared by `por_rewind_clear()` at the end of a good `state_load_file` and in `input.c`'s `load()`; freed by
    `por_rewind_release()` in `porjni.c`'s `run` (each new game). OFF frees it at the next boundary.
  - App: `Native.rewind(on, every, mb)` from `applySettings` (pref `rewind`, default true; `REWIND_EVERY` 2,
    `REWIND_MB` 64), `Native.rewindHold(held)` from `holdRewind()` (only in play, menu shut, setting on), and
    `Native.rewindInfo(int[12])` for the OSD (REWIND / NO FURTHER BACK / REWIND IS OFF). `Keymap.REWIND` 18 (held: its
    up ends it, repeats ignored) and `Keymap.C_REWIND` 3 (L3 & X; the combo ends with either key's up).
  - Known: a load then a save differs in the SPU's ADPCM decoder fields and some GPU2D latches (re-made on load; slot
    loads the same), so the verify check counts sections 9 and 10 apart. FF stays on while rewinding.
  - Driver: `rewind on every mb`, `rwhold 0|1`, `rwinfo`. Test: `tests/rewind/rewind.sh`.
- **RetroAchievements (Dec 4, the user's "look at softcore support now", then "Yes, build 0.28"; in the APK since
  0.28; `../research/retroachievements.md` "Prototype" and "0.28")**:
  - The app (0.28): `Ra.java` holds the state (prefs `raOn`, `raUser`, `raToken`; never the password: the login box's
    chars go to `Native.raLogin` as UTF-8 bytes and every array is wiped). `ra-net` waits in `Native.raNext(1000)`
    and hands each request to a pool of 3; `Ra.send` POSTs it with `HttpURLConnection` (15 s timeouts, the error
    stream for 4xx/5xx, -2 for no answer) and `raReply` gives the answer back. **No `setFixedLengthStreamingMode`:**
    with it a 401 (RA's expired token) throws `HttpRetryException` and the token would never be dropped. Events are
    pumped each frame (`ra.pump()` in `frameLoop`), `ra.idle()` each second while not playing (menu open, paused).
    `porjni.c` `run` sets `por_ra_live(1)` before `nds_load_rom` and `0` after; `quit` sets `0` before `nds_quit`.
    START GAME (no state) on the same ROM resets the set's progress (`raReset`); another ROM unloads and loads. The
    cards: `ScreenView.showCard` (4.5 s each, up to 8 queued) at the foot of the game picture. The menu reads
    `Host.info().ra`; `Host.raOn/raLogin/raLogout`; the login is `MainActivity.showRaLogin` (an AlertDialog).
  - rcheevos is built with `-DNDEBUG -ffile-prefix-map`: its `assert()`s put the build machine's paths in the library.
  - rcheevos 12.3.0 in `native/rcheevos` (no disc, zip or encrypted hashing); `native/ra.c` owns the `rc_client`,
    softcore only (hardcore, encore, unofficial, spectator off), every call under one lock.
  - Core hooks (the patch, inert while NULL): `por_ra_frame_hook(machine)` in `input_poll_and_pause` after the wide
    patch (every frame run, fast-forward ones too; not while paused) runs `rc_client_do_frame` on the core thread;
    `por_ra_state_hook` after a state's machine is written (`state_save_file`) and after a state loads
    (`state_load_file`) writes / reads the progress beside it (`<SEEDLESS_ROOT>/<dir>/<rom>_N.dss.ra`; none = the
    count starts again; saved with no set loaded = removed). `Ds.swapStates` moves them with the states (`rom_*`).
  - The RAM: RA's `0x0-0x3FFFFF` is main RAM from `nds_main_ram(machine)` in the hook; zeros until a frame has run
    (rc_client checks every address as a set loads and would disable the achievements). `por_ra_live(0)` must come
    before a quit tears the RAM down. Data TCM (`0x1000000`) isn't given.
  - No JNI from native: requests wait for the host (`por_ra_next_request` / `por_ra_reply`; status -2 = retry), events
    in a 64-slot ring (`por_ra_poll_event`, "type\x1fid\x1fpoints\x1ftitle\x1fdescription\x1fframe\x1fbadge" (the
    badge since 0.29; for 101 the game's icon name); a progress update replaces the last one waiting for the same
    achievement). Our events: 100 login, 101 load.
  - 0.29: `por_ra_list` (`Native.raList`) gives the ACHIEVEMENTS page its list (format in `ra.h`); `Ra` fetches RA's
    pictures itself by name (`IMAGE_BASE` + `Badge/` or `Images/`), never `rc_api_set_image_host` (rcheevos 12.3
    crashes building badge URLs with only that set). Kept in `files/ra-badges`; the page gets `file://` URLs.
  - 0.30: RA's own warning entry (`client_warning()`: ID 101000001, or 0 points and a "Warning: " title) is kept out
    of the list, the counts (`game_counts()`, never rc_client's summary directly) and the events.
  - 0.31: a state loaded while no set is loaded keeps its progress in `pend` until `load_cb` (see "Open issues"
    0.31); don't clear it in `por_ra_unload_game` (the app's retry unloads first). The page shows a row's rarity only
    once it's unlocked.
  - The ROM hashed by `rc_hash_generate_from_file` (Europe `9d45cdbb...` = set 9407; USA `75f46c82...` unlinked), then
    `rc_client_begin_load_game` by hash.
  - Driver: `ra init DIR | login | load | sync | events | game | user | reset | unload | idle | logout | live | offline`
    (mock server in `drive.c`; rc_client's clock counts frames there). Test: `tests/ra/ra.sh`.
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
000000000000000000000000000000000. **0.43 (enemies and room objects drawn whole in WIDE's sides at a room's end) is on
   the Duo since Dec 10 17:36 and the Konkr since Dec 11 00:32 (over 0.40, SHA-256 read back, saves kept), not
   started on either yet; not on GitHub** (the
   user on 0.42: "on 0.42 in the meat room the meat hanging still pops in", then "Build newest apk" and "and install
   on adb"). Core only: `cheats/engine.c` `por_gdraw_frame` (20 routines that draw with 0x0200E464, bound widened in
   place) and `por_gdraw_ov0_frame` (the four in overlay 0 whose draw keeps a per-layer depth count, through a helper
   that puts the count and the blink step back for an object only WIDE draws); 0x0207E6BC keeps the game's bound
   (`docs/widescreen.md` "Dec 10 (after 0.42, in 0.43)"). **Never widen a draw that keeps a depth count in place:**
   the extra objects bump the count and the DS screen's overlap order changes (the room scan caught it in 12 rooms).
   Known: a large enemy anchored in a side can reach a few columns into the DS screen at a room's end (3 scan shots a
   width), drawing only. The helper's words come from `helper2.py` (`~/por-work/doors/gdraw-tools`). **Only a device
   shows:** the butcher's room 1:0:3 at both ends in WIDE, enemies entering at a room's end, the frame cost.
00000000000000000000000000000000. **0.42 (doors and pickups drawn in WIDE's sides; the boss hints checked against
   the real fights) is built and published on GitHub as v0.42, on the Duo Dec 10 14:11-17:36, until 0.43 (the user's "Yes,
   install"; over 0.39, the app sent home first so it saved CONTINUE, then force-stopped; versionName 0.42 and the
   installed APK's SHA-256 read back, first install still Nov 30, the launcher seen at v0.42); not on the Konkr (not
   on adb then; it has 0.40)** (Dec 10; the user: "Yes build, then push to github"). Core: `cheats/engine.c` `por_door_frame` (door objects 0x82 and 0x22) and `por_pickup_frame`
   (every pickup) widen the game's draw bounds by WIDE's reach, drawing only, USA and Europe (`docs/widescreen.md`
   "Dec 10"). App: `BOSS_TIPS` say only what `tests/boss/watch.py`'s takes showed (`tests/boss/README.md` "The tips");
   Whip's Memory unchecked (never reached in the driver). PC: walks by doors and pickups, offcheck, the room scan at
   16:9 and 3:2, `boss.sh`, the boss text check. **Only a device shows:** City of Haze's butcher's room 1:0:3 with
   its meat in the sides, doors at a room's edge in WIDE, the new hints in a fight.
0000000000000000000000000000000. **0.41 (WIDE no longer loses pieces of 3D enemies; built, not installed)** (Dec 10;
   another session's brief, porting Phantom Hourglass Dual 0.2's fix after the user's "Water clips through" there).
   Core only: `raster/workers.c` `wide3d_copy_list` reads the vertex count's low nibble (Architecture, "packed word");
   the app is 0.40's but for the version. PC: the 16:9 scan old driver against new, 17 of 3,709 pictures changed
   (City of Haze's tentacles, the Nest of Evil's swords, drawn whole), game screens and the checker's flags
   unchanged; room ends 6 closer, 3 further (9:0:33, below); 3:2 in `docs/roomscan.md` "0.41". **Found, not fixed:**
   at a room's end the Nest of Evil's giant and flying swords (9:0:24, 9:0:33) are drawn a shift off their place
   (held with the screen instead of moving with the room), in 0.40 as in 0.41; probably their 3D's tag or a
   perspective run not learnt (`docs/widescreen.md` "0.4", "0.20"). **Only a device shows:** City of Haze's jellyfish
   and the Nest of Evil's swords in WIDE, at the sides and at a room's end.
000000000000000000000000000000. **0.40 (one-screen devices: WIDE SINGLE SCREEN by default with one display, the panel
   scaled to the screen's height) is on the Konkr since Dec 10 06:41, not on the Duo (not on adb)** (Dec 10; another
   session's brief, porting Order of Ecclesia Dual 0.9's two changes after the user on the Konkr there: "Yes, make it
   default", "text is too cramped on the konkr screen in the link panel. Can't really read as it cuts off"). App only,
   the library 0.39's byte for byte. `MainActivity` `screenMode`, `secondDisplay`, `panelScale`, `PANEL_COLS`,
   `Pane.rectOf`, `LinkBridge.minScale` (Architecture "SCREENS"). PC: `textcheck.sh` at 512 x 640 at 2x, all three
   TAB SIZEs, the three USA dumps and the three Europe ones, 0 faults (now in its standing sizes); `keymap.sh` +
   `menutest.py` pass. The page at 2x is 256 x 320 page pixels: the Duo drawer's 256 columns, 40 rows shorter
   (pictures `..\Renders\konkr-0.40`, game art, local only). On the Konkr: installed over 0.39 with the app closed,
   the first start black (WebView renderer pending, see Build and paths), started again fine; the launcher fills the
   screen (v0.40, ONE SCREEN); the drawer's WebView 960,0-1472,640 (512 px, shut). Whether the Konkr's prefs hold a
   picked mode isn't readable from outside (release APK). **Only a device shows:** the drawer's text read on the
   Konkr's 325 ppi screen at 2x, the pull tab and taps on it, a game in WIDE SINGLE SCREEN at 3:2, the boss page from
   the pull tab; on the Duo, nothing changed (WIDE by default, the drawer 3x and 768 px). DOMINUS on the Konkr is
   unchanged and still cramped (384 x 448 at 2x).
00000000000000000000000000000. **0.39 (the boss page takes the Link panel over, the hint behind a tap) is on the
   Duo since Dec 10 10:31 (over 0.37, started with no crash, the pause menu at v0.39), and was on the Konkr Dec 10
   05:49-06:41 (over 0.22, never started; 0.40 there now)** (Dec 9; the user, on 0.38's BOSS tab: "Not a new tab, just it pops up when in a boss room, taking over
   the link panel. Has the HP bars and a tap for hint"). App only, the library 0.38's byte for byte. `app.js` "BOSS":
   while `boss.on` (and not in a shop) no tabs, a BOSS FIGHT / FIGHT OVER plate where they stand (plain, TAB SIZE's
   height), the cards, a TAP FOR HINT / HIDE HINT plate pinned under the list (`hint`, tap area 48 dp or more,
   `boss.hint`, hidden again for a new boss id, scrolls to the hint when shown); THE END's tab only outside a fight.
   BOSS HELP reads HP BAR AND HINTS; the WIDE SINGLE SCREEN OSD BOSS HINT IN THE LINK PANEL. The bars over the game are
   as in 0.38 (the user said nothing against them). PC: `boss.sh` (bosspage: the takeover, the hint, the plate's
   place at four sizes and two TAB SIZEs), the boss text check (hint hidden and shown, 4 sizes, 3 TAB SIZEs),
   `menutest.py`, `tabtap.sh`. On a device: everything in 0.38's list below, plus the HINT plate by finger and the
   tabs coming back after a fight.
0000000000000000000000000000. **0.38 (boss fights: HP bars over the game, the panel's BOSS page with a way to win)
   is built, not installed; 0.39 replaces its BOSS tab** (Dec 9; the user: "When in a boss room, can we have the boss
   HP bar pop up and a tip on how to defeat them"). README "Boss fights" and "0.38"; `RAM-MAP.md` "Bosses";
   `tests/boss/README.md`.
   - App: `BossWatch.java` (reads every other frame once flags 0x0211174C & 0x2: slots 0x31-0x80 of 0x020FC500,
     id +0x132, type +0x133, HP +0x128, alive/dying +0x120; parts of one boss = different code, lowest HP; the same
     code = that many bosses; full HP = ROM's but four overrides, or the highest seen), `BossBars.java`, `ScreenView`
     `drawBosses` (top right of the picture, left edge at least 184 DS px in, right of the partner's portrait; the
     OSD below them), `MainActivity` "BOSS HP (0.38)", `LinkBridge.boss()` / `bossOpens()` / `panelOpen()`.
   - Panel: `app.js` "BOSS" (`bossWatch` from `poll()`, no new `hex()` reads: the Link's BLOCKS unchanged;
     `BOSS_TIPS` in the app's own words, never a guide's; `bossTip` picks the trio's, the sisters' (with Sanctuary,
     skill 41, owned or not), Dracula and Death's by the bosses present and their full HP). The panel opens itself
     unless WIDE SINGLE SCREEN (an OSD there), shuts 12 polls after the last boss if it opened itself, BOSS tab where
     THE END would be (0.39: no tab, the page takes the panel over).
   - Menu: SETTINGS > LINK PANEL (a page: TAB SIZE, HIGHLIGHT LAST KILL, HELD DROPS IN GREEN) and BOSS HELP (HP BAR
     AND TIPS / HP BAR ONLY / OFF, pref `bossHelp`; HINTS since 0.39).
   - The library is the core with `side_copy` (the item below): 0.38's differs from 0.37's, no DEV symbol, no desktop
     switch strings; the DEV APK's library is the DEV build's (`apkcmp.py`).
   - PC: `tests/boss/boss.sh` (168 + 47 checks, the page with every tip reached and 42 real readings), `textcheck.sh`
     with BOSS (0 faults), `menutest.py`, the Link's BLOCKS check, the Guide's hints; `tabtap.sh`, `killtest.py` and
     `endtest.py` (good and bad) pass with the BOSS tab in.
   - **Not seen anywhere:** the bars as `ScreenView` paints them (only their logic and place run on the PC), the frame
     cost of the reading (28 KB of slots every other frame in a boss room), the panel opening itself, the tips against
     the real fights, the Boss Rush (full HP) and the other modes (the tips speak of Jonathan and Charlotte). On a
     device: Dullahan (one bar, the pieces after he falls), the trio (three bars), the sisters (the Sanctuary line),
     Dracula then True Dracula, WIDE SINGLE SCREEN's OSD, BOSS HELP's three settings, a state loaded mid-fight.
000000000000000000000000000. **The core has a change no APK had until 0.38: `side_copy` (Dec 9, after 0.37)**, Order of
   Ecclesia Dual 0.8's fix for continued strips in the WIDE side copies (another session's brief: port it, check
   every room at the app's widths and the room ends, build only if a picture changes). No picture changed: the room
   scan at 16, 26, 32 and 43 (3,709 of 3,709 shots each, room ends against the game's screen too), every frame of
   the scan's walk in the 88 rooms with continued strips at each width (22,582 each, `stripscan.py`), and 0.36's 222
   room ends at 3:2 byte for byte (`docs/roomscan.md` "Dec 9"). So no build was made for it alone; 0.38 carries it
   (README "0.38" and "After 0.37"). Not seen anywhere: fights, bosses, spells and sub-weapon effects in WIDE (the scan's walk
   has none), and any device. The Android library compiles with it (`out/android` rebuilt Dec 9 20:47, no APK made;
   no DEV symbol, no desktop switch strings). **Don't remake 0.37's source zip from this tree**: its patch now has
   `side_copy`, which 0.37's library doesn't (0.37's own patch: `~/por-work/seedless-dual.patch.0.37`).
00000000000000000000000000. **0.37 (SAVE FILE: import, export, put back) is on the Duo, not yet tried there** (Dec 9;
   the user: "Where do i add my save game file", then "Yes, build 0.37", then "Yes, install": 14:18, `adb install -r`
   over 0.36, versionName 0.37 and the installed APK's SHA-256 read back, saves and login kept, started with no crash;
   another session started Order of Ecclesia Dual on the top display 10 s later, so 0.37's launcher wasn't seen; the
   Konkr keeps 0.22). App only
   (`SaveFile.java`, `MainActivity` "SAVE FILE (0.37)", `index.html` page `save`, `OLD_CONTINUE`, `warned`); the
   library is 0.35's. README "0.37". PC: `tests/savefile/savefile.sh` 102 checks + 5 saves' slots, `boot.sh` (the
   game reads, writes and reloads an imported save exactly as its own), `menutest.py`. **The `.sav` beside the
   user's ROM on the Duo** (`/sdcard/ROMs/NDS/Castlevania - Portrait of Ruin (USA).sav`, 64 KiB, Dec 5; a copy in
   `~/por-work/import/duo.sav`, never in the tree) **has no games in it**: SELECT DATA all NEW GAME in the driver,
   slot flags zero, so the import refuses it; so are RetroArch's melonDS saves on the Duo (`/sdcard/RetroArch/saves/
   melonDS/` `.sav`, `melonDS DS/` `.srm`; copies in `~/por-work/import`). The project folder's three `.duc` import. On
   a device: IMPORT through Android's picker (a real save with games;
   the message names its slots), START GAME and SELECT DATA, CONTINUE's question afterwards, EXPORT to a folder (the
   file 64 KiB, named for the ROM), PUT BACK twice, the "still closing" message straight after QUIT TO TITLE.
0000000000000000000000000. **0.36 (WIDE fits the screen's shape) was on the Duo until 0.37, not looked at there; it's
   in 0.37** (Dec 9
   09:01, the user's "install on Retroid DUo": `adb install -r` over 0.35, versionName 0.36 read back, the installed
   APK's SHA-256 the build's, saves and login kept, running with no crash while the Duo dozed; the Konkr keeps 0.22;
   the user: "Can
   we adapt the Wide screen rendering to suppor 3:2 as well, without issues? Kinda of like how Secret of Mana will
   auto select widescreen rednering aspect based on used screen when toggled"). App only (Java and the menu; the
   library is 0.35's): `wideFit` from the game view's shape, `WIDE_FITS` 43 / 32 / 26 / 16 / 0, refitted on a layout
   change, SETTINGS "SCREENS: WIDE 16:9" (`docs/widescreen.md` "0.36"). The Duo's top display stays 16:9; WIDE with
   R2's swap is now 4:3 on the lower display (was 16:9 with bars); the Konkr's 960 x 640: WIDE SINGLE SCREEN 3:2, WIDE
   4:3. PC: every room at 16, 26, 32 and 43, the room ends of 69 rooms at 16 column by column, the edge, pause,
   cube, City of Haze and Dark Academy regressions at 16 and 43, `menutest.py` (`docs/roomscan.md` "0.36"). On a
   device: the Duo in WIDE (16:9 as before), R2 there (4:3 filling the lower display, back to 16:9 on R2 again, no
   glitch at the switch), SETTINGS' label; the Konkr in WIDE SINGLE SCREEN (3:2 filling the screen, borders,
   a room's end) and WIDE (4:3); touch on the game picture at 3:2.
000000000000000000000000. **0.35 (HELD DROPS IN GREEN marks owned skill drops) was on the Duo until 0.36, not tried there**
   (Dec 6 08:13, the user's "Yes, install": `adb install -r` over 0.34, versionName 0.35 read back, saves and login
   kept, the launcher seen at v0.35, no crash; published on GitHub as v0.35 Dec 6; the user: "Fix the gap. Right now the MASTERY tab only
   tracks johnathan subweapons though").
   `app.js` `holds`: a drop id of `SKILL0` (0x150) or more is skill id - 0x150, held when `owned()` has it (0x02111A6C,
   both characters' skills). 20 enemies drop skills (7 sub-weapons, 13 spells); all were white in 0.34. MASTERY
   unchanged: the ROM's SP to master is 0 for all 42 spells (only Jonathan's 23 sub-weapons, 24,000 SP); spells never
   gain SP (research notes 1.5). The library is 0.34's. PC: `killtest.py` 40 checks (new section 11: the Axe and
   Summon Skeleton at the Entrance, owned and not); pictures `..\Renders\lastkill-0.35`. On the Duo: DROPS at the
   Entrance or City of Haze: Summon Skeleton and Axe green on a file that has them.
00000000000000000000000. **0.34 (DROPS: HIGHLIGHT LAST KILL and HELD DROPS IN GREEN) was on the Duo until 0.35, not
   tried there** (Dec 6 07:30, the user's "Yes, install": `adb install -r` over 0.33, versionName 0.34 read back, saves and
   login kept, the launcher seen at v0.34, no crash; not on GitHub; the user: "an option toggles on that will auto highlight the last enemy killed in DROPS tab. The player can
   still selection others and scroll but this would make grinding easier as you can see the drop rates", then
   "highlight if the player has that drop in their inventory, like change the text color to green or something. Also
   be a toggable option"). Both in SETTINGS between TAB SIZE and REWIND, both ON at first (prefs `followKills`,
   `markHeld`; `LinkBridge.followKills()` / `markHeld()`; `Host.info`). `app.js` `killWatch`, `holds`, `drawDrops`
   (an enemy not native to the place gets an extra card until the place changes; `dropJump` scrolls once). `poll()`
   reads P2's equipment now (0x021121E8, 14), so `linkapp/ra.js` BLOCKS has it (14 blocks; the Link isn't rebuilt).
   SETTINGS' 10 rows ran over the footer (`menutest.py`): a menu list past 8 rows gets `.list.dense` (`index.html`);
   a further SETTINGS row should go on a page of its own instead (0.38 did: SETTINGS > LINK PANEL).
   **Gap (found filming the 0.34 GIFs, Dec 6; fixed in 0.35):** `holds` checked only the bag and both players' gear,
   so a drop that is a skill (global id 0x150 + skill, e.g. City of Haze's Skeleton: Summon Skeleton, skill 78)
   stayed white though owned.
   PC: `tests/lastkill` (README there), `menutest.py`, `textcheck.sh`, `tabtap.sh`. On the Duo: kill something in a
   long room with DROPS open (the card picked and scrolled to), pick another card and scroll (kept until the next
   kill), a state load and a rewind (no jump), the green names against the bag, both settings off.
0000000000000000000000. **0.33 (save state pictures in the right colours) was on the Duo until 0.34, not looked at
   there; its fix is in 0.34** (Dec 6, the user's "Yes, install": over 0.32, saves kept; not on GitHub; the user on
   0.32, with photos of the title and the file select from another emulator: "Savestates images still show the
   inverted coloring"). A state's picture is packed by the core when it saves (`frontend/video_out.c` `a565`, apart
   from the screen output 0.32 fixed) and took red from the third byte: 0.31's pictures had the 2D swapped, 0.32's
   all of it. Now red from the low byte; `tests/colour/README.md` "0.33". PC: `tests/colour/check33.sh` (each
   picture equal to its screen at 5-6-5 bits, both screens, the forest and the name entry), a 0.33 state loads back,
   `check32.sh` unchanged. On the Duo: save a state, its picture in the pause menu's LOAD and the launcher in the
   screen's colours. States saved before 0.33 keep their old picture until saved over.
000000000000000000000. **0.32 (every 2D colour fixed) is on the Duo and published on GitHub as v0.32, not yet looked
   at on the Duo** (Dec 5; the user's "Install on adb", then "Push 0.32 to github, with release notes stating color bug
   fixed for 2d and 3d"; a photo the user sent of the first room in another emulator agrees with the PC: HP bar red,
   gold frame, the Change Cube blue, the map screen blue; the user on 0.31: "The ui
   colors are still swapped. e.g. health bar is blue instead of read. the gilded picture on second screen when startng
   a new game menu should be golden not blue, and cbes are blue not red"). The output swap dropped and 0.13's 3D swap
   undone (`tests/colour/README.md` "0.32"); the patch's `compose.c`, `line.c`, `wide.c`/`wide.h` and now
   `core/nds_api_video.c`. PC: `tests/colour/check32.sh` (2D explained as is, 3D unchanged, wide middle = screen),
   `offcheck.sh` 88/88 and 12/12, the Change Cube 21/21. On the Duo: the HP bar red, the HUD frame gold, the name
   entry's gold frame and red marble, the Change Cube blue, the map screen blue-grey; that the 3D (the players, rooms)
   looks as in 0.31.
00000000000000000000. **REWIND in WIDE draws no wide sides while it's held (found Dec 4 filming the 0.31 GIFs; not
   fixed, not seen on the Duo).** In the driver every held frame of a rewind in WIDE had black side columns (43 a
   side) and the game's own middle, 60 of 60, and no other frame (`tests/sizzle`, clip 14's first take). Likely: each
   step (`core/rewind.c` `rw_step`) loads a state, and a frame right after a load has no wide sides (the 3D side
   passes need the frame before's shadow geometry and edge read, which a load doesn't bring back; a slot LOAD shows
   the same for one frame). Since 0.24. A fix would keep the sides through a step (the wide state with the rewind
   state, or the last good sides held while stepping). Check: `w*.ppm` side columns while `rwhold 1`. The 0.31 GIF
   of rewind is in SWAPPED.
0000000000000000000. **0.31 (a state's RA progress kept until the set loads; rarity only on unlocked rows) is on the
   Duo** (Dec 4; the user: "Yes fix", to the two gaps against Secret of Mana Dual 0.34 in Dual Playbook 13, then "yes,
   install": `adb install -r` over 0.30 at 17:43, versionName 0.31 read back, saves and login kept, started with no
   crash while the Duo dozed; nothing seen on screen, no game started). `ra.c` `pend`: a state loaded with no set (CONTINUE at the app's start, before the fetch answers, or offline)
   keeps its `.ra` bytes, `load_cb` puts them in; a state saved meanwhile gets them; cleared by a state loaded with the
   set, a state with no `.ra`, `por_ra_reset`, `por_ra_live(0)`; kept through a failed fetch and the unload
   (`resumed()` unloads to ask again). `index.html` `achStatus`: "% OF PLAYERS HAVE IT" only with `a.time > 0`. PC:
   `jvm.sh` 96 of 96 (5b), `ra.sh` A-F (F new), `menutest.py`. On the Duo: CONTINUE straight after starting the app on
   a state saved partway through a counted achievement, then ACHIEVEMENTS: its progress as saved, not 0; a locked row
   with no player percentage.
000000000000000000. **0.30 (RA's warning entry hidden) is on the Duo** (Dec 4; the user: "Yes, hide it", then "Yes,
   install it": `adb install -r` over 0.29 at 16:06, saves and login kept, the launcher reads v0.30; no game started,
   so the counts are still to be seen there).
   RA's server adds "Warning: Unknown Emulator" (0 points, ID 101000001 = RAWeb's `Achievement::CLIENT_WARNING_ID`,
   `1=1.300.`, unlocks itself) to the set for a client it doesn't know; on the Duo it made 89 of the set's 88.
   `ra.c` `client_warning()` (that ID, or 0 points and a "Warning: " title) and `game_counts()` keep it out of the
   list, every count (`por_ra_list`'s heading, `por_ra_game`, the load's "u/t") and the events (no card); rc_client
   still sends its unlock. PC: `jvm.sh` 88 of 88 plus the JSON, `ra.sh` (the mock set has it and a made-up title-only
   second), `menutest.py`. On the Duo: the list and SETTINGS > RETROACHIEVEMENTS should read "of 88" and the warning
   row be gone; no card for it a few seconds into play.
00000000000000000. **0.29 (the ACHIEVEMENTS list and RA's pictures) is on the Duo** (Dec 4; the user: "We
   need a way to check the whole list of achivements on device as well", then "Can we use the images RA provides on
   first load with enabled?", then "Yes, install it": `adb install -r` over 0.28 at 15:41, saves kept; the page seen on
   the top display with RA's real set, its badges and the game's icon, 2 of 89. RA's server adds a 0-point "Warning:
   Unknown Emulator" entry, unlocked, for clients it doesn't know: it counts in the 89; hidden in 0.30). ACHIEVEMENTS in the launcher, the pause menu and SETTINGS > RETROACHIEVEMENTS while a
   set is loaded (`index.html` `achHtml` / `achPad`; `Ra.achievementsJson`; `ra.c` `por_ra_list`). Badges and the
   game's icon fetched from `media.retroachievements.org` once a set loads, kept in `files/ra-badges`, shown on the
   page (grey while locked) and the cards (`Ra.fetchImages`, `ScreenView.showCard`'s picture). PC: `jvm.sh` 84 of 84
   plus the JSON, `ra.sh`, `menutest.py`. On the Duo: the page against RA's own list for set 9407 (groups, dates,
   rarity, the unsupported count), the badges arriving on the first load (and the menu redrawing as they come), the
   unlock card's badge, the page's scrolling by pad and finger with ~100 rows of pictures, a load with no network
   (badges come at the next load). Don't call `rc_api_set_image_host` (see README "0.29").
0000000000000000. **0.28 (softcore RetroAchievements) is on the Duo, and the user says it works** (Dec 4; the user:
   "look at softcore support now", then "Yes, build 0.28", then "Install and transfer EUR rom as well": `adb install -r` over
   0.26 at 15:02, saves kept, opens with v0.28 and ROM: USA; the Europe ROM pushed to `/sdcard/ROMs/NDS` beside the
   USA one, SHA-1 checked there; the Konkr has 0.22; then "I verified it works": what exactly was tried isn't known). SETTINGS > RETROACHIEVEMENTS (OFF by
   default; LOG IN opens the app's own box, the user types their login; only the token kept), the set fetched per
   game (Europe only; the USA ROM gets a card saying so), unlock / set / offline cards over the game, the INTERNET
   permission (the app's first). PC: `tests/ra/jvm/jvm.sh` 51 of 51 (it found the 401 fault above), `tests/ra/ra.sh`,
   `menutest.py`; the APK has the 13 `Native.ra*` symbols, no DEV code, no build paths. Never against RA's server.
   On the Duo with the user's account: the login box and keyboard on the top display, the set's n of total against
   RA's page, an early real achievement, a state load mid-progress, airplane mode (Offline, Back online), QUIT TO
   TITLE and CONTINUE, a restart (token login), the USA ROM's card, the frame cost; `adb logcat -s PoRDualRA` for the
   real set's unsupported count. Not done (if wanted): counted achievements' progress line over the game (events 7-9);
   badges and an ACHIEVEMENTS list came in 0.29. Offline unlocks are only in memory (lost if the app closes first).
000000000000000. **0.27 (the Europe ROM, ACBP, SHA-1 `26fe05fa...`, in the project folder) is built, not on a device**
   (Dec 4; the user: "I put the Europe rom backup in. See if support can be added, and check softcore RA integration",
   then "Yes, build 0.27"). `..\research\europe-support.md` has the address table; README "0.27" what changed.
   - **Core:** `cheats/engine.c` `por_game_eu()` reads the game code at RAM `0x023FFE0C` each frame
     (`por_wide_patch_frame`) and sets `por_code_shift` (8, the wide patch words), `por_ov0_shift` (`0x7774`, DEV
     GOD/PHASE in ov5) and `por_ram_shift` (`0x3520`, `gpu2d/wide.c`); `POR_RAM(a)` (`wide.h`) moves the wide code's
     USA RAM addresses (`wide3d.c` layers, game state, room pointer; `line.c` game state). The driver's `warp`,
     `where` and `settle` add `por_ram_shift` since Dec 4 (the game object at 0x020F6270 + the shift; for the
     showcase GIFs), so Europe runs can warp; `room` still reads USA addresses.
   - **Panel:** `por.js` `REGIONS` (ACBE, ACBP): overlays, arm9 tables, palettes, `ram`; `POR.R`, `POR.region`,
     `POR.ramAddr` (USA RAM address to this release's; `app.js` `hex()` uses it, so `poll()` keeps literal USA
     addresses and the Link's BLOCKS check holds), `POR.arm9`. Portraits by asset number (Europe `/sc2/`). `POR.load`
     and `ART.init` drop everything cached from the last ROM.
   - **App:** `Ds.GAME_CODES` / `ROM_SHA1S` / `REGION_NAMES` / `region()` / `swapStates()`; pref `romCode` (missing =
     ACBE, every ROM before 0.27); CHANGE ROM to the other release moves `User/savestates/rom_*` to
     `User/savestates-<old code>` and back; `rom.dsv` is shared (Europe reads the USA file); the launcher's last line
     ROM: USA / ROM: EUROPE (`Host.info().romRegion`).
   - **PC tests:** driver walks (`~/por-work/eu`: `root` = the 1000% file as `eu.dsv`, state 1 Master's Keep, 4 the
     opening dialogue, 5 later in it, 6 in play in the forest (Start skips the dialogue)); the panel's pages on both
     releases (`linktest.py`, pixel-identical), `textcheck.sh` with `ROM= DUMPS= RAMS=`, USA against 0.26
     (identical), `tests/region/region.sh`, `menutest.py`, `guidetest.py`, the Link's BLOCKS check.
   - **On a device:** pick the Europe ROM (ROM READY: EUROPE), CONTINUE / START GAME, the 1000% save loads, the panel's
     tabs, WIDE at room ends, a state saved and loaded; then CHANGE ROM back to USA: its states back, the battery save
     where it was.
   - Its RA hash is linked to set 9407; the USA ROM's isn't (`..\research\retroachievements.md`). Softcore RA is the
     next step (INTERNET permission, the user's own login).
   - The Link and the Guide still take USA only (`Link.java`, `Guide.java`, `ra.js`'s ACBE check; the Link's BLOCKS
     are USA addresses).
0000000000000. **0.26 (the panel's tabs easier to hit, SETTINGS > TAB SIZE) is on the Duo** (installed Dec 4 at the
   user's "Install latest dual to retroid", over 0.24, saves kept, started with no crash, not yet tried; the user:
   "The navigation tabs on top (MASTERY, QUESTS, DROPS, and TALK are too hard to click when in a tab. For example
   scrolling down in DROPS tab makes hitting the others hard, and instead it scrolls up in drop. Increase the sizing a
   little and touch target. Have option like shantae where you can selet tab size"). The cause: a DROPS card scrolled
   up past the list kept its whole hit box over the tabs, and won (cards were pushed after the tabs). `clipHit` cuts
   list hits to their view; tab bands are `top` hits, found first, acting on pointerdown (`drag = {done: true}` so the
   pointerup does nothing); the tap slop is 8 CSS px (was 3 page px); bands at least 48 dp (`bandH`). TAB SIZE: pref
   `tabSize` 0-2, `Native.tabSize()`, plate heights `TAB_H = [20, 26, 32]` (16 before), `ART.plate(..., h)` stretches
   the column's row 7 between its top and bottom 8 rows. The Link takes the page as it is at its next build (NORMAL, no
   setting; it has no `tabSize`). PC: `tests/tabtap/tabtap.sh`, textcheck at each size, menutest, tabhit. On a device:
   scroll DROPS down and tap each tab, in WIDE (lower display), ORIGINAL (top) and the drawer; each TAB SIZE.
000000000000. **0.25 (the pull tab's bigger tap area) is built, not installed** (Dec 4; the user: "Let's increase the
   touch target on the slide out tab so its easier to hit"; the Duo has 0.24, the Konkr 0.22). `TabBox.java` (plain
   Java) gives the tab view an unseen margin, 40 dp left and 16 dp above and below, at least 48 dp each way, never past
   the panel's edge; `TabView` draws the tab at 0.24's size at an offset inside it, clipped as before. The density is
   the tab's own display's (`getDisplay().getRealMetrics`). PC: `tests/tabhit/tabhit.sh` passes. On a device: tap
   just left of the tab, above and below it, shut and open, in WIDE, ORIGINAL and WIDE SINGLE SCREEN; that the open
   panel's left edge still takes its own taps; that the tab looks as before. The Link and the Guide draw the same tab
   in their own overlay windows (`LinkService`, `GuideService`) with the old size and take taps only on it.
00000000000. **0.24 (REWIND, built into the core) is built, published on GitHub and installed on the Duo, not yet played on it** (Dec 4; the user:
   "No rewind support in core?", then "Yes, build rewind"; then "Push as a new release on github":
   https://github.com/Nihilspire/Castlevania-PoR-Dual/releases/tag/v0.24, the same APK, checked by download). L3 & X held, a REWIND row in CONTROLLER BUTTONS (no key at first), SETTINGS >
   REWIND ON / OFF (ON). PC tests pass (`tests/rewind`, `tests/keymap`). On the Duo since Dec 4 ("Duo only": `adb install
   -r` over 0.22, saves kept, it started on the user's file with no crash); the Konkr keeps 0.22. On a device: the hold and its messages, the sound muting and coming back, the cost of a state take
   (expected ~2 ms) and of a step (a JIT flush each), how far back 64 MB reaches, rewinding with FF on, and the release
   after the menu opens mid-hold. Also 0.23's list below.
0000000000. **0.23 (combos from Secret of Mana, fast forward back as a toggle, all remappable) is built, not on a
   device** (Dec 4; the user: "Check Secret of mana for the hotkey button combo code. See if we can bring over thoses
   ( Fast forward toggle, etc.) Also make it so its remappable", then "Add the combo standarad and remappable controls
   to the playbook"). PC tests pass (`tests/keymap`, `tests/fastforward`). The Duo and the Konkr have 0.22; install is
   the user's call. On a device: L3 & L1 / L2 / R1 and their messages, L3 alone still quick saving on release, the x2
   pace and its sound, a combo with L2 sent as an axis, remapping a combo and the COMBO KEY. (REWIND: 0.24.)
   `RELEASE.md` now describes the combos (its title stays 0.22 until the next release); `RELEASE-discord.txt` is
   still the 0.22 post.
000000000. **0.22 is published on GitHub** (Dec 3, the user's "Go ahead and publish the inital release. Only include
   DUAL for now"): https://github.com/Nihilspire/Castlevania-PoR-Dual/releases/tag/v0.22, the same APK as on the
   Duo (checked by download). The Link and Guide aren't in the repo or the release. The test scripts' absolute paths
   were made relative for v0.24 (to the script's own folder; old scratchpad inputs as `${SCRATCH:-/tmp}`); this
   CLAUDE.md still names the playbook by its Windows path.
00000000. **0.22 (THE END card in the bad ending says THE BAD ENDING; the user's "Yes, fix it") is on the Duo**
   (installed Dec 3 over 0.19 with `adb install -r`: versionName 0.22, saves kept, started with no crash, the
   launcher seen on the top display; nothing played). It carries 0.21's and 0.20's untried checks below.
   - **What it has:** 0.21 and 0.20. Only `app.js` "THE END" changed:
     - `whichEnding(r)`: story bit 15 (`r.story[0] & 0x8000`) means bad, else good. 0.16-0.21 took any area-12
       ending for good.
     - The bad heading is THE BAD ENDING (was "BRAUNER DEFEATED: THE BAD ENDING", never shown, and wrong).
     - `endWatch` turns an open, unsaved card bad if the flag shows a poll later.
   - **PC:**
     - `endtest.py ... bad` passes 11 of 11, and the good ending's full test passes;
     - the libraries are byte-identical to 0.21's.
   - **On the Duo:** installed only. The bad ending needs a file at the sisters' fight that doesn't free them.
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
   rebinding: done in 0.21, SETTINGS > CONTROLLER BUTTONS; combos: done in 0.23; REWIND: 0.24.)
