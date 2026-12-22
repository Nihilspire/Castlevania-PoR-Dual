# Portrait of Ruin Dual 0.64

*Castlevania: Portrait of Ruin* (DS, USA or Europe) as a Dual: the game you play and the DS's other screen (the
map and status), each on its own display, with a **slide-out panel** over the map of things the game
keeps to itself: sub-weapon mastery, Wind's quests, and enemy drops with their real chances.

**Emulator:** **SeedlessDS** by SapphireRhodonite (GPL-3.0-or-later), its core *SeedlessDS-Core*
reconstructed from **DraStic** r2.6.0.4a (original authors including Exophase), built from source
here (app @ `97b71ac`, core @ `ef1a4ba`, our changes in `native/seedless-dual.patch`). Full credits:
[CREDITS.md](CREDITS.md). Because the core is GPL, the source zip goes with any APK that's shared.

**Nothing from the game ships.** You pick your own ROM (USA, `ACBE`, or since 0.27 Europe, `ACBP`); every name,
number and table on the panel is read from it while the app runs.

This README is for building and testing. The page for players (what it does, what's needed, install, known
issues) is [RELEASE.md](RELEASE.md), a draft until a release.

## Screens

SETTINGS > PICTURE > SCREEN LAYOUT (two displays: Retroid Pocket Duo, AYN Thor):

| SCREEN LAYOUT | Top / main display | Lower / second display |
|---|---|---|
| **ORIGINAL** | The map and status (the DS upper screen), with the panel sliding over it | The game, 4:3, as on the DS (Portrait of Ruin is played on its lower screen) |
| **SWAPPED** | The game, 4:3 | The map and status, with the panel |
| **WIDE** (default with two displays) | The game widened to the display's shape (0.36; below): 16:9 on the Duo | The map and status, with the panel |
| **DOMINUS** | All on one display, as the Dominus Collection does: the game on the left at 4:3 (1152 x 864 on the Duo), the map and status at the top right, the panel always open below it (0.61; the other way round till then) | Black |
| **WIDE SINGLE SCREEN** (default with one display, 0.40) | All on one display: the game widened to fill it (16:9 on the Duo, 3:2 on a 960 x 640 screen); L2 or the pull tab slides in the panel; R2 shows the map and status instead of the game | Black |

**R2 swaps the screens** in play: ORIGINAL and SWAPPED turn into each other; WIDE puts the game on the lower
display (since 0.36 at that display's shape: 4:3 on the Duo, where 0.6-0.35 kept it 16:9 with bars) and the map
with the panel on top; DOMINUS puts the map large on the left
and the game in its place at the top right; WIDE SINGLE SCREEN shows the map in the game's place.
Press again to go back. SETTINGS shows it ("WIDE, GAME BELOW", "DOMINUS, MAP LEFT", "WIDE SINGLE
SCREEN, MAP SHOWN"); picking a mode there starts it unswapped.

The panel always slides over the map, never over the game, but in the two one-display modes: in DOMINUS
it doesn't slide (it's always there, and L2 and LINK PANEL do nothing), in WIDE SINGLE SCREEN it slides
over the right of the picture, the display's height. There the panel draws at 3x, the size it has on
the Duo's lower display; since 0.40 at the display's height / 320, at most 3x, 4x since 0.50 (the page is made for 320 rows), and
the drawer is at least 256 of the panel's columns wide: 3x and 768 px on the Duo as before, 2x and 512 px on a
960 x 640 screen. With no mode picked in SETTINGS the app starts in WIDE with a second display and in WIDE SINGLE
SCREEN with one (0.40). The menu shows on the top display. On one display the game
takes two thirds of the width with the map and panel beside it (ORIGINAL and SWAPPED are the same
there, at 4:3). Touches on the game picture go to the DS touch screen, wherever it is.

**With SETTINGS > LINK PANEL > LINK PANEL: OFF** (0.60; ON at first) there is no panel:
- WIDE SINGLE SCREEN: L2 or the tab slides in the DS's second screen, the map and status, instead: a 4:3 picture at the right
  edge, halfway down, in a thin gold edge (768 x 576 on the Duo, 3x; 2x on a 960 x 640 screen, 4x on a 2560 x 1440 one). With R2's
  swap it's the game that slides in over the map. Touches on it stay on it.
- DOMINUS (0.61): as in the Dominus Collection, the game at two thirds of the width, the map at the top right and the game's own
  status page at the bottom right, each half the game's size (on the Duo 1280 x 960 and 640 x 480 each). It's the page SELECT turns
  to, with the pair's stats and the last enemy hit, so SELECT does nothing in play there. The other modes have no such page: the map
  is alone there, halfway down. (0.60: the map alone, at 3x.)
- ORIGINAL, SWAPPED and WIDE show both DS screens anyway: no panel and no tab, and L2 does nothing.
- What the panel brings goes with it: no boss hints (the HP bars stay), no tracked drop over the game (the target and its count are
  kept and come back), no THE END card at an ending. Signed cards stay in the menus.

## Controls

| Pad | Does |
|---|---|
| D-pad, left stick | D-pad |
| A, B, X, Y, L1, R1, Start, Select | The DS buttons of the same names (SeedlessDS's default mapping) |
| L2 | Slide the panel in or out (nothing in DOMINUS, where it's always out); with the LINK panel off, the second screen in WIDE SINGLE SCREEN (0.60) |
| R2 | Swap the screens (above). Fast forward, R2 until 0.9, is a toggle on L3 & R1 since 0.23 |
| L3 / R3 | Quick save / quick load (a hidden slot, not one of the four). Since 0.23 L3 saves when let go, and only if no combo was made while it was held |
| Back, Mode | Pause menu (Back shuts the panel first if it's out) |
| Right stick, with R (the Sisters' mode alone, 0.56) | A cursor over the game, and the touch at it: "The other modes" below |

**Combos** (0.23, as Secret of Mana Dual's; Dual Playbook 05 "Combos"): hold the COMBO KEY (L3) and press

| Combo | Does |
|---|---|
| L3 & L1 | Save to slot 1 (the SAVE STATES page's first card), over what's there; says SAVED TO SLOT 1 |
| L3 & L2 | Load slot 1; says LOADED SLOT 1, or SLOT 1 IS EMPTY |
| L3 & R1 | Fast forward on or off (the core's, x2 with frames skipped); says FAST FORWARD or NORMAL SPEED |
| L3 & X (held) | Rewind (0.24): the game runs backwards while both are held, at twice its speed; says REWIND, then NO FURTHER BACK at the oldest point kept. Let go to play on from there |

While L3 is held those keys do only their combo (L1 doesn't also press the DS's L). The messages show for 1.5 s over
the top of the game picture; quick save and load say QUICK SAVED, QUICK LOADED or NO QUICK SAVE YET too. A new game
starts at normal speed.

**Rewind** (0.24, `core/rewind.c` in the patch; Secret of Mana Dual's `somrewind.inc` brought to the DS core): while
the setting is on (SETTINGS > GAMEPLAY > REWIND, ON at first) the core keeps a state every 2 frames in memory, the newest whole and
the older ones as the bytes that changed, 64 MB at most (over a minute of play; the oldest go first). Held, it loads
one state back at each frame, so it runs at twice the game's speed, with the sound off and the DS getting no buttons or
touch. A slot or quick load, a new game or REWIND OFF forget the history. The game's own save (the save statues'
battery memory) isn't rewound. With REWIND OFF the combo says REWIND IS OFF and nothing is kept.

These are the defaults. **SETTINGS > CONTROLLER BUTTONS** (0.21; in the launcher and the pause menu) changes any of
them: pick a row (UP to SELECT, PAUSE MENU, LINK PANEL, SWAP SCREENS, QUICK SAVE, QUICK LOAD, FAST FORWARD, REWIND),
then press its new button. A button already in use swaps with the old one; a keyboard key is added beside the pad's.
FAST FORWARD (0.23) and REWIND (0.24, held) have no button of their own at first (every pad button is taken): giving
one a button in use leaves that one's function with NONE. BACK isn't bound: it always opens the menu, goes back and cancels a change. BACK TO
DEFAULTS puts these back, combos too. Triggers that a pad sends as axes count as L2 and R2; the left stick and the
hat stay the D-pad. The menu follows the new buttons (A and START pick, B and PAUSE MENU go back). Stored in the
`keyBinds` pref (`Keymap.java`).

The page's third column, **COMBOS** (0.23), changes the COMBO KEY and each combo's other button: pick SAVE SLOT 1,
press the button to use with L3. The COMBO KEY itself is refused there (a combo is two buttons); moving the COMBO KEY
onto a combo's button swaps (the old COMBO KEY makes that combo). Stored in the `comboBinds` pref
("comboKey|code:combo,...").

## The panel

Dressed in the game's own pause-menu art, read from your ROM: the GUIDES pages' ornate silver frame on
its dark fill, the title plates (one per tab), the text box with the game's back button, the 8 px
font, the enemy card's colours and the bestiary's own enemy pictures ([docs/panel-art.md](docs/panel-art.md)).

The pull tab on the panel's edge opens and shuts it (L2 too). It takes a tap well beyond what it draws (0.25): 40 dp
to its left and 16 dp above and below, never onto the open panel; at least 48 dp each way. On the Duo that is 67 x
100 dp around a tab drawn 27 x 68 dp (`TabBox.java`).

The tabs at the top (MASTERY, QUESTS, DROPS, TALK; none during a boss fight, when the boss page takes the panel over,
0.39, nor on THE END card; until 0.53 a THE END tab joined them after an ending) switch the moment a finger touches
them (0.26), and each takes taps in its whole column from the panel's top edge down into the frame's border: 54 dp
tall on the Duo's lower display at NORMAL, and never less than 48 dp. **SETTINGS > LINK PANEL > TAB SIZE** makes the
plates taller: NORMAL (20 page pixels, 16 before 0.26), LARGE (26), LARGER (32); the labels stay in the game's 8 px
font. Since 0.64 each tab has a small icon before its label (gold on the page shown) where every tab's icon and label
fit its plate; where one doesn't (DOMINUS, the Konkr's drawer) the whole row goes without, one look for the row (0.19).

0.64 follows Order of Ecclesia Dual 0.26's layout (the user there: "I like it. Message PoR and DoS sessions to follow
this new layout when applicable"): QUESTS in views, DROPS as one large card over a row for each other enemy, FILTER, the
pink Q for drops a quest still needs, and a page's one action in the text box (on DOMINUS's short page, which has no
text box, a plate across the page's foot). A text box line too long for the box ends in "..".


- **MASTERY:** each sub-weapon you own (of the 23 that can be mastered), its SP against what the ROM
  says mastering takes, a bar, MASTERED in gold, the equipped one highlighted. **BEST HERE** names the
  enemy in your area worth the most SP (doubled per Master Ring worn) and each row says how many such
  kills are left.
- **QUESTS:** Wind's 37 quests with the game's own status (offered, accepted, ready, done), the quest's
  own text, a guide hint for where to go, what it needs with **how many you hold** and **which enemies
  drop each item, where they live and the chance at your LCK**, kill and SP progress where a quest
  counts them, and the reward. The two items that exist once (the Long Sword and Moldy Bread, for
  Poison vs. Poison) say **KEEP IT**, and the quest gets a red ! in the list while you hold one.
  Since 0.64 four views across the top: **IN THIS AREA** (HERE on narrow pages: the quests offered or accepted with
  something to do in this place, an item an enemy here drops, an enemy here to defeat, or the hint naming it; then
  READY: SEE WIND), **ACTIVE** (accepted, not done; the first view), **READY** and **ALL**. A row per quest across the
  page with its progress at the right (an item's count, ITEMS h/n, KILLED k/n, or the status where the page is
  narrow); a row tapped opens the quest's page with BACK at its foot; the QUESTS tab or a view goes back to the list.
  The view is kept (`pd.qview`). 0.14-0.63 had the 37 in a narrow list with the picked quest's page beside it.
- **In a shop** the panel opens itself on **YOUR ITEMS**: everything you hold with its count, red for
  the one-of-a-kind quest items, gold for anything an unfinished quest needs, white for the rest, and
  a warning in the text box ("DON'T SELL ..."). Leaving the shop shuts it again; a tab tapped there
  goes back to the tabs.
- **DROPS:** every kind of enemy placed in the area you're in (from the ROM's room data), how many
  you've killed, EXP, SP, and both drops with the game's own drop chance at your current LCK
  (`((base + rings) × (100 + LCK × 1.92)) / (256 − rings × 4)`, capped at 50%). Each enemy is a card
  with everything the game's own enemy page shows: its bestiary picture (dimmed until you've killed
  one), number, name, kills, HP, EXP, SP, both drops with their chance, its weaknesses and
  resistances. Tap a card for its page (0.50): the picture, KILLED, HP, EXP, SP, both drops as tall bars with their
  chance, the kills that takes on average and how many you hold, WEAK and RESISTS in full, where it lives and the
  game's description; BACK or the DROPS tab goes back to the cards. Until 0.63, when you moved to a new area the cards
  turned over to the new area's enemies.
  **Since 0.64** one enemy has the **large card** (the one picked or last killed, else the first): its picture, name,
  KILLED n or LAST KILL, HP, EXP and SP, WEAK, and its drops as bars with their chance, each with a **TRACK** plate
  (tapped: that drop is tracked from DROPS itself; tracked, the plate shows the count and opens the enemy's page). Every
  other enemy is a row under it: picture, name, its main drop (one a quest needs, else the tracked one, else the first)
  and its chance. A tap on the card or a row opens the enemy's page. **FILTER** in the text box turns through FILTER (all),
  QUEST ONLY (enemies with a drop an accepted quest still needs) and MISSING (drops you don't hold). A drop an accepted
  quest still needs has a **pink Q** and how many more (on the large card Q x1, in a row Q1, on the enemy's page Q in its
  number box). The cards no longer turn over: a new place shows its list from the top.
  - **The last kill** (0.34, SETTINGS > LINK PANEL > HIGHLIGHT LAST KILL, on at first): the enemy you just killed is picked (gold
    border, its description below headed LAST KILL), and the list scrolls to show its whole card (since 0.64 it takes
    the large card, LAST KILL on it, and the list goes back to its top). You can still pick
    and scroll as you like; the next kill moves it again. An enemy from elsewhere gets its card at the end until you
    change places. State loads, rewinds and bosses don't count (`tests/lastkill/README.md`).
  - **Drops you hold** (0.34, SETTINGS > LINK PANEL > HELD DROPS IN GREEN, on at first): a drop's name is green when it's in your
    bag or either character is wearing it, or (0.35) when it's a sub-weapon or spell you already have.
  - **TRACK** (PLANNER, 0.47; Dawn of Sorrow Dual's and Order of Ecclesia Dual's, started from a drop rather than a
    tab of its own, as the user asked; since 0.52 on the enemy's page itself, the user: "Let's make the TRACK auto pin
    to game screen. Remove the lowest menu and add the buttons needed for tracking and reset to the large card of the
    monster inside. This eliminates some menuing"):
    - each drop on an enemy's page has a **TRACK** button (a button the bar's height at its right, or on narrow pages
      a boxed word on its line; the whole bar takes the tap): tapped, that item is the **target** from 0 kills (another
      target's count ends) and goes over the game at once (the pin, below);
    - the tracked drop's bar has a gold edge and its count on a line of its own: TRACKING: KILLED n, counting kills
      of every ordinary enemy that drops it, or GOT ONE AFTER n KILLS (green) once a copy comes; **RESET** (the count
      from 0) and **STOP** (no target, the pin gone) stand beside **BACK** while it's on the page;
    - on another enemy's page the text box names what's being counted ("TRACK to switch"); on the cards the target's
      drop has a gold edge.

    The app counts on the game's frames (`TargetWatch.java`), so the count goes on with the panel shut and is kept
    across sessions; a state loaded, a rewind, another file or the title counts nothing. A boss fight takes the panel
    over as before; the page comes back after. The Link (no app underneath) counts by the page's own polls, by the
    same rules, and has no pin. 0.47-0.51 opened a view of the item from the drop (every enemy that drops it, best
    chance first, nine kills in ten; TRACK THIS, PIN TO GAME / UNPIN): gone in 0.52.
  - **The pin** (0.47; shown whenever there's a target since 0.52, PIN TO GAME before): the target's name, HELD n, the kills (GOT ONE AFTER n in green) and the best odds where they
    fit, in a lilac-edged box in the boss bars' column (right of the partner's portrait). With no fight it's at the
    top; in a fight it sits under the bars and slides down as a bar pops up and back up as a beaten boss's bar fades,
    never over a bar shown whole; the fight's OSD goes under it (the user: "Check to see interaction when a boss HP
    bar is also up"; `tests/planner`, `..\Renders\planner-0.47\pin-with-boss-bars.png`). In 4:3's 68 DS px column the
    odds are left out.
- **TALK** (0.18): what the pause menu's TALK command would say right now, as a script: each line with who says it
  and the game's own portrait of them as they say it, Charlotte's on the left (turned to face the text) and
  Jonathan's on the right. The panel picks the talk the way the game does:
  - first it unlocks or locks talks by the sub-weapons and spells you own, two items and the story so far;
  - then it plays the talk the room or fight sets, if there is one ("THIS PLACE'S OWN");
  - otherwise the first unlocked talk you haven't heard ("A NEW ONE");
  - once all are heard, the game picks one heard before at random ("ONE HEARD BEFORE"). The tab shows one of those,
    picked again when you change rooms, open the panel or tap TALK.

  Only that talk is shown; HEARD and NEW count the talks. The tab has no text box: its page runs to the bottom.
- **In a boss fight** (0.38, below; not a tab since 0.39): the panel is the boss page, a card per boss and a way to
  win behind its HINT plate.

It slides in from the map display's right edge (the brown and gilded tab, or L2); the text box's back button (on
TALK, the same button in the page's corner), Back or L2 close it.

### The other modes (0.56)

The user: "The alt modes unlocked after beating the game with certain requirements all don't have items drops, talk
mechanic, mastery, etc. Would it be possible to switch over LINK to a timer and maybe some other things for those modes?",
then "Go ahead with alt modes". Nothing drops there, nobody has quests or talks, and the game counts no kills, so the panel
has pages of its own in Richter & Maria's, the Sisters' and Old Axe Armor's modes:

- **RUN:** the game's own clock, large; the best time of that mode (hard and normal apart), bosses beaten, MAP RATE, LV;
  then a line for each boss that mode has, with the time it fell and how far ahead (green) or behind (red) of the best run
  that was. The rest wait under them in the best run's order. The Nest of Evil's bosses join the list once beaten (the game
  leaves no mark for the trio and the second pair of Creatures). True Dracula falling ends the run; a faster one becomes
  the best. A run is kept with its save file, so it goes on after a save, a state load or a restart; a boss that fell
  before 0.56, or while a state was loaded past it, says BEATEN with no time. It's the game's clock: it goes on while PAUSE is up, and
  a loaded state takes it back. A run with a DEV option on sets no best.
- **ENEMIES:** the DROPS cards without drops, kills or SP: HP, EXP, WEAK, RESISTS, and where it lives on its own page.
- **MAP:** MAP RATE, place by place, the one you're in in gold.
- **Boss Rush** has RUN alone: its clock to the hundredth all through (the game shows it only between fights), a line per
  fight, the best of each course and of each party: it takes any file, so it can be played as any of the four.
- A boss fight takes the panel over there too, with the run's clock on its plate and hints for who is playing. A tracked
  drop's pin hides and comes back with the main game.
- THE END's card in those modes has TIME, BEST, BOSSES, MAP, LEVEL and EXP.

**The Sisters by pad.** The user: "Would it be possible, ONLY in sisters mode to have DUEL draw a cursor on game screen that
can be controlled with right stick, that would simulate touch when R is press?" The right stick moves a ring over the game
(gold for Stella, ice blue for Loretta; it fades after four seconds alone), and R touches there. Stella's blade cuts only while a touch
moves, so a tap of R makes a short stroke for her, and holding R draws with the stick; for Loretta R holds the touch,
long enough for her ice even on a tap. A finger on the screen works as ever and comes first. It reaches the DS screen only,
not WIDE's extra room at the sides, which no touch does. R is whatever button CONTROLLER BUTTONS gives R. SETTINGS > GAMEPLAY >
SISTERS ON CONTROLLER: OFF (0.60; ON at first) leaves them to the finger alone: no ring, and R touches nothing.

`RunWatch.java`, `SisterCursor.java`, `tests/altmode/README.md`.

### THE END card

The card opens itself when the ending starts (the epilogue, then through the credits). It shows the run's numbers
as the game keeps them:
- the play time;
- MAP RATE, as the pause screen shows it (tap it for each of the ten maps);
- quests done;
- bosses beaten;
- sub-weapons mastered;
- enemy kinds and kills;
- level, EXP and gold;
- the characters and difficulty;
- how the run ended.

Below them is a field for your signature, with the date and time beside it, then **SIGN** and **CLOSE**.

**Signing (0.54, the whole display since 0.57):** tap the field (or SIGN) and it opens over the whole display the panel is on,
over the map or the game, with **CLEAR**, **BACK** and **SAVE** under it: on the Duo's top display 1875 x 925 px to write on. The
controller's BACK or PAUSE MENU folds it too, the ink kept; a second press shuts the panel. SAVE keeps the card and folds the field back into it, the signature fitted to its place in
its own proportions; BACK folds it back unsaved, the ink kept, with SAVE on the card. A saved card can be signed again
(SIGN AGAIN): it replaces that card.

The card stays until the ending is over, or CLOSE; opening the panel again while the ending still runs brings a closed
card back as it was. Signed cards stay on the device, 30 at most, and are looked at in the launcher's SETTINGS or the pause menu:
**SIGNED CARDS** (below). Until 0.53 they were behind a CARDS button and a THE END tab on the panel; the Link, with no
launcher, keeps both.

**On one screen (0.44, the Dual Playbook's "Single screen: the end card shrinks after it's signed"):** in WIDE SINGLE
SCREEN the panel is a drawer over the game, so once SAVE keeps the card the drawer shrinks to a 4:3 box at the
screen's right edge, centred top to bottom beside the tab: 30% of the screen's height, at most a third of its width
(`MainActivity.compactSize`; the Duo's 432 x 324, the Konkr's 256 x 192). It shows the time large, the date and the
signature, no buttons; a tap anywhere on it brings the whole card back (saved, SIGN AGAIN / CLOSE). SAVE on the
full-screen field does the same: the field goes straight to the small box. Shutting
the panel (the tab, L2, BACK, the pause menu) closes the card to the end of that ending unless the panel is opened
again; the credits ending closes it as before. With the panel beside the game (a second display, DOMINUS) nothing changes.

The DEV app adds a red line, "DEV GOD MODE / PHASE USED", when either was on.

## Boss fights (0.38, 0.39)

The user: "When in a boss room, can we have the boss HP bar pop up and a tip on how to defeat them"; then, on 0.38's
BOSS tab: "Not a new tab, just it pops up when in a boss room, taking over the link panel. Has the HP bars and a tap
for hint" (0.39).
- **HP bars over the game.** Walking into a boss's room, its bar pops up at the top right of the game picture (right
  of the partner's portrait, in every SCREEN LAYOUT): the boss's name, its HP as the game counts it, a red bar that
  fills as it appears. A hit leaves the lost stretch pale for a moment before it drains away. Up to three bars (the
  trio, the sisters, Dracula and Death, the two Creatures numbered 1 and 2). A beaten boss's bar says DEFEATED, then
  fades; the OSD's messages move below the bars while they show.
- **The boss page takes the panel over** (0.39; 0.38 had it as a BOSS tab). A fight starting opens the panel (not in
  WIDE SINGLE SCREEN, where the panel would cover the game: an OSD says BOSS HINT IN THE LINK PANEL instead), and
  while the fight is on the panel is the boss page: no tabs, a BOSS FIGHT plate where they stand (FIGHT OVER for its
  last moments). Each boss gets a card: its bestiary picture, name, HP on a live bar, and the ROM's weaknesses and
  resistances. Under them a TAP FOR HINT plate: tapped, HOW TO WIN shows, a short way to beat it written for this app
  (`app.js` `BOSS_TIPS`; fights of several bosses have their own), and the list scrolls to it; HIDE HINT hides it. A
  boss new to the fight (True Dracula) hides it again. The sisters' hint says whether you own Sanctuary. Three
  seconds after the last boss is gone the tabs come back as they were, and the panel shuts if it opened itself; shut
  by hand, it stays shut until a new boss comes.
- **SETTINGS > GAMEPLAY > BOSS HELP:** HP BAR AND HINTS (at first), HP BAR ONLY (the bars over the game, the panel left alone),
  OFF.

How it reads the fight (`BossWatch.java`): every other frame, once the game's boss-fight flag is on, the room's
entity slots: a boss is a slot with its enemy id (0x81-0x9A) and its own code; one boss may be several slots (its
parts: the lowest HP counts), and two slots of the same kind with the same code are two bosses. The game keeps no full
HP, so it's the ROM's, but for four the game sets apart as they start (Death and Stella in their first fights, the
Nest of Evil's Doppelganger and Fake Grant), or the highest seen this fight if higher. `RAM-MAP.md` "Bosses",
`tests/boss/README.md`.

## Widescreen

SCREEN LAYOUT: WIDE: the DS's 256 in the middle exactly as the game draws it, and more of the game's own picture each
side: the room (drawn by the DS 3D engine), the 2D layers and sprites. **Since 0.36 the width fits the screen the
game is on** (the user: "auto select widescreen rendering aspect based on used screen", as Secret of Mana Dual does):
the widest of **16:9** (342 x 192, 43 px a side), **5:3** (320, 32), **16:10** (308, 26), **3:2** (288, 16) and
**4:3** (256, none) that fits the game's view, up to 2 DS pixels a side over (`MainActivity.wideFit`). The Duo's top
display gets 16:9, its lower display (WIDE with R2's swap) 4:3, a 960 x 640 screen (the Konkr) 3:2 in WIDE SINGLE
SCREEN and 4:3 in WIDE (there the game shares the display with the map, a square). It follows the view as it changes
(R2, a mode, the window), and SETTINGS says which: "SCREEN LAYOUT: WIDE 16:9". Each width is checked over every room
(`tests/roomscan`, `SCAN_WIDE`); 0.6-0.35 always used 16:9.

**At a room's start and end the picture stops at the room's edge**, as a wide game's camera would: the
view is drawn from where a wide camera would stand, every room layer moved by its own scroll speed so
the far ones don't slide, pickups lying in the room moving with it. **The HUD** (the HP and MP box and the partner's
portrait) **sits at the wide picture's left edge** (0.48, the user's "Also slide over HP bar on display to left aligned
in wide rooms"), as it sits at the DS screen's; beside a room one screen wide it keeps to the room's left end, by the
border; through 0.47 it stayed at its place on the DS screen, 43 px in at 16:9. **Rooms only one screen wide** (save and warp rooms,
shafts) and **pages outside play** (title, file select, pause, shop and quest menus) get a border either
side: SETTINGS > PICTURE > BORDERS, GILDED FRAME, STONE or ROOM MIRRORED. How it works and how it was checked:
[docs/widescreen.md](docs/widescreen.md).

## Launcher and menus

The launcher (six rows since 0.58, the user's list): CONTINUE (back where you left off; the app saves there when it goes to the
background), START GAME, SAVE STATES (four slots, a picture each, SAVE and LOAD, press again to confirm), CHANGE ROM,
SETTINGS, EXIT. Its last line says which release is in (ROM: USA or ROM: EUROPE, 0.27).

**SETTINGS**, in pages since 0.58; the line under the title says where you are, B or BACK goes one page up:
- **PICTURE:** SCREEN LAYOUT (SCREENS until 0.57: ORIGINAL / SWAPPED / WIDE / DOMINUS / WIDE SINGLE SCREEN, the WIDE ones with
  their shape), BORDERS in the WIDE ones (GILDED FRAME / STONE / ROOM MIRRORED), SMOOTH PICTURE ON / OFF.
- **GAMEPLAY:** BOSS HELP (HP BAR AND HINTS / HP BAR ONLY / OFF), REWIND ON / OFF, SISTERS ON CONTROLLER ON / OFF (0.60).
- **LINK PANEL:** LINK PANEL ON / OFF (0.60), TAB SIZE (NORMAL / LARGE / LARGER), HIGHLIGHT LAST KILL and HELD DROPS IN GREEN ON /
  OFF. With the panel off the other three are grey, and a line says what there is instead.
- **CONTROLLER BUTTONS** (0.21).
- **RETROACHIEVEMENTS:** ON / OFF, LOG IN / LOG OUT, ACHIEVEMENTS while a set is loaded (0.29).
- **SAVE FILE** (0.37, from the launcher only): IMPORT SAVE FILE, EXPORT SAVE FILE, PUT BACK THE SAVE CHANGED <date>.
- **SIGNED CARDS** (0.54, from the launcher; the pause menu has it on its first page), once a THE END card has been signed: a card at
  a time, newest first, with every number of the run, the ten maps and the signature; left / right (or the buttons) for
  another card. **DELETE** (0.58; up, then A, or a tap) asks SURE? and deletes that card for good on the second press.

**The pause menu:** RESUME, LINK PANEL (not in DOMINUS; with the panel off SECOND SCREEN in WIDE SINGLE SCREEN, else no row), SAVE STATES, ACHIEVEMENTS while a set is loaded, SIGNED CARDS once there is
one, SETTINGS, QUIT TO TITLE.

## Build

Windows with WSL (Ubuntu). No Gradle, no NDK: clang against the family's bionic stub sysroot.
```bash
bash tools/setup_toolchain.sh          # once: core worktree + patch, zlib, sysroot, stub libs
bash tools/build_native.sh host        # desktop driver (aarch64, runs under qemu-aarch64)
bash tools/build_apk.sh                # ../Portrait of Ruin Dual X.Y.apk, signed, ROM-checked
python3 tools/make_source_zip.py       # ../Portrait of Ruin Dual X.Y source.zip (no key, no ROM)
```

## Test

- Run `python3 tests/rewind/pictures.py` under WSL with the USA ROM and save35480 slot 1 in POR_WORK. The driver uses a temporary copy and moves through room 0:1:4. It compares held frames and camera shifts at both ends and in the middle, then checks release and the oldest picture. The buffered 4:3 screen needs a three-tick offset.

- `tools/drive.sh script.txt [root]`: the desktop driver under qemu (commands in `native/drive.c`).
- `python3 tests/linktest.py rom.nds ram.bin outprefix`: the panel in headless Chromium with the
  real ROM and a RAM dump; fails on any page error.
- `tests/layout/layout.sh` (0.60): the app's own screen layout code on the PC's JVM, in every SCREEN LAYOUT on the Duo, the Konkr and
  the Pocket S: what shows, where, over what, with the LINK panel on (against an older release) and off; `README.md` there.
- `tests/rings/rings.py` (0.62): the Eye for Decay's rings at all 36 breakable walls, USA and Europe, their place in WIDE at a room's end,
  and the gauge over Charlotte as she charges a spell (its place, its flash). About 7 minutes. `tests/rings/README.md`.
- `tests/status/status.sh` (0.61): the game's status page as the app draws it, against the game's own to the pixel, and SELECT in
  DOMINUS with the LINK panel off; `README.md` there.
- `tests/altmode/` (0.56): the other modes: the run timer and the Sisters' cursor on the PC's JVM, their pages in headless
  Chromium, the real endings, the cursor's touches given to the game; `README.md` there.
- `tests/endcard/`: THE END card against the real ending (`mkending.py` plays it in the driver, `endtest.py`
  feeds the page its dumps, signs on the full-panel field and shows the kept cards in the launcher's SIGNED CARDS,
  0.54; 0.44: `cardsmall.py`, the card shrinking after SAVE on one screen, and `creditshot.py`,
  the credits in WIDE for its whole-screen pictures); `README.md` there.
- `tests/edges/movie.sh` (0.54): the opening movie in WIDE, frame by frame through the driver: a border beside every
  frame of it. About 2 minutes a play.
- `tests/keymap/keymap.sh`: CONTROLLER BUTTONS. `Keymap.java` on the plain JVM (`KeymapTest.java`), then
  `tests/menutest.py` (the launcher's SETTINGS and the buttons page in headless Chromium). A few seconds.
- `tests/fastforward/ff.sh` (0.23): fast forward turned on and off mid-game in the driver (`ff 0|1`), against a plain
  run of the same walk: memory, pictures and frame counts. About 1 minute.
- `tests/rewind/rewind.sh` (0.24): rewind in the driver (`rewind on every mb`, `rwhold 0|1`, `rwinfo`) from the 1000%
  save: each step back landing on the state taken there (`POR_RW_VERIFY`), two different walks rewound past and
  replayed alike, REWIND ON changing nothing, the budget, the oldest state, slot loads and OFF. About 15 minutes under
  qemu; its work goes to `~/por-work/rewind`. Run in place.
- `tests/tabhit/tabhit.sh` (0.25): the pull tab's tap area (`TabBox.java`) on the plain JVM: the tab drawn exactly as
  in 0.24, the tap area holding it, 48 dp or more, short of the panel's edge and inside the pane; the Duo's two
  displays as measured, every step of the slide, then a sweep of pane sizes and densities. A second. Run in place.
- `tests/tabtap/tabtap.sh` (0.26): the panel's tabs tapped with real pointer events in headless Chromium, at the Duo's
  densities, every layout's panel size and every TAB SIZE, from two saves, with DROPS scrolled to its end: a 5 x 5 grid
  over every tab's band, wobbling taps, drags from a tab and on the cards, a card picked with a 5 dp wobble, nothing
  between the tabs and a list with a card or quest row half scrolled out. About 2 minutes. Run in place. 0.47: a
  card picked on its picture, each drop's tap area opening its planner view, the planner's plates 48 dp or more.
  0.50: a card opening its enemy page, each drop's bar 48 dp or more. 0.52: a drop tapped tracking it, BACK, RESET
  and STOP 48 dp or more, STOP, a drag from a drop tracking nothing. 0.64 (Order of Ecclesia Dual 0.26's checks):
  FILTER's area 44 dp or more and its four corners each turning the filter; the large card's TRACK areas not
  overlapping each other or (DOMINUS) FILTER, five points in each tracking its drop, the tracked plate opening the
  enemy's page; QUESTS' four view buttons by real taps, their areas meeting, a quest's row and its BACK.
- `tests/textcheck/areas.sh` (0.64, Order of Ecclesia Dual 0.26's): `areas.py` at ten layouts (textcheck.sh's eight,
  the short pages at LARGER too) in every place of the game (38): each ordinary enemy on DROPS' large card where it
  first lives, at the top and scrolled to the end, every other one with a drop tracked; QUEST ONLY and MISSING; QUESTS'
  IN THIS AREA. Every quest accepted and nothing held, so every pink Q shows. No texts meeting or past the edge, no
  NaN / undefined / null; a hash of each view (`PAGE=` another copy of the page to compare). About 30 s a layout,
  4 at a time. `SHOTS=dir` keeps pictures (game art) of the first cards with a pink Q.
- `tests/textcheck/textcheck.sh` runs at each TAB SIZE since 0.26 (`TABSIZES="0"` for NORMAL alone). Since 0.27 it
  takes another ROM and its dumps: `ROM=~/por-work/eu/eu.nds DUMPS=~/por-work/eu/dumps RAMS="eu_keep eu_newgame eu_play"`.
  Since 0.40 it also checks the Konkr's drawer (512 x 640 at 2x); `SIZES="spec;spec"` runs only the sizes given.
  Since 0.64 `linktest.py --textcheck=1` also checks every quest's page scrolled to its end, QUESTS' four views and
  DROPS' three FILTERs, each at its top and its end.
- `tests/textenc/textenc.py [ROM] [RAM]` (0.46, Order of Ecclesia Dual 0.17's check): the panel's text and font against
  a decode made from the ROM with DSVEdit's table: every text the same, the font in the text's order, `POR.font8`'s
  glyph for each character the record at its place, and the characters past ASCII in what the panel shows. `PAGE=dir`
  runs another copy of `app/assets/link`. A few seconds a ROM; run it on both.
- `tests/region/region.sh` (0.27): the two releases (`Ds.region`) and each one's own save states (`Ds.swapStates`) on
  the plain JVM: slots moved aside and brought back exactly, the battery save untouched. A second. Run in place.
- Europe (0.27): `../research/europe-support.md` has the tables, the overlays and the test states (`~/por-work/eu`).
- `tests/ra/ra.sh` (0.28): RetroAchievements in the desktop driver (the core's hooks, progress beside states) against
  the driver's own mock server and a made-up set. About 30 s. Run in place.
- `tests/ra/jvm/jvm.sh` (0.28): the app's own `Ra.java` and `Native.java` on the PC's JVM over `native/rajni.c` +
  `ra.c` + rcheevos built for the PC (`testlib.c` stands in for the core), under `-Xcheck:jni`, talking HTTP to
  `mockserver.py`: login by password and token, an expired token, the set by hash, unlocks, offline and back, the USA
  ROM, a failed fetch tried again, LOG OUT, `Ra.send`'s statuses. Never RA's server. About a minute. Run in place.
  0.29: the ACHIEVEMENTS list at each step (`Native.raList`, `Ra.achievements` / `achievementsJson`) and RA's pictures
  (the mock serves made-up PNGs): fetched once, kept, on the cards and the page, retried; 84 checks, then the saved
  JSON parsed by Python. 0.30: RA's warning entry in the mock set, kept out of the list, the counts and the cards;
  88 checks. 0.31: a state loaded before its set (`RaJniTest.state`, the core's hook): its progress kept through a
  dropped fetch and the unload, a state saved meanwhile given the same bytes, put in when the set loads; 96 checks.
- `tests/ra/ra.sh` run F (0.31): the same in the driver: a state with progress loaded after `ra unload`, then the set
  loaded again; the count goes on from the save's.
- `tests/colour/check32.sh` (0.32): every colour against the game's own palettes, 2D (the HP bar, the name entry,
  against palette RAM from the driver's `vdump`) and 3D (Jonathan, the forest, against the ROM), as built and the
  0.13-0.31 way (`POR_OLD_COLOURS=1`); the wide middle against the game's screen. A few minutes. Run in place.
- `tests/colour/check33.sh` (0.33): save states' pictures against the screens they were saved from, read as the app
  reads them (the driver's `stshot`), as built and the old way. Under a minute. Run in place.
- `tests/lastkill/` (0.34): DROPS' last kill and held drops (skill drops since 0.35). `mkdumps.sh` takes RAM around
  real kills in the driver (about a minute), `killtest.py` feeds it to the page in headless Chromium (a few seconds).
  `README.md` there.
- Other widths (0.36): `SCAN_WIDE=16 python3 tests/roomscan/scan.py ...` scans every room at that width, and
  `tests/roomscan/width*.py` compare it with a 16:9 scan (`tests/roomscan/README.md`); `WIDE_E=16` runs the room-end
  scripts, `drop7.py` and `px17.py` at it. Any width added to `WIDE_FITS` is scanned first.
- A core change against the build before (Dec 9): scan again at each width and compare to the pixel
  (`tests/roomscan/scancmp.py`, `endcmp.py`), and every frame of the walk with a desktop switch on and off
  (`tests/roomscan/stripscan.py`, `stripcmp.py`; the driver's `whash`). `tests/roomscan/README.md`.
- The HUD's place (0.48): the scan's `checkshots.py` (`hud`) and `hudcheck.py` check the HUD at the picture's left
  edge (`hudcheck.py --still` and `checkshots.py --hudstill` its DS place, for scans of 0.47 and before);
  `tests/roomscan/hudcmp.py OLD NEW` passes a scan against one from before the HUD moved when every changed pixel lies
  in the HUD's box.
- `tests/savefile/savefile.sh` (0.37): `SaveFile.java` on the plain JVM (`SaveFileTest.java`): the formats taken
  (raw, padded, repeated, `.dsv`, short `.dsv`, Action Replay `.duc`) and refused, `dsv()` byte for byte the core's
  own `rom.dsv`, the slots with a game against SELECT DATA for five saves, and the store (nothing lost through imports
  and put-backs, export following the game's writes). 102 checks and 5 saves. A second. Run in place.
- `tests/savefile/boot.sh` (0.37): imported saves in the driver against the core's own file: SELECT DATA, file 1
  loaded (the game's memory), saving at the statue into the imported file, booted again, EXPORT. `DUO_SAV=` adds a
  real `.sav` from another emulator (kept outside the tree). About 4 minutes. Pictures in `~/por-work/savefile`.
- `tests/boss/boss.sh` (0.38): BOSS HP. The reader (`BossWatch.java`) on the plain JVM over RAM dumps of every boss
  fight (`tests/boss/mkdumps.py` makes them in the driver) and the endings', the bars' timing (`BossBars.java`) with
  made-up time and through real fights, then the panel's boss page in headless Chromium fed the reader's own readings.
  About a minute. Run in place. `textcheck.sh` checks the boss page's text too (hint hidden and shown).
  `tests/boss/README.md`.
- `tests/planner/planner.sh` (0.47): PLANNER. `TargetWatch.java` and the pin's place under the boss bars on the plain
  JVM (`TargetWatchTest.java`: made-up memory, random fights, the real kill dumps), then `plantest.py`: TRACK, RESET
  and STOP on the enemy page (0.52; the planner view 0.47-0.51) by real taps on the Link's page (its own count against
  `TargetWatch` over the same dumps) and the Dual's (what it hands the app). About a minute. Run in place.
  `pinrender.py` draws the pin with the bars (no game art); `textcheck.sh` checks every enemy page's text with a drop
  tracked and not (`linktest.py --tabs=enemy`); `tabtap.sh` taps the drops. `tests/planner/README.md`.

## Changes

### 0.64 (2026-12-22)
Order of Ecclesia Dual 0.26's LINK panel layout, where it fits this game (its session passed on the user's words there,
on its 0.26: "I like it. Message PoR and DoS sessions to follow this new layout when applicable"). App only (`app.js`);
the library is 0.63's.

- **Tab icons:** a 9-pixel icon before each tab's label, gold on the page shown (QUESTS' page and DROPS' gem are
  Ecclesia's; MASTERY a sword, TALK a speech bubble, and in the other modes RUN an hourglass, ENEMIES a skull, MAP a
  map, THE END a star). Where any tab's icon and label don't fit its plate the whole row goes without (0.19's rule).
- **QUESTS in four views:** IN THIS AREA (HERE where narrow), ACTIVE (the first), READY, ALL; full-width rows with each
  quest's progress or status, the red ! kept; a row opens the quest's page (the old lines, full width) with BACK at its
  foot; the QUESTS tab again goes back to the list.
- **DROPS:** one large card (the enemy picked or last killed, else the first) over a 23-px row for every other enemy;
  TRACK beside each of the large card's drops (`quick:<item>`; tracked, the plate shows the count and opens the
  enemy's page); FILTER (all / QUEST ONLY / MISSING) in the text box; the flip animation gone.
- **The pink Q:** a drop an accepted quest still needs, with how many more (`missingForQuests`: one of each item per
  accepted quest, less what you hold), on DROPS and the enemy's page.
- **The text box:** a page's one action sits in it (DOMINUS's short page, with no text box: a plate across the
  page's foot, its area to the page's edge); a line cut short ends in "..".

Not taken: Ecclesia's villagers and GLYPHS NEARBY (nothing like them here), its PLANNER tab (this game's TRACK lives on
the enemy's page since 0.52), its scroll bars. Choices made without asking: QUESTS opens on ACTIVE (Ecclesia's on its
area view: here the 1000% file and a new game both have nothing in their area); a quest's BACK at the page's foot; the
cards' flip dropped with the cards.

The large card's TRACK plates are 22-30 dp tall (Ecclesia's are too); the enemy page's drop bars stay 48 dp. Found by the
new checks and fixed: a row's enemy name running into its drop's name (Armor Knight's, no overlap to flag), and the
view buttons' tap areas reaching 4 px into the tab bands on DOMINUS's short page (`bandFoot`).

PC: `areas.sh` (10 layouts, 38 places, 482 views each, 0 faults); `textcheck.sh` in full (72 runs, every quest page
scrolled, the four views, the three filters: 0 faults), Europe (24 runs), the other modes (32 runs), TALK's;
`tabtap.sh` (7,816 and 7,807 checks, 0 failed); `killtest.py` (the last kill on the large card); `planner.sh` (the gold edge
now on the large card's TRACK plate); `boss.sh`, `menutest.py`, `guidetest.py`, `textenc.py` on both ROMs, `endtest.py`
good and bad, `altmode.sh`, `status.sh`. The APK against 0.63's: the manifest, `app.js`, the dex and the signatures differ;
the library is the same, with no DEV code. 0.63's page: `~/por-work/app-0.63.js`.

### 0.63 (2026-12-20)
- Fixed missing scenery while holding REWIND in WIDE, including at room edges. Rewind now saves the side and shifted center geometry and compresses large history entries within the existing memory budget.

### 0.62 (2026-12-20)
The user: "Eye of Decay apparently has an issue displayin on Drastic. Check", "Eye of Decay is a headgear piece that highlights breakable walls". It had: in DraStic, and in every Dual up to 0.61.

- **The Eye for Decay's rings show.** The item marks a breakable wall with three rings, white, blue and red. The game draws them as
  four-cornered shapes with no thickness, which the DS shows as lines one pixel wide; the core, like the DraStic it's rebuilt from, drew
  nothing. Such a shape now gets one DS pixel of thickness (`gpu3d/poly.c` `thicken_line`).
- **The other thin lines come back with it:** the ring round Charlotte as she casts most of her spells, the trails of some sub-weapons, the
  threads swirling round the orb a beaten boss leaves, rings in the Whip's Memory and Doppelganger fights, and
  the red aiming lines of enemies with rifles.
- **WIDE, at a room's end:** these rings and lines move with the room. They stood still with the HUD, up to 43 px off their wall; and one
  passing behind the HP bar was cut there, a piece of it moved over with the HUD (`gpu3d/wide3d.c` `effect_run`).

- **The gauge over Charlotte's head as she charges a spell (the user: "Yes fix charging and then build 0.62")** stays over her at a room's
  end in WIDE; it stood up to 43 px to her side, since 0.4. And once the spell is fully charged its outline flashes red and white, as on
  the DS: it's a shape the DS draws as an outline alone (alpha 0), which the core left out (`gpu3d/poly.c` `gauge_outline`).

Core only: the app differs from 0.61's by its version. PC: all 36 breakable walls on the USA and Europe ROMs; every frame of the walk through all 806 rooms against 0.61's,
at 16:9 (1,107 of 228,154 changed, in 17 rooms) and 3:2 (1,074, the same rooms and one frame more), only thin lines, sparks and
splashes; 24 boss fights; every spell and sub-weapon; the gauge at both ends of a room, in the middle and high up, on both ROMs; with
WIDE off the 88 game screens checked are unchanged; the standing suites pass. No device yet.

### 0.61 (2026-12-19)
The user, with a picture of the Dominus Collection: "Here is how the official DOMINUS layouts. You can see MAP is upper right and half the size of the gap to the right of the GAME window. In our DOMINUS, Move link panel to bottom right. If LINK is switched off, replace that with the other menu that shows in select."

- **DOMINUS: the map at the top right, the LINK panel at the bottom right.** The column is split in half: on the Duo the map has 720 x
  540 (it had 512 x 384), the panel 768 x 540 (768 x 696 till now); the Konkr 384 x 320 (384 x 448), the Pocket S 1024 x 720 (1024 x 1056).
  The game's size is as before. `MainActivity.dominusRects`.
- **The panel's page has a short layout** for under 220 page rows (DOMINUS alone): no help text box, but for a shop's warning, and a thin
  frame. THE END's card keeps its field and its numbers; its AREAS page shows the numbers without their bars.
- **LINK PANEL: OFF in DOMINUS is the collection's layout:** the game, the map above, the game's status page below (`dominusThree`).
  - The DS draws one of the two pages at a time, so the app draws the status page itself: `status.js`, from the game's memory and the
    ROM's own art, in the panel's view (`research/select-page.md`). The same as the game's to the pixel.
  - `StatusPage.java` keeps the DS's own upper screen on the map: in play SELECT isn't given to the game, and if the game is on its status
    page (a state saved there) the app presses SELECT for it. In the menus SELECT is the game's.
- **Fixed, older:** on the Konkr's DOMINUS a long enemy name ran into KILLED on DROPS' cards: the name has the line to itself there now.

App only; the library is 0.55's byte for byte. PC: `tests/status` (60 USA and 24 Europe states the same as the game's page, pixel for pixel),
`tests/layout` (3,608 checks; with the panel on, every other layout as in 0.60, 1,030 states), the text check at DOMINUS's three new
sizes, the standing suites. Pictures `..\Renders\dominus-0.61` (game art). **Only a device shows** the two layouts as they are drawn there,
the panel at half the height under a finger, R2, and SELECT.

### 0.60 (2026-12-19)
The user: "Let's have an option to disable the link panel. If disabled, the slide out panel is the second screen. Also have controller Sisters a toggle in settings, on by default."

- **SETTINGS > LINK PANEL > LINK PANEL: ON / OFF** (ON at first). Off, the drawer in WIDE SINGLE SCREEN is the DS's second screen; the
  other layouts under "Screens" above. The pause menu's LINK PANEL row, and the button's on CONTROLLER BUTTONS, then read SECOND SCREEN;
  BOSS HELP is HP BAR ONLY or OFF. `MainActivity`: pref `linkOn`, `sideScreen` (which DS screen is in the drawer), `sideRect` (where),
  `noDrawer` (nothing slides in), `Pane`, `arrangeViews` (the drawer's screen over the other, which with R2's swap is the other way round);
  `ScreenView.frame` (the gold edge) and `solid` (a touch on the map doesn't go through to the game under it). The panel's page still
  runs, hidden, as it does in the menu: `Native.playing()` says no, so it reads nothing and asks for nothing (`LinkBridge`).
- **With R2's swap the game in the drawer is 4:3,** as WIDE is when R2 puts it on the Duo's lower display: WIDE's width follows the
  shape of the view it's in (0.36).
- **SETTINGS > GAMEPLAY > SISTERS ON CONTROLLER: ON / OFF** (ON at first; pref `sisterPad`): 0.56's cursor on the right stick and R's
  touch. Off, the RUN page's line about it goes too.

App only; the library is 0.55's byte for byte. PC: `tests/layout/layout.sh` (new): with the panel on, 1,138 states in all five layouts on six
screens the same as 0.59's; with it off, 3,269 checks, and ten faults put in on purpose: nine caught, the tenth shows nothing (the
panel is laid out off the screen then as well). `menutest.py` (both settings, five layouts, five window sizes), the standing suites, pictures
of every menu page (`..\Renders\launcher-0.60`) and of the layouts with the panel off (`..\Renders\link-off-0.60`, game art). **Only a
device shows** the drawer sliding with the map in it, its edge, R2 with it open (the game's width changes with it), and touches on it.

### 0.59 (2026-12-19)
Found by the Dual Playbook's session while it wrote 0.57's signing field up as a standard; the user: "Fix it", then, asked whether to
install 0.58 at once, "Wait for 0.59".

- **A double tap on THE END's buttons no longer hits the button that comes up under the finger.** Twice on SIGN AGAIN landed on the
  pad's CLEAR (the signature gone) or BACK, twice on the pad's SAVE on the card's CLOSE (the card shut; the signature was kept by then).
  Only the ink waited for 250 ms after the pad opened. Now every press within 250 ms of the pad opening, the card coming back or the
  small box appearing does nothing, and neither does its lift (`setFull` and `setCompact` stamp `end.padAt`; `pointerdown`).
- All of 0.58, which was never installed. App only; the library is 0.55's byte for byte.

PC: `endtest.py states` double taps SIGN AGAIN, BACK and SAVE with a real pointer (0.58's page fails it); the playbook session's probe
(`~/por-work/dbltap/dbl.py`) did it at three spots of each button in the nine layouts of `pads`, before and after the page resizes, 162
of 162 right. The standing suites. **Only a device shows** whether 250 ms is enough when the WebView is slow to resize.

### 0.58 (2026-12-19)
The user: "Last thing for now. Launcher Main Menu screen now is too clutered. Should have (Continue, Start Game, Save States, Change ROM, Settings, and Exit). The other options should be nestled in under setting. Have a way to delete signed cards. Leave the in-game menu (The one that has Resume and quit to title on it) the same. Settings we can clean up to be in catergories, like PICTURE having BORDERS and SCREEN LAYOUT nestled under it, e.g."

- **The launcher has those six rows,** whatever is loaded or signed. ACHIEVEMENTS is in SETTINGS > RETROACHIEVEMENTS (where it also
  was), SAVE FILE and SIGNED CARDS in SETTINGS.
- **SETTINGS in pages:** above, "Launcher and menus". SCREENS is SCREEN LAYOUT now, the user's name for it. 8 rows at most; a new setting
  goes on one of the pages. The line under the title says which page it is.
- **The pause menu is as it was:** its pages drawn by 0.57's and 0.58's menus are the same to the pixel. Its SETTINGS has the same pages,
  without SAVE FILE (never while a game runs) and SIGNED CARDS (its own row).
- **SIGNED CARDS has DELETE,** beside the signature: SURE? in red for 3 s, then the second press deletes the card. A double tap isn't an
  answer, moving to another card or B takes the question away, and BACK is picked again after it, so a third press can't start
  on the next card. The panel's page has its own copy of the cards and hands them over each time it starts, so the app keeps the
  times of those deleted (`MainActivity.dropCard`, pref `cardsGone`) and the page drops its copies (`goneCards`). A card deleted from the
  pause menu while its ending still shows it can be signed again: it's a new card.
- **In the menus A and B count once a press.** A held A repeats, and would have answered SURE? by itself: the card deleted, a state
  loaded. The directions still repeat.

App only; the library is 0.55's byte for byte. PC: `menutest.py` (every page, each row's way in and back, DELETE by pad and finger,
five to six window sizes), `tests/endcard/endtest.py` (DELETE against the panel's real page: deleted cards stay gone over its restart,
also when it wasn't told), `tests/launcher/renderpages.py` (20 pages, `..\Renders\launcher-0.58`), the standing suites. **Only a device
shows** DELETE through the app itself (`cards.json` written, gone after a restart of the app) and the held A.

### 0.57 (2026-12-19)
The user: "Also make it so when you tap to sign, it fills the whole screen that Link page is on, not just the whole link panel. So there's more area to sign. Also change true Dracula boss tip from saying "walls" to "claws"".

**THE END is signed on the whole display.** Through 0.56 the field opened over the panel: 86% of its display's width, or in the
one-display modes a column of it. Now the panel takes the whole display while the field is open and its own size back after
(`MainActivity.setPanelFull`, `LinkBridge.panelFull`, the page's `setFull`). Room to write on, in px:

| Where | 0.56 | 0.57 | |
|---|---|---|---|
| Duo, WIDE (lower display) | 1074 x 843 | 1254 x 843 | 1.2x |
| Duo, ORIGINAL (top display) | 1616 x 940 | 1875 x 925 | 1.1x |
| Duo, WIDE SINGLE SCREEN | 741 x 948 | 1875 x 925 | 2.5x |
| Duo, DOMINUS | 741 x 561 | 1875 x 925 | 4.2x |
| Konkr, WIDE SINGLE SCREEN | 494 x 554 | 944 x 554 | 1.9x |
| Konkr, DOMINUS | 368 x 362 | 944 x 554 | 3.9x |
| Konkr, WIDE (the panel beside the game) | 266 x 561 | 944 x 554 | 3.5x |
| Pocket S, WIDE SINGLE SCREEN | 988 x 1268 | 2499 x 1218 | 2.4x |

- A signature is kept as shares of the field's shorter side now (its width before), so the same handwriting is as large on the card
  as it was; cards already signed look as they did.
- In WIDE SINGLE SCREEN, SAVE goes from the whole display straight to the small box.
- BACK and PAUSE MENU go one step a press: the field, the panel, then the menu. Holding BACK no longer runs through them.

**True Dracula's hint** says "claws close in from both sides", not "walls".

App only; the library is 0.55's byte for byte. PC: `tests/endcard/endtest.py` (its new part `pads`: nine layouts of the Duo, the Konkr
and the Pocket S at their real density), `cardsmall.py`, and the panel's and menus' standing suites. The app's side (the panel
growing over the game and coming back) compiles and was read through; it can't run on the PC. **Only a device shows** that, and
signing there by finger.

### 0.56 (2026-12-19)
The user: "Go ahead with alt modes" (`..\research\alt-modes.md`).

**LINK has pages of its own in the modes after the ending**, and **the Sisters can be played with the right stick and R**:
"The other modes" above. App only; the library is 0.55's byte for byte.

**Fixed with it:** the Nest of Evil's Doppelganger has 2000 HP and twice the player's max HP, so its bar was right only at a
max HP of 1000; right at any now, in the main game too. The boss hints for Astarte, the Doppelganger and the sisters no
longer speak of Jonathan and Charlotte when someone else is playing. THE END's card would have called the other modes'
ending the bad one, and opened only at the credits: their epilogue plays in another place than the main game's.

PC: `tests/altmode` (the timer over made-up runs on both ROMs, over the real endings of all three modes and over a new
Richter run from its first second; the cursor's own touches against Astarte on both ROMs: a tap hurt her 12 times in 12 as
either sister), the pages' text at eight sizes and three TAB SIZEs with no two texts meeting, and every standing suite of
the panel and the menus. **Only a device shows:** the right stick's feel and its axes there, R as the touch, the cursor over
the game, best times kept over a restart.

### 0.55 (2026-12-19)
The user: "check after reasearch is UI in the alt modes. The box around the SUBWEAPON in ritcher mode breaks in WIDE rooms".

**The sub-weapon box is whole in WIDE.** Richter, Maria and Old Axe Armor have a box under the HP bar for the sub-weapon.
In rooms wider than the DS screen its two top corners went to the picture's edge with the HP bar (0.48) and the rest
stayed where the DS has it. The whole box goes now (`docs/widescreen.md` "0.55").

**The app no longer closes as a game starts.** START GAME, CONTINUE or loading a state could close it within a few seconds
of opening: the screen was drawn before the game had a first picture. It happened on the Duo three times on Dec 18 with
0.52; the fault is in every version through 0.54. `MainActivity.frameLoop`.

### 0.54 (2026-12-18)
The user: "a few more things I noticed. Opening anime cutscene shows bad data on side of teh 4:3 picture. It should
stretch here, it should have borders. THE END should not become a TAB, signed cards should be able to be viewed in
launcher menu, not as a tab. See if we can make it so on the THE END card, you can tap the signing field to expand it
full LINK page screen, then collaspe it after writing. Signing it should stll shrink it for single screen modes; just we
need to give people more room to sign". ("It should stretch" read as "shouldn't": borders are what was asked for.)

**The opening movie has borders.** The film is a picture shown straight from video memory, with no layers to draw wider,
and the app carried its edge pixels out to the sides, so each side was a smear of the film's last column. It's now
framed like every other page outside play, in the style picked in SETTINGS > BORDERS (ROOM MIRRORED gives stone there,
having no room), and the frame holds through the film's cuts and fades. `gpu2d/line.c` `por_wide_plain`; the DS screens
are untouched (`docs/widescreen.md` "0.54").

**THE END is no tab; signed cards are in the launcher.** The card still opens by itself at the ending. SIGNED CARDS, in
the launcher and the pause menu once there's one, shows them one at a time. Cards signed before 0.54 are there too: the
panel's page hands its list to the app when it starts and at each SAVE (`LinkBridge.saveCards`, `files/cards.json`).
The app's list only grows (30 at most): the page adds its cards to the ones the app has (`signedCards`), so a page that
came up with its storage empty can't empty the launcher's.

**A whole panel to sign on.** Above, "THE END card". The field on the card only opens the big one, so a stroke started
on the small field isn't lost in it; one finger draws (a resting palm is ignored); every button under it is 48 px or
taller. A signature keeps its proportions on the card, in the small box and in the launcher. In WIDE SINGLE SCREEN,
SAVE shrinks the card to its small box as before.

PC: the whole movie twice through the driver against 0.53's (601 moments: DS screens identical, the film's own picture
identical, a border beside all of it), at all four widths, in every style and on the Europe ROM; the room scan at 16:9
and 3:2, the edges on/off check, the pause pages; the card, the field and the launcher's page in headless Chromium at
six panel sizes and six menu sizes, from the real ending's memory, good and bad; the single-screen box at the Duo's, the
Konkr's and 1440p's sizes. **Only a device shows:** the film and its border on the Duo, a signature by finger on the
full field, old cards turning up in SIGNED CARDS.

### 0.53 (2026-12-18)
Three WIDE faults in 3D backgrounds, and a fourth of the same family. The user: "A couple of 3d background errors. In the
reverse painting (Dark academy) some of the interior rooms with 3d, like slam against the edge when near a doorway. In
forgotten city, the moon sifts strangely when near the end of a wide room", then "The backdrop in the Reverse portrait
rooms with all the painitngs (seen after a boss in a reverse painting ) is also messed up and slides" and "That's also
the Whip's memory boss fight background". The core's `gpu3d/wide3d.c` only; the DS screens are untouched
(`docs/widescreen.md` "0.53").

**Dark Academy's walls stay put by a doorway.** At a room's end the 3D walls have to move by how far the game moves
them for a pixel of camera. The app measured that from the game's own frames, which takes a little walking, and you
enter a room at its end: so in the first such room the walls slid along with you from the door, then jumped up to 23 px
into place, with a black strip by the door until then. The rate is a constant in the game's code for each such room
object, so the app now looks the object up in the room's own list (`k_object`) and has it right from the first frame.
The same goes for Forest of Doom's halls and trees, City of Haze's houses and the Master's Keep's bridge.

**Forgotten City's moon stays put.** The sky there sinks slowly back the longer you're in the room, and the moon and
stars in front of it don't. After 4 or 5 seconds the app no longer took them for part of the sky and moved them with
the room at its ends, up to 43 px, even with the player standing still. They're now known by the sky's texture and
attributes, at any depth.

**The rooms of paintings and the Whip's Memory fight.** Their backdrop is a curtain, dead branches and a floor, each
moving at its own speed against the camera (an eighth, three eighths, and the floor's lines from none to all of it). At
a room's end the app moved them all with the room, so they slid up to 43 px as you walked and left a black strip at the
side. Each now moves at the speed the game gives it, read from the game's own objects (`pr_read`), and the curtain and
branches go on to the picture's edge. All five rooms (Master's Keep and the four reverse portraits) and the fight.

**3D things standing in a room move with it at its ends**: the giant and flying swords in the Nest of Evil (noted in
0.41 as found, not fixed), a stone enemy's flame in City of Haze, Forest of Doom's gravestones. They stayed at their
place on the screen while the enemy holding them moved.

PC: 18 walks from rooms' ends against 0.52's driver, every frame (the DS pictures identical), 13 of them on the Europe
ROM too; rooms entered by doors as well as warps; every room scanned at all four widths against 0.51's (3,709 pictures
each: every game screen identical, 42 to 79 wide pictures changed, all in the rooms above); the edges on/off check 88
of 88; two surveys of all 806 rooms for more of the same kind (none left). The APK against 0.52's: manifest,
signatures, `app.js`, dex, library. **Only a device
shows:** the walls by Dark Academy's doors, the moon at both ends of Forgotten City's wide rooms and a room of paintings
on the Duo.

### 0.52 (2026-12-18)
**TRACK on the enemy's page, and the target always shown over the game.** The user: "Let's make the TRACK auto pin to
game screen. Remove the lowest menu and add the buttons needed for tracking and reset to the large card of the monster
inside. This eliminates some menuing". 0.47-0.51 went cards, then the enemy's page, then a planner view of the drop
(its enemies best first, KILLED SINCE PICKED, RESET / STOP, TRACK THIS, PIN TO GAME). That third level is gone:

- each drop's bar on the enemy's page has a **TRACK** button: the bar's height at its right where every drop's name
  and chance still fit beside it, else a boxed TRACK on the bar's second line (DOMINUS, the Konkr); side by side on
  the shortest pages, TRACK under the name. The whole bar takes the tap, as in 0.50. A tap makes that item the
  target from 0 kills at once (any other target's count ends) and the page stays;
- the tracked drop's bar gets a gold edge and a third line, TRACKING: KILLED n (shorter where it must be: KILLED n,
  n KILLS) or GOT ONE AFTER n KILLS in green, the bar 36 page px or more for it;
- **RESET** and **STOP** stand beside **BACK** while the page's enemy drops the target; on any other page the text
  box says what's being tracked and that TRACK switches;
- the app shows the pin whenever there's a target (`MainActivity.planPush`); PIN TO GAME / UNPIN and the `planPin`
  preference are gone, so a target kept from 0.47-0.51 shows from the first start; STOP takes it away;
- the planner view's list of every enemy that drops the item (chance, average and nine-in-ten kills, where) is gone
  with it; the pin still shows the best odds, and each enemy's own page its chance and average.

App only: `app.js` (`drawEnemy`'s `bar` / `barH` / `tallTrack`, the plates, `track`; `drawPlan`, `planPin`,
`planOpen`, `smallButton`, `state.planView` removed), `MainActivity` (`planPinned` and `LinkBridge.planPin` removed).
The library is 0.51's byte for byte. Touch targets: RESET and STOP were 17-45 dp tall in the planner view; now plates
of TAB SIZE's height with 48 dp tap areas (`docs/touch-targets.md` fix 4).

PC:
- `tests/planner/planner.sh`: `TargetWatchTest` 67 checks; `plantest.py`, rewritten for this flow, on the Link's
  and the Dual's page.
- `tests/tabtap/tabtap.sh`: 8 layouts, 3 TAB SIZEs, 2 saves; 6,462 and 6,633 checks, 0 failed. Every drop's bar,
  BACK, RESET and STOP are 48 dp or more.
- The text check of DROPS and every ordinary enemy's page: 8 sizes, 3 TAB SIZEs, 3 dumps, 72 runs, each enemy with
  a drop tracked or not and the count at 99999. 0 faults on the enemy pages. At the Konkr's DOMINUS (384 x 448) the
  DROPS cards' clipped names touch KILLED, line for line as 0.51's page (run from its source zip) has them.
- The other tabs at NORMAL: 24 runs; MASTERY's summary past the edge at that same size, which is older.
- `killtest.py` and `boss.sh` pass.
- The APKs against 0.51: manifest, signatures, `app.js` and dex differ; the library is the same.

**Only a device
shows:** TRACK by finger, the pin coming up at TRACK and going at STOP, a target kept from 0.48 or 0.51 shown at the
first start, the narrow TRACK box on the Konkr.

### 0.51 (2026-12-18)
Two WIDE faults in Forest of Doom, and Dagon's tip. The user, with two Duo screenshots: "This two maps have issues. I
believe its the forest of doom. First one with the Treant the background splits when it thumps, showing brown seams
around the ruins.The second one has a darkness effect that runs out in wide rooms at near the end trantion screen. Also
Dagon hint should specifiy water jet attack, not just jet". The core's `gpu3d/wide3d.c` only, and one tip in `app.js`;
the DS screens are untouched (`docs/widescreen.md` "0.51").

**The Treant's thump no longer splits the background at a room's end.** The thump shakes the screen, a pixel sideways in
some frames, by moving the geometry, not the layers' data; at 7:0:5's left end the two far layers (the ruined wall, the
sky) are mirrored into the side about their ends as the data gives them, so the layer moved and its mirror didn't, and
a seam of the brown behind showed at each. The mirror now follows the layer's own tiles (`layer_jolt`).

**The dark rooms stay dark to the picture's edge at their ends.** The darkness is a grid of quads 256 px either side of
the player, enough for the DS screen; at a room's end the wide picture reaches further on the far side, and with the
player near the end that part showed lit (7:0:7's right end: the left 58 columns at 16:9). At a room's end the sides
and the middle now draw the grid once more beyond its edge (`dark_pass`). 7:0:7 and 7:2:10 are the wide dark rooms.

**Dagon's tip says "its water jet attack"** (was "a jet").

PC: the thump filmed frame by frame at 7:0:5's left end (the seams in three frames before, none after; everything else,
DS screens included, byte for byte) and its right end (unchanged); 7:0:7 and 7:2:10 at both ends at 16:9 and 3:2 (dark
to the edge, DS screens byte for byte); the room scan at all four widths against the last: 3,704 of 3,709 shots
identical each, the four dark-room ends changed, and one column of 2:1:16's first shot (2-7 px: the first frame after the warp,
where the far layer's tiles and its data disagree by a pixel; the mirror now meets the tiles); every frame of the
scan's walk at 16:9, 0.50's way against 0.51's: 160 of 228,154 differ, all the dark-room ends, the thumps, or one
outermost column in frames where a layer moved a pixel (`docs/roomscan.md` "0.51"); `tests/boss` and the boss page's
text check (24 runs, 0 faults). **Only a device shows:** the thump at 7:0:5's left end and the dark rooms'
ends on the Duo.

### 0.50 (2026-12-18)
**DROPS: a card opens its enemy's page; the drops are tapped there.** The user, after the touch review
(`docs/touch-targets.md`): "For the DROPS, we can make it nested so tapping on the card opens it full panel, then you
can tap the drop there to start tracking". 0.47-0.49 shared each card's right side between its two drops (27-42 dp
tall on the Duo, 21-24 on the Pocket S) and left the card itself only its picture, name row and RESISTS. Now the whole
card opens a page (`app.js` `drawEnemy`): the name and number, the picture with KILLED, HP, EXP and SP beside it, the
drops as tall bars (48 dp or more on every layout: `max(30, ceil(48 * dpr / S))` page px, the two areas meeting) with
the chance at your LCK, the kills that takes on average and how many you hold (TARGET on PLANNER's own, with its gold
edge), WEAK and RESISTS wrapped whole, where it lives (HERE in gold) and the game's description, in one list that
scrolls, BACK under it. On short pages (DOMINUS, ORIGINAL's top display) the drops come straight under the name, so
they need no scroll, and where two stacked bars still wouldn't fit in view (DOMINUS at TAB SIZE LARGE and LARGER, the
Konkr's DOMINUS at any) they stand side by side, their names wrapped, the two tap areas meeting at the gap's middle. A
drop tapped opens PLANNER's view as before (`planOpen`), whose BACK now comes back to the
enemy page; the DROPS tab, from either, goes back to the cards. A kill with the page open picks the kill's card for
the cards (HIGHLIGHT LAST KILL) and leaves the page as it is.

**QUESTS' rows 15 page px tall** (11 before; the user: "Quest LOG we can increase the sizing a little bit to help"):
20-26 dp on the Duo, 20 on the Konkr and on the Pocket S at 4x (14-19 and 11 before). **A tap acts on what the finger
went down on** (`pointerup`'s `find(d.p)`), not where it lifted: through 0.49 a tap that wobbled up to the slop (8 dp)
near a row's edge could pick the next quest.

**The panel scales up one more step on a tall screen** (the user: "Let the panel scale up one more step"):
`MainActivity.panelScale()` clamps to 1-4 (1-3 since 0.40). Only displays 1280 rows or more change: the Pocket S's
2560 x 1440 draws the drawer's page at 4x, 256 x 360 page px in its 1024 px (the Duo drawer's page), and DOMINUS 256 x
264; everything on its panel a third bigger (tab bands 48 dp at TAB SIZE NORMAL, 42 before).

**Stella's solo fight gets her own tip** (below, "After 0.49").

PC: `tests/tabtap` with the Konkr's and Pocket S's layouts added (eight), `tests/planner`, `tests/lastkill`
(`killtest.py`), the text check with the enemy page for all 129 ordinary enemies and three more sizes (Konkr DOMINUS,
the Pocket S's drawer and DOMINUS at 4x), `tests/boss`, the guide and the end card. **Known, older than 0.50:** at
the Konkr's DOMINUS (384 x 448 at 2x, a size the text check gained here) MASTERY's summary line runs past the edge and
DROPS cards' clipped names meet KILLED; 0.49's panel does the same there. **Only a device shows:** the
enemy page and its drops by finger, the quest rows, the Pocket S's panel at 4x (the WebView's own rounding of its
size).

### After 0.49 (2026-12-18; built as 0.50)
**Stella's solo fight gets her own tip.** The user: "Stella is fought earlier in game before her dual fight with
Loretta. Tip shows the dual fight. There's a story falg of talking to Wind and finding out his real name that happens
after wards, or the flag of using the cog on the machine to open the door. Set it so her solo fight tip is shown if one
of those flags isnt set yet". The boss page (`app.js` `stellaSolo`) now picks Stella's own tip (0x91) for a fight with
Stella or Loretta while either story flag is clear, and the sisters' tip once both are set. Both flags were found in
the ROM (`RAM-MAP.md` 0x02111BB0): bit 30 is set by Wind's scene as he tells his real name ("It's Eric. Eric
Lecarde."), bit 10 as the cog goes into its machine in the Tower of Death ("Cog is inserted. We can get through
now!"). Through 0.49 the page went by Stella's full HP (1875 alone in the Tower of Death, 2500 with her sister), and
any fight with Loretta in it got the sisters' tip; the Boss Rush still goes by full HP. PC: `tests/boss/boss.sh`
(bosspage's 15 new cases, the real Stella dump as a first playthrough has it), the boss page's text check (45 runs, 0
faults); her solo fight played to its end in the
driver with bits 9, 10 and 30 clear (`tests/boss/watch.py` with a scratch variant: GOD, her HP set to 1 at 15 s, the
take run on through the scene after; `~/por-work/boss/watch50`, game art): only Stella is ever read as a boss, Loretta
coming for her in the scene isn't (her object is no boss id), and bit 9 is set as that scene ends, bits 10 and 30 still
clear. In that take 0.49's full-HP rule gave her own tip too (1875 in the Tower of Death), so what showed the
sisters' tip in the user's game isn't known; the new rule doesn't go by her HP. **Only a device shows:** her solo fight
in a real playthrough.

### 0.49 (2026-12-17)
**The partner's small portrait moves with the HUD whole.** Seen on the Duo in the user's game (their "take a screenshot
of top screen", then "Fix and build 0.49"). With the partner called out (A), the game draws a small portrait of them
beside the big one. In 0.48 the right half of its frame stayed at the HUD's old place, 43 px in at 16:9, and the moved
portrait lost its edge. The frame's two right quads reach x 193, and 0.48's 3D HUD box ended at 192 exactly (16 px of
slack on the left and top, none on the right). `gpu3d/wide3d.c` `hud_run` now allows 16 px past 192 on the right too.
No PC check of 0.48 had called the partner out.

**Legion's tip** opens with the user's own words ("Also add to legion's boss tip that attacking the mass leads to parts
falling off. You need to get to the cetner before you can start damaging it"): "Attacking the mass makes parts fall off
it, but you need to get to the center before you can start damaging it." It replaces the takes' "While the shell of
bodies holds, hits do nothing" (`tests/boss/README.md` "The tips").

**Checked on the PC** (pictures `..\Renders\hud-0.49`, game art, local only):
- 0.48's driver against 0.49's with the partner called out (mid-room, Jonathan leading, a room's right end) and sent
  away (the left end; the right end after A again): every DS screen identical; with the partner out the wide pictures
  differ only at the small portrait (columns 181-235, rows 2-22), now drawn whole at the edge as the game draws it; with
  it sent away, identical.
- 0.48's walks without the partner (mid-room, both ends, after a hit, the pause menu, Master's Keep, low HP, Y / X /
  L, Europe): every picture identical to 0.48's. `POR_WIDE_HUDSTILL=1`: still 0.47's pictures exactly.
- The room scan at 16:9 and 3:2 against 0.48's: all 3,709 pictures identical at each, every flag the same (the scan
  has one hero, so the partner's portrait never shows in it).
- Legion's tip: `boss.sh` passes (every tip reached); the boss page's text check, 32 fights at five sizes, three TAB
  SIZEs and three saves, hint hidden and shown: 45 runs, 0 faults.

**The APKs:** `Portrait of Ruin Dual 0.49.apk` (SHA-256 `cbd2c059...`) and `0.49 DEV.apk`; against 0.48 only the
manifest, the signature files, `app.js` (the version and Legion's tip), `classes.dex` and the library differ. No DEV
code in the release, no ROM pieces. The patch against 0.48's: the box's line and its comment in `wide3d.c`.

**Only a device shows:** the partner's portrait whole at the edge (the Duo, where 0.48 showed the fault), and Legion's
tip on the boss page. **On the Konkr since Dec 17 22:57 with the Europe ROM picked (the user's "Install onKonkr with
the EUR rom"; no game started there yet); not on the Duo, not published.**

### 0.48 (2026-12-17)
**The HUD at the wide picture's left edge** (the user's "Also slide over HP bar on display to left aligned in wide
rooms"; Order of Ecclesia Dual 0.6's change, ported). In WIDE the HP and MP box and the partner's portrait sit at the
picture's left edge, as they sit at the DS screen's. Through 0.47 they stayed at their place on the DS screen, 43 px
in from the edge at 16:9 with the room showing beside them. Beside a room one screen wide (bordered both sides) the
HUD keeps to the room's left end, by the border. Outside play (pages, menus) nothing moves. Core and app (`docs/widescreen.md` "0.48"):
- **How far:** `clamp(out_l, 0, extra) - extra`, with the room's edges (`gpu3d/wide3d.c` `edge_read_frame`,
  `por_edge_t.hud`), in play only.
- **The box** (sprites, `gpu2d/obj.c` `hud_run`): the run from the HP bar's first tile to the frame's last piece.
  Damage numbers come before it in the sprite list and stay where they are.
- **The portrait** (3D, `gpu3d/wide3d.c` `hud_run`): the screen-fixed quads tagged 0 in the HUD's corner, drawn
  moved from the third shadow; only the bands holding the HUD's rows are drawn for it (`raster/workers.c`,
  `bands.c`), a quarter of a frame.
- **The middle's HUD rows** (`gpu2d/line.c`): rows 0-33 composed again with the HUD moved.
- **Touches** (`ScreenView`, `Native.frame`'s `info[2]`): a touch on the HUD's corner of the picture maps to the HUD's
  place on the DS screen; through 0.47 the top 32 rows mapped to the HUD's old place.
- Desktop only: `POR_WIDE_HUDSTILL=1` keeps 0.47's place.

**Checked on the PC** (pictures `..\Renders\hud-0.48`, game art, local only):
- **Old driver against new**, the same walks (mid-room, both room ends, walking after a hit, the pause menu, Master's
  Keep, HP at 5, Charlotte leading, the Europe build): every DS screen identical; the wide pictures differ only in the
  HUD's box (columns 4-222, rows 0-23 at 16:9), and not at all in Master's Keep and the pause menu.
  `POR_WIDE_HUDSTILL=1` gives 0.47's pictures byte for byte. Through a door the game stays in play and the HUD follows
  the room's edge.
- **The room scan** at 16:9, 5:3, 16:10 and 3:2 (`tests/roomscan`, 3,709 shots each). At 16:9 and 3:2 against 0.43's
  scans (the core's last change), shot by shot (`hudcmp.py`, new): 3,039 pictures changed, every changed pixel inside
  the HUD's box, the other 670 (rooms one screen wide, frames outside play) unchanged, every game screen identical,
  and every flag but `hud` the same. The HUD where it belongs: `checkshots.py`'s `hud` (retuned for this HUD) 0
  flagged; `hudcheck.py` (the HUD's own colours) 2 flagged at each width, both false (the game drew the portrait a few
  rows lower in those frames; the wide picture's portrait is the game's to the pixel). At 16:10 and 5:3, against
  Dec 9's scans: every flag but `hud` the same.
- The text checks, `tabtap.sh`, `killtest.py`, `boss.sh` and `planner.sh` aren't rerun: the panel is 0.47's.

**The APKs:** `Portrait of Ruin Dual 0.48.apk` (SHA-256 `86676145...`) and `0.48 DEV.apk`, the source zip made after
them. Against 0.47 only the manifest, the signature files, `app.js` (its version line), `classes.dex` and the library
differ. The release library has no DEV code (`devGod`, `Native_dev`) and no desktop switch's name. `romcheck` finds no
ROM pieces in either. The patch (`native/seedless-dual.patch`) against 0.47's: `wide.h`, `wide.c`, `obj.c`, `line.c`,
`wide3d.c`, `workers.c` changed and `bands.c` new to it. Every changed file keeps 0.47's count of non-ASCII bytes.

In the driver the HUD is at the edge from the first frame after a state load, and with REWIND held.

**Only a device shows:** the HUD at the edge while playing (Duo 16:9, the Konkr's 3:2), its frame cost (a third pass
for 34 rows and a quarter of a 3D frame each frame in play), touches on the HUD, and no flicker between the edge and
the DS place in long play. **On the Duo since Dec 17 06:23** (over 0.45, saves kept; not started there yet), not
published. It has 0.47's PLANNER.

### 0.47 (2026-12-17)
**PLANNER** (Dawn of Sorrow Dual's and Order of Ecclesia Dual 0.18's, the user's "Let's add the planner tab from Dawn of
Sorrow and OoE to this game. Check to see interaction when a boss HP bar is also up", then "One change in planner, let
it start by tapping on a drop listed in the DROP tab instead of its own tab"). No new tab: a drop tapped on a DROPS card
opens its planner view (The panel, above).
- **The count** (`TargetWatch.java`, new, plain Java): Ecclesia's, its counting written for this game's per-enemy kill
  counts (0x02111D76, 155 u16). Every 4 frames in a game (state byte 0x020F6284: play, pause, a shop, the quest menu;
  not the title), the target's enemies' kills since the last read are counted; any count going down, or more than 8
  kills in all at once, is a load or a rewind and counts nothing. So are the 60 frames after a state load from the
  pause menu or the launcher. Held = the bag's nibble, both players' gear (`WORN`), or a skill owned (drop ids from
  0x150). A copy got while counting: GOT ONE AFTER n KILLS. Europe's addresses 0x3520 on. Kept in the prefs (`plan*`)
  and handed to the page by `LinkBridge.plan()` / `planSet` / `planReset` / `planPin` / `planInfo`.
- **The page** (`app.js` "PLANNER"): drop tap areas on every card (`clipHit`, name `drop:<card>:<i>`), the view
  (`drawPlan`: held, the target's line with STOP and RESET, a preview with TRACK THIS, the enemies best first with
  AVG and 9 IN 10 BY, HERE in gold), the gold edge on the target's drop bar. On the Link (no `Native.plan`) the page
  counts by its own polls, by the same rules; no new `hex()` reads, so the Link's BLOCKS are unchanged.
- **The pin** (`ScreenView.drawPin`, `BossBars.pinTop` / `pinLowest` / `osdTop(bars, pin)`): in the boss bars' column,
  under the bars and sliding with them; the OSD under the pin.

**A card's tap areas changed:** right of the picture, from the stats line down to the WEAK line, a tap now opens a
drop's planner view (the first drop's area takes the stats line and its bar, the second's its bar and WEAK: 24 and 21
page pixels tall, as tall as the card allows). The picture, the name
row and the RESISTS line still pick the card for its description. `tests/lastkill/killtest.py` and
`tests/tabtap/tabtap.py` now pick a card by its picture.

**Checked on the PC:**
- `tests/planner/planner.sh` (new): `TargetWatchTest.java` 67 of 67 (the real kills of enemies 71, 68 and 67 counted as
  the game counts them, loads counting none, the pin never over a bar shown whole in 36,000 frames of random fights);
  `plantest.py` all passed on the Link's page (its own count equal to `TargetWatch`'s over 38 polls of real dumps) and
  the Dual's (e.g. drop 100 on card 71 at LCK 86: 10.36%, AVG 10, 9 IN 10 BY 22; LCK +40 hands "13.36%  AVG 7" to the
  app once).
- The pin with the bars: `pinrender.py`'s sheet at 4:3, 3:2 and 16:9 (`..\Renders\planner-0.47\pin-with-boss-bars.png`,
  no game art). While a bar pops up (200 ms) or fades (500 ms) the pin slides with it and may cross its half-drawn
  part; it never covers a bar shown whole. In 4:3's 68 DS px column the odds are left out and a long name is cut.
- The text check (`linktest.py --tabs=plan`: every drop of the cards in view, the item most enemies drop, the longest
  name; as the target at 99,999 kills, pinned, as a preview, and on the Link) at every size and TAB SIZE with the
  other tabs: USA 45 runs (3 saves, 5 sizes, 3 TAB SIZEs), Europe's DROPS and PLANNER 45 runs, 0 faults. DOMINUS on
  the Konkr (384 x 448 at 2x, not one of the standing sizes) has 2-4 faults a save: a card's clipped name ("R..")
  meeting its KILLED count. 0.46's page has the same four on the same save, so they're older than PLANNER;
  `tabtap.sh` (3,104 and 3,169 checks: the drop areas, a 5 dp wobble, the plates 48 dp or more);
  `killtest.py`, `boss.sh`, `tests/talk/textcheck.sh`, `guidetest.py`, `endtest.py` good and bad (from a copy) and
  the Link's BLOCKS pass.
- **The APK** against 0.46: only the manifest, the signature files, `app.js` and `classes.dex` differ; the library is
  0.46's byte for byte (and 0.45's, 0.43's), no DEV code. The dex has `TargetWatch`. No ROM pieces.
- **The encoding:** every source keeps 0.46's count of non-ASCII bytes; the new files are ASCII; the porting log's
  pattern finds nothing in `app`.

**Only a device shows:** the pin as Android draws it and its slide with real bars, the count with the panel shut
(and its cost: four small reads every 4 frames), the prefs across a restart, a state loaded from the pause menu while
counting, and the drop taps by finger (the areas are 27-42 dp tall on the Duo, under 48 because the card is 68 page
pixels for both drops). App only. **Not on a device, not published**; 0.48 has it.

### 0.46 (2026-12-16)
**The panel's font keyed by the text's own codes** (Order of Ecclesia Dual 0.17 found the fault in its copy of the
same code). The game's 8 px font (`/font/LD_font_u8.DAT`) keeps its first 192 glyphs in the text's byte order: ASCII
from 0x20, then the 96 characters of the game's text table (`por.js` `SPECIAL`: the accented capitals and small
letters, the ligatures, curly quotes, the ellipsis, the euro and the rest). `POR.font8()` keyed them by id + 0x20, as
if they were Latin-1. So past ASCII a character drew with another one's glyph (97 of them: an E with an acute drew as
an oe) or with none, a 4 px gap (52 of the text's own characters, every small accented letter among them). Now each
glyph is keyed by the character it draws, and the panel has a glyph for all 191 of the text's characters.
`POR.SPECIAL` and `POR.BUTTONS` are exported for the check.

**Nothing on the panel looks different.**
- The English text it shows, USA and Europe alike, has no character past ASCII but the four arrows. The font has
  never had those, so they stay 4 px gaps (0.45's notes).
- Of the ROM's 1,865 texts only two use the table (0x624 and 0x626, 8 and 7 characters, most likely the options
  menu's language names), and the panel shows neither.
- Its own strings past ASCII are the same arrows, and no text from the save or the outside reaches it (THE END's
  signature is a drawing).

So the fix is for text the panel doesn't draw yet. The Guide (`guideapp`, built from the same `por.js` and `art.js`)
can show it: its NOTHING MATCHES line repeats what was typed in SEARCH in the game's font. An accented letter typed
there draws right from the Guide's next build. Guide 0.3 and Link 0.1 have the old keying.

**Checked on the PC:**
- **The check:** `tests/textenc/textenc.py` (new; Ecclesia's, ported), on USA and Europe.
  - Every text is the same as a decode made from the ROM with DSVEdit's table, 1,865 of 1,865, and the page's table
    equals DSVEdit's.
  - The font is in the text's order: the 26 small accented letters hold their base letter's glyph (17 fully, all at
    least 0.67).
  - The page's glyph for each of the 191 characters is the record at its place.
  - 0.45's page fails it: 97 characters with another's glyph, 52 left out.
- **The pictures:** every tab and the boss page (hint hidden and shown, the trio) at the five sizes, on the three USA
  dumps and the three Europe ones, TAB SIZE NORMAL. 0.46's panel and 0.45's each drew 210 pictures, and all 210 are
  the same to the pixel; the comparison does see a difference between two saves (35 of 35). The text check found 0
  faults in all 30 runs, on both.
- **The other panel tests:** `tabtap.sh` (2,884 checks), `boss.sh`, `killtest.py`, `tests/talk/textcheck.sh` (0
  faults) and `guidetest.py` (ALL OK) pass. `endtest.py` passes, the good ending (81) and the bad (11). It ran from a
  copy under `~/por-work/textenc/mirror`, so its pictures went there and not into `..\Renders`. `cardsmall.py` wasn't
  run, since it always writes into `..\Renders`; the card draws only ASCII, whose glyphs are the same in both keyings.
- **The APKs:** against 0.45 (release and DEV) only the manifest, `app.js`, `por.js` and `classes.dex` differ. The
  library is 0.45's (and 0.43's) byte for byte, the certificate is the same, and the release has no DEV code. The dex
  differs in 26 bytes (the version). The APK's `por.js`, `app.js`, `art.js` and `index.html` equal the tree's.
- **The encoding:** the porting log's pattern finds nothing in `app`, and every file keeps 0.45's count of non-ASCII
  bytes. The two new test files are ASCII.

App only. **Not on a device, not published.**

### 0.45 (2026-12-16)
**0.44's mangled text put right** (found while forking 0.44 into Dawn of Sorrow Dual). During 0.44's work
`MainActivity.java` and `app.js` were each rewritten whole by something that read their UTF-8 as Windows-1252 (most
likely Windows PowerShell 5.1), so every non-ASCII character in them came out as two or three:
- SAVE FILE's messages after an import ("... CHOOSE START GAME TO PLAY IT · THE ONE IT REPLACED IS KEPT") and after
  PUT BACK ("THE SAVE CHANGED <date> ... IS BACK · THE ONE IT REPLACED IS KEPT") showed `Â·` for `·`.
- Three `QUEST_HINTS` (the two button inputs as Jonathan, the 13th Street church's cross) had `â†’`, `â†“`, `â†‘`, and
  `â†` plus an invisible U+0090, for their arrows. On the panel that drew three gaps an arrow and a stray glyph for
  each `←`.

Both files are back to 0.43's text on those five lines, byte for byte, and nothing else changed. App only; the library
is 0.43's. Known, and older than 0.44: the game's 8 px font has no arrows (192 glyphs, 0x20-0xDF; `ART.text` skips any
other character with a 4 px gap), so those hints' arrows are gaps on the panel, as in 0.43.

**Checked on the PC:**
- **The fix:** each of the five lines equals its line in 0.43's source zip, byte for byte. The two files differ from
  0.44's only there.
- **The search:** every text file in the project folder was searched with a pattern wider than `Â` and `Ã`, and nothing
  is left. The game's character tables in `por.js` and `research\por-rom-format.md` hold those letters on purpose.
- **The APKs:** against 0.44 only the manifest, `app.js` and `classes.dex` differ. The library is 0.44's (and 0.43's)
  byte for byte, the release has no DEV code, and the certificate is the same. The dex holds `·` twice and no `Â·`;
  0.44's held `Â·` twice. `app.js` has the three hints' arrows and no mojibake.
- **The font:** checked in the page (`linktest.py --eval`, `POR.font8()`): no arrow has a glyph. 0.44's form of the first
  hint drew 219 px against 185.
- **The tests:** `savefile.sh` (102 checks and five saves), `keymap.sh` with `menutest.py`, `region.sh`, `tabhit.sh`
  (275,134 checks), and `guidetest.py` (37 hints, all OK). The QUESTS text check ran through every quest at the five
  sizes and three dumps, with 0 faults. Also `boss.sh`, `endtest.py` good (81) and bad (11), and `cardsmall.py` (41;
  the three picture checks need the credits frames).

`cardsmall.py` always writes its page pictures to `..\Renders\endcard-small-0.44`, so 11 of them now carry Dec 16's
date (the README there says which). Published on GitHub as v0.45 (the user: "Yes, publish it"). **Not on a device.**

### 0.44 (2026-12-15)
**THE END card shrinks after it's signed, on one screen** (the user: "\"Single screen: the end card shrinks after
it's signed\" Add this standard feature and push to github"; the Dual Playbook's standard, from Wario Land 2 Dual
0.21-0.22). App only; the library is 0.43's.
- `MainActivity`: `compactSize(w, h)` (4:3, `ch = min(round(h * 0.3), round(w / 3 * 3 / 4))`), `panelCompact`,
  `setPanelCompact` (only in WIDE SINGLE SCREEN with the panel open), `Pane.rectOf` puts the Link view in the box at
  the right edge, centred top to bottom, the tab on its left edge as ever. Shutting the panel with the box up shuts it
  at once (no slide) and tells the page (`dropCompact` -> `onPanelShut`); so do the pause menu and a mode change.
  `LinkBridge.panelOn()` (the panel a drawer over the game and open) and `panelCompact(on)`.
- `app.js` "THE END": after a good SAVE, if `Native.panelOn()`, `setCompact(true)`; `drawEndSmall` (the time up to 4x,
  the date up to 2x, the signature below, a gold border; one hit over all of it, `small`, which asks for the drawer
  again). `closeEnd(shut, fromApp)`: the app's shut closes the card and holds it (`end.shut`) to the ending's end.
  `__test.end().compact`, `__test.layout().small` / `.time`.
- Known: the box's WebView keeps the page's scale (`minScale`), so the box is 144 x 108 page pixels on the Duo, 128 x
  96 on the Konkr; the time 96 and 48 display pixels tall.

**Tested on the PC:** `tests/endcard/cardsmall.py` (new, 44 checks): the Duo's top display, the Konkr and a 1440p
handheld, the real ending's dumps; SAVE asks for the box, the box has one tap target and the time, date and signature,
the credits keep it, a tap brings the whole card back; the credits ending, the app's shut, a second display (no box),
THE END tab's card. The box covers 6.8% of the game's picture on the Duo and 1440p (the drawer 40%), 8.0% on the
Konkr (the drawer 53%). `endtest.py` (good 81 checks, bad), `tabcheck.sh` 0 faults. Against 0.43 only the manifest,
`app.js` and `classes.dex` differ (the library the same); the release has no DEV code. Pictures (game art)
`..\Renders\endcard-small-0.44`. **Not on a device.**

### 0.43 (2026-12-10)
**Enemies and room objects drawn whole in WIDE's sides at a room's end** (the user on 0.42 on the Duo: "on 0.42 in
the meat room the meat hanging still pops in"; then "Build newest apk" and "and install on adb"). Core only; the app
is 0.42's but for the version.
- The butcher's room's carcasses (City of Haze 1:0:3) are room objects drawn by the game's generic draw (0x021DB0A4,
  the one most enemies and objects use), which skips an object anchored more than 64 px past the DS screen. At a
  room's end WIDE's far side reaches 86 px, so they popped in. `cheats/engine.c` widens that bound by WIDE's reach,
  in 23 of the 25 routines that share it, drawing only, USA and Europe (`docs/widescreen.md` "Dec 10 (after 0.42 ...)"):
  - `por_gdraw_frame`: the 20 that draw with 0x0200E464, three words each, in place;
  - `por_gdraw_ov0_frame`: the four in overlay 0 whose draw keeps a depth count per layer (the carcasses' among
    them) go through a helper written over two of them. For an object only WIDE draws it puts the count and the
    blink step back after the draw, so the game's own objects keep their depth. A first version widened these in
    place, and the room scan caught it changing the DS screen in 12 rooms; it was never built.
  - 0x0207E6BC (arm9) keeps the game's bound.
- Known: a large enemy anchored in the side (a dragon's wing tip) can now reach a few columns into the DS screen at a
  room's end, where the game left that piece out (3 of 3,709 scan shots at each width). Drawing only; the object
  drawn whole across the seam.

**Tested on the PC:** the butcher's room walked end to end and room 1:0:20, USA and Europe, against 0.42 (game
screens identical, RAM only drawing state), width changes, wide off against on, `offcheck.sh` at 43 and 16, the room
scan at 16:9 and 3:2 (408 and 13 of 3,709 wide pictures changed, objects drawn whole in the sides; room ends the
same; `docs/roomscan.md` "The generic draws' bound"). Against 0.42 only the manifest, `app.js` (its version),
`classes.dex` and the library differ; the release library has no DEV code or desktop switches; the DEV APK has the
DEV library.

### 0.42 (2026-12-10)
**Doors and pickups drawn in WIDE's sides, and the boss hints checked against the real fights.** Published on GitHub
as v0.42 (the user: "Yes build, then push to github").
- **Doors and pickups** (a side session's port of Order of Ecclesia Dual 0.11's door fix, then the user's "Also check
  items that are drops. Some seem to not redner if off the original 4:3 size. Most egergious so far is the meat room
  in the first painting"): the game skips drawing two door objects (0x82 at a room's edge, -16..0x110; 0x22 the boss
  door, -8..0x108) and every pickup (lying in a room or dropped, more than 16 px past its screen) once they're off the
  DS screen, so in WIDE's sides they were missing (City of Haze's butcher's room 1:0:3 the worst). `cheats/engine.c`
  `por_door_frame` and `por_pickup_frame` widen those bounds by WIDE's reach each frame, drawing only, USA and Europe
  (`docs/widescreen.md` "Dec 10"). Left as they are: candles (their bound also gates their hitbox) and the enemies'
  draw bound (-64..0x140).
- **Boss hints** (the user's "Yes check them", told 0.38's were written from memory): every fight but Whip's Memory
  filmed in the driver (`tests/boss/watch.py`) and each hint checked claim by claim; eight had something wrong and
  many claims never showed. `BOSS_TIPS` now says only what the fights showed (`tests/boss/README.md` "The tips").
  The sisters' hint has the user's own line, "A taunt can help get them close enough for Sanctuary".

**Tested on the PC:** doors and pickups walked by in USA and Europe, a Zombie's drops on both sides, a pickup in the
side picked up alike, width changes, `offcheck.sh` at 43 and 16, the room scan at 16:9 and 3:2 (game screens
identical; `docs/roomscan.md` "Dec 10"). `tests/boss/boss.sh` and the boss page's text check (5 sizes, 3 TAB SIZEs, 0
faults). Release library: no DEV code, desktop switches or build paths; the DEV APK has the DEV library. Not on a
device.

### 0.41 (2026-12-10)
**WIDE no longer loses pieces of 3D enemies** (Phantom Hourglass Dual 0.2's core fix, ported at another session's
brief; the user's "Water clips through" there, on the Duo). WIDE draws its sides, and at a room's end the middle too,
from copies of the game's polygon list that keep only the polygons reaching that band (`raster/workers.c`
`wide3d_copy_list`). It read each polygon's vertex count as the whole packed word, but the count is the word's low
nibble: the geometry sets bit 6 on every other triangle of a strip (0x43 = 3 vertices), so read whole such a triangle
near the end of the frame's list looked like it ran past the vertex bank and was left out. It now reads the low nibble,
as the rasterizer does (`span.c`, `bands.c`).
- **What it fixes here:** City of Haze's jellyfish tentacles had gaps or missing pieces, and Nest of Evil's flying
  swords lost most of their broad blades (the giant sword its grip). At a room's end the middle is drawn the same way,
  so there a missing tentacle showed in the middle of the picture, not only at the side.
- The game's own screen is unchanged (the copies feed only WIDE's extra passes). Core only: the app is 0.40's, the
  version aside.

**Tested on the PC:** the room scan at 16:9 with the old driver and the fixed one (`tests/roomscan/scancmp.py`): every
game screen identical; 17 of 3,709 wide pictures changed, all in City of Haze (1:0:10, 1:0:20, 1:0:22) and the Nest of
Evil (9:0:24, 9:0:33), each the missing triangles drawn (looked at: `..\Renders\wide-0.41`); the checker's flags the
same in every shot, no `middle` fault. At a room's end against the game's screen (`endcmp.py`): 6 shots closer, 3
further, all three in 9:0:33, where the giant sword already sat a shift off its place in both builds (an older fault:
the fix draws more of it there). At 3:2 the same: 12 shots changed in the same rooms, flags the same. Release library:
no DEV code, desktop switches or build paths; the DEV APK has the DEV library (`apkcmp.py`). Not on a device.

### 0.40 (2026-12-10)
**One-screen devices** (Order of Ecclesia Dual 0.9's two changes, from the user on a Konkr Pocket Advance, one
960 x 640 screen: "Yes, make it default"; "text is too cramped on the konkr screen in the link panel. Can't really
read as it cuts off").
- **The default screen mode follows the displays:** with no mode picked in SETTINGS, WIDE SINGLE SCREEN when there's
  one display, WIDE when there's a second (the Duo, as before). Through 0.39 the default was always WIDE, which on one
  display splits the screen 2:1 for the two DS screens and left the launcher on two thirds with a black third. A mode
  picked in SETTINGS still wins. `MainActivity` `screenMode`, `secondDisplay` (also `layoutScreens`'s).
- **The panel on one display is scaled to the screen's height:** `panelScale` = the height / 320, at most 3x (the page
  is made for 320 rows), for `Native.minScale` in DOMINUS and the WIDE SINGLE SCREEN drawer; the drawer is at least
  256 of the panel's columns wide (`PANEL_COLS`). The Duo: 3x and 768 px as before. A 960 x 640 screen: 2x and 512 px
  (the same 256 columns as the Duo's drawer), where the fixed 3x gave a 384-px drawer of 128 columns.
- App only: the library is 0.39's, byte for byte.

**Tested on the PC:** `tests/textcheck/textcheck.sh` at the Konkr's drawer, 512 x 640 at 2x (now one of its standing
sizes): every tab, every quest and card, the boss page through 32 fights with the hint hidden and shown, the three
USA dumps and the three Europe ones at all three TAB SIZEs, 0 faults; `tests/keymap/keymap.sh` with `menutest.py`.
**On the Konkr:** installed, the launcher filling the screen, the drawer laid out 512 px wide (read from the device's
view tree). Not yet played there; not on the Duo.

### 0.39 (2026-12-09)
**The boss page takes the Link panel over, with the hint behind a tap** (the user, on 0.38's BOSS tab: "Not a new tab,
just it pops up when in a boss room, taking over the link panel. Has the HP bars and a tap for hint").
- `app.js` "BOSS": no BOSS tab; while a fight is on, no tabs at all, a BOSS FIGHT plate in their place, the cards, and
  a TAP FOR HINT / HIDE HINT plate pinned under the list (its tap area 48 dp or more); the hint hidden for each new
  boss. After the fight the tabs come back as they were.
- SETTINGS > BOSS HELP reads HP BAR AND HINTS (was TIPS); the WIDE SINGLE SCREEN OSD reads BOSS HINT IN THE LINK PANEL.
- App only: the library is 0.38's, byte for byte.

**Tested on the PC:** `tests/boss/boss.sh` (the page: no tabs in a fight, the hint hidden, shown and hidden, kept
through hits and a scene, hidden again for True Dracula, the plate under the list and inside the page at four panel
sizes and two TAB SIZEs, every tip, the real readings), `linktest.py --tabs=boss --textcheck` through 32 fights with
the hint hidden and shown at four sizes and three TAB SIZEs, `menutest.py`, `tabtap.sh`. Not yet on a device.

### 0.38 (2026-12-09)
**Boss fights: HP bars over the game and the panel's BOSS page with a way to win** (the user: "When in a boss room,
can we have the boss HP bar pop up and a tip on how to defeat them"; "Boss fights" above).
- `BossWatch.java` (the reading, plain Java), `BossBars.java` (the bars' timing and place, plain Java), `ScreenView`
  draws them; `MainActivity` "BOSS HP (0.38)" reads every other frame and hands the panel `Native.boss()`,
  `bossOpens()` and `panelOpen()`.
- The panel (`app.js` "BOSS"): the page, its tab, `BOSS_TIPS`. No new RAM reads in the panel's poll (the Link's
  BLOCKS stay as they were); the Link and the Guide have no `Native.boss` and never show it.
- **SETTINGS changed:** TAB SIZE, HIGHLIGHT LAST KILL and HELD DROPS IN GREEN moved to a page of their own, SETTINGS >
  LINK PANEL (at 10 rows SETTINGS had to close up; 0.34's note), and BOSS HELP is new. SETTINGS has 9 rows in the WIDE
  modes, 8 in the others.
- The core change below ("After 0.37") is in this build's library.

**Tested on the PC:** `tests/boss/boss.sh` (the reader: 168 checks over 68 USA fight dumps, 3 Europe and 68 ending
dumps; the bars: 47; the page: opening and shutting, tabs, every tip reached, the real readings of 42 fights),
`textcheck.sh` with the BOSS page through 32 fights at the four panel sizes, `menutest.py` (LINK PANEL, BOSS HELP).
Not yet on a device: the bars as drawn over the game (ScreenView's paint doesn't run on the PC), the panel opening
itself on a fight, the tips against the fights.

### After 0.37 (2026-12-09, in the core; in 0.38)
**WIDE's side copies start continued strips anew** (`gpu3d/wide3d.c` `side_copy`, Order of Ecclesia Dual 0.8's fix,
ported at another session's brief). A strip the game continues from the batch before takes its first two vertices from
the vertex bank; a side's copy of that batch could have dropped them (all past its own edge), losing or smearing that
polygon (Ecclesia: a wedge of a spotlight ring at 3:2). In Portrait of Ruin **it changes no picture**: every room
scan shot at 3:2, 16:10, 5:3 and 16:9 identical to 0.36's, every frame of the scan's walk in the 88 rooms that draw
such strips identical with and without it at each width, 0.36's 222 room ends at 3:2 byte for byte
(`docs/roomscan.md` "Dec 9"). So it waits for the next build; this section becomes part of that version's entry.

### 0.37 (2026-12-09)
**SAVE FILE: import and export the game's save** (the user: "Where do i add my save game file", then "Yes, build
0.37"). Through 0.36 the save lived only in the app's private storage (`files/User/backup/rom.dsv`).
- The launcher's SAVE FILE page (above CHANGE ROM; not in the pause menu: the core reads the save as a game starts
  and writes into it while it runs). IMPORT SAVE FILE opens Android's file picker; `SaveFile.read` takes a raw `.sav`
  (also padded or repeated to 128-512 KiB, as some emulators and flash carts write it), DeSmuME's `.dsv` and Action
  Replay's `.duc`, and refuses anything else: empty, NO$GBA, too small, bigger with something else after it, blank,
  not starting as every Portrait of Ruin save does, or with no games in it. It goes in as the core's own `.dsv`
  (footer byte for byte), written beside and renamed over.
- Nothing is lost: the save it replaces moves to `User/backup/replaced/rom-<time>.dsv`. PUT BACK THE SAVE CHANGED
  <date> (asks first) swaps the last one back in, keeping the one in use, so pressing it again swaps back.
- EXPORT SAVE FILE writes the save in use as a raw 64 KiB `.sav`, offered under the ROM's No-Intro name.
- The page says when the save in use changed and which of SELECT DATA's six slots hold a game (bytes 8-13 of the
  save, `SaveFile.games`); the import's and PUT BACK's messages say the same.
- Save states hold the battery save (Ds.config bit 25): a state made before the save changed would bring the old one
  back into the game, and the game's next save would write it out. CONTINUE and a LOAD of such a state ask first
  (pref `saveChangedAt` against the state file's time); START GAME plays the new save.
- App only (`SaveFile.java`, `MainActivity`, the menu). The library is 0.35's.

**Tested on the PC:** `tests/savefile/savefile.sh` (102 checks; the five slot sets match SELECT DATA),
`tests/savefile/boot.sh` (the 1000% save as raw, `.duc` and padded: the same file as the core's, SELECT DATA and
file 1 loaded identically, a statue save written into the imported file and loading back with its new time, EXPORT
of it; the `.sav` beside the user's ROM on the Duo: no games in it, refused), `menutest.py` (the page, the questions,
the layout at five sizes). Not yet on a device: the file picker, writing to the picked place, the messages there.

### 0.36 (2026-12-09)
**WIDE fits the screen's shape** (the user: "Can we adapt the Wide screen rendering to suppor 3:2 as well, without
issues? Kinda of like how Secret of Mana will auto select widescreen rednering aspect based on used screen when
toggled").
- WIDE and WIDE SINGLE SCREEN widen the game to the shape of the view it's drawn in: the widest of 16:9, 5:3, 16:10,
  3:2 and 4:3 that fits (`MainActivity.wideFit`, `WIDE_FITS`). 0.6-0.35 always drew 16:9.
- The Duo's top display: 16:9 as before. WIDE with R2's swap (the game on the 4:3 lower display): 4:3, filling it,
  where 0.35 drew 16:9 with bars. A 960 x 640 screen (the Konkr): WIDE SINGLE SCREEN 3:2 (288 x 192, filling it);
  WIDE 4:3 (the game's pane there is square).
- It follows the view as it changes (R2, a mode, the window) and SETTINGS says which: "SCREENS: WIDE 16:9".
- App only: the core took any width all along. The library is 0.35's.

**Tested on the PC:** every room at 3:2, 16:10, 5:3 and 16:9 (`tests/roomscan`, `SCAN_WIDE`, 3,709 shots each):
the middle the game's own screen, the stop exact at every room end, the HUD in place; where the view hasn't
stopped each narrower picture is the 16:9 picture's middle, but for the 3D side pass's rounding at the clipped
edge. The room ends of 69 rooms at 3:2 column by column against the game's screens: nothing black where the game
isn't. Room edges on and off, the pause pages, the Change Cube, City of Haze's sky and Dark Academy's end at 3:2
as at 16:9. `menutest.py` (the SCREENS label). `docs/roomscan.md` "0.36". Not yet on a device.

### 0.35 (2026-12-06)
**HELD DROPS IN GREEN marks skill drops you have** (the user: "Fix the gap", found filming the 0.34 GIFs: City of
Haze's Skeleton listed Summon Skeleton in white on a file that has the spell).
- 20 enemies drop a skill: Jonathan's sub-weapons (the Axe Armor's Axe, Skelerang's Boomerang, the Armor Knight's
  Javelin, ...) and Charlotte's spells (the Skeleton's Summon Skeleton, Malachi's Nightmare, Vapula's Hex, ...). Their
  global ids are 0x150 + the skill's index, past every item kind, so 0.34's bag and gear check never found them: all
  were white. `app.js` `holds` now takes a skill drop as held when the owned-skills counts (0x02111A6C, every skill of
  both characters) have it.
- MASTERY is unchanged: it lists only Jonathan's sub-weapons because only they can be mastered. The ROM's SP to master
  is set for his 23 masterable sub-weapons (24,000 in all) and 0 for all 42 of Charlotte's spells; spells never gain
  SP in the game (research/por-research-notes.md 1.5).
- The library is 0.34's (no native change).

**Tested on the PC:** `tests/lastkill/killtest.py`, with a new section: a sub-weapon drop (the Axe) and a spell drop
(Summon Skeleton) green when owned, white once the skill is taken away, every other mark unchanged; Forest of Doom's
four skill drops (Boomerang, Summon Frog, Stone Circle, Nightmare) now green, so all 21 of its drops are on the 1000%
file. Everything else as in 0.34. Installed on the Duo (Dec 6), not yet tried there. Published on GitHub as v0.35.

### 0.34 (2026-12-06)
**DROPS follows your kills and shows what you hold** (the user: "an option toggles on that will auto highlight the
last enemy killed in DROPS tab. The player can still selection others and scroll but this would make grinding easier
as you can see the drop rates", then "highlight if the player has that drop in their inventory, like change the text
color to green or something. Also be a toggable option").
- **HIGHLIGHT LAST KILL** (SETTINGS, ON at first): each poll compares the bestiary's kill counts with the last one's.
  One to three enemies up by eight or less in all is a kill; anything else (a state load, a rewind, a new file) is
  passed over, and so are bosses. The enemy's card is picked and scrolled into view once, its description headed
  LAST KILL. Picking and scrolling work as before until the next kill. An enemy not in the place's list gets its card
  at the end until the place changes. Off, nothing moves.
- **HELD DROPS IN GREEN** (SETTINGS, ON at first): a drop's name is green when the bag has one or either character
  wears it (P2's equipment, 0x021121E8, is read for this: the Link's `ra.js` asks for it too).
- `app.js` `killWatch`, `holds`; prefs `followKills`, `markHeld` (`Native.followKills()` / `markHeld()`). Without
  them (the Link, the Guide) both are off.
- SETTINGS now has 10 rows in WIDE with RA (9 in ORIGINAL), which ran over the footer at every window size
  (`menutest.py`'s layout check). A list of more than 8 rows closes up a little (`.list.dense`: rows 0.75vh
  padding, 2.9vh text, 0.7vh apart); shorter pages are as before.

**Tested on the PC:** `tests/lastkill/killtest.py` on real RAM from the driver (Forest of Doom, kills of enemies 71,
68 and 67): the kill picked and in view, a user's pick and scroll kept, rewinds, a far-off state, the menu and other
tabs passed over, four kinds, nine kills and a boss ignored, the added card and its going, follow off; green on 17 of
21 drops exactly where the test's own reading of the bag and both players' gear says, an item taken out of the bag and
one worn by P2, marks off. `menutest.py` (the two rows, OFF / ON, the prefs, the layout at five sizes),
`textcheck.sh` and `tabtap.sh` as before. Installed on the Duo (Dec 6), not yet tried there.

### 0.33 (2026-12-06)
**Save state pictures in the right colours** (the user on 0.32: "Savestates images still show the inverted
coloring"). The picture saved with each state is packed by the core when it saves (`frontend/video_out.c` `a565`),
apart from the screen output 0.32 fixed, and it took red from the byte where the screen keeps blue: in 0.31 a
state's picture had its 2D swapped like the screen, in 0.32 all of it. Now red comes from the low byte.
- States saved before 0.33 keep the picture they were saved with until the slot is saved over.
- `POR_OLD_COLOURS=1` (desktop) packs the old way too. The driver's new `stshot N prefix` writes slot N's picture.

**Tested on the PC:** `tests/colour/check33.sh`: the forest (3D and 2D) and the name entry (2D), both screens, the
picture equal to the screen at 5-6-5 bits (0 of 49,152 differ, before and after the save); 0.32's packer would have
stored them with red and blue swapped. A state saved by 0.33 loads back into play. `check32.sh` as for 0.32 (the
screens unchanged). The release library has no `POR_OLD_COLOURS`, DEV code or build paths. Installed on the Duo
(Dec 6), not yet looked at there.

### 0.32 (2026-12-05)
**Every 2D colour fixed** (the user on 0.31: "The ui colors are still swapped. e.g. health bar is blue instead of
read. the gilded picture on second screen when startng a new game menu should be golden not blue, and cbes are blue
not red"). The HP bar was blue and is red; the name entry's frame was blue and is gold, its marble red-brown;
the Change Cube was orange-red and is blue; the map screen's parchment is the game's blue-grey; menus and pickups
alike.
- The core's composed screens are red in the low byte, 2D and 3D alike, but `nds_screens_rgba` (upstream's
  `from_bgra`, `core/nds_api_video.c`) and our wide rows (`gpu2d/line.c` `wide_rgba`) swapped red and blue on the way
  out. 0.13 found the 3D swapped and swapped it back in `gpu2d/compose.c`, which left every 2D colour wrong. 0.32
  drops both: the pixels leave the core as they are and the 3D is composed as it is. The 3D on screen is byte for
  byte as in 0.13-0.31.
- `POR_OLD_COLOURS=1` (desktop only) draws the old way for comparisons; `POR_3D_RGB_AS_IS` is gone.

**Tested on the PC:** `tests/colour/check32.sh`: the HP bar's pixels against its OBJ palette, 191 of 1024 explained
as they are (0.31: 66; swapped 191), the name entry 27,565 of 49,152 (0.31: 9,547); Jonathan 414 of 799 and the
forest 1,271 of 2,550 against their ROM palettes as before; the wide middle equal to the game's screen.
`tests/edges/offcheck.sh`: 88 of 88 game screens identical with room edges on and off, 12 of 12 wide frames at shift
0. The Change Cube in place 21 of 21. The release library has no `POR_OLD_COLOURS`, DEV code or build paths. Installed
on the Duo (Dec 5), not yet looked at there. A photo of the same room from another emulator agrees with the PC: the HP
bar red in a gold frame, the Change Cube blue, the map screen blue.

### 0.31 (2026-12-04)
The two places Secret of Mana Dual 0.34 did better (Dual Playbook 13 "Not everywhere yet"; the user: "Yes fix"):
- **A state's progress kept until the set loads.** CONTINUE right after the app starts loads its state at once on the
  core thread, while the set is still being fetched (`Ra.ensure` hands the load to the pool; the state comes before
  the answer). Through 0.30 the state hook saw no set and did nothing, so the measured counts (TEST 600 FRAMES here;
  the real set's counted ones) started again from 0; the same with no connection.
  - `native/ra.c`: a state loaded with no set loaded reads its `.ra` into `pend` ("kept until the set loads (N
    bytes)"); `load_cb` puts it in with `rc_client_deserialize_progress_sized` once the set has loaded ("progress from
    before the set: N bytes, put in"). A state saved meanwhile gets those bytes beside it (nothing has counted without
    a set), so the progress isn't lost by a save either; with nothing waiting it's removed as before. A state loaded
    with the set there clears it, so does a state with no `.ra`, START GAME's reset and the game's end (`por_ra_live(0)`).
    A failed fetch keeps it, and so does the unload: the app unloads to ask again for the same game (`resumed()`).
  - `write_whole` / `read_whole` (the `.tmp` and rename, as before) shared by both branches.
- **"% OF PLAYERS HAVE IT" only on unlocked rows**, as Secret of Mana Dual shows it (`index.html` `achStatus`: `a.time
  > 0`). A locked row reads LOCKED, its progress or MISSABLE and nothing about other players.

**Tested on the PC:** `tests/ra/jvm/jvm.sh` 96 of 96 (5b: progress 481/600 saved, kept through a dropped fetch and
`resumed()`'s unload, 482/600 after the set loaded; a state saved meanwhile byte for byte the same; one with no
progress clears it) and the saved JSON (4 lists); `tests/ra/ra.sh` A-F with the driver rebuilt (F: 202 at the save,
204 once the set loaded again, 304 100 frames on; B still "no progress file" for a state saved before any set);
`menutest.py` (row 7 reads LOCKED, row 0 still "12% OF PLAYERS HAVE IT"). The APK: no DEV code, no build paths, no
ROM pieces. **On the Duo** (Dec 4 17:43, over 0.30, saves and login kept): it starts with no crash; not yet tried
there.

### 0.30 (2026-12-04)
- **RA's warning entry hidden** (the user: "Yes, hide it"). For a client it doesn't know, RA's server adds an entry
  of its own to the set: "Warning: Unknown Emulator" (or "Warning: Outdated Emulator (please update)"), 0 points,
  "Hardcore unlocks cannot be earned using this emulator.", which unlocks itself 300 frames in. On the Duo it made the
  set read 89 instead of 88 and stood on the list with a "?" badge. It isn't one of the game's achievements, so:
  - `native/ra.c`: `client_warning()` knows it by RAWeb's `Achievement::CLIENT_WARNING_ID` (101000001), or by 0
    points and a title starting "Warning: "; `game_counts()` takes it out of rc_client's summary (the total, the
    softcore unlock and its points, unsupported) for the list's heading, `por_ra_game` and the load's "u/t"; the list
    skips it, and its events (the unlock) aren't queued, so no card. rc_client still keeps it and sends its unlock,
    as the server expects; its badge isn't fetched (`Ra` fetches from the list).
  - Tests: the mock set has the warning entry (101000001, `1=1.300.`, badge 00000) and a made-up second known only by
    its title (101000002); every count in both tests still reads "of 3".

**Tested on the PC:** `tests/ra/jvm/jvm.sh` 88 of 88 (the 84, plus: the warning entries not on the list or the page,
their badge not fetched, their unlocks sent, no card, still 3 and 15 points) and the saved JSON (3 rows, none a
warning); `tests/ra/ra.sh` with the driver rebuilt (both unlock themselves, no event for either, 0/3 and 3/3 as
before); `menutest.py`. The APK: no DEV code, no build paths, no ROM pieces. **On the Duo** (Dec 4 16:06, over 0.29,
saves kept): it starts and reads v0.30; the counts not yet seen there.

### 0.29 (2026-12-04)
- **ACHIEVEMENTS** (the user: "We need a way to check the whole list of achivements on device as well"): a page in the
  launcher and pause menu (after SAVE STATES) and SETTINGS > RETROACHIEVEMENTS, only while a set is loaded. The set's
  every achievement in rc_client's groups for a player (active challenges, recently unlocked, almost there, unlocked
  but not sent yet, locked, unofficial, unsupported, unlocked), each with its points, description and a line: the
  date unlocked, or PROGRESS n/m with a bar, or LOCKED; MISSABLE / PROGRESSION / WIN CONDITION; the share of players
  who have it. Up / down by row (BACK after the last, wrapping), left / right by group, finger scroll and tap, B back
  where it was opened; an unlock while it's open reads the list again.
  - `native/ra.c` `por_ra_list` (`rc_client_create_achievement_list`, CORE, grouped by progress; records split by
    `\x1e`, fields by `\x1f`), `Native.raList`, `Ra.achievements()` / `achievementsJson()` (plain Java, no org.json,
    so the PC test checks the very string the page gets), `Host.raList`. The mock set has a type and a rarity.
- **RA's pictures** (the user: "Can we use the images RA provides on first load with enabled?"): when a set loads with
  RetroAchievements on, each achievement's badge and the game's icon are fetched from `media.retroachievements.org`
  (`/Badge/<name>.png`, `/Images/<name>.png`) on two `ra-img` threads and kept in `files/ra-badges` (`b_<name>.png`,
  `g_<name>.png`). The URL is built from RA's name for it, never taken from the server's answer, and only plain names
  ([A-Za-z0-9_-]) are used; only a PNG under 1 MB is kept (written to `.tmp`, then renamed). Missing ones are asked
  for again at each load, and when the page opens a minute after a failure. The page shows the kept files as
  `file://` URLs (each row's badge, grey while locked; the icon in the heading; a plain square until fetched); the
  unlock card shows the badge at its left, the set's card the game's icon (from its second load). Pad moves on the
  page now only move the mark (no rebuild, so the pictures don't reload).
  - `ra.c`: the event's 7th field is the badge name (the game's icon name for 101, load); the list's records end with
    the badge name, its first record with the icon name. **Not `rc_api_set_image_host`:** rcheevos 12.3 with only its
    image host set reads its unset web host (`strstr(NULL, ...)`) building each badge URL as a set loads.
  - `Ra.Ui.card` takes a picture path; `ScreenView.showCard` decodes it once per card (32 DS px at the left).
  - Nothing of the game's is in the APK: the pictures are RA's, fetched on the player's device. The tests use made-up
    PNGs.

**Tested on the PC:** `tests/ra/jvm/jvm.sh` 84 of 84 (pictures fetched once by plain names from the image host, the
server's own BadgeURL elsewhere ignored, a bad name not fetched, the User-Agent, the cards' pictures, a missing badge
asked for at the next load, an answer that isn't a PNG not kept, the minute's wait, no token in picture requests) and
the saved JSON parsed; `tests/ra/ra.sh` with the driver rebuilt; `menutest.py` (88 made-up rows: groups, rows, status
lines, text as text, pad moves, wrapping, finger scroll and tap, a refresh, back where it came from, no list, layout at
five sizes; 86 pictures loaded, none on a row with no picture or with one from elsewhere, locked ones grey, the rows
kept through pad moves). The APK: no DEV code, no build paths, no ROM pieces, no pictures bundled. **On the Duo**
(Dec 4, the Europe ROM, the real set): the badges and the icon came and show on the list and the cards. It showed
RA's own warning entry too ("2 OF 89"), hidden in 0.30.

### 0.28 (2026-12-04)
- **RetroAchievements, softcore only** (the user: "look at softcore support now", then "Yes, build 0.28").
  SETTINGS > RETROACHIEVEMENTS (off by default): ON / OFF, LOG IN (the app's own box: the name and password typed on
  the device, the password sent once to rc_client and wiped, only the token kept in prefs), LOG OUT, and lines saying
  who's in, the set's n of total, the USA ROM's lack of a set, what's sent. Portrait of Ruin's set (game 9407) is
  linked to the Europe ROM's hash only.
  - **Native:** rcheevos 12.3.0 in `native/rcheevos` (MIT, a release build: no asserts); `native/ra.c` owns the
    `rc_client` (hardcore, encore, unofficial, spectator off); two hooks in the core patch run `rc_client_do_frame`
    at each frame boundary on the core thread and keep each state's progress in `rom_N.dss.ra` beside it;
    `porjni.c` sets `por_ra_live` round each game (off before a quit tears the RAM down); `native/rajni.c` the JNI
    (`Native.ra*`; text as UTF-8 bytes, no calls into Java).
  - **App:** `Ra.java` (plain Java over `Core` / `Store` / `Ui`): a thread takes rc_client's requests and up to three
    go at once over HTTPS (`HttpURLConnection`, 15 s timeouts, User-Agent `PoRDual/0.28 (Android <release>)
    rcheevos/12.3`; nothing back = -2, which rc_client retries for unlocks); the token's login at the app's start;
    the set asked for at each game (by ROM: not again for the same one; a failed fetch again after the menu; START
    GAME resets the progress); `rc_client_idle` once a second while no frames run; events as cards. `ScreenView`
    cards at the foot of the game picture (a heading, the title in gold, up to three lines, 4.5 s each, queued):
    unlocks with points, the set loaded (n of total), no set for this ROM (USA: use the Europe ROM), offline, back
    online, a server error, not logged in. The INTERNET permission (the app's first). `CREDITS.md`, the rcheevos
    licence in the APK's licences, `RELEASE.md`'s RetroAchievements section.

**Tested on the PC:** `tests/ra/ra.sh` (the native side in the driver, 5 runs) and the new `tests/ra/jvm/jvm.sh` (51
checks, with `-Xcheck:jni` quiet): it found that `HttpURLConnection` in fixed-length streaming mode throws on a 401
(RA's answer to an expired token) instead of giving the status, which would have kept a dead token; fixed.
`menutest.py` with the new page (rows, calls, lines, layout at five sizes). The APK: the INTERNET permission, the 13
`Native.ra*` symbols, no DEV code, no build paths in the library, no ROM pieces. **Not tried on a device, and never
against RetroAchievements.org itself** (that needs your login): the login box, HTTPS to the real server, the cards'
look and the cost of a frame are for the Duo.

### 0.27 (2026-12-04)
- **The Europe ROM works** (the user: "I put the Europe rom backup in. See if support can be added", then "Yes, build
  0.27"). *Castlevania: Portrait of Ruin* (Europe, `ACBP`, SHA-1 `26fe05fa...`) is accepted beside the USA one. Its
  English is the USA game's (4 of 1,865 texts differ), but its code, tables and RAM sit elsewhere, so each part finds
  which release is in and uses its own addresses (`../research/europe-support.md`).
  - **Core** (`native/seedless-dual.patch`): `cheats/engine.c` reads the game code from the header's copy in RAM
    (`0x023FFE0C`): Europe's wide patch words are 8 bytes on, DEV GOD MODE / PHASE 0x7774 on (its overlay 5), and the
    RAM the wide code reads (game state, room layers, room pointer) 0x3520 on (`por_ram_shift`, `POR_RAM()` in
    `gpu2d/wide.h`, used by `wide3d.c` and `line.c`).
  - **Panel** (`por.js`): a table per release (`REGIONS`): the overlays (Europe's English text table in 6, strings in
    11 and 12; USA's 0 is its 5, 7 its 25, 8 its 26, room overlays 18 on), every arm9 table, the palettes; portraits
    found through their asset number (`/sc/` in USA, `/sc2/` in Europe); `POR.ramAddr` moves `app.js`'s RAM reads
    (`hex()`); the map's tile counts through `POR.arm9`; `art.js`'s palettes from the table. Loading a ROM clears
    everything read from the last one.
  - **App:** `Ds.GAME_CODES` / `ROM_SHA1S` / `REGION_NAMES`; CHANGE ROM takes either (an unknown file: NOT PORTRAIT OF
    RUIN (USA OR EUROPE)); the launcher shows ROM: USA or ROM: EUROPE. **Each release keeps its own save states**
    (`Ds.swapStates`): a state is one release's memory, so switching moves the other's slots (1-4, quick, CONTINUE)
    to `User/savestates-<code>` and brings this one's back. **The battery save is shared**: Europe loads the USA
    file (the user's 1000% file loads and plays).
  - The Link and the Guide still take the USA ROM only (their own checks); Europe there is for later.

**Tested on the PC:** Europe in the desktop driver: WIDE's game screens unchanged by the patch (88 of 88 frames with
and without it, both releases); room ends in Europe's forest give a shift of -43 and +43 like USA's, the wide sides
filled with room; DEV GOD and PHASE patch Europe's words and put them back. The panel on Europe against USA from the
same save: the tables equal (444 items, 155 enemies, 37 quests, 807 rooms, 150 enemies placed), every tab, a card and
a place change pixel-identical; `textcheck.sh` with Europe's three dumps at every size and TAB SIZE, no faults. USA
unchanged: the panel pixel-identical to 0.26's on two saves; the Link's `poll()` check, `tests/guide/guidetest.py`,
`keymap.sh` + `menutest.py` (the launcher's release line at four sizes), `tests/region/region.sh`. Not yet tried on a
device.

### 0.26 (2026-12-04)
- **The panel's tabs are easier to hit** (the user: "The navigation tabs on top (MASTERY, QUESTS, DROPS, and TALK are
  too hard to click when in a tab. For example scrolling down in DROPS tab makes hitting the others hard, and instead
  it scrolls up in drop. Increase the sizing a little and touch target. Have option like shantae where you can selet
  tab size").
  - **The bug behind "scrolling down in DROPS":** a card scrolled up past the list's top kept its whole tap box, over
    the header and the tabs. Cards came later in the list of taps than the tabs, so they won: a tap on a tab picked a
    hidden card instead. QUESTS' rows did the same over the frame's top. Now a row or card takes taps only where it
    shows (`clipHit`).
  - **Taps:** a tab acts the moment the finger goes down, as Shantae's do, so it can't turn into a scroll; its band is
    checked before anything else. Elsewhere a tap may now wobble 8 dp (Android's touch slop) and still count; it was 3
    page pixels, about 4.5 dp on the Duo, past which a tap became a small drag and did nothing.
  - **Bigger targets:** each tab takes taps in its whole column, from the panel's top edge down into the frame's top
    border, the end ones out to the sides. At NORMAL on the Duo: 134-142 x 54 dp on the lower display, 175-182 x 62 dp
    on top, 79-88 x 48 dp in DOMINUS and the drawer (it was 89 x 20 page pixels, about 134 x 30 dp, on the lower one).
  - **Bigger tabs, and SETTINGS > TAB SIZE** (Shantae's LINK BUTTONS): NORMAL 20 page pixels tall (16 before), LARGE
    26, LARGER 32, the bands 54, 63 and 72 dp on the lower display. The labels stay in the game's 8 px font, centred;
    the plate's middle row is stretched between its top and bottom 8 rows (`ART.plate`'s new height). The page below
    moves down by the difference.
  - **Code:** `app.js` (`TAB_H`, `readTabSize`, the tab bands, `clipHit`, `slop`, `find`'s two passes, the pointer
    handlers, `pointercancel`, test hooks `__test.hits / state / scroll`), `art.js` (`ART.plate`'s height),
    `menu/index.html` (TAB SIZE), `MainActivity` (`tabSize()`, `Host.info`, `Native.tabSize`).

**Tested on the PC:** `tests/tabtap/tabtap.sh`, `tests/textcheck/textcheck.sh` at each TAB SIZE, `tests/menutest.py`
(TAB SIZE cycles, the pref written, the SETTINGS page fits at five window sizes), `tests/tabhit/tabhit.sh`. Not yet
tried on a device. It has 0.25's pull tab.

### 0.25 (2026-12-04)
- **A bigger tap area for the pull tab** (the user: "Let's increase the touch target on the slide out tab so its easier
  to hit"). The tab was about 27 dp wide (4.3 mm on the Duo's lower display), under Android's 48 dp. It now takes a tap
  in an unseen margin around it: 40 dp to its left (over the map, which takes no touches; in WIDE SINGLE SCREEN over the
  game's wide side while shut), 16 dp above and below, never onto the open panel, at least 48 dp each way.
  - **On the Duo:** lower display 54 x 137 px drawn, 134 x 201 px to tap (10.6 x 16 mm); top display 61 x 154 drawn,
    153 x 228 to tap (12.1 x 18.1 mm).
  - **The look is unchanged** (0.7 made it smaller at the user's word): the tab is drawn at 0.24's size inside the
    larger view, clipped as before so the gilded edge isn't any thicker. Each display's own density (2.31 on top, 2.0
    below) sets the margin.
  - **Code:** `TabBox.java` (plain Java: where the tab is drawn and where it takes a tap); `TabView.place` lays the
    view out as the tap area and draws the tab at its offset.

**Tested on the PC:** `tests/tabhit/tabhit.sh`, 275134 checks pass. The libraries are byte-identical to 0.24's; only
the classes, the manifest and the page's version differ. Not yet tried on a device.

### 0.24 (2026-12-04)
- **Rewind** (the user: "Yes, build rewind", after "No rewind support in core?"): neither our core nor SeedlessDS had
  any, so it's built into the core (`src/core/rewind.c`, in `native/seedless-dual.patch`), on Secret of Mana Dual's
  pattern (`somrewind.inc`): the newest state kept whole, older ones XOR deltas (skip/length runs), a budget dropping the
  oldest, a step loading one back with no state taken after it. Hold **L3 & X** (Secret of Mana's combo) or the
  **REWIND** row's key (CONTROLLER BUTTONS, none at first). **SETTINGS > REWIND ON / OFF** (ON at first).
  - A state every 2 frames, 64 MB of history: a state is 5.36 MB whole, a step about 28.5 KB as deltas, so over a minute
    is kept. Going back runs at x2 (a state per frame).
  - At the frame boundary (`frontend/input.c` `input_poll_and_pause`, where slot saves and loads happen): while held the
    DS gets no buttons or touch and the sound is muted; let go, the game plays on from there.
  - States taken for rewind skip the sections' CRC (`state_write_skip_crc`), and leave out the screens and the cart's
    backup memory, so the game's own save isn't undone. Slot and quick loads and OFF clear it; a new game starts with
    none (`por_rewind_release` in `Native.run`).
  - Messages: REWIND, NO FURTHER BACK at the oldest state, REWIND IS OFF.
  - Native: `Native.rewind(on, every, mb)`, `rewindHold`, `rewindInfo` (12 numbers: states, KB, last size and time,
    hold state...); the driver's `rewind`, `rwhold`, `rwinfo`.

**Tested on the PC:**
- `tests/rewind/rewind.sh`. In the driver from the 1000% save:
  - every step back (`POR_RW_VERIFY`): the state rebuilt from the deltas is the one taken there (hash);
  - two different walks, rewound past, replay to the same memory just after and the same memory and pictures 200
    frames on (a third, stopped inside its walk, differs, so the test can tell);
  - REWIND ON with nothing held changes nothing against a plain run (memory at each point);
  - a small budget (8 MB) drops the oldest and every step past the drops is still right, holding past the oldest stays
    there, states are taken again after letting go, a slot load clears the history, OFF frees it.

  A load followed by a save differs only in the sound's ADPCM decoder fields and some 2D latches, re-made on load:
  slot loads do the same. A state take costs about 5 ms under qemu, with no change in the driver's frame rate. PASS.
- `tests/keymap/keymap.sh`: REWIND keyless at 18, its combo L3 & X, 0.23's combo pref growing REWIND on X, the pref
  round trip and the fuzz with the new rows; `menutest.py`: SETTINGS > REWIND turning off and on (the pref written), the
  24 rows (REWIND NONE, the L3 & X combo row), pad moves to and from it. PASS.
- The release library has no debug strings (`rwdiff`, `POR_RW_VERIFY`) and exports the three new JNI calls; the APKs
  hold no ROM pieces.

**Not tested:** on a device: the key handling, the sound muting and coming back, the messages, what a state costs on the
Duo and the Konkr (a JIT flush with each step back), and how far back 64 MB goes there.

### 0.23 (2026-12-04)
- **Combos, from Secret of Mana Dual** (the user: "Check Secret of mana for the hotkey button combo code. See if we
  can bring over thoses ( Fast forward toggle, etc.) Also make it so its remappable"). Hold L3, then L1 saves slot 1,
  L2 loads it, R1 turns fast forward on or off (Controls, above). Secret of Mana's fourth, L3 & X REWIND, isn't here:
  the DS core has no rewind.
  - **Fast forward is back**, as a toggle: the core's own (`Ds.config` bit 29, x2 with frames skipped), set with
    `Native.applyConfig` the moment it's toggled. It had been on R2 until 0.9.
  - **L3 alone still quick saves**, when it's let go with no combo made.
  - **FAST FORWARD** is also a row of its own in CONTROLLER BUTTONS (no button at first).
  - **Messages** over the game picture for the combos, fast forward and the quick keys (`ScreenView.showOsd`).
- **All remappable** (CONTROLLER BUTTONS' new COMBOS column), and written into the Dual Playbook as the standard
  (05 "Remapping: CONTROLLER BUTTONS" and "Combos"; the user: "Add the combo standarad and remappable controls to the
  playbook").

**Tested on the PC:**
- `tests/keymap/keymap.sh`. `KeymapTest.java`: FAST FORWARD keyless at 17; the combo defaults; a combo given a free
  key, another combo's key (swap), the COMBO KEY moved onto a combo's key (swap) or a free key; the COMBO KEY refused as
  a combo's key; BACK, key 0 and bad rows refused; the combo pref's round trip, nine unreadable ones, dropped entries,
  defaults filled in; 0.22's button pref loads as it was; a later version's function or combo dropped alone; BACK TO
  DEFAULTS resets the combos; 20000 random rebinds over every row (no combo ever without a key, the COMBO KEY never a
  combo's, BACK never bound). `menutest.py`: the 22 rows, FAST FORWARD NONE, the COMBOS column and heading, pad moves
  into and out of it, a combo row's messages, a refused key, a new COMBO KEY shown on every combo, the layout while a
  combo waits at five sizes (the Konkr's 960 x 640 too). PASS.
- `tests/fastforward/ff.sh`: from the 1000% save, a walk with fast forward on for 500 frames and off again, against
  the same walk without: memory identical at three points, the wide and both DS pictures identical after, frame
  counts the same; the fast stretch took 6.0 s against 8.4 s in the driver (frames skipped). PASS.
- The release library is unchanged from 0.22 (only the Java, the menu page and the driver changed); the APKs hold no
  ROM pieces.

**Not tested:** on a device: the key handling (Java, no Android on the PC), the real x2 pace and its sound, the
messages' look. A message is drawn on the game picture, so in WIDE SINGLE SCREEN with the map shown (R2) it isn't seen.

### 0.22 (2026-12-03)
- **THE END card in the bad ending says THE BAD ENDING** (the user's "Verify the end card appears in the bad
  ending", then "Yes, fix it").
  - **Before:** in 0.16-0.21 the card opened in the bad ending, but it was headed DRACULA DEFEATED. The card took
    any ending in area 12 for the good one, and the bad ending plays its scene in area 12 too.
  - **The ending is now told by the game's own flag:** story bit 15, which its scene sets (`RAM-MAP.md`).
  - **The heading is now THE BAD ENDING.** It was "BRAUNER DEFEATED: THE BAD ENDING", which was never shown and was
    wrong: in the bad ending the sisters are beaten, not Brauner.
  - **If the flag shows a poll after the card opened,** an open card that isn't saved turns to the bad ending. A
    saved card never changes.
- Found by playing the bad ending in the desktop driver for the first time (`tests/endcard/mkbadending.py`):
  - Stella and Loretta are beaten without being freed;
  - a scene plays in their room, then one in area 12;
  - then GAME OVER, with no credits.

**Tested on the PC:** `tests/endcard/endtest.py`.
- **`bad`, on the bad ending's 16 dumps:**
  - the card opens at the area-12 scene, says THE BAD ENDING (in the heading drawn too), and has no texts meeting;
  - it isn't up before and is gone after GAME OVER;
  - the flag a poll late turns an open card bad but not a saved one;
  - no page errors. 11 of 11 pass.
- **The good ending's 52 dumps** (states, live, four sizes): all pass, still DRACULA DEFEATED.
- `badorder.py`: the game sets the flag on the frame the area becomes 12.
- **The APKs:** only the page and the version differ from 0.21. The libraries are byte-identical, and the release
  library has no DEV code.

**Not tested:**
- on the Duo;
- with a file that really took the bad path: the run starts from a finished save with the sisters' flags put back.

### 0.21 (2026-12-03)
- **SETTINGS > CONTROLLER BUTTONS: change any button** (the user's ask: "Let's include a remap buttons option in
  the launcher"). Seventeen rows: the twelve DS buttons, then PAUSE MENU, LINK PANEL, SWAP SCREENS, QUICK SAVE and
  QUICK LOAD, each with its buttons. Pick one, press its new button. The playbook's rules (05 "Controls"): a button
  already in use swaps with the one it replaces; a keyboard key goes beside the pad's; BACK TO DEFAULTS. The
  defaults are exactly 0.20's fixed buttons. It's in the launcher's SETTINGS and the pause menu's.
  - BACK is never bound: it always opens the menu, goes back, and cancels a change.
  - Triggers sent as axes are L2 and R2 (most pads); the stick and hat stay the D-pad.
  - The menu follows the new buttons. PAUSE MENU now also leaves the pause menu (0.20's Mode did nothing there).
  - The bound button's release and repeats are swallowed, so holding it doesn't pick the row again.

**Tested on the PC:** `tests/keymap/keymap.sh`:
- `KeymapTest.java`: the defaults are 0.20's 19 keys; a used button swaps (B onto A, L2 onto QUICK SAVE); an unused
  pad button replaces; a keyboard key goes beside; BACK, bad rows and key 0 are refused; the pref round-trips and
  eight unreadable prefs give the defaults; an older pref gets new functions' defaults only where free; the page's
  list; 20000 random rebinds leave no function without a button and never bind BACK. PASS.
- `menutest.py`: CONTROLLER BUTTONS above BACK in SETTINGS (launcher and pause menu); the 17 rows in order with their
  buttons; pad moves over the two columns; a pick or a tap asks the app and the row waits; the swap shown after;
  BACK's cancel shows NOT CHANGED; a pad move and `show()` stop a wait; BACK TO DEFAULTS; back to SETTINGS on its
  row; at 1920 x 1080, 960 x 540, 1024 x 768 and 640 x 480 every row fits, none meets another, none is cut off. PASS.
- The release library has no DEV code; the APKs hold no ROM pieces; the DEV app's rows still go in.

**Not tested:** on the Duo (the key capture, triggers as axes, the menu following new buttons). The Java input code
only compiles on the PC; there's no Android on the desktop driver.

### 0.20 (2026-12-03)
- **WIDE: no black strip at Dark Academy's room ends** (the user's report from the 0.19 showcase reel's clip 12:
  "the background runs out and its black background"). At a room's end the wide picture moved the floor and end
  wall but left the grey walls and pillars, which are 3D models in perspective, so about 29 px of the side went
  black. The factor they move by was never learnt there: they come in two batches a frame, and 0.11-0.19 took one
  sample a batch and needed three. Now a sample per run, and a room starts with the factor learnt in another room
  of its sector, so a room entered through its end door is right from its first frame.
- **WIDE: far layers no longer run out at a right end** (Forest of Doom 7:1:3, 7:2:11, 7:2:16, 7:2:17: the last 10
  px black, found by the recheck). Such a layer is mirrored at the end of its tiles, as at left ends since 0.15.

**Tested on the PC:** see `docs/widescreen.md` "0.20" and `docs/roomscan.md` "0.20".
- 8:0:3's right end, the game's camera held exactly at the wide camera's stop point and then nearer the end: the
  walls and pillars match the game's own frame in all 256 columns (0.19: none), nothing black.
- Every room the scans flagged black at an end (37 rooms in Forest of Doom and Dark Academy, both ends, every
  screen row; 90 ends), column by column against the game's own screens: 0.19 had columns black where the game's
  screen isn't at 27 ends, 0.20 at none.
- The room scan again (806 rooms): shots flagged black 83 to 38 against 0.15's run, nothing else changed but one
  `truth` shot; the rest are dark places or a room entered at its very end before its sector's walls were seen.
- Regressions: the game's screens with room edges on and off 88 of 88 identical; the Entrance walk 90 of 90 wide
  frames identical to 0.19's; the Change Cube in place 21 of 21; City of Haze's houses as in 0.11; the release
  library has no DEV code; no ROM pieces in the APKs.

**On the Duo:** not installed (0.19 is there).

### 0.19 (2026-12-02)
- **The panel's tabs all have the plain plate** (the user's report from the Duo: in ORIGINAL, "two are ornate and
  two normal. switch all to normal"). `ART.plate` drops the scroll ends only where a label is too long for them, so
  at ORIGINAL's page (412 page pixels across, 99 a tab) MASTERY and QUESTS were plain and DROPS and TALK ornate,
  since 0.18 added the fourth tab. The tab row now always asks for the plain plate. The other three sizes were all
  plain already, so only ORIGINAL changes.

**Tested on the PC:**
- each tab plate's look at the four panel sizes (a wrapper on `ART.plate`): all plain, where 0.18 gave DROPS and
  TALK the ends at ORIGINAL's size;
- `tests/textcheck/textcheck.sh`: three dumps, four sizes, every tab: 0 faults in 12 runs;
- the release library has no DEV code, the DEV one has; the APKs hold no ROM pieces.

**On the Duo:** installed Dec 2 over 0.18 (saves kept); it starts with no crash. The tab row not yet seen there.

### 0.18 (2026-12-02)
- **A TALK tab on the panel** (the user's ask: "pull what the current room talk command says and list it, like a
  dialogue tab"). It shows what the pause menu's TALK would say now, line by line with who says it. Then, on the
  user's word: only that talk, no list of those heard before and no text box; when the game would pick at random,
  one of those it picks from, picked again on a room change, the panel opening or a tap on TALK; and each speaker's
  portrait on their lines, Jonathan's on the right and Charlotte's on the left.
  - The talks are the game's text 0x714-0x747, read from your ROM.
  - The pick follows the game's own code (arm9 0x02038D20, run when TALK is chosen):
    - it unlocks or locks some talks by sub-weapons and spells owned, two items and story flags;
    - then it plays the talk the room or fight has set (0x02122BE6);
    - else the first unlocked talk not yet heard;
    - else one heard before, at random.
  - Each talk has a byte at 0x02111ED4: bit 0 unlocked, bit 1 heard.
  - The portraits are the game's own, read from your ROM: the text's PORTRAIT code indexes a table at arm9
    0x020E03DC naming `/sc/f_<name>.dat` (128 x 128, a byte a pixel, row by row), with one 256-colour palette at
    0x022C5860 in overlay 7 (`docs/panel-art.md`). The faces all look left, so Charlotte's is mirrored.
  - Where the game splits a sentence over two text boxes, the tab runs it on instead of starting a new line.
- **Held items read right for equipment.** The game keeps a block of counts per kind of item: consumables
  0x02111BF8, weapons 0x02111C2C, body 0x02111C54, head 0x02111C74, legs 0x02111C88, accessories 0x02111C98 (its
  own count read, ov0 0x021E45A4). 0.14-0.17 read one run by item number, right for consumables only. So in 0.14 to
  0.17 these were wrong:
  - the shop view's list of weapons, armour and accessories;
  - QUESTS' HAVE line for equipment (the Long Sword, the three Nun's pieces, the Thick Glasses);
  - the shop warning for the Long Sword.

**Tested (PC):** `tests/talk/talk.sh`. Six cases in the desktop driver, each a RAM dump and then TALK picked in the
pause menu (its fifth row). In each the page named the talk the game then played (the one whose heard bit came on),
with the same talks unlocked:
- the 1000% save as it was: the first talk;
- with that one heard: the next;
- everything heard and one story flag cleared: the talk that needs an accessory held, which only the new item read
  gets right;
- a room's own talk set: that one, though others were new;
- everything heard: one at random (the game marked nothing new); the tab showed one of the eleven heard;
- a new game in the forest.

In every case each speech's portrait loads, Jonathan's exactly on his lines.

Also passed:
- `tests/talk/textcheck.sh`: the text check on the tab at the four panel sizes, with THE END's tab too (five tabs): no
  text meets another or a portrait (the check learned portraits in 0.18);
- `tests/textcheck/items7.sh`: the shop dump lists the Long Sword, Moldy Bread and Amanita as held and marked, and the
  1000% save's kinds held per sort match the game's blocks;
- the earlier checks: the text check (three dumps, four sizes, every tab), THE END's tab and card tests, and the
  Link's block list (13 blocks).
- The release library has no DEV code; the APKs hold no ROM pieces.

**On the Duo:** installed Dec 2 over 0.16 (saves kept); it starts with no crash. Not yet seen on the screen.

**Not tested:**
- the TALK tab and the portraits on the Duo's display;
- the other modes (Richter, Sisters, Old Axe Armor), which may have no TALK.

### 0.17 (2026-12-02)
- **CONTINUE, START GAME or a state loaded after QUIT TO TITLE no longer crashes the app** (the user's report on
  0.16; the bug was there since 0.1).
  - QUIT TO TITLE ends the game with the core tearing itself down. Among other things, it destroys its video
    output's lock and frees its picture memory.
  - Only creating the core builds those again. SeedlessDS does that before every game; the Dual did it once, when
    the app started.
  - So the second game in one run of the app locked a destroyed lock at its first frame, and Android stopped the app.
  - Now each game after the first creates the core again (`native/porjni.c`).
- Also, a quit now stops the picture and RAM reads of the UI and the Link panel before the teardown starts. They
  could otherwise read memory the core was freeing.

**Tested (PC):** `tests/restart/restart.sh`. The driver's new `restart N` does what the app does at QUIT TO TITLE
then CONTINUE, from the 1000% save:
- **The 0.16 way:** the video context is freed and destroyed after the quit, and the second game crashes in the
  driver too (segfault).
- **With the fix:**
  - the context is built again;
  - the game comes back where QUIT left off (play time exact) with both screens drawn, and takes input.

The release library has no DEV code. **Not yet tried on the Duo.**

### 0.16 (2026-12-02)
- **THE END card** (the Dual Playbook's end report; the user's go-ahead): the panel opens itself through the ending
  and its credits, with the run's numbers read from RAM, a finger signature with the date and time, and CLEAR, SAVE,
  CARDS and CLOSE. Details are under "The panel" above.
- The Link page (`linkapp/ra.js`) now also asks RetroArch for the held-items block. It was missing since 0.14, and
  the Link's build check stopped on it. The card fills in its numbers on the next poll there, since RetroArch answers
  a new block a round late.

**Tested (PC):** `tests/endcard` (`README.md` there).
- The real ending was played in the desktop driver from the 1000% save: Dracula beaten, then the epilogue, credits,
  logos and title, with 52 RAM dumps fed to the page:
  - the card opened once, at the epilogue, stayed through the credits and was gone after;
  - every number matched the game's own (play time, level, EXP, gold and MAP RATE were also checked against the
    pause screens of five saves).
- Each behaviour above passed, as did the Link's late answer.
- At the four panel sizes:
  - the field is at least 528x168 CSS px, with the date beside it and all buttons in view;
  - no two texts meet.
- Regression checks:
  - the text check with and without the tab;
  - the menu test;
  - the Link test (8 of 8);
  - the release library is byte-identical to 0.15's, with no DEV code in it.

Renders: `..\Renders\endcard-0.16`. **Not on a device yet.** The bad ending and the other modes' endings are
untested.

### 0.15 (2026-12-02)
- **Every room checked in WIDE** (`tests/roomscan`, `docs/roomscan.md`): 806 rooms with a DEV build. Far layers
  narrower than the wide picture are now mirrored into the sides:
  - Sandy Grave's sunset;
  - the vortex in Nation of Fools and Burnt Paradise;
  - Forgotten City's sky;
  - parallax layers at a room's end.
- **The DEV APK** (`tools/build_dev_apk.sh`): its own app beside the release, with SETTINGS > DEV GOD MODE and DEV
  PHASE. The release library has none of it.

### 0.14 (2026-12-02)
- **Quest item warnings** (the user's pick from the research's complaints: quests need items you can
  sell or use up, and two exist once): QUESTS shows how many of each you hold, KEEP IT under the Long
  Sword and Moldy Bread, a red ! in the list. **In a shop the panel opens itself** on your items, each
  marked keep (red), quest (gold) or free to sell, with the warning; it shuts again when you leave.
- **The launcher's night castle** (the user's ask, after Shantae Dual's night city): a pixel-art scene
  drawn in code behind the menu (a castle on a crag before a full moon, lit windows, bats, mist, a
  graveyard), slowly moving, stopped while the menu is hidden. Now the family's standard launcher
  backdrop (the Dual Playbook, 05 "Launcher: the pixel-scene backdrop").
- **A new app icon** in the family's format: adaptive, a gilded painting round a moonlit castle with
  DUAL beneath, a monochrome layer for themed icons (`tools/make_icon.py`; the Link gets the same with
  LINK on its next build).

**Tested (PC):** owned item counts read as the game's own USE ITEM page shows them; the shop view and
warnings at all four panel sizes with a new game holding the Long Sword and Moldy Bread and with the
1000% save; the text check across every tab and quest (no overlaps); the launcher in headless Chromium at
16:9 and 4:3 (moving, asleep when hidden, no errors); the menu test. Renders: `..\Renders\shop-0.14`,
`..\Renders\launcher-0.14`. **Not on a device yet**; the shop flag (game state 8) is DSVEdit's documented
value, not yet seen in a real shop on the PC.

### 0.13 (2026-12-01)
- **The game's true colours** (the user's report: the players' portraits bluish, not as on a DS). Every
  picture the DS draws in 3D (the rooms, the players, enemies, the HUD portraits) had red and blue
  swapped: Jonathan's red coat and blond hair came out blue, Charlotte's blue outfit red, the night forest
  orange. The palettes in the DS's memory were right; the emulator core put its 3D picture into the
  screen with its colour bytes the wrong way round. The 2D picture (map, HUD bars, menus) was right.
  Fixed in the core (`gpu2d/compose.c`); display capture untouched.

**Tested (PC):** Jonathan's pixels against his palette in the ROM: 414 of 799 matched only with red and
blue swapped in 0.12, now 414 as they are (the rest is the forest behind him); a room texture the same
(951 as is, 0 swapped). The game's own screens with room edges on and off: 88 of 88 identical; the
Change Cube in place 21 of 21; time as before. Before/after: `..\Renders\colour-0.13`. **Not on a
device yet.**

### 0.12 (2026-12-01)
- **No overlapping text on the panel** (the user's report, from the Duo's lower display): MASTERY's
  counts ran into "BEST HERE" and each row's SP count into its kills. The counts and the best SP here go
  on two lines when they'd meet; each sub-weapon has its name and SP on one line, the bar and the kills
  left on the next.
- **WIDE SINGLE SCREEN's drawer is the panel alone**, the display's height (the user's word: the map is
  R2's); **R2 there shows the map in the game's place**, and again the game.

**Tested (PC):** a new check records every text the panel draws and fails when two meet
(`tests/textcheck`): it finds both of the user's overlaps in 0.11's panel, and none in 0.12's at all four
panel sizes with three saves, every tab and every quest's page (12 runs). The menu test; WIDE SINGLE
SCREEN composed shut, open and with the map (`..\Renders\dominus-0.12`). **Not on a device yet.**

### 0.11 (2026-12-01)
- **DOMINUS's panel is readable** (the user's report): it draws at 3x, as on the Duo's lower display, in
  a compact layout (plain tab plates, a 2-line text box, no back button since it can't shut). To give
  it room the game is 4.5x (1152 x 864) instead of 5x, the map 2x under the panel.
- **SCREENS > WIDE SINGLE SCREEN** (the user's ask): the game at 16:9 filling the main display; L2 or
  the pull tab slides in a column with the panel (3x) over the map. R2 does nothing there.
- **Far backgrounds fill the wide picture** (the user's report: City of Haze's sky behind the buildings
  stopped short of the sides). The game draws such skies as a few flat 3D quads covering exactly the DS
  screen at the far plane; the sides now continue them (mirrored at the screen's edge) and they no longer
  move with the room at its ends. In the same rooms, the houses drawn in 3D perspective now move with
  the room at its ends instead of sliding (`docs/widescreen.md` "0.11").

**Tested (PC):** the menu (all five SCREENS), the panel at 3x in DOMINUS's column and the drawer from
the 1000% save, both layouts composed from real frames (`..\Renders\dominus-0.11`). City of Haze's sky
fills both sides mid-room and holds at a room's end (`..\Renders\parallax-0.11`); areas 5 and 7's
backdrops fill too. The game's own screens identical with room edges on and off; the Entrance walk and
the Change Cube as in 0.10. **Not on a device yet.**

### 0.10 (2026-12-01)
- **SCREENS: ORIGINAL, SWAPPED, WIDE, DOMINUS** (the user's list): 0.9's SINGLE SCREEN is now DOMINUS.
- **R2 swaps the screens** in every mode (the user's ask; it was fast forward, which has no button now).
  ORIGINAL and SWAPPED turn into each other; WIDE: the game to the lower display at 16:9, the map and
  panel on top; DOMINUS: the map large on the left, the game at the bottom right. SETTINGS shows the
  swap and picking a mode clears it.
- **L2 does nothing in DOMINUS** (the panel is always out there).
- A trigger that a pad sends as a key and as an axis for one press counts once (it would have toggled
  twice, so L2 might have seemed to do nothing on such a pad).

**Tested (PC):** the menu (all four SCREENS, the swap shown and cleared, BORDERS only in WIDE, LINK PANEL
only outside DOMINUS); the panel at DOMINUS's 640 x 600 from two saves; DOMINUS and DOMINUS swapped
composed from real frames (`tests/dominus`, renders in `..\Renders\dominus-0.10`). The APK holds the
new code and no fast forward. **Not on a device yet**: the swap moves views between the two displays'
windows mid-game, as SCREENS did since 0.6, never yet seen on the Duo.

### 0.9 (2026-12-01)
- **SETTINGS > SCREENS > SINGLE SCREEN** (renamed DOMINUS in 0.10; the user's ask, after the Dominus Collection's single-screen
  mode): everything on the main display. The game on the left at 4:3, the Link panel at the top right,
  always open, the DS's other screen (map and status) below it. On the Duo's 1920 x 1080 top display:
  the game 1280 x 960 (exactly 5x), the panel 640 x 600, the map 640 x 480; the lower display black.
  On a one-display device it fills the screen. The pause menu drops LINK PANEL there.
- The panel draws at 2x in a column that narrow (a page of 300-480 of its pixels across), so the game's
  font stays readable; other sizes as before.

**Tested (PC):** the menu (SCREENS cycles all four, BORDERS only in WIDE, LINK PANEL only outside
SINGLE SCREEN); the panel at 640 x 600 from the 1000% save and a new game, every tab, no page errors;
the whole display composed from real frames (`tests/single`, renders in `..\Renders\single-0.9`). The
APK holds the new layout code. **Not on a device yet.**

### 0.8 (2026-12-01)
- **Pickups stay on their spot at a room's start and end** (the user's report: in the Entrance the
  Change Cube slid off its pedestal as you walked right). The game draws pickups lying in a room as
  2D sprites; 0.4-0.7 left every sprite where the game put it, like the HUD, so while the wide picture
  stopped at the room's edge the cube was off by up to 43 px. Sprites of priority 1-3 (pickups) now
  move with the room; priority 0 (HUD, message boxes) stays put.

**Tested (PC):** in the cube room, walking right, left and right again: the cube where the room puts it
in 21 of 21 shots (as 0.7: off by the shift, 6 to 20 px, in 7 of them). The Entrance walk again: 70 of
90 wide shots identical to before, the other 20 differ only where the cube moved. The game's own
screens with room edges on and off: 88 of 88 identical; wide shots away from a room's ends 12 of 12;
time as before. **Not on a device yet.**

### 0.7 (2026-12-01)
- **The panel in the game's own pause-menu look** (the user's ask, from the CONFIG page: ornate
  silver, dark, white text): the GUIDES pages' ornate frame and dark fill, the title plates as tabs, the
  text box with the game's back button, the game's 8 px font. All read from your ROM at run time.
- **DROPS as cards:** each enemy in your area gets a card with everything the game's enemy page shows,
  with the bestiary's own picture (dimmed until you've killed one), drops with your chance, weaknesses
  and resistances; tap for its description; a new area turns the cards over. (The ENEMIES tab tried
  first was folded into this at the user's word.)
- **MASTERY:** only the sub-weapons you own, each with its own picture: a frame of its in-game effect
  sprite (the game's menus have no icon per sub-weapon), its mastered look once mastered.
- **A smaller pull tab**, brown leather with a gilded edge.

**Tested (PC):** the panel in headless Chromium from the real ROM and the 1000% save's and a new game's
RAM, at the Duo's lower display (two columns) and in ORIGINAL mode on the top display (one column):
every tab, a picked card, a change of area mid-turn, no page errors. The 23 sub-weapon pictures are
pixel-identical to the reference decoder's (`research/por-sprites.md` 4.6); all 155 enemy pictures
decode. The tab previewed from the same drawing code (`tests/tabpreview.html`). **Not on a device yet.**

### 0.6 (2026-11-30)
- **SCREENS: ORIGINAL, SWAPPED, WIDE** (the user's three), in place of WIDESCREEN. ORIGINAL is the
  DS's own layout: the map on the top display and the game on the lower one, 4:3. SWAPPED puts the game
  on top at 4:3, WIDE on top at 16:9 (the default; a 0.3-0.5 WIDESCREEN OFF becomes SWAPPED). The Link
  panel and its tab go with the map, so in ORIGINAL they're on the top display. BORDERS shows only in WIDE.
- The second display's window is kept when another display comes or goes (before, a new one was made
  over the old).

**Tested:** the settings page in headless Chromium (`tests/menutest.py`: SCREENS cycles, BORDERS only
in WIDE, the pref written); the APK builds. **Moving the pictures between the displays is not tested:
it needs the Duo.**

### 0.5 (2026-11-30)
- **The pause menu never repeats at the sides** (the user's report from 0.3). 0.4 already bordered it,
  but its first frame fading in from black still showed the menu wrapping round; a page's sides are now
  always the border or black. Every pause page checked: the menu, Use Item, Suspend, Config, Talk.

**Tested (PC):** the pause menu opened, each page entered and left, closed, frame by frame at 16:9 and
3:2 in the 1000% save and at 16:9 in a new game: no side repeats in any of 378 frames (the border, the
room or black). The game's own screens still byte-identical with room edges on and off (88 of 88).
**0.4 was never installed** (built an hour before; this replaces it).

### 0.4 (2026-11-30)
- **Room starts and ends:** the wide picture stops at the room's edge instead of showing nothing past
  it. Near an end the picture is drawn from where a wide game's camera would stand: each room layer
  moved by its own scroll speed (to the whole pixel, so a far sky doesn't waver), the player and enemies
  with the room, the HUD where it is. Touches on the picture follow.
- **Borders** beside rooms one screen wide and beside pages outside play (title, file select, pause,
  shop and quest menus, whose sides showed their own art wrapping round). SETTINGS > BORDERS: GILDED
  FRAME (default for now), STONE, ROOM MIRRORED; renders of each in `..\Renders\edges-0.4`. The border
  fades with the game and is left off around black screens.

**Tested (PC, desktop driver):** at a room's end, every frame from the one the game drew with its
camera exactly where a wide camera stops is identical to it but for the walking player (15 of 15);
both ends and a room change look right; the game's own screens byte-identical with room edges on and
off over a 616-frame walk (88 of 88, at 16:9 and at 3:2); wide frames away from room ends identical to
0.3; under 2% more time under qemu. **Not on a device yet.**

### 0.3 (2026-11-30)
- **Installs now.** 0.2 failed with "not a valid package" (INSTALL_FAILED_INVALID_APK, "Failed to extract
  native libraries"): the manifest asked for the library to stay inside the APK
  (`extractNativeLibs="false"`), which this build's layout doesn't satisfy. The flag is gone.
- **16:9** (342 x 192) as a setting: WIDESCREEN cycles OFF, 3:2, 16:9. 3:2 stays the default while it's
  being playtested. The drawing-only patch is now worked out from the width (3 more tile columns left,
  4 right at 16:9) and changes as the setting changes.

**Tested:** on the PC: at 16:9, a 640-frame walk with both sides fully drawn in all 16 frames, the middle
identical to the game's screen, the game's screens byte-identical with 16:9 on and off, and 11.7 s
against 11.4 s off under qemu; switching 16:9, 3:2, off and 16:9 again mid-walk left the game's screens
identical to never-on (12 of 12). **On the Retroid Pocket Duo:** installed over adb (with the ROM in
`/sdcard/ROMs/NDS`), opens on both screens with no crash in the log; not played by Claude.

### 0.2 (2026-11-30)
**Never installed: 0.2 is not a valid package (see 0.3).**
Widescreen at 3:2, on by default: 288 x 192, 16 px of the game's own picture each side of the DS
screen. The rooms are 3D, so the core follows the game's 3D geometry twice more from a view 16 px to
each side and draws only the polygons that reach each side's 16 columns; a three-instruction,
drawing-only patch makes the game send one more tile column each side (put back when wide is off).
The 2D layers and sprites past the edge come from the side passes added in 0.1.

**Tested (PC only):** a 640-frame walk from the new game through the forest and the castle entrance:
both sides fully drawn in every captured frame (16 of 16 and 14 of 14 in two runs), the wide picture's
middle 256 columns identical to the game's own screen, and the game's own screens byte-identical with
wide on and off (the patch and side passes change nothing the game shows). The extra cost under qemu
is about 2% (11.6 s for 640 frames, 11.4 s off). **Not on a device yet**: speed there is unmeasured.

### 0.1 (2026-11-30)
First build. SeedlessDS-Core built without Gradle or the NDK, with a plain-`.nds` ROM reader, no
Wi-Fi, and a fixed save-state rename (the core's posix file layer never renamed the finished state).
Game on the top display, DS upper screen and the slide-out panel (MASTERY, QUESTS, DROPS) on the
second display, a menu with four save slots, CONTINUE, fast forward, quick save. Widescreen
machinery in the core (2D layers and sprites), off: the 3D-drawn rooms aren't widened yet.

**Tested:** on the PC only. The core boots the ROM, loads the user's four saves (converted from the
Action Replay files), plays a new game from the title to the forest, saves and loads states (desktop
driver under qemu-aarch64). The panel, drawn in headless Chromium from the real ROM and RAM dumps of
a 1000% save in Master's Keep and a new game at the Entrance: every tab, no page errors. The APK
builds, signs, and has no ROM bytes in it. **Not yet run on a device**: the Android host, sound,
speed, the second display and the panel's slide are untested.
