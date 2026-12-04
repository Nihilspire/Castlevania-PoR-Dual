#!/bin/bash
# Evaluate the JS expression in a file in the Link page (headless, real ROM, the 1000% save's RAM).
#   probe.sh expr.js
cd "/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
expr=$(tr -d '\r' < "$1")
python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/save35480_keep.bin /tmp/lt --tabs= "--eval=$expr"
