# BOSS HP (0.38, 0.39)

The user: "When in a boss room, can we have the boss HP bar pop up and a tip on how to defeat them"; then, on 0.38's
BOSS tab: "Not a new tab, just it pops up when in a boss room, taking over the link panel. Has the HP bars and a tap
for hint" (0.39).

What it is in the app:
- `BossWatch.java` reads the fight from the game's memory every other frame: which bosses, their HP, their full HP
  (the class comment has the rules and what each fight showed).
- `BossBars.java` times the bars: the pop-up and fill, the pale stretch a hit leaves, DEFEATED, the fades.
- `ScreenView` draws up to three bars at the top right of the game picture, right of the partner's portrait, and
  moves the OSD below them.
- The panel's boss page (`app/assets/link/app.js`, section "BOSS") gets the fight through `Native.boss()`. While a
  fight is on it is the whole panel (0.39; a BOSS tab in 0.38): no tabs, a BOSS FIGHT plate, a card per boss
  (bestiary picture, name, HP bar, the ROM's weaknesses and resistances), and a TAP FOR HINT plate that shows the way
  to win in the app's own words (`BOSS_TIPS`). A fight starting opens the panel, except where it is a drawer over the
  game (WIDE SINGLE SCREEN: an OSD says the hint is in the panel instead).
- SETTINGS > BOSS HELP: HP BAR AND HINTS, HP BAR ONLY, OFF (pref `bossHelp` 0-2).

## Files

| File | What |
|---|---|
| `boss.sh` | Everything below but `mkdumps.py`, about a minute. Run it in place: `wsl -e bash '<por-dual>/tests/boss/boss.sh'` |
| `BossWatchTest.java` | The reader on the PC's JVM (168 checks): each of the 68 USA dumps against what it holds (`WANT`), three Europe dumps, a fight's readings in order, the highest HP seen, bars kept in their order, the slot rules on edited memory (a fourth boss, two of a kind, one boss's parts, a part of type 1, arm9 code, dying, gone, slot 0x81 never read), no RAM. The 68 ending dumps (`tests/endcard`) never show a bar. `--json DUMP...` prints each dump's reading as the panel gets it |
| `BossBarsTest.java` | The bars' timing (47 checks) with made-up time, where they go across each WIDE fit, the OSD's place, then three real fights read every 33 ms (the Werewolf dying with the fight flag still on, two Creatures, the trio) |
| `bosspage.py` | The panel page in headless Chromium with a stand-in `Native` (its `panel()` records opens and shuts and answers with `onPanel` as the app does). The page and the panel opening and shutting, no tabs in a fight and the tab you had after it, the HINT plate (hidden, shown, hidden; kept through hits and a scene; hidden again for a new boss), the panel already open, shut by hand, the drawer, Dracula then True Dracula, the plate under the list and inside the page with a 48 dp tap area at four panel sizes and two TAB SIZEs, every tip reached, the Sanctuary line from the RAM, odd answers; then the reader's own readings of the fight dumps (`--json`) with each dump as the RAM. 0.50: which of Stella's tips by the story flags (the user's rule: her solo fight's tip while Wind hasn't told his real name, bit 30, or the cog isn't in, bit 10; `RAM-MAP.md` 0x02111BB0), 15 cases with each flag set or cleared in the base dump, Loretta alone after her solo fight, and the Boss Rush (area 10) by full HP; the `stella_*` dumps get both flags cleared (made from the 1000% save, where both are set) |
| `mkdumps.py` | Makes the dumps in the desktop driver from the 1000% save (`~/por-work/save35480`): each boss's beaten bit cleared, GOD and PHASE, a warp in, talks tapped through, the player held beside the boss throwing sub-weapons; dumps at rounds 3, 30 and 60. `eu`: three on the Europe ROM. About a minute and a half a fight, 6 at once (`JOBS`); `DUMPS=` writes elsewhere (Dec 9: Dullahan made again into a scratch folder read exactly as the kept set). `python3 -I` |
| `watch.py [NAME...]` (Dec 10) | Films each fight to check the hints against what the boss does (the user: "Yes check them"). `mkdumps.py`'s way in, but GOD only (no HP lost; hits, knockback, grabs and petrifying still happen), then 6 s cycles: 4 s standing 50-110 px off, 2 s held beside the boss attacking; every boss cut to 60% of full HP a third of the way in and 25% two thirds in (logged `POKE`), so the low-HP phases show. A game-screen shot every 15 frames (`WATCH/NAME/W%05d.png`, 1x), `NAME.log` (each shot's flags, the player, each boss's HP, alive bits and place, and the thrown / called-up slots' code and id), contact sheets `NAME_sheetN.png` (2 a second). `NAME_j` plays as Jonathan (X before the warp). 75 s a fight (`SECS`; longer for `dracula`, `sisters`, `trio`), about 5 min each, 6 at once. `WATCH`: `~/por-work/boss/watch` (game art: keep it local). What the first takes taught it: a warp in never shuts the room's doors, so the player is kept 56 px inside the room's width (the layer with rate 4096, `room_width`) or walks out; the player turns to the boss (`run 1 R/L`) before each attack; `HOLD_DY` holds higher for a boss hit only up high (Dagon's frog). Variants (`VARIANTS`): `stella_ev` / `death_ev` also clear the room's event bit (9, 12: a warp in skips the scene that starts their fight, and they stand frozen); `keremet_hi/up/mix` other holds; `dracula_kill2/3/4` set Dracula or Death to 1 HP (`KILL`), `dracula_kill4` filmed on through the scene (`NOBREAK`): True Dracula comes after it; `whip16` and friends: Whip's Memory never appeared (clearing story bit 16 stops the driver right after the warp) |

`linktest.py --tabs=...,boss` and `tests/textcheck/textcheck.sh` (BOSS is in its tabs since 0.38) check the page's
text at the four panel sizes through 32 fights (each boss alone, the fights of several, Stella alone, two Creatures,
a beaten boss), at the top and scrolled to the end, with the hint hidden and shown (0.39; the plates' labels too).

## The dumps (`~/por-work/boss/dumps`, game memory: keep them local)

`NAME_t03`, `_t30`, `_t60` for 22 fights (`dracula` and `sisters` only `_t60`): 68 USA dumps, and `eu_dullahan_t02`,
`eu_keremet_t02`, `eu_death_t02`. Room entry sets the fight flag before some bosses appear, so a `_t03` may hold the
flag and no boss yet (`whip` never showed its boss in the driver until 0.53: he waits for event 32, `mkdumps.STORY2_SET`; those dumps are from before). `creature2`: the Nest of Evil's two Creatures. The
Behemoth's chase room (0:1:7) spawns nothing on this save; `behemoth1` is its first room.

## The tips (checked Dec 10, for 0.42)

0.38's tips were written from memory, never checked. Each fight was filmed with `watch.py`, each hint split into
claims (`tips-claims.md`), and each take's sheets and shots looked at for every claim: seen, contradicted, not shown
(`tips-findings.md`: what each boss was seen doing, and when in its take). 0.42's tips say only what was seen. What the takes changed:
- Contradicted: the Behemoth's chase, pillars and climbing (its fight is in a flat room: it leaps over you and
  charges back from the end it left by); Balore's beam passing over a ducking player (it reached a standing one);
  Zephyr's drop from the ceiling (a diagonal dive) and screen flash (the screen greys); the Doppelganger copying your
  gear (it fights as the other hero); Grant knocked down by any hit; Stella only up high (she lands to attack);
  Dagon's far corner (his jet runs along the floor and climbs the far wall);
  True Dracula's walls beaten back (their HP never fell; they go after about 11.5 s whatever you do, and he can't be
  hurt meanwhile). Since 0.57 his tip calls them claws, the user's word.
- Never shown, so dropped: Gergoth's slide, Keremet
  turning on whoever hit last and his head from a ledge, Legion's Axes and Bible, Dagon's tadpoles, Death's grabbing
  hands and two forms, Medusa's gaze and tail, Sypha bringing Trevor back, "stay high" for Dracula's bats.
- Whip's Memory: filmed Dec 18 (0.53; `~/por-work/boss/watch53`, `whip` and `whip_j`), his plain-advice tip holds
  (`tips-findings.md`). Keremet's HP never fell in five ways of attacking, so what
  hurts him is still unknown. The Sanctuary line for the sisters comes from the game's endings (`tests/endcard`
  `mkbadending.py`), not from a take; "A taunt can help get them close enough for Sanctuary" is the user's own line
  (Dec 10), added as given.
- Legion (0.49, Dec 17): the user's own words, "attacking the mass leads to parts falling off. You need to get to the
  center before you can start damaging it", open its tip in place of the takes' "While the shell of bodies holds, hits
  do nothing" (the takes saw HP stay put while bodies peeled off, not what reaching the center does).
- Dagon (0.51, Dec 18): the user's "Dagon hint should specifiy water jet attack, not just jet": "a jet runs along the
  floor" now reads "its water jet attack runs along the floor" (the takes' swirling cyan jet from the mouth).

## Not covered

- The bars over the game on a device (ScreenView's drawing doesn't run on the PC; `BossBars` and the placement are
  tested, the paint isn't).
- The Boss Rush (full HP may differ: the highest HP seen then counts as full) and the other modes (Richter, the
  Sisters, Old Axe Armor): the tips speak of Jonathan and Charlotte.
- The tips with a player who dodges: the takes stand and attack with GOD on, so what a move does to you is seen, how
  best to avoid it mostly isn't.
