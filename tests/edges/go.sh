#!/bin/bash
# go.sh NAME [mkwalk args...]: write and run a walk, print the room/shift log.
name=$1; shift
cd ~/por-work/edge
python3 mkwalk.py $name.txt ~/por-work/edge/$name "$@" > /dev/null
bash run.sh $name.txt > $name.log 2>&1
grep -E '^(room|wshot|frames)' $name.log | paste - - | sed -E 's|/home/nihilspire/por-work/edge/||' | cut -c1-230
grep -E 'drive:|stalled' $name.log | head -3
