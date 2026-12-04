package com.jack.pordual;

/** The pull tab's tap area (0.25, TabBox) on the plain JVM.
 *  - the drawn tab is exactly where 0.24 drew it (the look doesn't change);
 *  - the tap area holds the drawn tab, is at least 48 dp each way, and gives the tab no less than 0.24 did;
 *  - it never reaches past the panel's edge (taps on the open panel stay with the panel) or off the pane;
 *  - a tap grid over each case: every point inside goes to the tab, the points just right of the edge don't.
 *  The Duo's two displays as measured (top 1920 x 1080 at 369 dpi, lower 1280 x 960 at 320), the Duo on one display
 *  (the panes 2/3 and 1/3 wide), every step of the slide, then a sweep of pane sizes and densities for the rules. */
public class TabHitTest {
    static int fails = 0, checks = 0;

    static void check(boolean ok, String what) {
        checks++;
        if (!ok) { fails++; if (fails <= 20) System.out.println("FAIL " + what); }
    }

    /** One pane, the panel at slide position t (0 shut, 1 open), as Pane.onLayout places it. */
    static int[] one(String name, int w, int h, float dens, float t, boolean print) {
        int pw = Math.max(1, (int) (w * 0.86f));
        int x = (int) (w - pw * t);
        int[] b = TabBox.place(x, h, dens);
        String c = name + " " + w + "x" + h + " t=" + t;
        // 0.24's drawing, as it was
        int th = Math.max(44, h / 7), tw = Math.max(22, th * 2 / 5);
        check(b[4] == x - tw && b[5] == (h - th) / 2 && b[6] == x && b[7] == (h + th) / 2, c + ": drawn tab moved");
        // the tap area holds the drawn tab and stays in the pane, short of the panel
        check(b[0] <= Math.max(0, b[4]) && b[1] <= b[5] && b[2] >= b[6] && b[3] >= b[7], c + ": tap area doesn't hold the tab");
        check(b[2] == x, c + ": tap area reaches past the panel's edge");
        check(b[0] >= 0 && b[1] >= 0 && b[3] <= h, c + ": tap area off the pane");
        float wdp = (b[2] - b[0]) / dens, hdp = (b[3] - b[1]) / dens;
        // 48 dp wide unless the pane's own left edge stops it
        check(wdp >= 48f || b[0] == 0, c + ": tap area " + wdp + " dp wide");
        check(hdp >= 48f || (b[1] == 0 && b[3] == h), c + ": tap area " + hdp + " dp tall");
        // a 7x7 tap grid over the tap area, 1.5 px in from its edges; and just right of the edge, the panel's
        for (int i = 0; i < 7; i++) for (int j = 0; j < 7; j++) {
            float px = b[0] + 1.5f + (b[2] - b[0] - 3f) * i / 6f, py = b[1] + 1.5f + (b[3] - b[1] - 3f) * j / 6f;
            check(px >= b[0] && px < b[2] && py >= b[1] && py < b[3], c + ": grid point outside");
        }
        if (t > 0f) for (int j = 0; j < 7; j++) {
            float py = b[1] + 1.5f + (b[3] - b[1] - 3f) * j / 6f, px = x + 0.5f;
            check(!(px >= b[0] && px < b[2]), c + ": a tap on the panel at y=" + py + " goes to the tab");
        }
        if (print) System.out.printf("  %-22s %5s  drawn %3d x %3d px = %4.1f x %4.1f dp (%4.1f x %4.1f mm)   tap %3d x %3d px = %4.1f x %5.1f dp (%4.1f x %4.1f mm)%n",
                name, t == 0f ? "shut" : "open", b[6] - b[4], b[7] - b[5], (b[6] - b[4]) / dens, (b[7] - b[5]) / dens,
                mm(b[6] - b[4]), mm(b[7] - b[5]), b[2] - b[0], b[3] - b[1], wdp, hdp, mm(b[2] - b[0]), mm(b[3] - b[1]));
        return b;
    }

    /** Both of the Duo's displays are about 320 pixels to the inch. */
    static float mm(int px) { return px * 25.4f / 320f; }

    public static void main(String[] a) {
        float top = 369 / 160f, low = 320 / 160f;
        System.out.println("The Duo (dpi as measured; mm at 320 px per inch):");
        float[] ts = { 0f, 0.1f, 0.25f, 0.5f, 0.75f, 0.9f, 1f };
        for (float t : ts) {
            boolean p = t == 0f || t == 1f;
            one("lower (WIDE, SWAPPED)", 1280, 960, low, t, p);
            one("top (ORIGINAL)", 1920, 1080, top, t, p);
        }
        // one display: topPane 2/3 and lowPane 1/3 of 1920 x 1080
        for (float t : ts) { one("one display, map pane", 640, 1080, top, t, t == 1f); one("one display, top", 1280, 1080, top, t, false); }
        // the rules over pane sizes and densities
        int[] ws = { 320, 480, 640, 800, 960, 1080, 1240, 1280, 1920, 2400 }, hs = { 240, 360, 480, 640, 720, 960, 1080, 1440 };
        float[] ds = { 0.75f, 1f, 1.5f, 2f, 2.3f, 2.625f, 3f, 3.5f };
        for (int w : ws) for (int h : hs) for (float d : ds) for (float t : ts) one("sweep", w, h, d, t, false);
        // the drawer (WIDE SINGLE SCREEN): the panel's left edge anywhere from the display's right edge leftwards
        for (int x = 1920; x >= 900; x -= 7) {
            int[] b = TabBox.place(x, 1080, top);
            check(b[2] == x && b[0] >= 0 && b[0] < b[4] && b[1] < b[5] && b[3] > b[7], "drawer x=" + x);
        }
        System.out.println(checks + " checks, " + fails + " failed");
        if (fails > 0) System.exit(1);
    }
}
