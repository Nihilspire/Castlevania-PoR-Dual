"""pictures side by side: python3 sheet.py OUT.png COLUMNS SCALE FILE.ppm..."""
import sys
from PIL import Image
out, cols, sc = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); ims = [Image.open(f).convert('RGB') for f in sys.argv[4:]]
w, h = [int(v * sc) for v in ims[0].size]; s = Image.new('RGB', (w * cols, h * -(-len(ims) // cols)))
for i, m in enumerate(ims): s.paste(m.resize((w, h), 0 if sc >= 1 else 1), (i % cols * w, i // cols * h))
s.save(out)
