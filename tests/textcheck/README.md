# Overlapping text on the panel (0.12)

`tests/linktest.py --textcheck=1` records every text the panel draws (through `ART.text`) as a box in
screen pixels, cut to the canvas clip in force, and fails when two boxes meet or one runs past the edge;
on QUESTS it checks every quest's page.

| File | What |
|---|---|
| `textcheck.sh` | The check at the panel sizes (the lower display 1100 x 960, ORIGINAL's top display 1651 x 1080, DOMINUS's column 768 x 696 at 3x, the WIDE SINGLE SCREEN drawer 768 x 1080 at 3x; since 0.40 the drawer on a 960 x 640 screen, 512 x 640 at 2x) with three RAM dumps, every tab, each TAB SIZE. `SIZES="spec;spec"` runs only those sizes |
| `mkpartial.py IN OUT` | A RAM dump like the one MASTERY's overlaps of 0.11 showed with: the new game's, with the Knife (skill 10, 6 SP) and Axe (11) owned |
| `textold.sh` | 0.11's panel from its source zip with that dump: the check finds the two overlaps it was written for (MASTERY's counts into BEST HERE, "0/1000" into "250 kills") |

0.12: 0 faults in 12 runs (4 sizes x 3 dumps). 0.40, at 512 x 640 at 2x: 0 faults in 9 runs (3 TAB SIZEs x 3
dumps) and in 9 more on the Europe dumps; DOMINUS on the same screen (`SIZES="384x448 --minscale=2 --fixed=1"`) has
4 in DROPS (each card's number and name meeting KILLED), not the default there. The check covers text against text, not text against
the frame's ornaments or bars. Run from WSL; they expect `~/por-work` (see `CLAUDE.md`).
