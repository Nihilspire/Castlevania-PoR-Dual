#!/bin/bash
# Native builds, from the cache tree (make can't take the Windows path's spaces).
#   tools/build_native.sh host      desktop driver: ~/.cache/por-dual-build/out/host/drive (run with tools/drive.sh)
#   tools/build_native.sh android   ~/.cache/por-dual-build/out/android/libpordual.so
set -e
C=$HOME/.cache/por-dual-build
T=${1:-android}
cd "$C"
make -f native/Makefile TARGET=$T -j6 $T
