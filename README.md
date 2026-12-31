# Portrait of Ruin Dual 0.70

*Castlevania: Portrait of Ruin* (Nintendo DS, USA or Europe) companion application: A guide panel slides out over the screen with information taken from the running game's RAM addresses. It shows what the game keeps to itself or allows for easier access to the information:
Sub-weapon mastery, what each of Wind's quests needs and where to find it, and every enemy's drops with your real chance of getting them, a dialogue log and some more improvements (Like widescreen support).

<img width="1280" height="640" alt="social-preview" src="https://github.com/user-attachments/assets/1e146243-dae5-4e0e-ac2b-484fc755fdf2" />


## Ai Assisted?
- Feel free to skip if you feel strongly about the topic. Initial RAM mapping and code was done with assistance of Claude's `Opus 5.5` model. Code is open source so feel free to human it up if you want to.

An unofficial fan project for Android. You need your own copy of the game: nothing from the game comes with the app.

## What it does
- **Widescreen:** the game draws at the shape of your screen (16:9, 16:10, 5:3 or 3:2), with more of the room at each side instead of black bars. Enemies and items display properly in the expanded space. The HP and MP box sits at the picture's left edge, as it does on the DS screen. One-screen rooms, narrow rooms and menus get a changeable border.
  <img width="540" height="605" alt="02 Widescreen 16x9 - Forest of Doom drawn out to the sides" src="https://github.com/user-attachments/assets/313f5c79-c243-40d5-964d-9d6e4f3a96f2" />
  <img width="2000" height="2240" alt="03 Borders - frames for rooms narrower than the screen" src="https://github.com/user-attachments/assets/93cfc072-c5ef-4a9d-86c4-913d774864a2" />
- **Five screen layouts,** Original, Swapped, Wide Rendering, Wide Rendering Single screen and Dominus. Supports single screen handhelds.
  
  <img width="540" height="605" alt="04 Screen modes - Original, Swapped, Wide, Dominus, Wide Single Screen" src="https://github.com/user-attachments/assets/12a60611-29da-44e2-a0f8-9414afa9127c" />

- **Screen looks and graphics effects:** make every screen look like an LCD or a CRT (SCREEN LOOK), draw the 3D scenery at your
  screen's resolution (SHARP 3D), and have lamps, candles and spells light the room (HD-2D LIGHT). All off until you turn them on.

- **MASTERY:** each sub-weapon you own, its SP against what mastering it takes, and the enemy in the current area worth the most
  SP.
<img width="540" height="605" alt="12 Mastery - SP per sub-weapon and the best enemy to farm" src="https://github.com/user-attachments/assets/cc158aae-062a-4258-9101-9cd992302da9" />


- **QUESTS:** all 37 of Wind's quests with their status, what each one needs, how many you hold, which enemies drop
  it, where they live and your chance at your current LCK. Four views across the top: IN THIS AREA (quests with
  something to do where you are, and those ready to turn in), ACTIVE, READY and ALL, each quest's progress on its row.
  <img width="540" height="605" alt="10 Quests - what each quest needs, who drops it and where" src="https://github.com/user-attachments/assets/9b5df8bb-a8d0-4d75-802b-d216af7f5625" />
  
- **DROPS:** every kind of enemy in the area you're in: one on a large card like the game's own enemy page (picture,
  HP, EXP, SP, weaknesses, and both drops with the chance at your LCK, each with a TRACK button), the others in rows
  under it with their main drop. The list only displays enemies in the current area.
  When you kill an enemy, it takes the large card (HIGHLIGHT LAST KILL), and drops you already have
  are green (HELD DROPS IN GREEN). A drop one of Wind's quests still needs has a pink Q. FILTER shows all, only
  enemies with a drop a quest needs, or only drops you don't have. Tap a card or row for that enemy's own page: both
  drops in large bars with the kills each takes on average, where it lives and its description.
  <img width="540" height="605" alt="09 Held drops - a Zombie drop picked up turns green" src="https://github.com/user-attachments/assets/04d4c08f-52a6-4e66-8ab5-c1e09c3b11f9" />
<img width="540" height="605" alt="08 Last kill - DROPS goes to the enemy you just killed" src="https://github.com/user-attachments/assets/35e89df3-925b-4ffe-8fed-0b075f1aa1cd" />

- **TRACK:** on the large card or an enemy's page, TRACK on a drop counts your kills of every enemy that drops it and shows the item and
  the count in a small box over the game, until you get one (GOT ONE AFTER n KILLS). RESET starts the count again and
  STOP ends it.

- **TALK:** what the pause menu's TALK would say right now, line by line, with each speaker's portrait. Allows you to see the current room's dialogue without menuing.
  <img width="540" height="605" alt="13 Talk - the next talk before you hear it, in the Nation of Fools" src="https://github.com/user-attachments/assets/3ffffbaf-0b02-4edf-ad7b-8bdcef02ae11" />

- **Boss fights:** walk into a boss's room and its HP bar pops up over the game (up to three bosses at once), and the
  panel pops up as the boss's page: each boss's HP, weaknesses and resistances, and a hint on how to beat it, a tap
  away.
  <img width="540" height="605" alt="15 Boss help - Dullahan, the options, HP bar only, the hint before and after a tap" src="https://github.com/user-attachments/assets/a0cac22b-eea3-4bb5-8547-841c76843845" />

- **Important Item Check:** A panel opens on your items and warns you before you sell one a quest needs, or one you can only
  get once.
  <img width="2000" height="2240" alt="11 Shop - a warning before you sell a quest item" src="https://github.com/user-attachments/assets/0ec18127-4c57-4933-b6da-44165049dcfa" />

- **THE END:** When the credits roll, a card with your run in numbers (time, map rate, quests, bosses, mastery, kills,
  level) appears that you can sign with a finger and keep: tap the signing field and it fills the whole screen. Look
  at your signed cards any time under SIGNED CARDS, in the launcher's SETTINGS or the pause menu. In WIDE SINGLE SCREEN, once you save it the card
  shrinks to a small box with the time, the date and your signature, so the credits stay in view; tap the box for the
  whole card.
  <img width="2000" height="2240" alt="22 The End card - your run in numbers, signed" src="https://github.com/user-attachments/assets/62b39dd7-ecba-4e7b-bd92-33c1aa7064b9" />

- **Pages for the extra modes:** Richter & Maria's, the Sisters' and Old Axe Armor's modes have no quests, drops or TALK,
  so the panel switches to **RUN** (the game's clock, your best time, and each boss's time ahead or behind it),
  **ENEMIES** and **MAP**. Boss Rush gets a RUN page with a time for each fight.
- **The Sisters' mode on a controller:** the right stick moves a cursor over the game, and R1 touches the screen there. It can
  be turned off in SETTINGS > GAMEPLAY.
- **Save states:** Four slots, each with a picture, plus a quick save and CONTINUE.
- **Save file import and export:** bring your save over from another emulator or a flash cart, or take it out to one.
- **Rewind, fast forward and combos:** hold L3 and X to rewind up to about a minute, L3 and R1 for fast forward, L3
  and L1 / L2 to save or load slot 1. Every button and combo can be remapped.
- **RetroAchievements (softcore):** log in with your RetroAchievements.org account and earn Portrait of Ruin's
  achievements as you play. Needs the Europe ROM. Off until you turn it on (see RetroAchievements).
  <img width="540" height="605" alt="21 RetroAchievements - an unlock, then every achievement with its badge" src="https://github.com/user-attachments/assets/40f000a2-e797-4f97-8177-6ee746c4ab7e" />

- **ACHIEVEMENTS list:** every achievement in the set with its badge, points and description, what you have and when
  you got it, how far along the counted ones are, and, once you have one, how many players have it.


## What you need
- **Android 8.0 or newer**, 64-bit (arm64-v8a). SCREEN LOOK and GRAPHICS need Android 10 or newer.
- **Two screens** for the two-screen layouts. Playtested with the Retroid Pocket Duo and Microsoft Surface Duo. On one-screen devices it starts in WIDE
  SINGLE SCREEN; DOMINUS works there too (see Screens).
- **Your own *Castlevania: Portrait of Ruin* (USA or Europe) game file:** a plain `.nds` file, not zipped, 64 MB.
  USA SHA-1 `382602e3615b2282eead584014125e71b5b0f033`, Europe SHA-1 `26fe05fa12019facea91556e4e6b00ba6989e15d`.
  The app checks the file when you pick it, and the launcher shows which one is in. Other regions (Japan) aren't
  accepted. A different dump of either is accepted with a warning that some panel numbers may be off.
- **For RetroAchievements:** the Europe ROM, an internet connection and a RetroAchievements.org account.

## Install
1. Download `Portrait.of.Ruin.Dual.0.70.apk` from the Assets of
   [the latest release](https://github.com/Nihilspire/Castlevania-PoR-Dual/releases/latest).
2. Open it on the device. The first time, Android asks you to allow installs from the app you opened it with (your
   browser or file manager).
3. Start **Portrait of Ruin Dual** and choose **PICK ROM**, then pick your game file. The app keeps its own copy
   (64 MB), so the file can stay where it is.
4. Choose **START GAME**.

**Updating:** install the new APK over the old one. Your save files will remain through updates.

**Uninstalling**: Deletes your saves and save states. Use **Export** to get the game's save file first before uninstalling (SETTINGS > SAVE FILE > EXPORT SAVE FILE).
Save states can't be exported currently; only the in-game save is exported.

## Screens
SETTINGS > PICTURE > SCREEN LAYOUT. WIDE is the default with two screens, WIDE SINGLE SCREEN with one. On one screen the panel is
drawn as large as the screen's height allows (2x on a 960 x 640 screen, 3x on a 1080p one, 4x on a 1440p one).

| SCREEN LAYOUT | Main screen | Second screen |
|---|---|---|
| **ORIGINAL** | The map on upper screen and game on lower, with the panel slide out button | The game, 4:3, as on the DS (this game is played on the DS's lower screen) |
| **SWAPPED** | The game, 4:3 | The map on lower screen and game on upper, with the panel slide out button |
| **WIDE** | The game widened to the screen's shape (16:9 on the Duo), puts game screen on top one | The map and status, with the panel |
| **DOMINUS** | All on one screen: the game on the left at 4:3, the map at the top right, the panel always open below it | Formatted like the Castlevania Dominus Collection |
| **WIDE SINGLE SCREEN** | All on one screen: the game widened to fill it (16:9, or 3:2 on a 3:2 screen); L2 slides the panel in from the right | R2 swaps the current displayed screen|

**R2 swaps the screens** while you play: ORIGINAL and SWAPPED turn into each other; WIDE puts the game on the second
screen (at that screen's shape: 4:3 on the Duo's) and the map on the main one; DOMINUS puts the map large on the left; WIDE SINGLE SCREEN shows the map in the
game's place. Press R2 again to go back. The row shows the shape WIDE picked, e.g. "SCREEN LAYOUT: WIDE 16:9".

## Controls
| Button | Does |
|---|---|
| D-pad, left stick | D-pad |
| A, B, X, Y, L1, R1, Start, Select | The DS buttons of the same names |
| L2 | Slide the panel in or out (in DOMINUS it's always out). With the panel turned off: the second screen, in WIDE SINGLE SCREEN |
| R2 | Swap the screens |
| L3 / R3 | Quick save / quick load |
| Right stick and R1, in the Sisters' mode only | Move the cursor, and touch the screen there (hold R1 to draw with the stick as Stella) |
| Back, Mode | Pause menu (Back closes the panel first if it's out) |

**Combos:** hold L3 and press L1 to save to slot 1, L2 to load slot 1, or R1 to turn fast forward on or off. Hold L3
and X to rewind: the game runs backwards while you hold them, up to about a minute; let go to play on from there.

Touches on the game picture go to the DS touch screen, wherever the picture is. Buttons and combos can be mapped in
SETTINGS > CONTROLLER BUTTONS (see Settings).

## The panel
Open it with L2 or the tab on the edge of the map screen. Close it with another tap, Back button or L2. Tap a tab on the top of the panel to
switch: **MASTERY**, **QUESTS**, **DROPS**, **TALK** (described above). Tap an enemy card or row in DROPS for its own
page (its drops in large bars, where it lives, its description). **TRACK** on a drop there, or on DROPS' large card,
counts your kills of every enemy that drops it and shows the count over the game (GOT ONE AFTER n KILLS once you get
one); RESET starts the count again and STOP ends it. **FILTER** in DROPS' text box picks which enemies show. Tap a
quest in QUESTS for its details, BACK for the list.

At the ending the panel opens on **THE END** card. Tap the signing field to open it over the whole screen, sign, then
SAVE (CLEAR starts again, BACK goes back to the card). Signed cards are kept on the device (up to 30): **SIGNED CARDS**
in the launcher's SETTINGS or the pause menu shows them, and DELETE there deletes one (press again to confirm). In WIDE SINGLE
SCREEN, SAVE shrinks the card to a small box at the screen's right edge, beside the tab: tap the box to bring the whole card back, or close the panel to close it.

In a boss fight the panel opens itself and becomes the boss's page until the fight is over (in WIDE SINGLE SCREEN,
where it would cover the game, a message says the hint is there instead): the bosses' cards and **TAP FOR HINT**,
which shows how to win (tap again to hide it). A few seconds after the fight the tabs come back as they were, and the
panel closes if it opened itself.

In Richter & Maria's, the Sisters' and Old Axe Armor's modes the tabs are **RUN**, **ENEMIES** and **MAP**:
- **RUN:** the game's own clock, the best time for that mode (hard and normal apart), how many bosses you've beaten, and the
  time each one fell, in green when you're ahead of your best run and red when you're behind. Beating True Dracula ends the
  run, and a faster one becomes the best. Bosses beaten before you had 0.59 show BEATEN without a time.
- **ENEMIES:** the enemies of the area you're in: HP, EXP, weaknesses, resistances and where they live.
- **MAP:** your map rate, place by place.

In **Boss Rush** the panel is the RUN page alone: a clock to the hundredth of a second, a line for each fight, and the best time
of each course.

## Settings
- **PICTURE:**
  - **SCREEN LAYOUT:** ORIGINAL, SWAPPED, WIDE, DOMINUS, WIDE SINGLE SCREEN. Default WIDE with two screens, WIDE SINGLE
    SCREEN with one.
  - **BORDERS** (WIDE and WIDE SINGLE SCREEN): GILDED FRAME, STONE or ROOM MIRRORED, for rooms one screen wide and for
    menus. Default GILDED FRAME.
  - **SMOOTH PICTURE:** ON or OFF. Default OFF.
  - **SCREEN LOOK:** OFF, LCD GRID, CRT CURVED or CRT FLAT, over both screens, the panel and the menus. Default OFF.
  - **GRAPHICS:** two effects for the game's picture, each ON or OFF. Default OFF. If the game runs slowly with one on, turn it off again.
    - **SHARP 3D:** 3D scenery and enemies at your screen's resolution instead of the DS's.
    - **HD-2D LIGHT:** lamps, candles and spells light the room around them, with fog, dust and glow to suit the place.
- **GAMEPLAY:**
  - **BOSS HELP:** HP BAR AND HINTS (default), HP BAR ONLY (the bars over the game, the panel left alone), or OFF.
  - **REWIND:** ON or OFF. Default ON. Off, nothing is kept for rewinding.
  - **SISTERS ON CONTROLLER:** ON or OFF. Default ON. The right stick's cursor and R1's touch in the Sisters' mode. Off, only
    the touch screen plays them.
- **LINK PANEL:**
  - **LINK PANEL:** ON or OFF. Default ON. Off, there is no panel. In WIDE SINGLE SCREEN the tab slides in the DS's second
    screen (the map) instead, in DOMINUS the game's status page (the one SELECT shows) takes the panel's place, and the
    other layouts just show both screens. The boss hints, the tracked drop and THE END's card come with the panel, so they're off too; the boss HP bars
    stay.
  - **TAB SIZE:** NORMAL, LARGE or LARGER: how tall the panel's MASTERY / QUESTS / DROPS / TALK tabs are. Default
    NORMAL.
  - **HIGHLIGHT LAST KILL:** ON or OFF. Default ON. DROPS puts the enemy you just killed on its large card. You can
    still pick other enemies and scroll; the next kill moves it again. Loading a state, rewinding and bosses
    don't.
  - **HELD DROPS IN GREEN:** ON or OFF. Default ON. On DROPS, a drop's name is green when you already have it: in your
    bag, worn by Jonathan or Charlotte, or a sub-weapon or spell you've already learned.
- **RETROACHIEVEMENTS:** ON or OFF (default OFF), LOG IN or LOG OUT, ACHIEVEMENTS once the set is loaded, and who's
  logged in and how many of the set's achievements you have (see RetroAchievements).
- **CONTROLLER BUTTONS:** every DS button plus PAUSE MENU, LINK PANEL, SWAP SCREENS, QUICK SAVE, QUICK LOAD, FAST
  FORWARD and REWIND (those two have no button until you give them one). Pick one, then press its new button; a button already in use swaps with
  it. The COMBOS column changes the combo key (L3) and the button each combo uses with it. BACK always opens the menu
  and cancels a change. BACK TO DEFAULTS puts the table above back.
- **SAVE FILE** (from the launcher): see Saves.
- **SIGNED CARDS** (from the launcher, once you've signed one): your THE END cards, one at a time, and DELETE.

## Saves
- **The game's own save** (at the save statues) is kept in the app.
- **SAVE FILE** (SETTINGS, from the launcher): **IMPORT SAVE FILE** takes a save from another emulator or a flash cart (`.sav`,
  `.dsv` or `.duc`, or RetroArch's `.srm`; USA or Europe) in place of the app's. The app checks it first and refuses a file that isn't a
  Portrait of Ruin save or has no games in it. The save it replaces is kept: **PUT BACK** brings it back. **EXPORT
  SAVE FILE** writes the app's save as a raw `.sav` (64 KB) that other emulators take. The page says which file slots
  hold a game.
- **CONTINUE or a save state made before the save file changed** holds the old save, so the app asks before
  loading one (press again to load it anyway). Choose START GAME to play the new save.
- **CONTINUE** starts where you left off: the app saves your place when it goes to the background.
- **SAVE STATES:** four slots, each with a picture and the date. Press SAVE or LOAD, then again to confirm.
- **Quick save and load** (L3 / R3) use a separate slot. L3 + L1 and L3 + L2 save and load slot 1.
- **Rewind** (L3 + X held) goes back about half as far with a GRAPHICS effect on. It doesn't undo the game's own save at a statue. Loading a state forgets what can be rewound.
- **USA and Europe:** the game's own save is shared, so a USA save file carries on in the Europe game. Save states
  belong to one or the other: changing the ROM to the other region puts the current states away and brings back that
  region's.
- Pause menu: RESUME, LINK PANEL (not in DOMINUS, where the panel is always open; SECOND SCREEN when the panel is off), SAVE STATES, SIGNED CARDS (once
  you've signed one), SETTINGS, QUIT TO TITLE.

## RetroAchievements
SETTINGS > RETROACHIEVEMENTS: turn it ON, then LOG IN with your RetroAchievements.org name and password.
- **Softcore only.** Save states, rewind and fast forward all stay usable; hardcore isn't offered.
- **The Europe ROM only.** RetroAchievements links Portrait of Ruin's set to the Europe release, not the USA one. With
  the USA ROM the game says there are no achievements for it.
- **Your password** is typed into the app's own box and sent once, over HTTPS, to retroachievements.org. The app keeps
  only the login token it gets back. LOG OUT forgets it.
- **What's sent to retroachievements.org:** your user name and token, the game's fingerprint (a hash of the ROM, not
  the ROM), each achievement you unlock, and while you play, every couple of minutes, what you're doing in the game
  (rich presence). Nothing is sent while RETROACHIEVEMENTS is OFF.
- **Pictures:** the first time the set loads, each achievement's badge and the game's icon are downloaded from
  media.retroachievements.org (nothing of yours is sent with them) and kept on the device. A picture that couldn't be
  downloaded is tried again later.
- **ACHIEVEMENTS:** in the pause menu and SETTINGS > RETROACHIEVEMENTS once the set is loaded. The whole
  set in groups (recently unlocked, almost there, locked, unlocked), each with its badge (grey until you have it),
  points, description, the date you got it or how far along you are, whether it's missable, and, once you have it,
  how many players have it too. Up / down moves a row, left / right a group; the list scrolls by finger too.
- **RetroAchievements' own warning:** RetroAchievements adds an entry of its own to the set for apps it doesn't
  list, "Warning: Unknown Emulator" (0 points; it says hardcore can't be earned, and this app is softcore only
  anyway). The app leaves it out of the list, the counts and the messages, so the numbers are the set's own.
- **Messages:** an unlock shows at the foot of the game picture with its badge, title and points; so do the set
  loading (how many you have), going offline and coming back.
- **Progress** toward counted achievements is saved with each save state and comes back when you load it, also when
  the state loads before the set has arrived (CONTINUE right after the app starts, or with no connection): it goes in
  once the set loads.
- **Offline:** an unlock still shows, and is sent when the connection comes back.


## Known issues
- No wireless: the DS's local wireless features are left out of this build. Low importance.
- WIDE: one Forest of Doom room's scenery doesn't quite line up at the room's end.
- SCREEN LOOK: at some screen sizes a few of LCD GRID's lines are fainter than the rest, and colours can come out a little brighter or darker.
- The Sisters' mode in WIDE: the cursor, like a finger, only reaches the middle of the picture, the part the DS shows.
- Save states made before 0.33 keep a picture with red and blue swapped until you save over that slot.
- RetroAchievements: unlocks made offline wait in memory; if the app is closed before the connection comes back,
  they aren't sent.

## Source and licence
Portrait of Ruin Dual is free software under the GNU General Public License, version 3 or later (`LICENSE`). The
source for this version is this repository, and `Portrait.of.Ruin.Dual.0.70.source.zip` beside the APK.
`DEVELOPMENT.md` says how to build it.

## Credits
- **Emulation:** SeedlessDS by SapphireRhodonite (GPL-3.0-or-later,
  https://github.com/SapphireRhodonite/SeedlessDS). Its core, SeedlessDS-Core, is reconstructed from DraStic
  r2.6.0.4a, whose original authors include Exophase; it isn't an official DraStic release.
- **Within the core:** replacement BIOS files (BSD-2-Clause), game database entries from melonDS (GPL-3.0-or-later),
  Lua 5.3 (MIT).
- **RetroAchievements:** rcheevos by the RetroAchievements team (MIT, https://github.com/RetroAchievements/rcheevos).
  This app isn't affiliated with RetroAchievements.org.
- **Game data formats** from LagoLunatic's DSVEdit (https://github.com/LagoLunatic/DSVEdit) and its RAM map.
- **Quest hints** from the Castlevania Wiki and the GameFAQs guides by Nyst and Crypt.

*Castlevania* is a trademark of Konami. This project isn't affiliated with or endorsed by Konami or Nintendo.
