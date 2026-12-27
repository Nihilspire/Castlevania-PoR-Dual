#!/bin/bash
# the PC test of the graphics modes: ~/por-work/look/gltest
set -e
cd "$(dirname "$0")/../.."
python3 tools/mkglsl.py
mkdir -p ~/por-work/look
gcc -O2 -g -Wall -Wno-format-truncation -Inative -Inative/gfx native/gfx/por_gl.c tests/gfx/gltest.c -o ~/por-work/look/gltest -lEGL -lGLESv2 -lm
