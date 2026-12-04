#!/bin/bash
# Run the desktop driver under qemu's gdb stub and print a backtrace if it
# crashes.   tools/gdbrun.sh script.txt [root]
R=${POR_BUILD:-$HOME/.cache/por-dual-build}
W=${POR_WORK:-$HOME/por-work}
PORT=$((23000 + RANDOM % 1000))
qemu-aarch64 -g $PORT -L /usr/aarch64-linux-gnu -E LD_LIBRARY_PATH="$R/out/host/lib" \
    "$R/out/host/drive" "${POR_ROM:-$W/rom.nds}" "$1" "${2:-$W/root}" &
QPID=$!
sleep 1
gdb-multiarch -batch -ex "set sysroot /usr/aarch64-linux-gnu" -ex "file $R/out/host/drive" \
    -ex "target remote :$PORT" -ex "handle SIGUSR1 SIGUSR2 SIG34 SIG35 nostop noprint" -ex "continue" \
    -ex "bt 12" -ex "info registers pc x0 x1 x2 x8" -ex "x/4i \$pc-8" 2>&1 \
    | grep -v -e '^\[New' -e '^warning' -e 'libthread_db'
kill $QPID 2>/dev/null
wait $QPID 2>/dev/null
