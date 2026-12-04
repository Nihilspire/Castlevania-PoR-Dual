# TALK tab (0.18)

The panel's TALK tab shows what the pause menu's TALK command would say now (`app/assets/link/app.js`, section
"TALK"; the conversations parsed by `POR.speeches` in `por.js`). The user's layout: that talk only (no list of those
heard before, no text box under the page), each speech with its speaker's portrait (Jonathan's on the right,
Charlotte's on the left, mirrored to face the text; `docs/panel-art.md` "Dialogue portraits"). When the game would
pick at random, the tab shows one of the talks it picks from, picked again on a room change, the panel opening or a
tap on TALK.

## How the game picks a talk

arm9 0x02038D20 runs when TALK is chosen in the pause menu (its fifth row in the main game). The talks are text
0x714-0x747, each two to four lines between Jonathan and Charlotte. 0x736 is the "no one to talk to" line.

1. It unlocks or locks some talks. Each talk has a byte at 0x02111ED4: bit 0 unlocked, bit 1 heard.
   - 0x714 is always unlocked.
   - Skill 0x5C owned unlocks 0x71B, 0x71C, 0x71E and 0x746.
   - Skill 0x5D owned unlocks 0x71D, 0x71F, 0x721 and 0x722, and also 0x724 if any skill 0x52-0x5B is owned.
   - Any of skills 0x66-0x68 owned unlocks 0x723.
   - 0x725: unlocked with item 0x129 (an accessory) held and story flag 0x02111BB0 & 0x40000000 clear, else locked.
   - 0x727: unlocked with item 0x4E held, else locked.
   - 0x72A: locked by 0x02111BB4 & 0x20, else unlocked by 0x02111BB4 & 0x10 with 0x02111BF0 & 2.
   - 0x72B: locked by 0x02111BB4 & 8, else unlocked by boss flag 0x021119DC & 0x4000.
2. It picks one:
   - the room's or fight's own talk at 0x02122BE6 if set (outside the range, 0x71B);
   - else the first unlocked talk not heard;
   - else one unlocked and heard, at random;
   - else 0x714.
3. It marks the pick heard.

Skills are counted at 0x02111A6C (ov0 0x02215BBC). Items are counted per kind (ov0 0x021E4574): this is where
0.14-0.17's item reads were found wrong for equipment (`RAM-MAP.md`).

## Files

| File | What |
|---|---|
| `talk.sh` | Six cases in the desktop driver, each a RAM dump and then TALK picked. Each dump then goes to the page (`linktest.py`, `__test.talk()`); the page's pick must be the talk whose heard bit the game set, with the same talks unlocked. The talk shown must be the pick (in the random case, one of those heard); each of its speeches must have a portrait that loads, Jonathan's (0x00-0x09, on the right) exactly on his lines. About 4 minutes; `PAGE_ONLY=1` reruns only the page against the last run's dumps (a minute) |
| `textcheck.sh` | The text check on the tab with `talk.sh`'s dumps (a new talk, a room's own talk, all heard) at the four panel sizes, THE END's tab in the row too. Since the portraits, `linktest.py --textcheck` also fails a text that meets a portrait |

Run from WSL with `~/por-work` as in `CLAUDE.md`. The dumps, logs and page pictures go to `~/por-work/talk`. The
pictures are game art, so they stay there.

Last run (Dec 2, with the portraits): `talk.sh` all passed (k1 0x714, k2 0x71B, k3 0x725, room 0x72D, rand one of
the eleven heard, ng3 0x714; every speech's portrait loads, Jonathan's on his lines); `textcheck.sh` 0 faults in 12
runs (2 to 3 portraits each).
