#!/bin/bash
# Rebuild after a wide.h / core change: drop the objects the Makefile can't
# tell are stale, then build the target (host or android).
T=${1:-host}
cd ~/.cache/por-dual-build
for o in gpu_gpu3d_raster_workers gpu_gpu3d_wide3d gpu_gpu2d_line gpu_gpu2d_wide gpu_gpu2d_obj \
         gpu_gpu3d_poly gpu_gpu3d_gxfifo frontend_cheats_engine frontend_input gpu_gpu; do
    rm -f out/$T/core/$o.c.o
done
rm -f out/$T/app/*.o
make -f native/Makefile TARGET=$T -j8 $T > /tmp/por-build-$T.log 2>&1
rc=$?
grep -E 'error|Error' /tmp/por-build-$T.log | head -20
tail -2 /tmp/por-build-$T.log
echo "build rc $rc"
