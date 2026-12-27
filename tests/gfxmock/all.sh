# all.sh [modes]: every scene side by side, then two sheets
s="$(dirname "$0")"; cd ~/por-work/gfx/s
for n in moon haze school pyramid burnt forest; do OMP_NUM_THREADS=2 python3 "$s/fx.py" $n $1 2>&1 | tail -3 & done; wait
python3 "$s/sheet.py" "$s/m1.png" 2 .5 {haze,moon,pyramid}/m_{light,3d}.png
python3 "$s/sheet.py" "$s/m2.png" 2 .5 {school,burnt,forest}/m_{light,3d}.png
python3 "$s/sheet.py" "$s/m3.png" 3 .33 {haze,school,moon}/m_now.png {haze,school}/m_sharp.png moon/m_smooth.png {haze,school,pyramid}/m_smooth.png
