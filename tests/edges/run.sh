#!/bin/bash
# Run a driver script from ~/por-work/edge. Root: $ROOT (default the new-game states).
cd "/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
script=$1; shift
POR_QEMU_ENV="$*" tools/drive.sh ~/por-work/edge/$script ${ROOT:-$HOME/por-work/ng/root}
