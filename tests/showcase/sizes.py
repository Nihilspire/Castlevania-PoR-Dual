import glob
from PIL import Image
for f in sorted(glob.glob('/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/Renders/device-0.*/*.png')):
    print(Image.open(f).size, f.split('/')[-2] + '/' + f.split('/')[-1])
