#!/bin/bash
# After the compose fix: Jonathan and the forest's top strip against their palettes again; the old
# behaviour with POR_3D_RGB_AS_IS for comparison.
S=/mnt/c/Users/Jackson/AppData/Local/Temp/claude/c0cd8efdba9e3a3b/084b24cf-bb46-4f88-b212-50518281f83f/scratchpad
cd ~/.cache/por-dual-build && make -f native/Makefile TARGET=host host -j8 > ~/por-work/show/tint-build.log 2>&1 || { grep -E 'error' ~/por-work/show/tint-build.log | head; exit 1; }
cat > ~/por-work/edge/tint9.txt <<EOF
wide 43
edges 1
load 3
run 6
wshot /home/nihilspire/por-work/tint/f9_wide.ppm
run 1
shot /home/nihilspire/por-work/tint/f9
quit
EOF
bash ~/por-work/edge/run.sh tint9.txt > ~/por-work/tint/tint9.log 2>&1
echo '-- Jonathan:'; python3 -I ~/por-work/show/tint5.py ~/por-work/tint/f9_bot.ppm 122,113,139,160 | tail -1
echo '-- forest top strip:'; python3 ~/por-work/show/tint8.py ~/por-work/tint/f9_bot.ppm 0,0,150,17 1460 34c0 34e1 3902 3923 3d44 4164 4585 49c6 4e08 522a 5a6c 741e 5143 4d22 4502 | head -1
python3 - <<EOF
from PIL import Image
a = Image.open('/home/nihilspire/por-work/tint/f3_bot.ppm').convert('RGB'); b = Image.open('/home/nihilspire/por-work/tint/f9_bot.ppm').convert('RGB')
o = Image.new('RGB', (520, 192), (40, 40, 40)); o.paste(a, (0, 0)); o.paste(b, (264, 0))
o.resize((1040, 384), Image.NEAREST).save('$S/forest_fix.png')
w = Image.open('/home/nihilspire/por-work/tint/f9_wide.ppm').convert('RGB')
w.resize((w.width * 2, w.height * 2), Image.NEAREST).save('$S/forest_fix_wide.png')
EOF
