# Reference sprite decoders (Python, from DSVEdit's formats)

Written while working out the panel's pictures; `research/por-sprites.md` is their spec. The panel's
`por.js` ports what it uses (bestiary pictures, sub-weapon frames). Work folder: `~/por-work/sprites`;
run with `python3 -I`, ROM first. Pictures they write are game art: keep them local.

- `render_enemy.py rom.nds ID out.png [--bestiary]`: an enemy's sprite frame (DSVEdit's way) or its
  bestiary picture; also the shared code (file table, overlays, asset list, pages, palettes, sprites).
- `render_all.py`: every enemy, both ways, and contact sheets.
- `render_icon.py rom.nds KIND INDEX out.png [--hud]`, `render_skill_icons.py`: item and skill icons.
- `render_subweapon.py rom.nds SKILL out.png [--mastered] [--sheet out.png]`: the MASTERY pictures.
