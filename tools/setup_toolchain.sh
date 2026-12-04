#!/bin/bash
# Portrait of Ruin Dual's native toolchain, no NDK and no Gradle:
#  - the core: SeedlessDS-Core @ ef1a4ba (SapphireRhodonite/SeedlessDS-Core, GPL-3.0-or-later)
#    in ~/src/seedless-core-por with native/seedless-dual.patch applied
#  - zlib 1.3.1 sources (the desktop driver links them; Android uses the device's libz)
#  - the build cache tree ~/.cache/por-dual-build (the Windows path has spaces)
#  - a bionic sysroot (Soul Blazer Dual's / River King Dual's), plus stub libraries for what this core
#    links that the family's sysroots lack: libz, libOpenSLES, libGLESv2 (only the names matter;
#    the device's real libraries run)
# Run once:  bash tools/setup_toolchain.sh
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
C=$HOME/.cache/por-dual-build
SRC=$HOME/src
mkdir -p "$C/out" "$SRC"
ln -sfn "$ROOT/native" "$C/native"
ln -sfn "$ROOT/tools" "$C/tools"

if [ ! -d "$SRC/seedlessds/.git" ]; then
  git clone -q https://github.com/SapphireRhodonite/SeedlessDS.git "$SRC/seedlessds"
  git -C "$SRC/seedlessds" checkout -q 97b71acf51df34931370c3fe314362e8e5a89abf
  git -C "$SRC/seedlessds" submodule update -q --init --recursive
fi
if [ ! -d "$SRC/seedless-core-por" ]; then
  git -C "$SRC/seedlessds/core" worktree add -q --detach "$SRC/seedless-core-por" ef1a4bac1a38f782ae53ad10f61e2e86c433677b
  cp -r "$SRC/seedlessds/core/third_party/lua/." "$SRC/seedless-core-por/third_party/lua/"
  git -C "$SRC/seedless-core-por" apply "$ROOT/native/seedless-dual.patch"
fi
[ -d "$SRC/zlib" ] || git clone -q --depth 1 --branch v1.3.1 https://github.com/madler/zlib.git "$SRC/zlib"

SYS=$C/out/sysroot
if [ ! -d "$SYS/usr/include" ]; then
  for s in "$HOME/.cache/soulblazer-dual-build/out/sysroot" "$HOME/.cache/riverking-dual-build/out/sysroot"; do
    if [ -d "$s/usr/include" ]; then mkdir -p "$SYS"; cp -r "$s/." "$SYS/"; break; fi
  done
  [ -d "$SYS/usr/include" ] || { echo "no bionic sysroot: run River King Dual's tools/setup_toolchain.sh first"; exit 1; }
fi
cp "$SRC/zlib/zlib.h" "$SRC/zlib/zconf.h" "$SYS/usr/include/"
clang --target=aarch64-linux-android23 -O2 -fPIC -c "$ROOT/tools/crtbegin_so.c" -o "$SYS/usr/lib/crtbegin_so.o"
python3 "$ROOT/tools/mkstubs_extra.py" "$SYS/usr/lib"
echo "toolchain ready: $C"
