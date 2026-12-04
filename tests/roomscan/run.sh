#!/bin/bash
# Run a driver script (tools/drive.sh) on the room-scan states.
#   run.sh script.txt [qemu -E ...]      ROOT= picks the states folder (default ~/por-work/scan/root,
#                                       a copy of the 1000% save's root made by setup.sh)
cd "$(dirname "$0")/../.."
script=$1; shift
POR_QEMU_ENV="$*" tools/drive.sh "$script" "${ROOT:-$HOME/por-work/scan/root}"
