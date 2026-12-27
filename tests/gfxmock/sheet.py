"""sheet.py OUT COLS SCALE files... : a contact sheet"""
import sys
from PIL import Image
o, c, s = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); I = [Image.open(f).convert('RGB') for f in sys.argv[4:]]
I = [i.resize((int(i.width * s), int(i.height * s)), Image.LANCZOS if s < 1 else Image.NEAREST) for i in I]
w, h = max(i.width for i in I), max(i.height for i in I)
S = Image.new('RGB', (c * (w + 4), ((len(I) + c - 1) // c) * (h + 4)))
for k, i in enumerate(I): S.paste(i, (k % c * (w + 4), k // c * (h + 4)))
S.save(o)
