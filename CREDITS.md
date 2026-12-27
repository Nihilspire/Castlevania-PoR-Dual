# Portrait of Ruin Dual: credits

**Emulator core: SeedlessDS** by SapphireRhodonite
(https://github.com/SapphireRhodonite/SeedlessDS, app @ `97b71ac`, core SeedlessDS-Core @ `ef1a4ba`),
GPL-3.0-or-later. SeedlessDS-Core is reconstructed from **DraStic** r2.6.0.4a, whose original
authors include **Exophase**; it is not an official DraStic release. This app builds the core from
source with the changes in `native/seedless-dual.patch` (the wide picture, rewind (`src/core/rewind.c`,
0.24), RetroAchievements' frame and save-state hooks (0.28), a plain-file save-state rename, test counters) and its own JNI layer. The full GPL-3.0 text is in `assets/licenses/GPL-3.0.txt`.

**Within the core:**
- Replacement BIOS files (BSD-2-Clause), as shipped by SeedlessDS.
- Game database entries derived from **melonDS** (GPL-3.0-or-later).
- **Lua** 5.3 (MIT).
- The core's archive support (libarchive, unarr, LZMA SDK) and Wi-Fi (melonDS, ENet) are left out of
  this build; `native/rom_plain.c` keeps the core's plain `.nds` reader.

**RetroAchievements** (0.28, softcore only): **rcheevos** 12.3.0 by the RetroAchievements team
(https://github.com/RetroAchievements/rcheevos, MIT; the text is in `assets/licenses/rcheevos-MIT.txt`), in
`native/rcheevos` with the disc, zip and encrypted hashing left out. The app's glue (`native/ra.c`) follows
upstream SeedlessDS's `ra_client.c` (GPL-3.0-or-later). Not affiliated with RetroAchievements.org.

**The graphics modes** (0.66, `native/gfx`): Khronos's OpenGL ES 3 headers (MIT, `native/gfx/khr`).

**Game data formats** from LagoLunatic's **DSVEdit** (https://github.com/LagoLunatic/DSVEdit) and its
RAM map. Quest hints from the Castlevania Wiki and the GameFAQs guides by Nyst and Crypt
(see `research/por-research-notes.md`).

**Nothing from the game ships.** The player supplies their own *Castlevania: Portrait of Ruin* (USA or Europe)
ROM; every name, drop table and number on the panel is read from it at run time.

*Castlevania* is a trademark of Konami. This project is not affiliated with Konami or Nintendo.
