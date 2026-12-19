package com.jack.pordual;

/** SisterCursor (0.56) on the PC's JVM: the stick's speed at any frame rate, the screen's edges, taps and holds for both
 *  sisters, the gap between touches, going off and on. --track MS R... prints a tap's touches. Run by altmode.sh. */
public final class SisterCursorTest {
    static int n, bad;
    static void ok(boolean c, String what) { n++; if (!c) { bad++; System.out.println("FAIL " + what); } }
    static final int S = SisterCursor.STELLA, L = SisterCursor.LORETTA;

    public static void main(String[] a) {
        if (a.length == 5 && a[0].equals("--track")) {   // WHO X Y MS: R held MS ms at X, Y, the touch on each of 60 frames ("x y" or "up")
            SisterCursor c = new SisterCursor();
            int who = Integer.parseInt(a[1]), ms = Integer.parseInt(a[4]);
            c.x = Integer.parseInt(a[2]); c.y = Integer.parseInt(a[3]);
            c.step(0, true, who, 0, 0, false);
            for (int i = 1; i <= 60; i++) {
                c.step(i * 1000L / 60, true, who, 0, 0, i * 1000L / 60 <= ms);
                System.out.println(c.down ? c.tx + " " + c.ty : "up");
            }
            return;
        }
        // the same distance in the same time at 30, 60, 120 and 144 frames a second
        float far = 0;
        for (int hz : new int[] { 30, 60, 120, 144 }) {
            SisterCursor c = new SisterCursor();
            long t0 = 1000000;
            for (int i = 0; i <= hz / 4; i++) c.step(t0 + i * 1000L / hz, true, S, 0.9f, 0, false);
            if (far == 0) far = c.x; else ok(Math.abs(c.x - far) < 8, hz + " Hz: " + c.x + " against " + far);
            ok(c.y == SisterCursor.H / 2, hz + " Hz straight");
            ok(!c.down, "no touch without R");
        }
        // full tilt crosses half the screen in about 0.28 s; a resting stick's drift does nothing
        SisterCursor c = new SisterCursor();
        long t = 5000;
        for (int i = 0; i < 100; i++) c.step(t += 16, true, S, 0.12f, -0.1f, false);
        ok(c.x == 128 && c.y == 96 && c.alpha(t) == 0, "drift inside the dead zone");
        int f = 0;
        while (c.x < 255 && f < 200) { c.step(t += 16, true, S, 1, 0, false); f++; }
        ok(f > 12 && f < 24, "to the right edge in " + f + " frames");
        ok(c.alpha(t) == 1, "drawn while it moves");
        for (int i = 0; i < 60; i++) c.step(t += 16, true, S, 1, 1, false);
        ok(c.x == 255 && c.y == 191, "stops at the corner: " + c.x + "," + c.y);
        for (int i = 0; i < 200; i++) c.step(t += 16, true, S, -1, -1, false);
        ok(c.x == 0 && c.y == 0, "and the other");
        // diagonal is no faster than straight
        SisterCursor d = new SisterCursor(), e = new SisterCursor();
        for (int i = 0; i < 10; i++) { d.step(16 * i, true, S, 1, 0, false); e.step(16 * i, true, S, 0.7071f, 0.7071f, false); }
        ok(Math.abs((d.x - 128) - Math.hypot(e.x - 128, e.y - 96)) < 0.5, "diagonal speed");

        // Stella, a quick tap with the stick still: one stroke, all of it, moving every frame, and back the other way next
        c = new SisterCursor(); t = 0;
        c.step(t += 16, true, S, 0, 0, false);
        int lo = 999, hi = -1, down = 0, dir = 0, last = -1, still = 0;
        for (int i = 0; i < 40; i++) {
            c.step(t += 16, true, S, 0, 0, i < 2);
            if (c.down) { down++; lo = Math.min(lo, c.tx); hi = Math.max(hi, c.tx); if (last >= 0) { dir += Integer.signum(c.tx - last); if (c.tx == last) still++; } last = c.tx; ok(c.ty == 96, "level"); }
        }
        ok(down >= 6 && down <= 9, "a stroke's frames: " + down);
        ok(hi - lo >= 24, "a stroke's length: " + lo + "-" + hi);
        ok(still <= 1, "it moves every frame");
        int first = Integer.signum(dir); dir = 0; last = -1;
        for (int i = 0; i < 40; i++) { c.step(t += 16, true, S, 0, 0, i < 2); if (c.down) { if (last >= 0) dir += Integer.signum(c.tx - last); last = c.tx; } }
        ok(first != 0 && Integer.signum(dir) == -first, "the next goes back");
        // at the screen's edge it keeps its length
        for (int i = 0; i < 100; i++) c.step(t += 16, true, S, 1, 0, false);
        lo = 999; hi = -1;
        for (int i = 0; i < 40; i++) { c.step(t += 16, true, S, 0, 0, i < 2); if (c.down) { lo = Math.min(lo, c.tx); hi = Math.max(hi, c.tx); } }
        ok(hi - lo >= 24 && hi <= 255, "a stroke at the edge: " + lo + "-" + hi);
        // R held and the stick moved: the touch is the cursor
        c = new SisterCursor(); t = 0;
        c.step(t += 16, true, S, 0, 0, false);
        for (int i = 0; i < 20; i++) { c.step(t += 16, true, S, 0.8f, 0.3f, true); ok(c.down && Math.abs(c.tx - c.x) <= 0.5f && Math.abs(c.ty - c.y) <= 0.5f, "dragging " + i); }
        c.step(t += 16, true, S, 0, 0, false);
        ok(!c.down, "let go");
        // the stick takes over from a stroke
        c = new SisterCursor(); t = 0;
        c.step(t += 16, true, S, 0, 0, false); c.step(t += 16, true, S, 0, 0, true); c.step(t += 16, true, S, 0, 0, true);
        for (int i = 0; i < 4; i++) c.step(t += 16, true, S, 1, 0, true);
        ok(c.down && Math.abs(c.tx - c.x) <= 0.5f, "the stick leads the blade");

        // Loretta: held at the cursor, long enough on a tap
        c = new SisterCursor(); t = 0; down = 0;
        c.step(t += 16, true, L, 0, 0, false);
        for (int i = 0; i < 40; i++) { c.step(t += 16, true, L, 0, 0, i < 1); if (c.down) { down++; ok(c.tx == 128 && c.ty == 96, "still"); } }
        ok(down >= 6 && down <= 9, "a tap's frames: " + down);
        down = 0;
        for (int i = 0; i < 60; i++) { c.step(t += 16, true, L, 0, 0, i < 50); if (c.down) down++; }
        ok(down == 50 || down == 51, "held as long as R: " + down);

        // tapping fast: every touch apart from the last by a gap the game can see
        for (int who : new int[] { S, L }) {
            c = new SisterCursor(); t = 0; int ups = 0, gap = 99, touches = 0; boolean was = false;
            java.util.Random rnd = new java.util.Random(7);
            boolean r = false;
            for (int i = 0; i < 5000; i++) {
                if (rnd.nextInt(4) == 0) r = !r;
                c.step(t += 16, true, who, 0, 0, r);
                if (c.down && !was) { touches++; if (touches > 1) gap = Math.min(gap, ups); }
                ups = c.down ? 0 : ups + 1;
                was = c.down;
                ok(c.tx >= 0 && c.tx < 256 && c.ty >= 0 && c.ty < 192, "on the screen");
            }
            ok(touches > 200 && gap >= 2, who + ": " + touches + " touches, the least gap " + gap + " frames");
        }

        // off: no touch, not drawn, its place kept; R held across is no press
        c = new SisterCursor(); t = 0;
        for (int i = 0; i < 20; i++) c.step(t += 16, true, S, 1, 0, true);
        float at = c.x;
        c.step(t += 16, false, S, 1, 0, true);
        ok(!c.down && c.alpha(t) == 0 && c.x == at, "off");
        for (int i = 0; i < 20; i++) c.step(t += 16, true, S, 0, 0, true);
        ok(!c.down, "R held as play comes back");
        c.step(t += 16, true, S, 0, 0, false); c.step(t += 16, true, S, 0, 0, true);
        ok(c.down, "pressed again");
        // left alone it fades, and comes back
        for (int i = 0; i < 20; i++) c.step(t += 16, true, S, 0, 0, false);
        ok(c.alpha(t) == 1, "still drawn");
        for (int i = 0; i < 400; i++) c.step(t += 16, true, S, 0, 0, false);
        ok(c.alpha(t) == 0, "faded");
        c.step(t += 16, true, S, 0, 0.5f, false);
        ok(c.alpha(t) == 1, "back with the stick");
        // a long hitch moves it no further than one long frame
        float y0 = c.y; c.step(t += 5000, true, S, 0, -1, false);
        ok(Math.abs(c.y - y0) <= SisterCursor.SPEED * SisterCursor.MAX_DT / 1000f + 0.5f, "after a hitch");

        // which axes are the right stick
        float no = Float.NaN;
        ok(java.util.Arrays.equals(SisterCursor.stick(-1, -1, no, no), new int[] { 11, 14 }), "Z and RZ (the Duo)");
        ok(java.util.Arrays.equals(SisterCursor.stick(0, 0, -1, -1), new int[] { 12, 13 }), "RX and RY, Z and RZ triggers");
        ok(java.util.Arrays.equals(SisterCursor.stick(-1, -1, -1, -1), new int[] { 11, 14 }), "both: Z and RZ");
        ok(SisterCursor.stick(no, no, no, no) == null && SisterCursor.stick(0, 0, 0, 0) == null, "none");
        System.out.println("SisterCursor: " + (n - bad) + " of " + n + " checks pass");
        if (bad > 0) System.exit(1);
    }
}
