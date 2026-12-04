#!/bin/bash
# offcheck.sh NAME EXTRA: the long walk with room edges on and off; the game's
# own screens (shot) must be byte-identical, and wide frames with shift 0 too.
name=${1:-oc}; extra=${2:-43}
cd ~/por-work/edge
plan='R:135,RB:20,R:135,RB:20,R:135,RB:20,R:135,RB:20'
for e in 1 0; do
    python3 mkwalk.py $name$e.txt ~/por-work/edge/$name$e --extra $extra --edges $e --plan $plan --every 15 --shots-too > /dev/null
    ( time bash run.sh $name$e.txt ) > $name$e.log 2>&1
done
same=0; diff=0
for f in $name\1/*_bot.ppm $name\1/*_top.ppm; do
    g=$name\0/$(basename $f)
    if cmp -s $f $g; then same=$((same+1)); else diff=$((diff+1)); echo "game screen differs: $f"; fi
done
echo "game screens: $same identical, $diff different"
wsame=0; wdiff=0; moved=0
while read -r line; do
    f=$(echo "$line" | awk '{print $2}'); s=$(echo "$line" | awk '{print $4}')
    if [ "$s" != "0" ]; then moved=$((moved+1)); continue; fi
    g=${f/$name\1/$name\0}
    if cmp -s $f $g; then wsame=$((wsame+1)); else wdiff=$((wdiff+1)); echo "wide differs at shift 0: $f"; fi
done < <(grep '^wshot' $name\1.log)
echo "wide frames at shift 0: $wsame identical, $wdiff different; $moved frames at a room's end"
grep real $name\1.log $name\0.log
