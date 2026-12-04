#!/bin/bash
# Run the desktop driver under qemu-aarch64.
#   tools/drive.sh script.txt [root]     (ROM: $POR_ROM or $POR_WORK/rom.nds)
# POR_WORK defaults to ~/por-work. root defaults to $POR_WORK/root.
# Extra environment for the core goes in POR_QEMU_ENV ("-E A=1 -E B=2").
# A start that stalls under qemu (exit 3, see CLAUDE.md) is tried again, up
# to 4 times.
R=${POR_BUILD:-$HOME/.cache/por-dual-build}
W=${POR_WORK:-$HOME/por-work}
ROOTDIR=${2:-$W/root}
for attempt in 1 2 3 4; do
    qemu-aarch64 -L /usr/aarch64-linux-gnu -E LD_LIBRARY_PATH="$R/out/host/lib" $POR_QEMU_ENV \
        "$R/out/host/drive" "${POR_ROM:-$W/rom.nds}" "$1" "$ROOTDIR"
    rc=$?
    [ $rc -ne 3 ] && exit $rc
    echo "drive.sh: start stalled, trying again ($attempt)" >&2
done
exit 3
