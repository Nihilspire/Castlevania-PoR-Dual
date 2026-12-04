#!/bin/bash
# Jonathan's palette as the 3D engine reads it from texture palette VRAM (POR_TEXPAL), against the ROM's.
cd ~/.cache/por-dual-build && make -f native/Makefile TARGET=host host -j8 > ~/por-work/show/tint-build.log 2>&1 || { grep -E 'error' ~/por-work/show/tint-build.log | head; exit 1; }
cat > ~/por-work/edge/tint7.txt <<EOF
wide 43
load 3
run 6
quit
EOF
bash ~/por-work/edge/run.sh tint7.txt -E POR_TEXPAL=1 > ~/por-work/tint/tint7.log 2>&1
echo "textures decoded: $(grep -c '^texpal' ~/por-work/tint/tint7.log)"
echo '-- Jonathan (tex 2e400000):'
grep '^texpal tex 2e400000' ~/por-work/tint/tint7.log | sort | uniq -c | head -5
echo '-- ROM palette 0: 6A4C 00A0 1864 24C8 394C 45CF 5653 5AB6 31B1 369E 4F7F 5B5E 0895 149E 253F 048E'
echo '-- a room texture (tex 2e40b000):'
grep '^texpal tex 2e40b000' ~/por-work/tint/tint7.log | sort | uniq -c | head -3
