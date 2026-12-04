package com.jack.pordual;

/** Where the panel's pull tab is drawn and where it takes a tap (0.25, the user: "increase the touch target on the
 *  slide out tab so its easier to hit").
 *
 *  The drawing keeps 0.7's size (the user asked for a smaller tab then): h/7 tall, 2/5 of that wide, on the panel's
 *  left edge. That is about 27 dp wide on the Duo, under Android's 48 dp. The tap area adds an unseen margin, as the
 *  family's touch passes do: MARGIN_X_DP to the left (over the map, which takes no touches; in WIDE SINGLE SCREEN
 *  over the game's wide side while shut) and MARGIN_Y_DP above and below. It never reaches past the panel's edge, so
 *  the open panel keeps every tap on it, and it stays inside the pane.
 *
 *  Plain Java with no Android classes: tests/tabhit runs it on the PC. */
final class TabBox {
    static final int MARGIN_X_DP = 40, MARGIN_Y_DP = 16, MIN_DP = 48;

    private TabBox() {}

    /** The drawn tab's size, as 0.7-0.24 placed it: {width, height}. */
    static int[] drawnSize(int h) {
        int th = Math.max(44, h / 7), tw = Math.max(22, th * 2 / 5);
        return new int[] { tw, th };
    }

    /** x: the panel's left edge in the pane (the pane's width while shut); h: the pane's height; density: px per dp
     *  on the pane's display. Returns the tap area {left, top, right, bottom}, then the drawn tab's
     *  {left, top, right, bottom}, both in the pane's pixels. */
    static int[] place(int x, int h, float density) {
        int[] s = drawnSize(h);
        int tw = s[0], th = s[1];
        int dl = x - tw, dt = (h - th) / 2, dr = x, db = (h + th) / 2;
        // the margins, and never less than 48 dp each way in all (a small pane on a dense screen)
        int min = (int) Math.ceil(MIN_DP * density);
        int mx = Math.max(Math.round(MARGIN_X_DP * density), min - tw);
        int my = Math.max(Math.round(MARGIN_Y_DP * density), (min - th + 1) / 2);
        int hl = Math.max(0, dl - mx), ht = Math.max(0, dt - my), hb = Math.min(h, db + my);
        return new int[] { hl, ht, dr, hb, dl, dt, dr, db };
    }
}
