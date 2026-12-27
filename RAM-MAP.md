# Portrait of Ruin (USA, ACBE) RAM map: what this app reads

Fuller references: `..\research\por-rom-format.md` (DSVEdit's formats and RAM map, with citations) and
`..\research\por-research-notes.md` (mastery, quests, drops). `..\Ram addresses.txt` is the
RetroAchievements notes for the **EU** release: its addresses are +0x3520 from these.

**Europe (ACBP, played since 0.27):** every address below from 0x020F61B0 to past 0x02122C00 is 0x3520 later in the
Europe game (checked in the driver on its RAM dumps, `..\research\europe-support.md`); the panel keeps these USA
addresses and moves them with `POR.ramAddr` (`app/assets/link/por.js`), the core with `POR_RAM()` (`gpu2d/wide.h`).
Later RAM (the BSS past it) moves by 0x3720 or more; nothing here reads it.

"Seen" = read in the desktop driver, from a 1000% save (Master's Keep) and a
new game (Entrance), and checked against what the game shows or the ROM's own tables.

| Address | Size | What | How established |
|---|---|---|---|
| 0x020F6284 | u8 | Game state: 0x02 in play, 0x05 title, 0x07 pause, 0x08 a shop, 0x09 the quest menu, 0x0B logos, 0x0C credits, 0x12 file menus; +1 a sub-state (credits: 1, 2, 3) | DSVEdit RAM map (`research\por-rom-format.md`); seen 0x12 at the file menu, 0x02 in play. The shop view (0.14) keys on 0x08. 0.16: seen through the real ending in the driver (`tests/endcard`): play, epilogue (2 in area 12), credits 0x0C, logos 0x0B, title 5. 0.20: **0x06 GAME OVER** (sub 2, 3), seen at the end of the bad ending (`tests/endcard` `mkbadending.py`): its scene in area 12 (state 2), then 6, logos, title; no credits |
| 0x02111768 | u32 | Current room metadata pointer (arm9) | DSVEdit; seen; matched to the ROM's room lists to name the place (Master's Keep, Entrance) |
| metadata +0x14 | u32 | The room's entity list: 12 bytes each, x s16, y s16, a byte, **type +5** (2 = special object), **subtype +6**, var A u16 +8, var B u16 +10; an x of 0x7FFF ends it. **Europe numbers its special objects 0x20 higher** (every one seen, 0x16 to 0xA7; 0x01 is 0x01 in both); types, places and vars the same | 0.53: 19 rooms' lists read in both releases' RAM and compared; the WIDE code finds a room's 3D scenery by it (`docs/widescreen.md` "0.53"), in rooms entered by doors too |
| 0x02111785 | u8 | Current area (0 = castle; 12 = the endings: the epilogue after Dracula, and the bad ending's scene) | DSVEdit; seen 0 in both. 0.16: 12 from the epilogue through the credits to the title. 0.20: 12 in the bad ending too, from its scene through GAME OVER to the title |
| 0x02111BF8 | 0xC0 | Owned items: a 4-bit count per item, low nibble first, **a block per kind**: consumables (96) 0x02111BF8, weapons (73) 0x02111C2C, body (58) 0x02111C54, head (38) 0x02111C74, legs (29) 0x02111C88, accessories (42) 0x02111C98; each by its index in its own table | 0.18: the game's own count read (ov0 0x021E45A4, given global id + 1: 0x021E4860 the kind, 0x021E47E0 the index) reads these bases; the padding after the consumables and the weapons is 0 in both saves; TALK's accessory check (0x129) came out as the game's in `tests/talk`. **0.14-0.17 read one run by global id**: right for consumables only (the 0.14 check was the USE ITEM page: Potion 9, High Potion 9, ...); equipment was 8+ places off. Unused "---" entries can show a count |
| 0x02111BB0 / B4 | u32 x2 | Story flags (DSVEdit "event flags"): bit n is event n, the var_a of a room's event object. TALK reads 0x02111BB0 & 0x40000000 and 0x02111BB4 & 0x08 / 0x10 / 0x20. **0x02111BB0, the sisters (0.20):** bits 14 and 16 the scenes in their room 0:11:1 (before the fight; after it on the good path, they're freed); **bit 15 the bad ending's scene**, set on the frame the area becomes 12 until GAME OVER (clear through the good ending's epilogue: 0xC03F7FFE; THE END card tells the endings apart by it since 0.22); **bit 31 picks the path** after their fight: set, freed (object 0xA4, event 16), clear, the bad ending (0xA3, event 15) | 0.18: arm9 0x02038D20; the 1000% save holds 0xC00F7FFE / 0x000000F8. 0.20: 0xA3's and 0xA4's create code (overlay as loaded, 0x022E91F4 / 0x022E8DB4; the special-object create table 0x0221D908, an entry per subtype) tests G + 0x1B940 & 0x80000000 (G = [0x020CA580] = 0x020F6270); the bad ending played in the driver with bit 31 cleared, the good path with it set, Sanctuary owned or not (`tests/endcard`). At GAME OVER the game put the word back to its value before the fight, plus bit 22. What sets bit 31 in a new game not found. **0.50 (Dec 18), from the ROM:** bit 30 is set by Wind's scene as he tells his real name (overlay 79, the code after special object 0x98's create at 0x022EBD6C: text 0x6CD "Let me tell you my real name...", then G + 0x1B940 \|= 0x40000000); TALK's locket talk 0x725 is on only while you hold Stella's Locket and bit 30 is clear. **Bit 10 is the cog** (event 10, object 0x9E in the Tower of Death's 0:8:1, overlay 86: text 0x743 "Cog is inserted. We can get through now!", the Cog, item 0x4E, taken, then the event ended by 0x021D12D0, which sets the object's own event bit); DSVEdit's note "0A - talking to Wind about Stella's locket?" is wrong. Room 0:8:14, beside Stella's 0:8:15, has objects 0xB3 (event 0x27: without the Cog, text 0x742 "This door doesn't look like it'll open...") and 0xB2 (event 0x26: with it, sets 0x02111BB4 \|= 0x40). Bit 9 is Stella's solo room 0:8:15 (object 0x9D); its overlay also holds the scene after her fight (text 0x6CC, Loretta comes for her) and Charlotte's locket talk (0x744 / 0x745). The panel's boss page shows her solo tip while bit 30 or bit 10 is clear (`app.js` `stellaSolo`). Bit 14 is still clear during the sisters' fight (`tests/boss` dump `sisters_t60`: 0x400E3FFE): their room's events are set as each scene ends |
| 0x02111BF0 | u32 | More flags; TALK reads & 2 | 0.18: arm9 0x02038D20 (G + 0x1B980) |
| 0x02111ED4 + i | u8 x52 | TALK's talk 0x714 + i: bit 0 unlocked, bit 1 heard (G + 0x1BC64) | 0.18: arm9 0x02033638 reads, 0x020336A4 sets heard, 0x0203377C / 0x02033710 unlock / lock; seen in the driver, the game writing them as `tests/talk` predicts. All 0 in our test saves (TALK never used) |
| 0x02122BE6 | u16 | The talk the room or fight sets for TALK (G + 0x2C976), 0 for none; TALK plays it before any other (outside 0x714-0x747: 0x71B) | 0.18: written by boss and room overlays; seen 0x716 in a new game's Entrance; poked 0x72D, TALK played 0x72D |
| 0x02111A6C | 0x38 | Owned skills: a 4-bit count per skill index 0-107 (the skill table's order), 8 to a 32-bit word, low nibble first; non-zero = owned | 0.7: overlay 0 `0x02215B2C` sets, `0x02215B88` reads, `0x02214F34` adds clamping 0-9; arm9 `0x02048810` gives a skill (a sub-weapon not owned gets 1). Seen: all 23 masterable sub-weapons owned at 1000%, none at new game (skill 92 owned there) |
| 0x02111AAC | 0x24 | Bestiary "killed at least once" bits | DSVEdit (read, not shown yet) |
| 0x02111CB8 + 2i | u16 | Sub-weapon i's SP: `& 0x1FFF` SP, `& 0x8000` mastered | DSVEdit; seen: all 23 mastered at 1000%, 0 at new game |
| 0x02111D76 + 2i | u16 | Kills of enemy i | DSVEdit; seen (Zombie 189, Bat 80 at 1000%) |
| 0x02111EAC + i | u8 | Quest i: 01 offered, 02 accepted, 04 ready, 08 done | DSVEdit; seen all 37 done at 1000% |
| 0x02111BA0-AB | bits | Breakable walls already broken (with other room marks); cleared, all 36 walls stand again (special object 0x3B) | Dec 20: `tests/rings` |
| 0x0211217C | u16 x7 | Jonathan's equipment: weapon, sub-weapon, body, head, legs, accessory 1, 2 (local indexes, 0 none) | DSVEdit; seen sub-weapon 0x0C (Cross) at 1000%, all 0 but weapon and body at new game |
| 0x02111FE0 | u16 | Jonathan's LCK with gear | Action Replay codes (research notes); seen 78 at 1000%, 3 at new game |
| 0x02112030 | u16 | Charlotte's LCK with gear | Derived offset; seen 86 at 1000% |
| 0x020FCAB0 / B4 | s32 20.12 | Player 1 X / Y | DSVEdit; seen moving with the pad |
| 0x0211216C / 6E | u16 | HP / max HP (shared by both players) | 0.15 DEV: GOD holds the first at the second in play; the driver's `where` prints both |
| 0x02111F98 | u32 | The controlled player's entity (else player 1 at 0x020FCA80); entity +0x30 / +0x34 X / Y (20.12), +0x3C / +0x40 velocity | 0.15 DEV: `hold` writes these each frame; the scan's camera followed it in every room |
| 0x020CA580 | u32 | The game object G (0x020F6270); G+0x1C..0x1F transition bytes, G+0x1B000+0x7C2 / 7C3 sector / room and +0x7C4 / 7C6 X / Y of the next room | 0.15 DEV: the driver's `warp` writes what TeleportPlayer (0x02032D90) and TriggerRoomTransition (0x02032CF4) write (`native/drive.c`); every area reached |
| 0x02111A32 / 33 | u8 | Current sector / room **as the last warp set them: walking through a door doesn't change them** (the metadata pointer at 0x02111768 does follow) | 0.15: `where`; matched the warp's target in all 806 rooms. 0.20, 0.53: seen unchanged through doors |
| 0x02111744 | u8 | 6 while a room transition runs | 0.15: `settle` waits for it |
| 0x02112458 + 0x70i | 0x70 x4 | The room's layers as `DrawTiles` (0x02003314) reads them; base `[0x020F6270] + 0x1C1E8` | Disassembly and RAM dumps (0.4); seen in the Entrance (4 layers: rates 1, 1, 0.75, 0.25), the forest (768 wide, rates 1, 0.5), the Master's Keep save room (256 x 192) |

## The run's numbers (0.16, THE END card)

Each was checked against the game's own pause screens from several sources:
- the 1000% save;
- saves 16524 and 21719 (save 18639 is an empty file);
- a new game;
- the 1000% save with its map bits poked to 987.00%.

The ending was played through in the desktop driver (`tests/endcard/README.md`).

| Address | Size | What | How established |
|---|---|---|---|
| 0x0211174C | u32 | Global flags: 0x80000000 an event (talk) running, 0x2 a boss fight, 0x08000000 not in a game | 0.16: the Throne Room talk holds 0x80000000 until the fight; seen 0x00040006 as the fight starts |
| 0x021119DC | u32 | Bosses beaten: bits 1-16 Dullahan to Death, 17 Dracula, 18 set after True Dracula. A finished file holds 0x00F9FFFE: Dracula's bit is cleared after the credits | 0.16: 0x00FFFFFE right after the fight, reset about 13,860 frames after it (late in the epilogue, just before the credits). The card counts bits 1-16. 0.20: **bit 14 = Stella and Loretta** (cleared, the 1000% save's fight in 0:11:1 came back; `tests/endcard/badwarp.py`); put back to its value before the fight at the bad ending's GAME OVER |
| 0x021119FC | s32, 20.12 | The camera's x with its fraction: what scenery's rates are multiplied by | 0.53: the painting rooms' backdrop (`docs/widescreen.md` "0.53"), drawn on the sum in every frame of 7 walks on each ROM (Europe +0x3520) |
| 0x02111A08 | s32, 20.12 | The camera's x in whole pixels: what things are drawn against. A picture's place needs both: rate by the one, place by the other | 0.53: the same walks; with one camera for both the curtain shook by a pixel |
| 0x020F621C / 0x020F6220 | s32 x2 | The screen shake this frame, whole pixels, right and down positive; in every vertex, not in the layer structs. May already be the next frame's when a frame's 3D arrives | 0.65: RAM searches through a Treant's thump and a Griffon Wing bump (one match each), then 0x0201E9C0, which writes them; Europe + 0x3520, seen in six shakes there |
| 0x02111A55 / 56 / 57 | u8 x3 | The shake's frames left, and its masks across and down (a random number and'ed with each: the Treant 1 and 4, the Griffon Wing 0 and 7). 0x0201EAF0 starts one. Poke the masks, then the frames, to shake any room | 0.65: 0x0201E9C0's code; pokes in ten rooms |
| 0x021119E0 | u32 | Play time in frames (60 a second) | 0.16: the pause screen's TIME on five saves |
| 0x02111F51 | u8 | Mode: 0 Jonathan & Charlotte, 1 Richter, 2 the Sisters, 3 Old Axe Armor, 4 Boss Rush, 5 the shop | 0.16: 0 on the saves checked; Dec 19: 1-4 seen in play (the 1000% save's other files, Boss Rush from the title); 5 is DSVEdit's name, not seen |
| 0x02111F52 | u8 | Who the file's party is, in its own numbers: 0 Jonathan & Charlotte, 1 the Sisters, 2 Richter & Maria, 3 Old Axe Armor. Boss Rush takes any file, so there it says who plays | 0.56: Boss Rush started with each of the six files; every mode's dump |
| 0x02111746 | u8 | The file picked on SELECT DATA, 0-5 (a new one's too) | 0.56: all six, and a new file in the sixth |
| 0x02111F53 / 54 / 56 | u8 | The pair's characters (0 Jonathan, 1 Charlotte, 2 Stella, 3 Loretta, 4 Richter, 5 Maria, 6 Old Axe Armor) / the partner / the one in control | Dec 19: a dump in each mode; 56 changes with X |
| 0x020FC514 | u32 | Boss Rush's clock, 60 a second (the game draws it only between fights) | Dec 19: against the clock on screen, up by 60 in 60 frames, in the rest room and in a fight |
| 0x020FC4B8 | u16 x 2 | The touch as the game reads it, x and y in DS pixels (copies follow it) | Dec 19: two touches compared |
| 0x02111F55 | u8 | Difficulty: 1 hard (always 0 in Boss Rush) | 0.16: 1 on the 1000% save (a hard-mode file) |
| 0x02112168 | u8 | Level, shared by the pair (the pause screen's LV); 0x021121D4 reads 0 | 0.16: five saves |
| 0x021121C0 / C4 | u32 | EXP / gold | 0.16: five saves |
| 0x02111794 .. 0x0211196D | 2 bits a tile | Explored map tiles, a list per map: Castle 0x02111794, Haze 0x021118AC, 13th Street 0x021118D6, Sandy Grave 0x021118F8, Forgotten City 0x02111922, Nation of Fools 0x02111812, Burnt Paradise 0x02111844, Forest of Doom 0x0211186C, Dark Academy 0x02111890, Nest of Evil 0x0211194E; a tile counts with either bit set | MapGetPercentExplored (arm9 `0x02032DF0`) |

**In modes 1-4** the play time, the bosses' bits, the map, LV, EXP, HP and MP are kept as in the main game; the kill counts
(0x02111D76) are **not**: the same enemy killed in modes 0-3 gave its EXP each time, its count going up in mode 0 alone.
The clock goes on while the word PAUSE is up there (the game state stays 2). A new file starts at 0 with no bit set.
**0.56, bits 19 up of 0x021119DC:** 19 Balore, 20 Gergoth, 21 Zephyr, 22 Aguni, 23 Abaddon, 25 the Nest's Doppelganger
(`tests/altmode/nestbits.py`: each fight won); the trio and the second Creature pair set none. Those first five come back
with their bit set, the Doppelganger doesn't. **Their epilogue is area 0, sector 12** (the main game's: area 12), about 360
frames after True Dracula falls; about 1,080 later bits 17 and 18 are cleared, then the credits (state 0x0C), 0x0B and the
title. Story bit 15 (0x02111BB0), the bad ending's in the main game, is set all through them.
**Boss Rush** is area 10, a sector a course, a fight a room with an empty room at each end: 8, 10 and 12 rooms. The room in
play is the pointer at 0x02111768, found in the area table (USA 0x020DF36C, Europe 0x020E2288: the program's, not moved by
0x3520). Its clock stops in the last room.
Finished files' bosses: Richter and Old Axe Armor 0x00F9EFFE (no Whip's Memory), the Sisters 0x00F90FFE (also without
Stella, the Sisters, Brauner). `..\research\alt-modes.md`.

MAP RATE is the game's own formula (MapGetPercentExplored, arm9 `0x02032DF0`):
- for each map, the tiles with either bit set ×1000 ÷ that map's tile count, rounded down;
- the tile counts are a u16 table at arm9 `0x020BF914`: 498, 161, 130, 163, 175, 193, 156, 136, 110, 124;
- the total is the sum of the ten maps (10000 = 1000.00%).

The pause screen showed 987.00% for the poked save, and the card's sum agreed.

Room layer struct (used by the core for room edges, `gpu3d/wide3d.c`):

| Offset | Size | What |
|---|---|---|
| +0x00 | u32 | Layer data pointer (0 = layer unused); its byte 0 = width in screens, byte 1 = height in screens |
| +0x08 / +0x0C | s32 20.12 | X / Y: minus the layer's scroll (`DrawTiles` takes x / 4096 rounded toward zero) |
| +0x10 | u32 | Z for the layer's quads (through 0x02010B64) |
| +0x14 / +0x18 | s32 20.12 | X / Y scroll rate (0x1000 = with the camera; seen 0xC00, 0x800, 0x400) |
| +0x38 / +0x3A | u16 | Width / height in pixels |
| +0x54 | u32 | Polygon ID of the layer's quads (seen 14-17) |
| +0x58 | u32 | Alpha (0x1F) |
| +0x5C | u16 | Polygon attribute bits; `DrawTiles` ORs in 0xC2 |

Polygon attribute light bits as tags (the game draws nothing lit): 2 room layers, 1 player, enemies and
effects, 0 the HUD drawn in 3D. The play screen's OAM: priority 0 the HUD and message boxes; priority
1 pickups lying in the room (the Change Cube: 16x16, tiles 16/18, palettes 11/13, its 9-bit x past
255 when it's right of the screen). Seen over the forest, the Entrance and the 1000% save's Master's
Keep walk (`tests/edges/oamall.py`).

Code (overlay 0, for the DEV build's GOD and PHASE, `docs/roomscan.md`): ApplyDamageToPlayer at
`0x0220837C` (first words `push {r4-r6,lr}; ldr r2,[pc,#0x108]`), its HP subtraction at `0x02208418`
(`sub r2,r2,r4`). Found from DSVEdit's notes on CalcDamageToPlayer's callers.

The panel uses the higher of the two LCKs for drop chances (the controlled character isn't read yet).

## The upper screen's page (0.61, DOMINUS with the LINK panel off)

`0x02111F4C` u8 the page the game remembers (0 map, 1 status), `0x0211AB30` / `31` the page shown / wanted, `0x02111F4D` the last enemy hit
(0x9B none), `0x0211174C` & 0x80103140 SELECT not taken, `0x02111F51` the mode (only 0 has a status page). How it was established, and the
page's own numbers: `../research/select-page.md`; read by `StatusPage.java` and `status.js`.

## Bosses (0.38, BOSS HP)

Read by the app (`BossWatch.java`), not the panel: the panel gets the result through `Native.boss()`. Seen in the
desktop driver in every boss fight from the 1000% save (`tests/boss/README.md`, `mkdumps.py`), and on the Europe ROM
for Dullahan, Keremet and Death (these addresses + 0x3520).

| Address | Size | What | How established |
|---|---|---|---|
| 0x0211174C | u32 | Global flags (above): **0x2 from the moment you enter a boss's room** (0x83 as it loads, then 0x2 through the fight, still set after the boss falls while you stay), 0x4 once it's beaten | 0.38: every fight's dumps; never set in the 68 ending dumps |
| 0x020FC500 + 0x160 n | 0x160 | Entity slots. The room's own entities (those its list places, the boss among them) take 0x31-0x80; what a boss throws or calls up (Dagon's tadpoles, a copy of Loretta, Medusa's snakes) 0x81 on; scenery's pieces too (the painting rooms' backdrop: update routine at +4, polygon ID +0x20, rate +0xD0) | 0.38: every fight; slot 0x81 on never held a boss itself |
| slot +0x00 | u32 | Code run each frame: a boss's own is in its overlay (0x022xxxxx, Europe 0x022dxxxx); some parts run arm9 code (0x0201291C, Europe 0x02012B58) and still carry the boss's id | 0.38: Dullahan's armour pieces, Balore's, Gergoth's and Aguni's parts |
| slot +0x120 | u16 | Bit 0x80 alive, 0x40 dying (HP reached 0, 0x80 gone) | 0.38: every fight's end |
| slot +0x128 | u16 | HP. There is no max HP anywhere in the slot (searched for the ROM's HP and the HP at the start) | 0.38 |
| slot +0x132 / +0x133 | u8 / u8 | Enemy id (0x81-0x9A the bosses, `POR.enemies`) / type: a boss's main slots are 0; Legion's shell of bodies (500 HP each) and Abaddon's locusts are 1; Loretta, and Death beside Dracula, are 1 alone | 0.38 |
| 0x02111A32 | u8 | Sector (above): with the area, picks the full HP of the bosses the game sets apart as they start: Death in area 0 sector 7 3333 (ROM 4444), Stella in area 0 sector 8 1875 (2500); in area 9 (the Nest of Evil) the Doppelganger 2000 + twice the player's max HP, 0x0211216E (0.56: five values of it tried; 4000 at 1000; ROM 2000) and Fake Grant 3500 (3800) | 0.38: their HP at the fight's start in the driver, and a state loaded mid-fight |
| 0x021119DC | u32 | Bosses beaten, a bit each (the 1000% save: 0x00F9FFFE); a fight's room skips its boss while its bit is set | Dec 10 (`tests/boss/watch.py`): cleared before each warp in, set as the boss falls. The final fight: Dracula or Death falling sets bit 0x00020000 and ends it at once (a scene, then True Dracula, 0x00040000 as he falls) |
| 0x02111BB0 | u32 x 2 | Story events seen, bit n = event n: a room's event object (entity type 2, `var_a` its number) plays only while its bit is clear, and its scene starts some fights. The 1000% save: 0xC00F7FFE / 0x000000F8. Bit 9 Stella's scene before the Master's Keep, 12 Death's in his tower: a warp in skips the scene, and the boss stands frozen unless its bit is cleared too. **Event 32 (0x02111BB4 bit 0) brings the Whip's Memory**: his entity in 0:11:1 comes behind a condition entry (type 8, 0x20), and the scene before him plays while it's clear; set it and clear 0x021119DC bit 12 | Dec 10: `watch.py`'s `stella_ev` / `death_ev` against `stella_in` / `death_in`; the room's entity list (metadata at [0x02111768], list at +0x14, 12 bytes an entity: x, y, b4, type, subtype, `var_a` u16 at +8, `var_b` +10, ends at x = 0x7FFF) |
| slot (0x81 on), Death | | Death's chain move: a turning square of chains whose corner ring is an id-0x90 slot with 300 HP and alive bits 0x88, from 0x81 on (code 0x022E1254), so the app's reading (0x31-0x80) never shows it. True Dracula's 9999-HP piece (alive 0x88) is the same kind | Dec 10, `death_ev` and `dracula_kill4` |
