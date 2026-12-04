#!/bin/bash
# Run the desktop driver under qemu's gdb stub; if it hasn't finished after
# SECS seconds, interrupt it and print every thread's backtrace.
#   tools/hangcheck.sh script.txt root [secs]
R=${POR_BUILD:-$HOME/.cache/por-dual-build}
W=${POR_WORK:-$HOME/por-work}
SECS=${3:-30}
PORT=$((24000 + RANDOM % 1000))
OUT=$(mktemp -d ~/.cache/hangcheck.XXXX)
qemu-aarch64 -g $PORT -L /usr/aarch64-linux-gnu -E LD_LIBRARY_PATH="$R/out/host/lib" \
    "$R/out/host/drive" "${POR_ROM:-$W/rom.nds}" "$1" "$2" > "$OUT/driver.txt" 2>&1 &
QPID=$!
sleep 1
gdb-multiarch -batch -ex "set sysroot /usr/aarch64-linux-gnu" \
    -ex "file $R/out/host/drive" -ex "target remote :$PORT" \
    -ex "handle SIGUSR1 SIGUSR2 SIG34 SIG35 nostop noprint" \
    -ex "continue" -ex "info threads" -ex "thread apply all bt 10" > "$OUT/gdb.txt" 2>&1 &
GPID=$!
for i in $(seq 1 $SECS); do
    sleep 1
    kill -0 $QPID 2>/dev/null || break
done
if kill -0 $QPID 2>/dev/null; then
    echo "HUNG after ${SECS}s"
    kill -INT $GPID
    sleep 5
    grep -v -e '^\[New' -e '^warning' -e 'libthread_db' -e 'sysroot' "$OUT/gdb.txt" | tail -90
else
    echo "finished"
fi
kill $QPID $GPID 2>/dev/null
wait 2>/dev/null
echo "--- driver output"; tail -3 "$OUT/driver.txt"
rm -rf "$OUT"
