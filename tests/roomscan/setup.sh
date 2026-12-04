#!/bin/bash
# The room scan's own copy of the 1000% save's root (~/por-work/save35480: its battery save and
# state 1 at a Master's Keep save statue), so the scan never writes the other tests' states.
set -e
S=~/por-work/save35480
D=~/por-work/scan/root
mkdir -p "$D/User/savestates" "$D/User/backup"
cp -r "$S/system" "$D/" 2>/dev/null || true
cp "$S"/*.xml "$D/" 2>/dev/null || true
cp "$S/User/backup/"* "$D/User/backup/"
cp "$S/User/savestates/rom_1.dss" "$D/User/savestates/rom_1.dss"
ls -R "$D" | head -20
