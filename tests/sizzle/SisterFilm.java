package com.jack.pordual;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.Locale;

/** The 0.59 GIFs' Sisters (tests/sizzle, sisterfilm.py): the app's own SisterCursor, a game frame a line, as
 *  MainActivity.cursorFrame steps it. Lines on stdin: "LEAD SX SY R" (2 Stella, 3 Loretta; the right stick, -1 to 1; R
 *  held, 0 or 1), each 1/60 s after the last. Answers each with "X Y DOWN TX TY ALPHA": the cursor, whether it
 *  touches, the touch's point, how strongly it is drawn. Used live while scouting a take, and over a whole clip. */
public class SisterFilm {
    public static void main(String[] a) throws Exception {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
        SisterCursor c = new SisterCursor();
        long n = 0;
        for (String line; (line = in.readLine()) != null; ) {
            String[] s = line.trim().split(" ");
            if (s.length < 4) continue;
            long now = 10000 + Math.round(n++ * 1000.0 / 60);
            c.step(now, true, Integer.parseInt(s[0]), Float.parseFloat(s[1]), Float.parseFloat(s[2]), s[3].equals("1"));
            System.out.println(String.format(Locale.ROOT, "%.2f %.2f %d %d %d %.3f", c.x, c.y, c.down ? 1 : 0, c.tx, c.ty, c.alpha(now)));
            System.out.flush();
        }
    }
}
