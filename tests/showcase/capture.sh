#!/bin/bash
# Run the showcase capture scripts (mkshots.py) from the 1000% save.
mkdir -p ~/por-work/show/cap
cd ~/por-work/show
python3 mkshots.py
for s in A B C; do
    ROOT=~/por-work/save35480 bash ~/por-work/edge/run.sh show$s.txt > show$s.log 2>&1
    echo "show$s: $(grep -c '^wshot' show$s.log) wide shots"
    grep -E '^wshot' show$s.log
done
ls cap | tr '\n' ' '
