"""The showcase reel's clips: what happens in each, frame by frame (30 film frames a second, two game
frames each). Read by game.py (the driver script), panel.py (the Link panel's page) and compose.py (the
Duo's two displays). Playbook: Dual Playbook/11-showcase-reel.md.

A clip:
  k, name        number and working name (the title in the band is another thing: TITLES)
  room, at       warp target (area, sector, room) and the player's start (room pixels)
  hold           [(f0, f1, keys)]: game keys held over film frames f0..f1-1 (U D L R A B X Y T E Q W)
  press          [(f, key)]: a game button tapped at film frame f (4 game frames)
  layout         [(f, mode)]: SCREENS from film frame f: wide, swapped, original, dominus, single, and R2's
                 swap of two of them: wideswap (the game below at 16:9), domswap (DOMINUS, game and map traded)
  border         [(f, style)]: the driver's border style from film frame f (3 GILDED FRAME, 1 STONE,
                 4 ROOM MIRRORED: MainActivity.BORDER_STYLE); 3 when not given, the app's default
  tab, open      the panel's tab when the clip starts, and whether it starts open
  page           panel events, in the view's device pixels:
                   ('tap', f, x, y)            a tap on the page
                   ('drag', f0, f1, x0, y0, x1, y1)  a finger drawn across it
                   ('tab', f)                  the pull tab tapped (the app's setPanel(!open))
                   ('l2', f)                   L2 (the same, no finger)
                 the view is 'low' (lower display, 1100 x 960), 'dom' (DOMINUS, 768 x 540, fixed) or
                 'drawer' (WIDE SINGLE SCREEN, 768 x 1080), by the layout at that frame
  who            'J' Jonathan or 'C' Charlotte: the save comes up with Charlotte controlled; for Jonathan the
                 game's own switch button (X in this save) is pressed before filming starts
  caption        'mode' or 'border': the reel's own caption at the top screen's upper left naming the SCREENS
                 mode or the BORDERS style on screen (the app draws no such label)
  still          which moment is the still (0-1)
  n              the clip's length in film frames (N when not given)
  launch         the launcher (app/assets/menu) fills the top display until this film frame, the lower one
                 black; then CONTINUE starts the game (the state as it stands, no warp)
  pause          (f0, f1): the pause menu over the top display from f0 to f1 - 1, the game paused under it; or a
                 list of them (0.39's boss GIF: two), the game going on from where it stopped each time
  pad            [(f, key)]: the menu's keys (up down left right ok back), as MainActivity sends them
  slots          the save state slots the menu lists before the clip: {n: (date, (clip, film frame))}, the
                 picture from that clip's game screen; a SAVE in the clip takes the paused game's screen; a name
                 in place of the frame ('slot3') is a shot game.py took as it saved that state (below)
  saveto         the launcher's LOAD (second takes): after the warp the state is saved to this slot, its
                 picture shot, and loaded; the launcher's LOAD of that slot starts the clip's game
  prestate       dict(slot, room, at): a state saved in another room before the warp (its picture shot), for
  pause_load     the pause menu's LOAD of that slot: the game goes on from that state when the menu shuts
  src, load, pre a state from another root (src), its slot (load, 1 by default) and driver commands run
                 before filming instead of the warp (THE END: the ending's states from tests/endcard)
  pokes          False: the save's own values, none of the made-up ones below
  setup          driver commands before the warp (ASTARTE: her beaten bit cleared, so the warp starts the fight)
  page also takes: ('tabn', f, tab) a tap on a tab plate by name; ('btn', f, name) on a named button
                 (__test.layout: clear save cards close back prev next); ('tapxy', f, x, y) a tap at a point;
                 ('sig', f0, f1, strokes) a finger signing THE END's field, strokes in shares of the field
  seed           TALK's random pick (Math.random) made repeatable

Panel page geometry at 1100 x 960 (3 screen pixels a page pixel, page 366 x 320): tab plates at page
y 14, x 63 / 182 / 301; DROPS cards at page x 183, y 90 + 74 i; the quest list's rows at page
y 47 + 11 i - scroll; the back button from art.js (panel.py finds it).

Nine sets: CLIPS (the 2026-12-03 reel, 0.19), MORE (the second takes, 0.20), NEW (0.31's GIFs, 2026-12-04), V34
(0.33's and 0.34's GIFs, 2026-12-06), V39 (0.38's and 0.39's boss help, 2026-12-10), ALL (every feature of 0.42,
2026-12-10), ONE (one 960 x 640 screen, 0.43, 2026-12-11), V59 (0.56's extra modes and 0.57's signing pad, 0.59,
2026-12-19) and V64 (0.64's patch notes, 2026-12-22, put together by reel64.py): SIZZLE_SET=more, new, v34, v39, all, one,
v59 or v64 in the environment makes that set the CLIPS every script reads (film.sh, reel.py)."""
import os

N = 300          # film frames: 10 s at 30 fps (12 s until 2026-12-02's second cut)
VERSION = '0.19'  # the app version the launcher and the panel's bridge say (MORE: 0.20, the driver it was filmed with)

# The save used: the 1000% Jonathan save (hard, LV 50) at a Master's Keep save statue, with these made-up
# values written over it before each clip (the README says so): a game part-way through Wind's quests,
# a few sub-weapons part-way to mastery, and the items two quests need.
QUESTS = {}
for q in range(27, 37):
    QUESTS[q] = 0x00                  # not offered yet
for q in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 16, 17, 19, 25, 26, 31):
    QUESTS[q] = 0x0F                  # done (25, 26, 31: the save holds their items, which would make the
                                      # shop's warning run past the text box's three lines)
for q in (7, 14, 22, 24):
    QUESTS[q] = 0x03                  # accepted
QUESTS[18] = 0x07                     # ready: see Wind
for q in (15, 20, 21, 23):
    QUESTS[q] = 0x01                  # offered
ITEMS = {124: 1, 66: 1, 71: 2,        # Long Sword, Moldy Bread, Amanita (Poison vs. Poison)
         84: 1, 85: 0, 86: 1, 87: 0, 88: 0}   # Spade, Diamond, Heart, Club, Joker (The Gambler)
SP = {11: 640, 12: 1210, 13: 450, 15: 300, 17: 1100}   # Axe, Cross (equipped), Holy Water, Javelin, Boomerang

# The band between the screens, picked 2026-12-03: the 12-02 reel's wording where the feature is the same,
# words of their own for 01, 11, 12 and 13. The files are still named for what they show (`name`).
# The 2026-12-03 untitled cut had TITLES = {}: a blank band.
TITLES = {
    '01': 'Launcher with Built-In Settings',
    '02': '16:9 Wide Rendering Support',
    '03': 'Customizable Frame for Narrow Rooms',
    '04': 'Tailor Your Single/Dual Screen Experience',
    '05': 'Hotkey for Screen Swap',
    '06': 'Guide Panel Slides Out',
    '07': 'Every Drop % Calculated by Your Luck Stat',
    '08': 'Quest Helper',
    '09': 'Warnings for Sellable Items',
    '10': 'SP per Sub-Weapon, with the Best Mob to Farm in the Area',
    '11': 'See What Your Partner Will Say Next',
    '12': 'Save States with Picture Previews',
    '13': "A Signed End Card with Your Run's Stats",
}
SUBTITLE = 'A Portrait of Ruin Expanded Experience'   # the title card's line under the launcher picture


def lowxy(px, py):
    """a page pixel to the lower view's device pixels (3 to 1)"""
    return px * 3, py * 3


CARD = [lowxy(183, 90 + 74 * i) for i in range(3)]

# Astarte's fight (Sandy Grave 3:0:12, two screens wide; she is enemy 0x8D, bit 0x80 of the boss flags at
# 0x021119DC). The save has her beaten (low byte 0xFE): clearing her bit before the warp brings the fight back.
# The fight sets the room's own talk (0x02122BE6) to 0x733 at once, Jonathan's "So beautiful...", which
# the clip is there for; about 16 s in she charms him and it becomes 0x734.
ASTARTE = dict(room=(3, 0, 12), setup=['poke 0x021119DC 0x7E 1'])


def ending_pre():
    """THE END: from tests/endcard's state 6 (Dracula just beaten, GOD and PHASE off) the game as mkending.py ran
    it: 60 frames at a time, A tapped after every 3 s without a change, up to 60 frames before the epilogue (area
    12 from frame 2340), so filming starts 2 s before the card opens itself"""
    pre = []
    for i in range(38):
        f = 60 * (i + 1)
        pre.append('run 60')
        if f >= 240 and (f - 240) % 180 == 0:
            pre.append('tap A 4')
    return pre


# a signature for THE END's field, in shares of the field: a looped J, a run of letters, an underline
SIGNATURE = [
    [(0.10, 0.30), (0.16, 0.24), (0.22, 0.22), (0.20, 0.40), (0.19, 0.58), (0.16, 0.74), (0.11, 0.76),
     (0.08, 0.66), (0.10, 0.58)],
    [(0.24, 0.62), (0.28, 0.44), (0.31, 0.62), (0.35, 0.46), (0.38, 0.62), (0.42, 0.40), (0.45, 0.62),
     (0.49, 0.46), (0.52, 0.62), (0.56, 0.36), (0.58, 0.62), (0.63, 0.48), (0.66, 0.62), (0.70, 0.50),
     (0.74, 0.60)],
    [(0.10, 0.84), (0.40, 0.82), (0.78, 0.78)],
]

# The 2026-12-03 reel: every feature of 0.19, in the order a player meets them. `name` is the file's label.
CLIPS = [
    # the launcher: the night castle, SETTINGS (SCREENS through all five, BORDERS through all three), back, CONTINUE
    dict(k='01', name='Launcher - night castle, settings, continue', who=None, room=None, tab='mastery',
         open=False, n=360, launch=299,
         pad=[(25, 'down'), (40, 'down'), (55, 'down'), (70, 'down'), (88, 'ok'),
              (110, 'ok'), (132, 'ok'), (154, 'ok'), (176, 'ok'), (198, 'ok'),
              (215, 'down'), (230, 'ok'), (248, 'ok'), (266, 'ok'), (282, 'back'), (298, 'ok')],
         hold=[(318, 333, 'R')], press=[], layout=[(0, 'wide')], page=[], still=0.35),
    # the main promise: 16:9 with the room drawn out to the sides, in Forest of Doom's long outdoor room (7:0:9, six
    # screens: the ruined chapel, the forest, the evening sky). Jonathan walks right from mid-room whipping the
    # Maneating Plant (x 640) and the Moldy Corpses (848, 976), never near a room end. (The first titled take was in
    # Astarte's room, which is TALK's)
    dict(k='02', name='Widescreen 16x9 - Forest of Doom drawn out to the sides', who='J', room=(7, 0, 9),
         at=(470, 150), tab='mastery', open=False, hold=[(10, 40, 'R'), (90, 140, 'R'), (195, 235, 'R')],
         press=[(45, 'Y'), (60, 'Y'), (75, 'Y'), (145, 'Y'), (160, 'Y'), (175, 'Y'), (240, 'Y'), (255, 'Y'),
                (270, 'Y'), (285, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.45),
    # SETTINGS > BORDERS, where a room is narrower than the wide picture: GILDED FRAME, STONE, ROOM MIRRORED
    dict(k='03', name='Borders - frames for rooms narrower than the screen', who='C', caption='border',
         room=(7, 0, 1), at=(128, 110), tab='mastery', open=False,
         hold=[(15, 35, 'L'), (55, 90, 'R'), (120, 150, 'L'), (175, 200, 'R'), (225, 250, 'L'), (270, 290, 'R')],
         press=[], layout=[(0, 'wide')], border=[(0, 3), (100, 1), (200, 4)], page=[], still=0.8),
    # SCREENS: WIDE, SWAPPED, ORIGINAL, DOMINUS, WIDE SINGLE SCREEN (its drawer opened with L2)
    dict(k='04', name='Screen modes - Original, Swapped, Wide, Dominus, Wide Single Screen', who='C',
         caption='mode', room=(1, 0, 1), at=(140, 110), tab='drops', open=False,
         hold=[(6, 125, 'R'), (160, 280, 'L')], press=[(140, 'Y'), (150, 'Y')],
         layout=[(0, 'wide'), (60, 'swapped'), (120, 'original'), (180, 'dominus'), (240, 'single')],
         page=[('l2', 252)], still=0.65),
    # R2: in WIDE the game goes to the lower display at 16:9 and the map up top; in DOMINUS game and map trade
    dict(k='05', name='R2 - swap the screens with one button', who='J', room=(2, 0, 1), at=(100, 110),
         tab='mastery', open=False, hold=[(10, 290, 'R')], press=[],
         layout=[(0, 'wide'), (65, 'wideswap'), (140, 'dominus'), (215, 'domswap')], page=[], still=0.3),
    # the panel: the pull tab, MASTERY, QUESTS, DROPS and a card, TALK, its back button
    dict(k='06', name='Link panel - slides out, MASTERY, QUESTS, DROPS, TALK', who='J', room=(0, 1, 7),
         at=(40, 110), tab='mastery', open=False, n=360,
         hold=[(10, 175, 'R'), (195, 245, 'L'), (265, 300, 'R'), (330, 355, 'L')], press=[], layout=[(0, 'wide')],
         page=[('tab', 15), ('tabn', 70, 'quests'), ('tabn', 125, 'drops'), ('tap', 175) + CARD[0],
               ('tabn', 235, 'talk'), ('back', 315)], still=0.5),
    # DROPS in the Buried Chamber (0:2:16, four screens of sewer): Charlotte fights its Mermen, Slime and Frozen
    # Shades on top; below, the place's list (by id: Bat, Mud Man, Merman, Une, Skull Archer, Frozen Shade,
    # Invisible Man, Golem, Slime, Dragon Zombie), scrolled to the three on screen and each card's description:
    # card i's middle is at page y 90 + 74 i less the scroll, and a drag scrolls by its length (130, then 260,
    # then 390 + 92 = 482). (The first titled take was in Astarte's room, as 02's was)
    dict(k='07', name='Drops - every drop chance at your LCK, in the Buried Chamber', who='C', room=(0, 2, 16),
         at=(250, 150), tab='drops', open=True, hold=[(30, 60, 'R'), (120, 150, 'R'), (215, 240, 'R')],
         press=[(68, 'Y'), (80, 'Y'), (92, 'Y'), (158, 'Y'), (170, 'Y'), (182, 'Y'), (250, 'Y'), (262, 'Y'),
                (274, 'Y'), (286, 'Y')],
         layout=[(0, 'wide')],
         page=[('drag', 15, 40) + lowxy(183, 230) + lowxy(183, 100), ('tap', 55) + lowxy(183, 108),
               ('drag', 110, 135) + lowxy(183, 230) + lowxy(183, 100), ('tap', 150) + lowxy(183, 200),
               ('drag', 190, 205) + lowxy(183, 230) + lowxy(183, 100), ('drag', 215, 230) + lowxy(183, 220) + lowxy(183, 128),
               ('tap', 255) + lowxy(183, 200)],
         still=0.55),
    # QUESTS: the list, The Gambler (five cards: who drops them, where, at what chance), Poison vs. Poison
    dict(k='08', name='Quests - what each quest needs, who drops it and where', who='J', room=(4, 0, 2),
         at=(60, 110), tab='quests', open=True,
         hold=[(8, 55, 'R'), (95, 130, 'L'), (150, 185, 'R'), (210, 250, 'L')], press=[], layout=[(0, 'wide')],
         page=[('drag', 10, 28) + lowxy(60, 200) + lowxy(60, 85),
               ('tap', 40) + lowxy(60, 47 + 11 * 22 - 115 + 5),
               ('drag', 100, 130) + lowxy(250, 210) + lowxy(250, 110),
               ('tap', 170) + lowxy(60, 47 + 11 * 24 - 115 + 5),
               ('drag', 235, 260) + lowxy(250, 210) + lowxy(250, 140)], still=0.3),
    # Vincent's shop: the panel opens itself on every item held, KEEP / QUEST, the warning; shuts on leaving
    dict(k='09', name='Shop - a warning before you sell a quest item', who='C', room=(0, 1, 9), at=(118, 150),
         tab='mastery', open=False, hold=[],
         press=[(15, 'U'), (45, 'A'), (85, 'D'), (97, 'A'), (125, 'D'), (135, 'D'), (145, 'D'),
                (155, 'D'), (165, 'D'), (225, 'B'), (247, 'B')],
         layout=[(0, 'wide')], page=[], still=0.5),
    # MASTERY (Jonathan's sub-weapons, so Jonathan plays): SP to go for each, the best enemy to farm here;
    # through a door it changes (starts near the door)
    dict(k='10', name='Mastery - SP per sub-weapon and the best enemy to farm', who='J', room=(0, 3, 13),
         at=(170, 110), tab='mastery', open=True,
         hold=[(10, 95, 'R'), (140, 165, 'L'), (190, 225, 'R'), (262, 290, 'L')],
         press=[(98, 'Y'), (108, 'Y'), (118, 'Y'), (228, 'Y'), (238, 'Y'), (248, 'Y')],
         layout=[(0, 'wide')], page=[('drag', 200, 235) + lowxy(180, 230) + lowxy(180, 120)], still=0.4),
    # TALK (0.18) in Astarte's fight: the tab shows the fight's own talk, Jonathan's
    # "So beautiful...", each speech with its portrait. Then the game's own pause menu (START, its fifth row TALK,
    # as tests/talk/talk.sh) plays those lines on the top screen, and START again goes back to the fight
    dict(k='11', name='Talk - what TALK would say in a boss fight, with portraits', who='C', **ASTARTE,
         at=(100, 150), tab='talk', open=True, seed=7, n=360, hold=[(10, 30, 'R'), (315, 330, 'R')],
         press=[(50, 'T'), (75, 'D'), (80, 'D'), (85, 'D'), (90, 'D'), (95, 'A'), (140, 'A'), (212, 'A'),
                (305, 'T'), (335, 'Y'), (347, 'Y')], layout=[(0, 'wide')], page=[], still=0.5),
    # the pause menu over the game: SAVE STATES, a save into an empty slot (its picture is the paused game),
    # back, RESUME. After RESUME Jonathan turns back to the zombies: walking on right reached the room's right end,
    # where WIDE leaves Dark Academy's 3D pillars behind and the side goes black (as in the 12-03 titled
    # reel; an app fault, docs/roomscan.md had it as a dark doorway)
    dict(k='12', name='Pause menu - save states with pictures', who='J', room=(8, 0, 3), at=(60, 110),
         tab='mastery', open=False, n=360, pause=(75, 273),
         pad=[(95, 'down'), (110, 'down'), (128, 'ok'), (150, 'right'), (165, 'right'), (180, 'right'),
              (195, 'right'), (215, 'ok'), (250, 'back'), (272, 'ok')],
         slots={1: ('DEC 1 21:14', ('02', 120)), 2: ('DEC 2 08:03', ('07', 40))},
         hold=[(5, 60, 'R'), (288, 306, 'L')], press=[(314, 'Y'), (326, 'Y'), (338, 'Y'), (350, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.55),
    # THE END (0.16): the real ending from the 1000% save (tests/endcard): the card opens itself as the epilogue
    # starts, MAP's ten maps, a signature, SAVE, CARDS. The save's own numbers (no made-up values)
    dict(k='13', name='The End card - your run in numbers, signed', who=None, room=None, tab='mastery',
         open=False, n=360, src='~/por-work/end/dumps/root', load=6, pre=ending_pre(), pokes=False,
         hold=[], press=[(120, 'A'), (210, 'A'), (300, 'A')], layout=[(0, 'wide')],
         page=[('tapxy', 80, 590, 190), ('btn', 135, 'back'), ('sig', 160, 235, SIGNATURE), ('btn', 252, 'save'),
               ('btn', 300, 'cards')], still=0.6),
]

# a second signature for the second THE END: a C, a run of letters, a flourish under them
SIGNATURE2 = [
    [(0.19, 0.30), (0.13, 0.26), (0.08, 0.36), (0.07, 0.54), (0.11, 0.70), (0.18, 0.72), (0.22, 0.64)],
    [(0.25, 0.62), (0.28, 0.42), (0.30, 0.62), (0.33, 0.50), (0.36, 0.62), (0.39, 0.44), (0.42, 0.62),
     (0.46, 0.52), (0.49, 0.62), (0.53, 0.40), (0.56, 0.62), (0.60, 0.50), (0.64, 0.62), (0.68, 0.46),
     (0.71, 0.60)],
    [(0.08, 0.86), (0.30, 0.80), (0.55, 0.84), (0.84, 0.74)],
]

# The second takes (2026-12-03): every feature again in
# another place, mostly with the other character, filmed with 0.20's driver; GIFs only (reel.py gif). Places from
# the room scan's busy rooms (enemies placed: type 1 entities), checked by a shot of each first.
MORE = [
    # the launcher: SETTINGS (up twice from CONTINUE: the list wraps), BORDERS round all three and back to GILDED
    # FRAME, BACK; then SAVE STATES (it opens on slot 1's LOAD), down to slot 3, LOAD, SURE? Slot 3 was saved in
    # Dark Academy's rain garden (8:1:1), which starts the game there; Charlotte among the Toads and a Wakwak Tree
    dict(k='01', name='Launcher - settings, then load a save state into Dark Academy', who='C', room=(8, 1, 1),
         at=(330, 150), tab='mastery', open=False, n=360, launch=241, saveto=3,
         pad=[(20, 'up'), (32, 'up'), (45, 'ok'), (62, 'down'), (75, 'ok'), (88, 'ok'), (101, 'ok'),
              (114, 'down'), (127, 'down'), (140, 'ok'), (155, 'down'), (167, 'down'), (180, 'ok'),
              (200, 'down'), (220, 'ok'), (240, 'ok')],
         slots={1: ('DEC 2 22:41', ('04', 100)), 2: ('DEC 3 07:15', ('10', 60)), 3: ('DEC 3 18:02', ('01', 'slot3'))},
         hold=[(255, 290, 'R'), (325, 345, 'R')], press=[(295, 'Y'), (307, 'Y'), (319, 'Y'), (350, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.3),
    # 16:9 in City of Haze's foggy square (1:0:19, three screens): Charlotte through the Zombies, mid-room
    dict(k='02', name='Widescreen 16x9 - City of Haze drawn out to the sides', who='C', room=(1, 0, 19),
         at=(200, 150), tab='mastery', open=False, hold=[(10, 35, 'R'), (85, 115, 'R'), (170, 200, 'R')],
         press=[(40, 'Y'), (52, 'Y'), (64, 'Y'), (76, 'Y'), (120, 'Y'), (132, 'Y'), (144, 'Y'), (156, 'Y'),
                (205, 'Y'), (217, 'Y'), (229, 'Y'), (241, 'Y'), (253, 'Y'), (265, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.45),
    # BORDERS in a one-screen room: the Forgotten City's portrait room (4:0:0), the styles in another order
    dict(k='03', name='Borders - frames for a narrow room in the Forgotten City', who='J', caption='border',
         room=(4, 0, 0), at=(128, 110), tab='mastery', open=False,
         hold=[(15, 35, 'L'), (55, 90, 'R'), (120, 150, 'L'), (175, 200, 'R'), (225, 250, 'L'), (270, 290, 'R')],
         press=[(95, 'Y'), (205, 'Y'), (255, 'Y')], layout=[(0, 'wide')], border=[(0, 1), (100, 4), (200, 3)],
         page=[], still=0.8),
    # SCREENS, all five, in Sandy Grave's tomb hall (3:1:15): Jonathan and the Red Skeletons
    dict(k='04', name='Screen modes - all five in Sandy Grave', who='J', caption='mode', room=(3, 1, 15),
         at=(240, 150), tab='drops', open=False, hold=[(6, 80, 'R'), (130, 210, 'L'), (265, 290, 'R')],
         press=[(90, 'Y'), (102, 'Y'), (114, 'Y'), (220, 'Y'), (232, 'Y'), (244, 'Y')],
         layout=[(0, 'wide'), (60, 'swapped'), (120, 'original'), (180, 'dominus'), (240, 'single')],
         page=[('l2', 252)], still=0.65),
    # R2 in Burnt Paradise (6:0:4): Charlotte under the Yoricks, by the Skeleton Trees
    dict(k='05', name='R2 - swap the screens in Burnt Paradise', who='C', room=(6, 0, 4), at=(200, 150),
         tab='mastery', open=False, hold=[(10, 95, 'R'), (160, 215, 'L'), (270, 295, 'R')],
         press=[(100, 'Y'), (112, 'Y'), (124, 'Y'), (136, 'Y'), (220, 'Y'), (232, 'Y'), (244, 'Y'), (256, 'Y')],
         layout=[(0, 'wide'), (65, 'wideswap'), (140, 'dominus'), (215, 'domswap')], page=[], still=0.3),
    # the panel's tour in the Forgotten City (4:1:18): Charlotte at a Gorgon and a skeleton
    dict(k='06', name='Link panel - slides out over the Forgotten City', who='C', room=(4, 1, 18), at=(200, 150),
         tab='mastery', open=False, n=360,
         hold=[(10, 45, 'R'), (100, 130, 'R'), (195, 240, 'L'), (265, 290, 'R'), (330, 355, 'L')],
         press=[(50, 'Y'), (62, 'Y'), (74, 'Y'), (86, 'Y'), (135, 'Y'), (147, 'Y'), (159, 'Y'), (171, 'Y'),
                (295, 'Y'), (307, 'Y')],
         layout=[(0, 'wide')],
         page=[('tab', 15), ('tabn', 70, 'quests'), ('tabn', 125, 'drops'), ('tap', 175) + CARD[1],
               ('tabn', 235, 'talk'), ('back', 315)], still=0.5),
    # DROPS in Dark Academy's rain garden (8:1:3): Jonathan at the Toads, a Mandragora, the Dead Warrior; the list
    # (Dark Academy, 22 kinds by id: Dead Warrior 9, Toad 10, Mandragora 15) scrolled to each and its card tapped.
    # A drag must start inside the list (page y 56 to about 239; where it ends doesn't matter) and scrolls by its
    # length: card i sits at page y 150 when the scroll is 74 i - 60 (Toad 680, Mandragora 1050, Dead Warrior 606)
    dict(k='07', name='Drops - every drop chance at your LCK, in Dark Academy', who='J', room=(8, 1, 3),
         at=(180, 150), tab='drops', open=True, hold=[(30, 60, 'R'), (120, 150, 'R'), (215, 240, 'R')],
         press=[(68, 'Y'), (80, 'Y'), (92, 'Y'), (158, 'Y'), (170, 'Y'), (182, 'Y'), (250, 'Y'), (262, 'Y'),
                (274, 'Y'), (286, 'Y')],
         layout=[(0, 'wide')],
         page=[('drag', 15, 35) + lowxy(183, 235) + lowxy(183, 60), ('drag', 40, 60) + lowxy(183, 235) + lowxy(183, 60),
               ('drag', 65, 85) + lowxy(183, 235) + lowxy(183, 60), ('drag', 88, 98) + lowxy(183, 215) + lowxy(183, 60),
               ('tap', 108) + lowxy(183, 150),
               ('drag', 120, 138) + lowxy(183, 235) + lowxy(183, 60), ('drag', 141, 158) + lowxy(183, 235) + lowxy(183, 40),
               ('tap', 168) + lowxy(183, 150),
               ('drag', 190, 205) + lowxy(183, 60) + lowxy(183, 235), ('drag', 208, 222) + lowxy(183, 60) + lowxy(183, 235),
               ('drag', 225, 232) + lowxy(183, 100) + lowxy(183, 194), ('tap', 250) + lowxy(183, 150)],
         still=0.55),
    # QUESTS in 13th Street (2:2:16): Charlotte; Master the Javelin (14, accepted), 3,000 kills (21, offered),
    # no gold at all (18, ready)
    dict(k='08', name='Quests - progress on each quest, in 13th Street', who='C', room=(2, 2, 16), at=(300, 150),
         tab='quests', open=True, hold=[(8, 50, 'R'), (95, 125, 'L'), (150, 180, 'R'), (210, 245, 'L')],
         press=[(55, 'Y'), (67, 'Y'), (79, 'Y'), (130, 'Y'), (142, 'Y'), (185, 'Y'), (197, 'Y'), (250, 'Y'), (262, 'Y')],
         layout=[(0, 'wide')],
         page=[('drag', 10, 25) + lowxy(60, 200) + lowxy(60, 140), ('tap', 35) + lowxy(60, 47 + 11 * 14 - 60 + 5),
               ('drag', 100, 120) + lowxy(60, 200) + lowxy(60, 130), ('tap', 130) + lowxy(60, 47 + 11 * 21 - 130 + 5),
               ('tap', 190) + lowxy(60, 47 + 11 * 18 - 130 + 5),
               ('drag', 235, 260) + lowxy(250, 210) + lowxy(250, 140)], still=0.3),
    # Vincent's shop as Jonathan: SELL, down the game's list; a finger scrolls the panel's list of everything held
    # (KEEP and QUEST first); the panel shuts as he leaves
    dict(k='09', name='Shop - every item you hold, marked KEEP or QUEST', who='J', room=(0, 1, 9), at=(118, 150),
         tab='mastery', open=False, hold=[],
         press=[(15, 'U'), (45, 'A'), (85, 'D'), (97, 'A')] + [(f, 'D') for f in range(115, 215, 8)] +
               [(255, 'B'), (277, 'B')],
         layout=[(0, 'wide')],
         page=[('drag', 125, 150) + lowxy(183, 230) + lowxy(183, 80), ('drag', 165, 190) + lowxy(183, 230) + lowxy(183, 80),
               ('drag', 205, 225) + lowxy(183, 80) + lowxy(183, 230)], still=0.55),
    # MASTERY in the Nest of Evil (9:0:42): Jonathan among the Cave Trolls, the place's best SP on the panel
    dict(k='10', name='Mastery - SP per sub-weapon and the best enemy, in the Nest of Evil', who='J',
         room=(9, 0, 42), at=(420, 150), tab='mastery', open=True,
         hold=[(10, 35, 'L'), (100, 115, 'L'), (190, 210, 'R'), (262, 280, 'L')],
         press=[(f, 'Y') for f in range(40, 100, 10)] + [(f, 'Y') for f in range(120, 180, 10)] +
               [(215, 'Y'), (225, 'Y'), (235, 'Y'), (245, 'Y'), (285, 'Y'), (295, 'Y')],
         layout=[(0, 'wide')], page=[('drag', 200, 235) + lowxy(180, 230) + lowxy(180, 120)], still=0.4),
    # TALK with nothing set by the room: the first talk not yet heard (this save has heard none), shown before
    # the pause menu's TALK plays it, then the tab moves on to the next. Nation of Fools (5:0:28), Jonathan.
    # Its speeches type out slowly (Jonathan's three lines take about 80 frames): an A while one types finishes it,
    # the next A goes on; START once the pause menu is back
    dict(k='11', name='Talk - the next talk before you hear it, in the Nation of Fools', who='J', room=(5, 0, 28),
         at=(250, 150), tab='talk', open=True, n=360, hold=[(10, 30, 'R'), (305, 325, 'R')],
         press=[(50, 'T'), (75, 'D'), (80, 'D'), (85, 'D'), (90, 'D'), (95, 'A'), (140, 'A'), (185, 'A'),
                (225, 'A'), (270, 'A'), (295, 'T'), (330, 'Y'), (342, 'Y'), (354, 'Y')], layout=[(0, 'wide')],
         page=[], still=0.5),
    # the pause menu's LOAD: in Dark Academy's rain (8:0:2) Charlotte pauses, SAVE STATES, LOAD slot 2 (saved on
    # City of Haze's Markt Street, 1:1:4, before the take) and goes on from there
    dict(k='12', name='Pause menu - load a save state, from Dark Academy to the City of Haze', who='C',
         room=(8, 0, 2), at=(200, 150), tab='mastery', open=False, n=360, pause=(75, 226),
         prestate=dict(slot=2, room=(1, 1, 4), at=(700, 150)), pause_load=2,
         pad=[(95, 'down'), (110, 'down'), (128, 'ok'), (150, 'right'), (165, 'right'), (180, 'right'),
              (200, 'ok'), (225, 'ok')],
         slots={1: ('DEC 2 22:41', ('02', 150)), 2: ('DEC 3 18:40', ('12', 'slot2')), 3: ('DEC 3 07:15', ('07', 100))},
         hold=[(5, 60, 'R'), (240, 290, 'R')], press=[(64, 'Y'), (295, 'Y'), (307, 'Y'), (319, 'Y'), (331, 'Y'),
                                                      (343, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.5),
    # THE END in DOMINUS: the card in the panel's column beside the epilogue; signed, SAVE, CARDS, BACK
    dict(k='13', name='The End card - signed in DOMINUS', who=None, room=None, tab='mastery', open=False, n=360,
         src='~/por-work/end/dumps/root', load=6, pre=ending_pre(), pokes=False,
         hold=[], press=[(120, 'A'), (210, 'A'), (300, 'A')], layout=[(0, 'dominus')],
         page=[('sig', 95, 175, SIGNATURE2), ('btn', 195, 'save'), ('btn', 240, 'cards'), ('btn', 320, 'back')],
         still=0.6),
]

# The 0.31 GIFs (2026-12-04), for what was new since the set before. Of the eight clips drafted
# five were filmed: rewind, remapping, TAB SIZE, the Europe ROM, and RetroAchievements'
# unlock card with the ACHIEVEMENTS page as one clip. GIFs only, numbered on from 13 as drafted; filmed with 0.31's
# driver. SIZZLE_SET=new, frames in ~/por-work/reel-new. New keys:
#   rewind      [(f0, f1)]: REWIND held from film frame f0 to f1 (the driver's rwhold; the app's L3 & X); the
#               history is kept from the first filmed frame (rewind 1 2 64, the app's REWIND_EVERY / REWIND_MB)
#   ff          [(f0, f1)]: fast forward on: four game frames a film frame (the app's x2, frames skipped)
#   osd         [(f, text)]: ScreenView.showOsd's message (1.5 s) over the game picture; REWIND's come from `rewind`
#   cards       [(f, head, title, desc, picture)]: ScreenView.showCard (4.5 s each, queued); picture 'icon' or a badge
#   capture     [(f, key)]: the key pressed while CONTROLLER BUTTONS waits (the app binds it as Keymap.assign does)
#   tabsize     [(f, n)]: TAB SIZE set in the menu at f (the panel's page lays out again, as applySettings has it)
#   rom         'eu': the Europe ROM (~/por-work/eu: eu.nds, root = the 1000% file, state 1 at Master's Keep); the
#               driver's warp adds Europe's RAM shift since Dec 4; no made-up values (they're USA addresses)
#   ra          the RetroAchievements set the menu's ACHIEVEMENTS page shows: RA's real set 9407 (its public page:
#               titles, descriptions, points, badges, rarity), the unlocks made up (below)
#   caption     also a fixed text (the reel's own plate, as 'mode' and 'border')
RA_SET = os.path.expanduser('~/por-work/reel-new/ra/set9407.json')
RA_BADGES = os.path.expanduser('~/por-work/reel-new/ra/badges')
# made-up unlocks (the README says so): a 1000% file at LV 50 would have the story's bosses (0-17), every area's map
# (18-27), the levels (29-33) and the key items (34-39); "Legendary explorer" (28, the 1000% map) is the one the clip
# unlocks. No player's own unlocks are used.
RA_UNLOCKED = list(range(0, 28)) + list(range(29, 40))
RA_RECENT = 28
UNLOCK_CARD = ('ACHIEVEMENT UNLOCKED · 25 POINTS', 'Legendary explorer', 'Get 1000% total map completion', 'b:103790')
LOAD_CARD = ('RETROACHIEVEMENTS · SOFTCORE', 'Castlevania: Portrait of Ruin', '39 of 88 achievements unlocked.', 'icon')

NEW_TITLES = {
    '14': 'Hold L3 and X to Rewind',
    '17': 'Remap Every Button and Combo',
    '18': 'Bigger Panel Tabs, Your Pick of Size',
    '19': 'Plays the Europe Release Too',
    '20': 'Earn RetroAchievements, See Every Badge',
}

NEW = [
    # REWIND: Jonathan whips the Maneating Plant and the Moldy Corpses in Forest of Doom's long room (02's walk), then
    # L3 & X held for 2 s takes him back 4 s (a state every 2 frames, stepped one a frame), the corpses up again;
    # let go, he turns back left. In SWAPPED (the game's own 4:3 picture): in WIDE every frame of the hold has black
    # sides (each step loads a state, and a frame right after a load has no wide sides; found filming this, Dec 4)
    dict(k='14', name='Rewind - hold L3 and X, the fight in Forest of Doom undone', who='J', room=(7, 0, 9),
         at=(470, 150), tab='mastery', open=False, rewind=[(185, 245)],
         hold=[(10, 40, 'R'), (90, 140, 'R'), (255, 272, 'L')],
         press=[(45, 'Y'), (60, 'Y'), (75, 'Y'), (145, 'Y'), (160, 'Y'), (175, 'Y'), (277, 'Y'), (289, 'Y')],
         layout=[(0, 'swapped')], page=[], still=0.7),
    # CONTROLLER BUTTONS in the pause menu: FAST FORWARD (no key at first) given R3 (QUICK LOAD's, which swaps to
    # FAST FORWARD's none), back, RESUME; R3 then turns fast forward on and off among Sandy Grave's Red Skeletons
    dict(k='17', name='Remap - FAST FORWARD given its own button, then used', who='C', room=(3, 1, 15),
         at=(240, 150), tab='mastery', open=False, n=360, pause=(40, 247),
         pad=[(50, 'down'), (58, 'down'), (66, 'down'), (76, 'ok'), (88, 'up'), (96, 'up'), (106, 'ok'),
              (118, 'right'), (126, 'down'), (132, 'down'), (138, 'down'), (144, 'down'), (150, 'down'),
              (156, 'down'), (162, 'down'), (176, 'ok'), (222, 'back'), (234, 'back'), (246, 'ok')],
         capture=[(196, 'R3')], ff=[(262, 335)], osd=[(262, 'FAST FORWARD'), (335, 'NORMAL SPEED')],
         hold=[(5, 30, 'R'), (250, 262, 'R'), (292, 306, 'L')],
         press=[(268, 'Y'), (275, 'Y'), (282, 'Y'), (311, 'Y'), (318, 'Y'), (325, 'Y'), (345, 'Y'), (357, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.5),
    # TAB SIZE: the panel open on DROPS at NORMAL in the Buried Chamber (07's room), a tab or two, shut; the pause
    # menu's SETTINGS > TAB SIZE to LARGE, then LARGER; RESUME, the panel again with the taller tabs, DROPS scrolled
    # and each tab tapped
    dict(k='18', name='Tab size - the panel tabs NORMAL, then LARGER', who='C', room=(0, 2, 16), at=(250, 150),
         tab='drops', open=True, n=360, pause=(88, 213),
         pad=[(98, 'down'), (106, 'down'), (114, 'down'), (124, 'ok'), (136, 'down'), (144, 'down'), (152, 'down'),
              (164, 'ok'), (180, 'ok'), (198, 'back'), (212, 'ok')],
         tabsize=[(164, 1), (180, 2)],
         hold=[(5, 25, 'R'), (228, 248, 'R'), (300, 315, 'L')],
         press=[(35, 'Y'), (47, 'Y'), (59, 'Y'), (253, 'Y'), (265, 'Y'), (277, 'Y'), (289, 'Y'), (320, 'Y'),
                (332, 'Y'), (344, 'Y')],
         layout=[(0, 'wide')],
         page=[('drag', 12, 30) + lowxy(183, 230) + lowxy(183, 120), ('tabn', 42, 'quests'), ('tabn', 60, 'drops'),
               ('tab', 76), ('tab', 225), ('drag', 240, 258) + lowxy(183, 230) + lowxy(183, 110),
               ('tabn', 272, 'quests'), ('tabn', 296, 'mastery'), ('tabn', 320, 'talk'), ('tabn', 342, 'drops')],
         still=0.75),
    # the Europe ROM: the launcher says ROM: EUROPE (CHANGE ROM is where it's picked), CONTINUE into the City of
    # Haze's square, the panel reading Europe's text and RAM: QUESTS, DROPS and a card
    dict(k='19', name='Europe ROM - the launcher, the game and the panel on Europe', who='C', rom='eu',
         room=(1, 0, 19), at=(200, 150), tab='mastery', open=False, n=330, launch=121, pokes=False,
         caption='ROM: EUROPE',
         pad=[(40, 'down'), (50, 'down'), (60, 'down'), (85, 'up'), (95, 'up'), (105, 'up'), (120, 'ok')],
         hold=[(130, 155, 'R'), (200, 225, 'R')],
         press=[(160, 'Y'), (172, 'Y'), (184, 'Y'), (230, 'Y'), (242, 'Y'), (254, 'Y'), (300, 'Y'), (312, 'Y')],
         layout=[(0, 'wide')],
         page=[('tab', 140), ('tabn', 180, 'quests'), ('tabn', 228, 'drops'), ('tap', 262) + CARD[0]],
         still=0.6),
    # RetroAchievements on the Europe ROM in Dark Academy's rain garden: the set's card (loaded as the game started,
    # just before the clip), then the unlock card with RA's badge (staged: the README says so); the pause menu's
    # ACHIEVEMENTS: the recent unlock, LOCKED (RA's badges greyed), UNLOCKED with how many players have each; RESUME
    dict(k='20', name='RetroAchievements - an unlock, then every achievement with its badge', who='C', rom='eu',
         room=(8, 1, 1), at=(330, 150), tab='mastery', open=False, n=420, pause=(228, 379), pokes=False, ra=True,
         cards=[(-60,) + LOAD_CARD, (60,) + UNLOCK_CARD],
         pad=[(238, 'down'), (246, 'down'), (254, 'down'), (264, 'ok'), (284, 'right'), (294, 'down'), (302, 'down'),
              (310, 'down'), (322, 'right'), (332, 'down'), (340, 'down'), (348, 'down'), (356, 'down'),
              (368, 'back'), (378, 'back')],
         hold=[(10, 40, 'R'), (110, 135, 'L'), (385, 405, 'R')],
         press=[(48, 'Y'), (60, 'Y'), (72, 'Y'), (140, 'Y'), (152, 'Y'), (190, 'Y'), (202, 'Y'), (410, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.3),
]

# The 0.34 GIFs (2026-12-06), a clip for each thing the two versions
# brought: 0.33's save state pictures and 0.34's two DROPS settings. GIFs only, numbered on from 20; filmed
# with the 0.33/0.34 driver (the core is the same). SIZZLE_SET=v34, frames in ~/por-work/reel-34. New keys:
#   follow, mark  the panel's Native.followKills() / markHeld() (SETTINGS > HIGHLIGHT LAST KILL / HELD DROPS IN GREEN,
#                 both on in the app; earlier sets were filmed without them)
#   items         made-up held counts over ITEMS for this clip (23: the bag without the Zombie's two drops)
#   slots         a picture may be (clip, frame, 'rb'): as 0.32 stored it (red and blue swapped: the core's a565 took
#                 red from the byte where the screen keeps blue; tests/colour/check33.sh). Every slot picture is
#                 shown at RGB565, as Native.stateShot gives it
# The scenes: 21 Burnt Paradise (6:0:4, MORE 05's room), where 0.32's swap turns the blue curtains orange; 22 Forest of
# Doom's long room on 02's walk, which kills three kinds (Maneating Plant at film frame 64, Moldy Corpses at 188 and
# 244, a Tombstone at 280); 23 City of Haze's square on MORE 02's moves, a Zombie's drop picked up (the take found by
# a search over pre-waits: the game's random draws decide drops; README "0.34")
V34_TITLES = {
    '21': 'Save State Pictures in True Color',
    '22': 'DROPS Jumps to Your Last Kill',
    '23': 'Drops You Already Have Turn Green',
}
# 23's pre-wait: 7 game frames after the warp's settle. A search over waits 0-15 (the clip's moves, the peeks of the
# two nibbles and the kill counts) found the Hobo's Clothes picked up at film frame 92 and the Rotten Meat at 180 for
# waits 5-11 (Zombie kills at 44, 72, 148, 240 for 7); waits 0-4 pick one up at 44 (too soon to read) or none
CITY_WAIT = 7

V34 = [
    # SAVE STATES in the pause menu in Burnt Paradise (6:0:4, MORE 05's room: blue curtains, pink Skeleton Trees):
    # slots 1-3 saved with 0.32 (their pictures with red and blue swapped: slot 1, this room, has orange curtains and
    # blue trees), slot 1 saved over now (SURE?, then the save), its picture in the screen's own colours beside the two
    # old ones for 2.5 s; back, RESUME. First take (Dec 6) showed the new picture 1.6 s: too short to compare
    dict(k='21', name='Save states - pictures in the right colors, saved over a 0.32 slot', who='C', room=(6, 0, 4),
         at=(200, 150), tab='mastery', open=False, n=300, pause=(66, 242),
         pad=[(80, 'down'), (90, 'down'), (102, 'ok'), (140, 'ok'), (154, 'ok'), (228, 'back'), (241, 'ok')],
         slots={1: ('DEC 5 21:47', ('21', 34, 'rb')), 2: ('DEC 5 19:02', ('22', 150, 'rb')),
                3: ('DEC 4 23:15', ('23', 60, 'rb'))},
         hold=[(6, 34, 'R'), (246, 276, 'R')],
         press=[(40, 'Y'), (52, 'Y'), (282, 'Y'), (294, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.6),
    # HIGHLIGHT LAST KILL: DROPS open at the top of Forest of Doom's 18 kinds; Jonathan's whip kills a Maneating Plant
    # and the list goes to its card (gold, LAST KILL in the text box); a finger scrolls back up and picks another card;
    # a Moldy Corpse killed, the list goes to its card; a Tombstone, the same
    dict(k='22', name='Last kill - DROPS goes to the enemy you just killed', who='J', room=(7, 0, 9),
         at=(470, 150), tab='drops', open=True, follow=True, mark=True, n=330,
         hold=[(10, 40, 'R'), (90, 140, 'R'), (195, 235, 'R')],
         press=[(45, 'Y'), (60, 'Y'), (75, 'Y'), (145, 'Y'), (160, 'Y'), (175, 'Y'), (240, 'Y'), (255, 'Y'),
                (270, 'Y'), (285, 'Y'), (300, 'Y')],
         layout=[(0, 'wide')],
         page=[('drag', 112, 128) + lowxy(183, 100) + lowxy(183, 235), ('tap', 140) + lowxy(183, 150)],
         still=0.25),
    # HELD DROPS IN GREEN: City of Haze's Zombies; DROPS open, every drop this file holds in green but the Zombie's two
    # (made up: the bag without Rotten Meat and Hobo's Clothes); a Zombie drops one, Charlotte walks over it, and its
    # name turns green; later the other. No Amanita either: with ITEMS' two (Poison vs. Poison accepted) the game
    # checks quests at a pickup, and the first take had "Quest Successful! Poison vs. Poison" over the first pickup.
    # Without it the draws after the first pickup went otherwise: Hobo's Clothes at film frame 92, Rotten Meat at 264
    # (not 180), so the clip runs to 336 for the second green to stay 2 s
    dict(k='23', name='Held drops - a Zombie drop picked up turns green', who='C', room=(1, 0, 19),
         at=(200, 150), tab='drops', open=True, follow=True, mark=True, items={72: 0, 171: 0, 71: 0}, n=336,
         pre=['run %d' % CITY_WAIT] if CITY_WAIT else [],
         hold=[(10, 35, 'R'), (85, 115, 'R'), (170, 200, 'R')],
         press=[(40, 'Y'), (52, 'Y'), (64, 'Y'), (76, 'Y'), (120, 'Y'), (132, 'Y'), (144, 'Y'), (156, 'Y'),
                (205, 'Y'), (217, 'Y'), (229, 'Y'), (241, 'Y'), (253, 'Y'), (265, 'Y'), (290, 'Y'), (302, 'Y'),
                (314, 'Y')],
         layout=[(0, 'wide')], page=[], still=0.6),
]

# The 0.39 boss GIF (2026-12-10): BOSS HELP, from its row in the menu to the fight: the HP bar alone,
# the plate that hides the hint, the hint open. A box at the upper left says which of the setting's values is
# on. One 20 s take, numbered on from 23; filmed with 0.41's driver (the newest build: its app
# pages are 0.39's for all of this). SIZZLE_SET=v39, frames in ~/por-work/reel-39. New keys:
#   pause       a list of (f0, f1): two pause menus in one take
#   bosshelp    [(f, n)]: SETTINGS > BOSS HELP from film frame f (0 HP BAR AND HINTS, 1 HP BAR ONLY, 2 OFF; the pref
#               bossHelp), the first its value as the clip starts; menu.py checks the menu's presses give these
#   boss        True: the bars over the game and the panel's boss page, from the real BossWatch and BossBars on the
#               PC's JVM fed game.py's RAM (bossfilm.py, BossFilm.java); compose.py draws the bars as ScreenView does
#   caption     'bosshelp': the reel's plate names BOSS HELP's value, over the pause menu too
#   page        ('hit', f, name): a tap on the page's named tap area (__test.hits: 'hint', the TAP FOR HINT plate)
# The scene: the Werewolf in 13th Street (2:2:20, tests/boss/mkdumps.py's room and start), his beaten bit (0x100 of
# the boss flags 0x021119DC, 0x00F9FFFE in this save) cleared so the warp starts the fight. He drops in once the
# player walks up to x 161 or so, lands about 64 film frames later, stands until about 146 film frames after the
# drop (his slot's flags 0x80), then fights (0xC2) and loses 216 a hit. The first take (Dec 10) walked in after the
# first RESUME: all that idle fell in the HP BAR ONLY part, no hit until after the second menu (and a wait before the
# walk changed nothing). So the walk is before filming (`pre`, Charlotte, then X hands over to Jonathan: 94 game
# frames), timed so he starts about 70 film frames after the first RESUME. Jonathan swings every 10 film frames,
# every 12 after the second menu, so the Werewolf lives to the end.
WEREWOLF = dict(room=(2, 2, 20), setup=['poke 0x021119DD 0xFE 1', 'peek 0x021119DC 4'], pre=['run 48 R', 'run 58'])
# Dullahan in City of Haze (1:2:11), 600 HP, beaten bit 0x02 (0x021119DC's low byte 0xFE in this save)
DULLAHAN = dict(room=(1, 2, 11), at=(64, 150), setup=['poke 0x021119DC 0xFC 1', 'peek 0x021119DC 4'],
                pre=['run 760'])
BOSS_HELP_NAME = {0: 'HP BAR AND HINTS', 1: 'HP BAR ONLY', 2: 'OFF'}
V39_TITLES = {
    '24': 'Boss HP Bars, and a Hint When You Want It',
    '25': 'Boss HP Bars and Hints: Dullahan',
}
V39 = [
    # The pause menu over the fight's first frame: SETTINGS > BOSS HELP from OFF through HP BAR AND HINTS to HP BAR ONLY,
    # BACK twice (the second resumes). The app reads the paused game while the menu is up (bossfilm.py), so the bar is
    # at the top right, full, as play goes on; the Werewolf fights and Jonathan whips him: the bar drops, a pale stretch
    # after each hit. The panel stays shut (HP BAR ONLY leaves it alone). The pause menu again: BOSS HELP to OFF (the
    # bar cleared under the menu), then HP BAR AND HINTS (it fills again); BACK twice. The panel slides out by itself
    # as the boss page (no tabs): BOSS FIGHT, the Werewolf's card, TAP FOR HINT. A finger taps it: HOW TO WIN shows
    dict(k='24', name='Boss help - the options, HP bar only, the hint before and after a tap', who='J', **WEREWOLF,
         at=(64, 150), tab='drops', open=False, n=600, boss=True, caption='bosshelp', pokes=False,
         pause=[(0, 125), (300, 400)],
         pad=[(8, 'down'), (14, 'down'), (20, 'down'), (28, 'ok'), (36, 'down'), (42, 'down'), (48, 'down'),
              (54, 'down'), (70, 'ok'), (96, 'ok'), (112, 'back'), (124, 'back'),
              (308, 'down'), (314, 'down'), (320, 'down'), (328, 'ok'), (336, 'down'), (342, 'down'), (348, 'down'),
              (354, 'down'), (368, 'ok'), (380, 'ok'), (390, 'back'), (399, 'back')],
         bosshelp=[(0, 2), (70, 0), (96, 1), (368, 2), (380, 0)],
         hold=[],
         press=[(f, 'Y') for f in range(150, 300, 10)] + [(f, 'Y') for f in range(404, 600, 12)],
         layout=[(0, 'wide')], page=[('hit', 474, 'hint')], still=0.9),
    # The same with Dullahan, whose fight every player meets
    # early on: City of Haze, the first boss (tests/boss/mkdumps.py's room and start)
    dict(k='25', name='Boss help with Dullahan - the options, HP bar only, the hint before and after a tap', who='J',
         **DULLAHAN, tab='drops', open=False, n=600, boss=True, caption='bosshelp', pokes=False,
         pause=[(0, 125), (300, 400)],
         pad=[(8, 'down'), (14, 'down'), (20, 'down'), (28, 'ok'), (36, 'down'), (42, 'down'), (48, 'down'),
              (54, 'down'), (70, 'ok'), (96, 'ok'), (112, 'back'), (124, 'back'),
              (308, 'down'), (314, 'down'), (320, 'down'), (328, 'ok'), (336, 'down'), (342, 'down'), (348, 'down'),
              (354, 'down'), (368, 'ok'), (380, 'ok'), (390, 'back'), (399, 'back')],
         bosshelp=[(0, 2), (70, 0), (96, 1), (368, 2), (380, 0)],
         hold=[(128, 142, 'R')], press=[(f, 'Y') for f in (160, 230, 500)],
         layout=[(0, 'wide')], page=[('hit', 474, 'hint')], still=0.9),
]

# The all-features reel (2026-12-10), a GIF and a still of each clip
# and one MP4 for the reel they make: every feature of 0.42 in one reel, refilmed with 0.42's
# driver, menu and panel (every reel before 0.32 has the old 2D colours). Each clip a GIF and a still PNG (reel.py
# gifstill), the reel one MP4 (reel.py reel). The clips come from the sets above, renumbered in the order a player meets
# the features; the earlier titles where the feature is the same, new ones for the rest. SIZZLE_SET=all
# (VERSION 0.42), frames in ~/por-work/reel-42. What 0.42 changes in them:
#   - the launcher lists SAVE FILE (0.37) above CHANGE ROM: 01's and 20's paths down take one more step
#   - SETTINGS > LINK PANEL (0.38) holds TAB SIZE: 14 goes through it
#   - TALK (13) is MORE's take in the Nation of Fools: in a boss fight (the first reel's Astarte) the panel is the boss
#     page since 0.39, with no tabs
#   - HIGHLIGHT LAST KILL and HELD DROPS IN GREEN on in every clip (the app's defaults since 0.34), but HIGHLIGHT LAST
#     KILL off in 07 and 14, where a finger scrolls DROPS while enemies die (a kill would take the list away from it)
#   - R2 in WIDE puts the game on the lower display at 4:3, filling it (0.36; compose.py)
#   - the app's boss reader runs in Dullahan's fight (15) and THE END (22, Dracula just beaten), bossfilm.py
#   - 19 is new: SAVE FILE (0.37) in the launcher, `says` (below)
# New key:
#   says    [(f, message, info)]: the app's answer to the menu at film frame f (MainActivity.sayMenu: say(), then
#           refresh(), which reads Host.info again), the stand-in's info first updated with `info` (a dict, or None).
#           19's: IMPORT SAVE FILE's file picker is Android's own and isn't filmed; its answer for the project folder's
#           Action Replay save 18639 (games in slots 2 and 5, read from the file as SaveFile.read reads it), then
#           EXPORT's answer
ALL_TITLES = {
    '01': TITLES['01'], '02': TITLES['02'], '03': TITLES['03'], '04': TITLES['04'], '05': TITLES['05'],
    '06': TITLES['06'], '07': TITLES['07'], '08': V34_TITLES['22'], '09': V34_TITLES['23'], '10': TITLES['08'],
    '11': TITLES['09'], '12': TITLES['10'], '13': TITLES['11'], '14': NEW_TITLES['18'], '15': V39_TITLES['24'],
    '16': TITLES['12'], '17': NEW_TITLES['14'], '18': NEW_TITLES['17'], '19': 'Import and Export Your Save File',
    '20': NEW_TITLES['19'], '21': NEW_TITLES['20'], '22': TITLES['13'],
}
# the save SAVE FILE shows in use: the 1000% file (its SELECT DATA flags 01 in all six slots), its date made up
SAVE_FILE = {'has': True, 'date': 'DEC 8 22:51', 'games': 'GAMES IN ALL SIX SLOTS'}
SAVE_IMPORTED = {'has': True, 'date': 'DEC 10 20:14', 'games': 'GAMES IN SLOTS 2 AND 5',
                 'back': 'DEC 8 22:51', 'backGames': 'GAMES IN ALL SIX SLOTS'}


def _re(c, k, **kw):
    d = dict(c)
    d.update(k=k, **kw)
    return d


ALL = [
    # 01: 0.19's launcher take, one more down to SETTINGS (CONTINUE, START GAME, SAVE STATES, SAVE FILE, CHANGE ROM,
    # SETTINGS, EXIT)
    _re(CLIPS[0], '01', pad=[(20, 'down'), (33, 'down'), (46, 'down'), (59, 'down'), (72, 'down'), (88, 'ok'),
                             (110, 'ok'), (132, 'ok'), (154, 'ok'), (176, 'ok'), (198, 'ok'),
                             (215, 'down'), (230, 'ok'), (248, 'ok'), (266, 'ok'), (282, 'back'), (298, 'ok')]),
    _re(CLIPS[1], '02'), _re(CLIPS[2], '03'), _re(CLIPS[3], '04'), _re(CLIPS[4], '05'), _re(CLIPS[5], '06'),
    _re(CLIPS[6], '07', follow=False),
    _re(V34[1], '08'), _re(V34[2], '09'),
    _re(CLIPS[7], '10'), _re(CLIPS[8], '11'), _re(CLIPS[9], '12'),
    _re(MORE[10], '13'),
    # 14: TAB SIZE is on SETTINGS > LINK PANEL since 0.38: SETTINGS, down to LINK PANEL, TAB SIZE twice, back to
    # SETTINGS, back to the menu, RESUME
    _re(NEW[2], '14', follow=False,
        pad=[(98, 'down'), (106, 'down'), (114, 'down'), (124, 'ok'), (134, 'down'), (142, 'down'), (150, 'down'),
             (160, 'ok'), (170, 'ok'), (184, 'ok'), (196, 'back'), (204, 'back'), (212, 'ok')],
        tabsize=[(170, 1), (184, 2)]),
    _re(V39[1], '15', name='Boss help - Dullahan, the options, HP bar only, the hint before and after a tap'),
    _re(CLIPS[11], '16', slots={1: ('DEC 9 21:14', ('02', 120)), 2: ('DEC 10 08:03', ('07', 40))}),
    _re(NEW[0], '17'), _re(NEW[1], '18'),
    # 19: SAVE FILE (0.37) in the launcher: the page (the save in use, what IMPORT takes), IMPORT (Android's picker not
    # filmed), the app's answer and the page's new PUT BACK row, EXPORT and its answer, BACK; CONTINUE now asks first
    # (its state holds the old save), START GAME instead. All menu: the game would start at its title screen
    dict(k='19', name='Save file - import an Action Replay save, export, then what CONTINUE asks', who=None, room=None,
         tab='mastery', open=False, n=400, launch=400,
         pad=[(20, 'down'), (30, 'down'), (40, 'down'), (55, 'ok'), (100, 'ok'), (196, 'down'), (210, 'ok'),
              (270, 'back'), (283, 'up'), (293, 'up'), (303, 'up'), (316, 'ok'), (376, 'down'), (399, 'ok')],
         says=[(108, 'CHECKING THE SAVE FILE...', None),
               (124, 'SAVE FILE IMPORTED (ACTION REPLAY .DUC, GAMES IN SLOTS 2 AND 5). CHOOSE START GAME TO PLAY IT'
                     ' · THE ONE IT REPLACED IS KEPT', {'saveFile': SAVE_IMPORTED, 'continueOld': True}),
               (222, 'SAVE FILE EXPORTED: A RAW .SAV (64 KB) THAT OTHER EMULATORS TAKE', None)],
         hold=[], press=[], layout=[(0, 'wide')], page=[], still=0.4),
    # 20: the Europe ROM, the launcher's path down to CHANGE ROM and back one longer (SAVE FILE)
    _re(NEW[3], '20', pad=[(34, 'down'), (42, 'down'), (50, 'down'), (58, 'down'), (84, 'up'), (92, 'up'), (100, 'up'),
                           (108, 'up'), (120, 'ok')]),
    _re(NEW[4], '21'),
    _re(CLIPS[12], '22', boss=True),
]
for _c in ALL:
    _c.setdefault('follow', True)   # SETTINGS > LINK PANEL's two DROPS settings, on as the app starts
    _c.setdefault('mark', True)

# The one-screen GIF (2026-12-11), for two features that had no GIF yet, 0.40's one-screen
# devices and 0.36's WIDE fitted to the screen's shape: the app on a single 960 x 640 display, the Konkr's, as
# MainActivity lays it out there (no second display: WIDE SINGLE SCREEN by default; wideFit(960, 640) = 16, WIDE at 3:2;
# panelScale() = 640 / 320 = 2, the drawer max(DOMINUS's 384, 256 x 2) = 512 px, 256 x 320 page pixels). Filmed with the
# PC driver at wide 16 and 0.43's menu and panel, not on the Konkr. SIZZLE_SET=one (VERSION 0.43), frames in
# ~/por-work/reel-one, reel.py gif. New keys and modes:
#   device  'konkr': one display, ONE_SCREEN's size; the launcher says ONE SCREEN and SCREENS: WIDE SINGLE SCREEN 3:2
#           (menu.py), the panel's view 'konkr' (512 x 640, Native.minScale 2), compose.py writes only g%04d.png
#   wide    the driver's WIDE width (43 when not given): 16 here, one of the room scan's widths
#   layout  'konkr' (the 3:2 game filling the screen, the drawer sliding in over its right, the tab on the drawer's
#           edge) and 'konkrswap' (R2 there: the map in the game's place, filling the screen's height)
#   page    ('cardn', f, i): a tap on the i-th DROPS card on show, top down (__test.hits)
ONE_SCREEN = (960, 640)
ONE_TITLES = {'26': '3:2 Wide Rendering on One-Screen Handhelds'}
ONE = [
    # the launcher at 960 x 640 (ONE SCREEN at its foot): up twice to SETTINGS (CONTINUE, START GAME, SAVE STATES, SAVE
    # FILE, CHANGE ROM, SETTINGS, EXIT; the list wraps), its first row SCREENS: WIDE SINGLE SCREEN 3:2, back, CONTINUE
    # into the City of Haze's square; Charlotte walks and attacks at 3:2, the pull tab opens the drawer (QUESTS, DROPS,
    # a card), R2 shows the map in the game's place and R2 brings the game back, the tab shuts the drawer
    dict(k='26', name='One screen - WIDE at 3-2 on a 960 x 640 handheld, the Link panel in a drawer', who='C',
         device='konkr', wide=16, room=(1, 0, 19), at=(150, 150), tab='mastery', open=False, n=480, launch=119,
         follow=True, mark=True,
         pad=[(22, 'up'), (32, 'up'), (44, 'ok'), (96, 'back'), (118, 'ok')],
         hold=[(128, 162, 'R'), (442, 470, 'L')],
         press=[(166, 'Y'), (178, 'Y'), (452, 'Y'), (464, 'Y')],
         layout=[(0, 'konkr'), (330, 'konkrswap'), (382, 'konkr')],
         # the card tapped is the second: HIGHLIGHT LAST KILL has the first (the Zombie, killed at 178) picked, and a
         # tap on a picked card puts it down
         page=[('tab', 190), ('tabn', 228, 'quests'), ('tabn', 262, 'drops'), ('cardn', 292, 1), ('tab', 420)],
         still=0.5),
]

# The 0.59 GIFs (2026-12-19), one for each of three features,
# 10 s long: 0.56's other modes (the panel's RUN, ENEMIES and MAP; the Sisters by
# pad) and 0.57's signing pad over the whole display. GIFs only, numbered on from 26. SIZZLE_SET=v59 (VERSION 0.59), frames
# in ~/por-work/reel-59, the states tests/altmode's (~/por-work/alt/root) and THE END's. New keys:
#   kept     what the app had kept before the clip, as RunWatch.save writes it: "B|1h|total|boss bit=time,..." the best run
#            of a mode, "R|1:3|-1|...|" the run so far (mode:slot); times in the game's frames, all made up (kept_runs).
#            runfilm.py gives them to the app's own RunWatch over the take's RAM, whose answers are the page's Native.run()
#   aim, rkey, leads   the Sisters by pad: the right stick, R and who leads (sister.py); the touches are SisterCursor's,
#            the ring over the game as ScreenView.drawCursor has it, and the reel's own cue for the stick and R
#   maps     each map's share in percent (the game's order: the castle, City of Haze, 13th Street, Sandy Grave, Forgotten
#            City, Nation of Fools, Burnt Paradise, Forest of Doom, Dark Academy, Nest of Evil), made up: game.py clears
#            the rest of the state's explored tiles, eight at a time, before the warp
#   keep     colours (RRGGBB) the GIF's 224 must have: the palette is made from what moves, so a still page's green or red
#            can be lost to a busy scene (27's "ahead" times came out olive); duo_reel.py's gif only
#   full     True: the page has the app's 0.54-0.57 calls for THE END (saveCards, signedCards, goneCards, panelFull): no
#            CARDS button, and the pad takes the whole display the panel is on
#   dpr      the page's devicePixelRatio (1 when not given, as every set before): the pad's plates are 48 dp tall and its
#            pen about 4 dp, so 29 has the Duo's upper display's 2.31 (endtest.py PADS; 768 / 332 keeps whole pixels)
#   page     ('field', f): a tap on THE END card's signature field
V59_TITLES = {
    '27': 'A Run Clock with Boss Splits in the Extra Modes',
    '28': "Play the Sisters' Mode on a Controller",
    '29': 'Sign Your Card on the Whole Screen',
}


def hms(t):
    """'1:03:41' in the game's clock (60 a second)"""
    v = 0
    for p in t.split(':'):
        v = v * 60 + int(p)
    return v * 60


def kept_runs(mode, diff, slot, run, best, total):
    """RunWatch.save's lines for a made-up run so far and a made-up best, by boss bit"""
    line = lambda d: ','.join('%d=%d' % (b, hms(t)) for b, t in d.items())
    return 'B|%d%s|%d|%s\nR|%d:%d|-1|%s|\n' % (mode, diff, hms(total), line(best), mode, slot, line(run))


def curve(pts, n=7):
    """a pen's line through the points (Catmull-Rom), n steps between two"""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


# a made-up signature for the whole screen: "Morris" (the game's hero, not anyone's own), written in one go, the dot, a flourish
SIGNATURE3 = [
    curve([(0.14, 0.66), (0.165, 0.44), (0.195, 0.20), (0.215, 0.36), (0.235, 0.58), (0.265, 0.36), (0.292, 0.20), (0.305, 0.42),
           (0.318, 0.62), (0.338, 0.64), (0.362, 0.50), (0.388, 0.42), (0.405, 0.50), (0.398, 0.62), (0.376, 0.65), (0.362, 0.55),
           (0.385, 0.45), (0.425, 0.47), (0.448, 0.40), (0.462, 0.45), (0.478, 0.47), (0.476, 0.60), (0.492, 0.65), (0.516, 0.52),
           (0.532, 0.40), (0.546, 0.45), (0.562, 0.47), (0.560, 0.60), (0.578, 0.65), (0.604, 0.53), (0.618, 0.43), (0.614, 0.58),
           (0.632, 0.65), (0.660, 0.52), (0.682, 0.40), (0.690, 0.50), (0.704, 0.60), (0.684, 0.66), (0.664, 0.62), (0.700, 0.64),
           (0.750, 0.56)]),
    [(0.622, 0.31), (0.626, 0.315)],
    curve([(0.78, 0.74), (0.60, 0.79), (0.40, 0.82), (0.22, 0.82), (0.17, 0.78), (0.30, 0.76), (0.52, 0.80), (0.84, 0.84)]),
]

V59 = [
    # The extra modes' LINK pages: Richter and Maria's mode (hard), 13th Street's Werewolf (2:2:20, V39's 24) with the panel
    # open on RUN: the game's clock running, the bosses beaten so far with their times, ahead of the best in green or behind
    # it in red. BOSS HELP at HP BAR ONLY (under HP BAR AND HINTS the fight has the panel). Richter's whip finishes the
    # Werewolf, his split comes in; a finger taps ENEMIES, then MAP. Made up before the warp: the clock (the state's own
    # isn't shown), the bosses beaten (bits 1-7, 16 and 13, so his and the later ones are still to come), the maps
    # explored (the state has every map full) and his HP, cut so he falls about 3 s in
    dict(k='27', name="Extra modes - Richter's run on the clock, a boss split, ENEMIES and MAP", who=None, room=(2, 2, 20),
         at=(64, 150), src='~/por-work/alt/root', load=3, pokes=False, tab='mastery', open=True, boss=True, bosshelp=[(0, 1)],
         setup=['poke 0x021119DC 0x000120FE 4', 'poke 0x021119E0 0x%X 4' % hms('1:02:38')],
         pre=['run 90 R', 'run 150', 'poke 0x02100C48 0x19A 2'],
         maps=(78, 92, 55, 88, 0, 84, 0, 81, 0, 0),
         kept=kept_runs(1, 'h', 3,
                        {1: '4:12', 2: '8:47', 4: '15:20', 3: '19:05', 7: '25:33', 5: '33:10', 6: '40:26', 16: '47:58',
                         13: '53:12'},
                        {1: '4:31', 2: '8:58', 4: '14:52', 3: '18:49', 7: '25:46', 5: '33:52', 6: '41:30', 16: '47:41',
                         13: '53:50', 8: '1:03:41', 9: '1:11:08', 10: '1:17:20', 11: '1:24:45', 14: '1:32:10',
                         15: '1:38:26', 17: '1:47:55', 18: '1:52:37'}, '1:52:37'),
         hold=[(0, 16, 'R')], press=[(f, 'Y') for f in range(18, 140, 10)], layout=[(0, 'wide')],
         page=[('tabn', 172, 'foes'), ('tabn', 236, 'map')], keep=('78D088', '62A873', '4A785A', 'E06058', 'A84A4C'), still=0.5),
    # The Sisters by pad, in Dark Academy (8:0:3): Stella's gold ring goes where the right stick pushes it; R with the stick
    # still is a stroke across the Ghouls, R held and the stick over a long cut; X swaps the two, and Loretta's blue ring
    # holds her ice on the Vapula until it falls. The app's own OSD as it starts; the panel open on RUN, whose foot says the
    # same; the stick and R at the upper left are the reel's. X before filming: the state has Loretta in the lead. Made up:
    # the clock, the bosses beaten, the maps, and the Vapula's HP (600 for its 420, so it lasts through Loretta's part)
    dict(k='28', name='The Sisters on a controller - the right stick aims, R touches', who=None, room=(8, 0, 3), at=(170, 110),
         src='~/por-work/alt/root', load=2, pokes=False, tab='mastery', open=True,
         setup=['poke 0x021119DC 0x000103FE 4', 'poke 0x021119E0 0x%X 4' % hms('1:08:24')],
         pre=['tap X 4', 'poke 0x02100AE8 0x258 2', 'run 90'],
         maps=(80, 90, 86, 89, 0, 82, 0, 77, 61, 0),
         kept=kept_runs(2, 'h', 2,
                        {1: '3:50', 2: '8:21', 4: '14:37', 3: '18:30', 7: '26:02', 5: '34:40', 6: '41:15', 16: '49:07',
                         8: '58:20', 9: '1:06:31'},
                        {1: '4:05', 2: '8:14', 4: '14:59', 3: '18:42', 7: '25:30', 5: '34:58', 6: '42:20', 16: '49:40',
                         8: '58:02', 9: '1:06:55', 10: '1:13:33', 11: '1:20:10', 17: '1:31:48', 18: '1:36:05'}, '1:36:05'),
         osd=[(4, 'RIGHT STICK AIMS, R TOUCHES')], leads=[(0, 2), (121, 3)],
         aim=[(3, 66, 64), (15, 128, 154), (20, 136, 154), (23, None, None), (36, 119, 154), (40, None, None),
              (54, 233, 143), (66, 160, 154), (74, None, None), (84, 226, 140), (97, None, None),
              (134, 214, 138), (172, 226, 118), (196, 204, 146)],
         rkey=[(26, 29), (43, 46), (54, 65), (77, 80), (84, 95), (106, 109), (150, 161), (176, 187), (202, 213)],
         hold=[], press=[(120, 'X')], layout=[(0, 'wide')], page=[], still=0.2),
    # THE END's card signed on the whole screen, in DOMINUS, where the field grows most (4.2 times; 2.5 in WIDE SINGLE
    # SCREEN, 1.2 in WIDE, whose lower display the panel nearly fills): the card in its column beside the epilogue, TAP TO
    # SIGN, the pad over the whole upper display, a made-up signature, SAVE, and the card with it. MORE's 13 is the same
    # card signed as before 0.54, in the small field
    dict(k='29', name='The End card - the signing field fills the whole screen', who=None, room=None, tab='mastery', open=False,
         src='~/por-work/end/dumps/root', load=6, pre=ending_pre() + ['run 88'], pokes=False, full=True, dpr=768 / 332,
         hold=[], press=[(150, 'A'), (262, 'A')], layout=[(0, 'dominus')],
         page=[('field', 48), ('sig', 68, 170, SIGNATURE3), ('btn', 192, 'save')], still=0.6),
]

# The 0.64 patch notes (2026-12-22): what 0.64 has that v0.62, the release before it on GitHub,
# hadn't. One GIF of eight titled clips,
# put together by reel64.py (Secret of Mana Dual's reel53.py's look: DUAL v0.64 / Patch Notes, a title between the screens, a
# small box naming the kind). SIZZLE_SET=v64, frames in ~/por-work/reel-64. All at the Duo's lower density (dpr 2), HIGHLIGHT LAST
# KILL and HELD DROPS IN GREEN on (the app's defaults). `page` coordinates are CSS pixels here (550 x 480). New keys:
#   quests   {q: bits}: this clip's own quest states over QUESTS (as `items` over ITEMS)
#   plan     True: TRACK's target counted as the app counts it: its own TargetWatch on the PC's JVM over the take's RAM
#            (PlanFilm.java, run by panel.py when the page hands a target over), given back to the page (Native.plan) and
#            drawn over the game as ScreenView.drawPin does (compose.py)
#   page     ('questn', f, i): a tap on the i-th row of QUESTS' list on show, from the top
V64_TITLES = {
    '30': 'Fixed: scenery in REWIND',
    '31': 'Quests in four views',
    '32': 'A full page for each quest',
    '33': 'One big card in DROPS',
    '34': 'TRACK right from DROPS',
    '35': 'Filter for drops you need',
    '36': 'Pink Q: a quest needs it',
    '37': 'Icons on the tabs',
}
_V = dict(layout=[(0, 'wide')], dpr=2, follow=True, mark=True, plan=True, still=0.5)
V64 = [
    # 0.63's fix, in Sandy Grave's tomb hall (3:1:15): Jonathan whips the Red Skeletons to bones, then L3 & X held takes him back
    # in WIDE, the sides drawn all through (0.24-0.62 left them black on every held frame: 14 had to be filmed in SWAPPED)
    dict(_V, k='30', name='Rewind in WIDE keeps its scenery', who='J', room=(3, 1, 15), at=(240, 150), tab='mastery', open=False,
         n=215, rewind=[(130, 188)], hold=[(6, 60, 'R')],
         press=[(66, 'Y'), (78, 'Y'), (90, 'Y'), (102, 'Y'), (114, 'Y')], page=[]),
    # QUESTS in Forest of Doom (7:0:9), where three accepted quests have something to do: ACTIVE, IN THIS AREA, READY, ALL
    dict(_V, k='31', name='QUESTS - the four views', who='C', room=(7, 0, 9), at=(900, 150), tab='quests', open=True, n=180,
         quests={25: 3, 11: 7}, items={70: 0, 71: 0}, hold=[(8, 24, 'L')], press=[(f, 'Y') for f in range(30, 175, 14)],
         page=[('hit', 30, 'qview:here'), ('hit', 78, 'qview:ready'), ('hit', 116, 'qview:list')]),
    # a quest's page in 13th Street (2:2:16): The Gambler, its five cards with who drops them and where; a finger scrolls to the
    # reward; BACK
    dict(_V, k='32', name='QUESTS - a quest\'s own page', who='C', room=(2, 2, 16), at=(300, 150), tab='quests', open=True, n=180,
         items={71: 0}, hold=[(8, 24, 'R')], press=[(f, 'Y') for f in range(34, 175, 14)],
         page=[('questn', 26, 3), ('drag', 78, 104, 300, 330, 300, 150), ('hit', 140, 'quest:back')]),
    # DROPS in the Buried Chamber (0:2:16): a kill goes on the large card; then a row tapped, its page, BACK: on the large card
    dict(_V, k='33', name='DROPS - one large card, the others in rows', who='C', room=(0, 2, 16), at=(250, 150), tab='drops', open=True,
         n=240, hold=[(20, 50, 'R')], press=[(f, 'Y') for f in range(56, 235, 12)],
         page=[('cardn', 150, 5), ('hit', 190, 'enemy:back')]),
    # TRACK on DROPS' large card in City of Haze's square (V34's 23, its moves and its bag: a Zombie drops the Hobo's Clothes,
    # picked up at film frame 92): tracked at 24, four kills counted over the game, then GOT ONE
    dict(_V, k='34', name='DROPS - TRACK on the large card, counted over the game', who='C', room=(1, 0, 19), at=(200, 150),
         tab='drops', open=True, n=210, items={72: 0, 171: 0, 71: 0}, pre=['run %d' % CITY_WAIT],
         hold=[(10, 35, 'R'), (85, 115, 'R'), (170, 200, 'R')],
         press=[(40, 'Y'), (52, 'Y'), (64, 'Y'), (76, 'Y'), (120, 'Y'), (132, 'Y'), (144, 'Y'), (156, 'Y'), (205, 'Y')],
         page=[('hit', 24, 'quick:171')]),
    # FILTER in the Nation of Fools (5:0:28): all, QUEST ONLY (The Gambler's Diamond and Joker), MISSING (those and three
    # pieces of clothing taken out of the bag). No Amanita from here on (71): with it Poison vs. Poison is done as the clip runs
    dict(_V, k='35', name='DROPS - FILTER, quest drops and missing drops', who='J', room=(5, 0, 28), at=(250, 150), tab='drops', open=True,
         n=180, items={85: 0, 88: 0, 71: 0, 203: 0, 217: 0, 244: 0}, hold=[(8, 26, 'L')], press=[(f, 'Y') for f in range(34, 175, 14)],
         page=[('hit', 40, 'drops:filter'), ('hit', 95, 'drops:filter')]),
    # the pink Q in Burnt Paradise (6:0:4), the Yoricks overhead: the Spade (The Gambler) and the New York Steak (Build Your
    # Strength 2) marked in the rows; the Gorgon's page, BACK, its large card with Q x1
    dict(_V, k='36', name='DROPS - the pink Q on drops a quest needs', who='C', room=(6, 0, 4), at=(200, 150), tab='drops', open=True, n=200,
         quests={26: 3}, items={84: 0, 12: 0, 71: 0}, hold=[(8, 30, 'R')], press=[(f, 'Y') for f in range(40, 195, 14)],
         page=[('cardn', 50, 5), ('hit', 100, 'enemy:back')]),
    # the tab icons, a page each, in the Nest of Evil (9:0:42), Jonathan among the Cave Trolls (Dark Academy's rain, tried first,
    # took half the GIF's size)
    dict(_V, k='37', name='The tabs - an icon on each', who='J', room=(9, 0, 42), at=(420, 150), tab='mastery', open=True, n=170, items={71: 0},
         hold=[(10, 30, 'L')], press=[(f, 'Y') for f in range(40, 165, 12)],
         page=[('tabn', 32, 'quests'), ('tabn', 64, 'drops'), ('tabn', 96, 'talk'), ('tabn', 136, 'mastery')]),
]

MAIN = CLIPS
if os.environ.get('SIZZLE_SET') == 'more':
    CLIPS, VERSION = MORE, '0.20'
elif os.environ.get('SIZZLE_SET') == 'new':
    CLIPS, VERSION, TITLES = NEW, '0.31', NEW_TITLES
elif os.environ.get('SIZZLE_SET') == 'v34':
    CLIPS, VERSION, TITLES = V34, '0.34', V34_TITLES
elif os.environ.get('SIZZLE_SET') == 'v39':
    CLIPS, VERSION, TITLES = V39, '0.41', V39_TITLES
elif os.environ.get('SIZZLE_SET') == 'all':
    CLIPS, VERSION, TITLES = ALL, '0.42', ALL_TITLES
elif os.environ.get('SIZZLE_SET') == 'one':
    CLIPS, VERSION, TITLES = ONE, '0.43', ONE_TITLES
elif os.environ.get('SIZZLE_SET') == 'v59':
    CLIPS, VERSION, TITLES = V59, '0.59', V59_TITLES
elif os.environ.get('SIZZLE_SET') == 'v64':
    CLIPS, VERSION, TITLES = V64, '0.64', V64_TITLES
OVERVIEW = 'png' if os.environ.get('SIZZLE_SET') == 'all' else 'jpg'   # the all-features reel: PNG and GIF only


def n_of(c):
    return c.get('n', N)


def pauses(c):
    """the clip's pause menus as a list of (f0, f1): `pause` is one, or a list of them"""
    p = c.get('pause')
    if p is None:
        return []
    return [tuple(x) for x in p] if isinstance(p[0], (tuple, list)) else [tuple(p)]


def gframe(c, f):
    """the game frame (game.py's film-frame numbering) shown at film frame f: None before the launcher's
    CONTINUE, the paused one under a pause menu"""
    if 'launch' in c:
        return None if f < c['launch'] else f - c['launch']
    gone = 0
    for f0, f1 in pauses(c):
        if f < f0:
            break
        if f < f1:
            return max(0, f0 - 1 - gone)
        gone += f1 - f0
    return f - gone


def gcount(c):
    n = n_of(c)
    if 'launch' in c:
        return n - c['launch']
    return n - sum(f1 - f0 for f0, f1 in pauses(c))


def film_of(c, g):
    """the film frame at which game frame g is filmed (the inverse of gframe outside the menus)"""
    if 'launch' in c:
        return g + c['launch']
    gone = 0
    for f0, f1 in pauses(c):
        if g + gone < f0:
            break
        gone += f1 - f0
    return g + gone


def menu_shown(c, f):
    if 'launch' in c:
        return f < c['launch']
    return any(f0 <= f < f1 for f0, f1 in pauses(c))


def bosshelp_at(c, f):
    """SETTINGS > BOSS HELP at film frame f (0 HP BAR AND HINTS, the app's default)"""
    v = 0
    for f0, n in c.get('bosshelp', []):
        if f >= f0:
            v = n
    return v


# the captions' words: the app's own names (menu/index.html, MainActivity.BORDER_STYLE)
MODE_NAME = {'wide': 'WIDE', 'swapped': 'SWAPPED', 'original': 'ORIGINAL', 'dominus': 'DOMINUS',
             'single': 'WIDE SINGLE SCREEN', 'wideswap': 'WIDE + R2', 'domswap': 'DOMINUS + R2',
             'konkr': 'WIDE SINGLE SCREEN 3:2', 'konkrswap': 'WIDE SINGLE SCREEN + R2'}
BORDER_NAME = {3: 'GILDED FRAME', 1: 'STONE', 4: 'ROOM MIRRORED'}


def border_at(c, f):
    b = 3
    for f0, style in c.get('border', []):
        if f >= f0:
            b = style
    return b


def by_key(k):
    for c in CLIPS:
        if c['k'] == k:
            return c
    raise KeyError(k)


def layout_at(c, f):
    m = c['layout'][0][1]
    for f0, mode in c['layout']:
        if f >= f0:
            m = mode
    return m


def view_of(mode):
    return {'dominus': 'dom', 'domswap': 'dom', 'single': 'drawer', 'konkr': 'konkr', 'konkrswap': 'konkr'}.get(mode, 'low')


def in_ff(c, f):
    """fast forward on at film frame f"""
    return any(f0 <= f < f1 for f0, f1 in c.get('ff', []))


OSD_FRAMES = 45      # ScreenView.showOsd: 1.5 s
CARD_FRAMES = 135    # ScreenView.CARD_MS: 4.5 s


def osd_at(c, f):
    """the OSD message showing at film frame f, or None: the clip's own, and REWIND's (MainActivity.rewindStart at
    the hold, rewindMsg again once more than a second has gone while it's held)"""
    ev = list(c.get('osd', []))
    for f0, f1 in c.get('rewind', []):
        t = f0
        while t < f1:
            ev.append((t, 'REWIND'))
            t += 31
    best = None
    for t, text in sorted(ev):
        if t <= f < t + OSD_FRAMES:
            best = text
    return best


def card_at(c, f):
    """the RetroAchievements card showing at film frame f and how long it has shown, or (None, 0): one at a time,
    each 4.5 s, the next as the last goes"""
    end = None
    for e in sorted(c.get('cards', []), key=lambda e: e[0]):
        t = e[0] if end is None else max(e[0], end)
        end = t + CARD_FRAMES
        if t <= f < end:
            return e[1:], f - t
    return None, 0
