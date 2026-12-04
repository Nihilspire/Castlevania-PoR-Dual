#!/bin/bash
# The one-display modes (0.9-0.11): the menu test, then the panel and layout renders (single2.sh).
P="/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
cd "$P"
python3 tests/menutest.py 2>&1 | tail -18
bash "$P/tests/dominus/single2.sh" "$@"
