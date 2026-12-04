#!/bin/bash
# Run a driver script from ~/por-work/edge. Root: $ROOT (default the new-game states).
cd "$(dirname "$0")/../.."
script=$1; shift
POR_QEMU_ENV="$*" tools/drive.sh ~/por-work/edge/$script ${ROOT:-$HOME/por-work/ng/root}
