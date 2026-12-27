#!/bin/bash
# Does the text check catch 0.11's overlapping texts? 0.11's panel (from its source zip) at the lower
# display's size with a RAM dump like the one they showed with (mkpartial.py).
P=$(cd "$(dirname "$0")/../../.." && pwd)
D=~/por-work/dumps
python3 ~/por-work/show/mkpartial.py $D/newgame_entrance.bin $D/partial.bin
rm -rf ~/por-work/link011 && mkdir -p ~/por-work/link011
cd ~/por-work/link011 && python3 -c "
import zipfile
z = zipfile.ZipFile('$P/Portrait of Ruin Dual 0.11 source.zip')
for n in z.namelist():
    if n.startswith('por-dual/app/assets/link/'):
        z.extract(n, '.')
"
cd "$P/por-dual"
python3 tests/linktest.py ~/por-work/rom.nds $D/partial.bin ~/por-work/textcheck/old011 --size=1100x960 --tabs=mastery --textcheck=1 --page=$HOME/por-work/link011/por-dual/app/assets/link 2>&1 | tail -6
