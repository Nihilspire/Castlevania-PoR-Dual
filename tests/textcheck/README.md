# Overlapping text on the panel (0.12)

`tests/linktest.py --textcheck=1` records every text the panel draws (through `ART.text`) as a box in
screen pixels, cut to the canvas clip in force, and fails when two boxes meet or one runs past the edge;
on QUESTS it checks every quest's page.

| File | What |
|---|---|
| `textcheck.sh` | The check at the four panel sizes (the lower display 1100 x 960, ORIGINAL's top display 1651 x 1080, DOMINUS's column 768 x 696 at 3x, the WIDE SINGLE SCREEN drawer 768 x 1080 at 3x) with three RAM dumps, every tab |
| `mkpartial.py IN OUT` | A RAM dump like the user's 0.11 report: the new game's, with the Knife (skill 10, 6 SP) and Axe (11) owned |
| `textold.sh` | 0.11's panel from its source zip with that dump: the check finds the user's two overlaps (MASTERY's counts into BEST HERE, "0/1000" into "250 kills") |

0.12: 0 faults in 12 runs (4 sizes x 3 dumps). The check covers text against text, not text against
the frame's ornaments or bars. Run from WSL; they expect `~/por-work` (see `CLAUDE.md`).
