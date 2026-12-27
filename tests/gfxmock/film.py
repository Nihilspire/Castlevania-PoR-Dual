"""a turn of the 3D camera, 3 s at 16 pictures a second, 1026 x 576: film.py scene PART PARTS; film.py join OUT"""
import os, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx, functools, pickle
from PIL import Image
G = fx.G; N = 48; K = 3; SC = ('haze', 'school', 'pyramid')
if sys.argv[1] == 'join':
    for s in SC:
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-framerate', '16', '-stream_loop', '1', '-i', G + s + '/f%02d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '%s/%s-3d-turn.mp4' % (sys.argv[2], s)])
else:
    s, p, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); d = pickle.load(open(G + s + '/L.pkl', 'rb')); th = fx.thickness; memo = {}
    fx.thickness = lambda al, most: memo.setdefault((al.shape, float(al.sum()), most), None) if memo.get((al.shape, float(al.sum()), most)) is not None else memo.__setitem__((al.shape, float(al.sum()), most), th(al, most)) or memo[(al.shape, float(al.sum()), most)]
    H = d['hud'][:, :fx.VW].repeat(K, 0).repeat(K, 1)
    for i in range(p, N, n):
        a = 2 * np.pi * i / N; im, _ = fx.view3d(s, 14 * np.sin(a), 5 + 2.5 * np.cos(a), K, t=0., d=d); im = im.copy(); im[:34 * K] = H[..., :3] + im[:34 * K] * (1 - H[..., 3:])
        Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8)).save(G + s + '/f%02d.png' % i)
