import glob, os
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'Renders'))   # beside por-dual
for f in sorted(glob.glob(R + '/device-0.*/*.png')):
    print(Image.open(f).size, f.split('/')[-2] + '/' + f.split('/')[-1])
