#!/bin/bash
# City of Haze room 1: mid-room (state 8) and walking on to its right end, with the backdrop handling and
# without (POR_WIDE_NOBACKDROP, as 0.10); pictures side by side in the scratchpad.
bash ~/por-work/show/buildhost.sh || exit 1
cd ~/por-work/edge
for tag in bd nobd; do
  L="wide 43\nedges 1\nborder 3\nload 8\nrun 6\nroom ${tag}0\nwshot /home/nihilspire/por-work/px/${tag}0.ppm\n"
  for k in 1 2 3 4 5 6 7; do L="${L}run 30 R\nroom ${tag}$k\nwshot /home/nihilspire/por-work/px/${tag}$k.ppm\n"; done
  printf "${L}quit\n" > px16_$tag.txt
done
ROOT=~/por-work/save35480 bash run.sh px16_bd.txt > ~/por-work/px/px16_bd.log 2>&1
ROOT=~/por-work/save35480 bash run.sh px16_nobd.txt -E POR_WIDE_NOBACKDROP=1 > ~/por-work/px/px16_nobd.log 2>&1
python3 ~/por-work/show/walk2.py ~/por-work/px/px16_bd.log | cut -c1-120
cd ~/por-work/px
S=/mnt/c/Users/Jackson/AppData/Local/Temp/claude/c0cd8efdba9e3a3b/084b24cf-bb46-4f88-b212-50518281f83f/scratchpad
python3 ~/por-work/show/up2.py $S/bd_mid.png nobd0.ppm bd0.ppm
python3 ~/por-work/show/up2.py $S/bd_end.png nobd5.ppm bd5.ppm nobd7.ppm bd7.ppm
