#!/bin/bash
# The City of Haze room end again (state 8, 2-frame steps), with K learnt: frames at shift -3..-43 against
# f30 (shift -43; the wide camera is the same in all of them).
bash ~/por-work/show/buildhost.sh || exit 1
cd ~/por-work/edge
mkdir -p ~/por-work/px/st2
python3 ~/por-work/show/px17.py st2
ROOT=~/por-work/save35480 bash run.sh px17_st2.txt -E POR_WIDE_PERSPK=1 > ~/por-work/px/px17_st2.log 2>&1
grep -E '^persp' ~/por-work/px/px17_st2.log | head
python3 refcheck.py ~/por-work/px/st2 30 15 29 2>/dev/null
cd ~/por-work/px/st2
python3 ~/por-work/show/up2.py /mnt/c/Users/Jackson/AppData/Local/Temp/claude/c0cd8efdba9e3a3b/084b24cf-bb46-4f88-b212-50518281f83f/scratchpad/st2.png f15.ppm f30.ppm
