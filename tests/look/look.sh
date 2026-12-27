#!/bin/bash
# SCREEN LOOK over frames of the game (made with drive's `cap 1 0`, `frm FILE`): look.sh H OUTDIR FILE.frm...
# the pictures are game art: keep OUTDIR out of the project
set -e
cd "$(dirname "$0")/../.."
python3 tools/mkglsl.py
mkdir -p ~/por-work/look
gcc -O2 -g -Wall -Wno-format-truncation -Inative -Inative/gfx native/gfx/por_gl.c native/gfx/look.c tests/look/looktest.c -o ~/por-work/look/looktest -lEGL -lGLESv2 -lm
H=$1; O=$2; shift 2; mkdir -p "$O"
printf '%s\n' "$@" | xargs -P 6 -I{} ~/por-work/look/looktest "$H" {} "$O"
