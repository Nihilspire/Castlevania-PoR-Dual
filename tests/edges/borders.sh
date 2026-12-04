#!/bin/bash
# Render each border style in the 1000% save's one-screen save room, at 3:2 and 16:9.
cd ~/por-work/edge
mkdir -p bd
for extra in 16 43; do
  for style in 0 1 2 3 4; do
    cat > bd/b.txt <<EOF
wide $extra
edges 1
border $style
load 1
run 30
wshot $HOME/por-work/edge/bd/s${style}_${extra}.ppm
quit
EOF
    ROOT=~/por-work/save35480 bash run.sh bd/b.txt > bd/s${style}_${extra}.log 2>&1
    grep -h wshot bd/s${style}_${extra}.log
  done
done
