"""The Sisters by pad in a clip (0.59's 28): the right stick and R as the clip has them, turned into the cursor and the
touches by the app's own SisterCursor (SisterFilm.java, on the PC's JVM), a game frame at a time. game.py gives the
touches to the driver with `stylus`, compose.py draws the ring as ScreenView.drawCursor does and the reel's controller cue.

A clip's keys:
  aim     [(f, x, y)]: from film frame f on, the right stick pushed towards the DS point (x, y), full over when far from
          it and easing off as the cursor comes near, let go once there; None for x: the stick let go
  rkey    [(f0, f1)]: R held over film frames f0..f1-1
  leads   [(f, who)]: who leads from film frame f (2 Stella, 3 Loretta), as the take's RAM has it (game.py checks it)
The stick's own movement (how fast a thumb gets it over) is made up here; what it does to the cursor is the app's."""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.path.join(HERE, '..', '..'))


class Cursor:
    """the app's SisterCursor, live: step(lead, sx, sy, r) -> (x, y, down, tx, ty, alpha), one game frame"""
    def __init__(self, cls):
        os.makedirs(cls, exist_ok=True)
        subprocess.check_call(['javac', '-nowarn', '--release', '8', '-encoding', 'UTF-8', '-d', cls,
                               os.path.join(P, 'app', 'src', 'com', 'jack', 'pordual', 'SisterCursor.java'),
                               os.path.join(HERE, 'SisterFilm.java')])
        self.p = subprocess.Popen(['java', '-cp', cls, 'com.jack.pordual.SisterFilm'], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True)
        self.x, self.y, self.sx, self.sy = 128.0, 96.0, 0.0, 0.0

    def step(self, lead, aim, r):
        """aim: the point the stick is pushed towards, or None"""
        wx = wy = 0.0
        if aim is not None:
            dx, dy = aim[0] - self.x, aim[1] - self.y
            d = (dx * dx + dy * dy) ** 0.5
            if d > 2.5:
                m = min(1.0, 0.34 + d / 60)
                wx, wy = dx / d * m, dy / d * m
        self.sx += (wx - self.sx) * 0.5     # a thumb, not a switch
        self.sy += (wy - self.sy) * 0.5
        if abs(self.sx) + abs(self.sy) < 0.02:
            self.sx = self.sy = 0.0
        self.p.stdin.write('%d %.4f %.4f %d\n' % (lead, self.sx, self.sy, 1 if r else 0))
        self.p.stdin.flush()
        x, y, down, tx, ty, a = self.p.stdout.readline().split()
        self.x, self.y = float(x), float(y)
        return self.x, self.y, int(down), int(tx), int(ty), float(a)

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def at(events, f, default=None):
    v = default
    for e in events:
        if f >= e[0]:
            v = e[1:]
    return v


def schedule(c, frames, cls):
    """the clip's whole cursor, a game frame each (two a film frame):
    {lead, sx, sy, r, x, y, down, tx, ty, a}"""
    cur, out = Cursor(cls), []
    for i in range(2 * frames):
        f = i // 2
        aim = at(c['aim'], f)
        if aim is not None and aim[0] is None:
            aim = None
        lead = at(c['leads'], f)[0]
        r = any(f0 <= f < f1 for f0, f1 in c['rkey'])
        x, y, down, tx, ty, a = cur.step(lead, aim, r)
        out.append({'lead': lead, 'sx': round(cur.sx, 3), 'sy': round(cur.sy, 3), 'r': r, 'x': x, 'y': y,
                    'down': down, 'tx': tx, 'ty': ty, 'a': a})
    cur.close()
    return out
