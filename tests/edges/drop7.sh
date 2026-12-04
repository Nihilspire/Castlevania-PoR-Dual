#!/bin/bash
cd ~/por-work/show
python3 drop7.py
[ -n "$REDO_STATE" ] && bash ~/por-work/edge/run.sh drop7a.txt > drop7a.log 2>&1
bash ~/por-work/edge/run.sh drop7fix.txt -E POR_WIDE_OAM=all > drop7fix.log 2>&1
bash ~/por-work/edge/run.sh drop7still.txt -E POR_WIDE_OAM=all -E POR_WIDE_OAM_STILL=1 > drop7still.log 2>&1
grep -E '^(room|wshot)' drop7fix.log | grep -oE '(room fix[0-9]+|L0 x [-0-9.]+ |shift -?[0-9]+)' | tr '\n' ' ' | sed 's/room/\nroom/g' | tr '\n' ';'
echo
echo '== fix'
python3 cubecheck.py drop7fix.log
echo '== still (as 0.7)'
python3 cubecheck.py drop7still.log | tail -12
