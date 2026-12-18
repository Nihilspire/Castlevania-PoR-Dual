# DROPS: HIGHLIGHT LAST KILL and HELD DROPS IN GREEN (0.34; skill drops 0.35)

The user's requests (Dec 6): "an option toggles on that will auto highlight the last enemy killed in DROPS tab. The
player can still selection others and scroll but this would make grinding easier as you can see the drop rates", then
"highlight if the player has that drop in their inventory, like change the text color to green or something. Also be a
toggable option".

## What the page does (`app/assets/link/app.js`)

- **Last kill** (`killWatch`, run by every poll): the bestiary's kill counts (0x02111D76, 155 u16) against the last
  poll's. A kill is one to three enemies rising by eight or less in all, none falling. Anything else is a state load,
  a rewind or a new file, and is passed over. Bosses are left out. When several rose, one native to the place wins.
  - **The card:** the enemy becomes `state.lastKill`. With HIGHLIGHT LAST KILL on, it is also the selected card (gold
    border, its description below with "LAST KILL: " before it), and DROPS scrolls to show the whole card once.
  - **What the player keeps:** after that they can pick and scroll as ever; the next kill moves the mark again.
  - **An enemy not native to the place** (one the list doesn't have) gets its card added at the list's end until the
    place changes.
  - Polls that stop (no game, the title) forget the last counts, so the first poll back compares nothing.
- **Held drops** (`holds`): a drop is held when the bag has one (a 4-bit count per item, a block per kind from
  0x02111BF8, `RAM-MAP.md`) or either player wears it (P1 0x0211217C, P2 0x021121E8, u16 x 7: weapon,
  sub-weapon, body, head, legs, two accessories; each the index within its kind, 0 = none, so the item is the kind's
  first global id (96, 169, 227, 265, 294) plus the value). With HELD DROPS IN GREEN on, a held drop's name is green.
  - **Skill drops (0.35):** a drop with global id 0x150 (336) or more is a skill, index id - 0x150: Jonathan's
    sub-weapons below 0x27, Charlotte's spells from 0x27. It is held once owned: the owned-skills counts (0x02111A6C,
    a 4-bit count per skill for both characters, the same `owned()` MASTERY uses). 0.34 left all 20 skill drops
    white (the user saw Summon Skeleton white in the 0.34 GIF 23).
- **Settings:** SETTINGS > HIGHLIGHT LAST KILL and HELD DROPS IN GREEN, both ON at first. They are the prefs
  `followKills` and `markHeld`, which the page reads through `Native.followKills()` / `Native.markHeld()`. A page
  without them (the Link, the Guide) has both off.

## Tests

- `mkdumps.sh` (the desktop driver, about a minute): real RAM around real kills.
  - **The kills:** the 1000% save, warped to Forest of Doom's long room (7:0:9), Jonathan whipping as he walks right,
    with a dump every swing (`k00..k30.bin`).
  - **A far-off state:** the new game's forest (`forest.bin`), to "load".
  - Dumps go to `~/por-work/lastkill/dumps` (game RAM, local). Run in place:
    `wsl -e bash '<por-dual>/tests/lastkill/mkdumps.sh'`.
- `killtest.py ROM DUMPDIR [PICDIR]`: the page in headless Chromium (420 x 400), with a mock `Native` whose switches
  are `window.__follow`, `__mark` and `__playing`. The page's own polls are stopped, so each step is one poll on the
  RAM the test serves. Checks:
  - the kill picked, in view, and its help line;
  - a card the player picks, and their scroll, kept until the next kill (since 0.50 a card tapped opens its enemy
    page; the test taps its BACK to come back to the cards);
  - (0.50) a kill with another card's enemy page open: the page kept, the kill's card picked and in view on the cards
    after its BACK;
  - a rewind, a far-off state, the menu and another tab: no new mark;
  - four kinds at once, nine kills of one, and a boss: passed over; two of one enemy counted;
  - the added card for an enemy from elsewhere, gone when the place changes;
  - follow off: the kill is noted, nothing moves;
  - held marks against the test's own reading of the bag, both players' gear and (0.35) the owned skills; Forest of
    Doom's four skill drops marked (all 21 of its drops are held on the 1000% file since 0.35; 17 in 0.34);
  - an item taken out of the bag, one worn by P2;
  - (0.35) a sub-weapon drop and a spell drop, at the first place with each (`__test.place`): marked while owned,
    white once the skill's count is cleared, every other mark unchanged;
  - marks off.

  Pictures (game art) go to PICDIR: keep them in `..\Renders` (`lastkill-0.34`; `lastkill-0.35` adds
  `held_skill_<id>_owned` / `_not_owned`: the Entrance's Skeleton and Axe Armor cards, Summon Skeleton and the Axe green
  while owned, the taken one white).
  `python3 tests/lastkill/killtest.py ~/por-work/rom.nds ~/por-work/lastkill/dumps '../Renders/lastkill-0.34'`
  from `por-dual`.
- `tests/menutest.py` checks the two SETTINGS rows (their place, OFF / ON, the prefs, the layout at five sizes).
