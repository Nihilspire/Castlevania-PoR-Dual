"""paintings entered, two at a time; then drawn as rooms3.py does"""
import sys, os
from concurrent.futures import ThreadPoolExecutor
import rooms3
from rooms3 import Seq, draw, ROOM, H, AFTER
L = [(0,11,0,144),(0,11,0,368),(0,11,0,448),(0,1,0,128),(0,4,18,128),(2,2,22,202),(4,1,7,310),(8,0,8,416),(6,0,6,96)]
def one(a):
    s = Seq('paint_%d_%d_%d_%d' % a)
    try:
        s.d.cmd('warp %d %d %d %d 120' % a, 'settle 600 60', 'cap 1 0'); r = s.d.u32(ROOM)
        for k in range(260):
            s.one('U' if k % 20 < 4 else '')
            if s.d.u32(ROOM) != r: s.at = s.i - 1; break
        if s.at is None: s.end(False); return s.name, None
        for _ in range(AFTER + 60): s.one()
        s.end(True); return s.name, draw(s.name, H + 'por-work/look/flash_new', H + 'por-work/look/gltest')
    except Exception as e: s.end(False); return s.name, repr(e)
with ThreadPoolExecutor(3) as x:
    for n, r in x.map(one, L):
        if not isinstance(r, tuple): print(n, r or 'not entered'); continue
        _, w, lit = r; print(n, 'entered; lit frames', len(lit), 'most off %.1f at frame %+d, whole %+.1f' % (w[2], w[0] * 2, w[3]) if w else 'nothing lit', '; first lit frames whole', [round(x[3], 1) for x in lit[:6]])
