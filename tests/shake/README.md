# Screen shakes and walls at a room's end (0.65)

`python3 tests/shake/shake.py` (about a minute) films seven short takes in the driver at 16:9 and measures the four faults the
user found on 0.64 (`docs/widescreen.md` "0.65"): Dark Academy's walls, Forgotten City's moon in a shake, the portrait's frame
when the Griffon Wing hits a ceiling, the strip at the picture's edge when a Treant stamps.

- Another width: `shake.py 16`, `26`, `32`. The Europe release: `shake.py eu`. Richter's save, with the sub-weapon box: `shake.py ric`.
- Another driver: `POR_BUILD=~/por-work/b64` (0.64's) fails every take.
- `KEEP=1` leaves the frames in `~/por-work/shake` (game art, local only).

Run it after any change to `gpu3d/wide3d.c`.

A shake can be made anywhere by poking the game's own: masks 0x02111A56 (across) and 0x02111A57 (down), then the frames
at 0x02111A55 (`RAM-MAP.md`). The Griffon Wing needs Jonathan (`run 8 X`, `run 30`), then L with Up, Up held.
