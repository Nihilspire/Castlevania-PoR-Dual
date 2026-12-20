package com.jack.pordual;

import java.util.ArrayList;
import java.util.List;

/** The app's screen layouts (MainActivity's own code, mkharness.py) on the user's three devices, in every SCREEN LAYOUT.
 *    LayoutTest dump    every state with the LINK panel on, a line each (layout.sh compares two releases' lines)
 *    LayoutTest         LINK PANEL OFF (0.60): what's shown, where, over what; DOMINUS (0.61) with it on and off */
final class LayoutTest {
    static final String[] MODES = { "ORIGINAL", "SWAPPED", "WIDE", "DOMINUS", "WIDE SINGLE SCREEN" };
    /** name, main display, second display, density, WIDE's width on the main display */
    static final Object[][] DEVICES = {
        { "Duo", 1920, 1080, 1280, 960, 2.31f, 43 }, { "Duo, one display", 1920, 1080, 0, 0, 2.31f, 43 },
        { "Konkr", 960, 640, 0, 0, 1.5f, 16 }, { "Pocket S", 2560, 1440, 0, 0, 3f, 43 },
        { "a 4:3 screen", 1280, 960, 0, 0, 2f, 0 }, { "a square one", 1080, 1080, 0, 0, 2f, 0 } };

    static int checks, bad;
    static String where = "";
    static void need(boolean ok, String what) {
        checks++;
        if (!ok) { bad++; System.out.println("FAIL: " + where + ": " + what); }
    }

    /** The app as it opens on a device: the panes as layoutScreens makes them, the launcher up. */
    static Act open(Object[] d, int mode) {
        final Act a = new Act();
        Base.act = a;
        Native.wide = -1;
        a.dw = (Integer) d[1]; a.dh = (Integer) d[2]; a.sw = (Integer) d[3]; a.sh = (Integer) d[4];
        a.tab.dens = (Float) d[5];
        a.presentation = a.sw > 0 ? a : null;
        a.game.name = "game"; a.map.name = "map"; a.link.name = "link"; a.menu.name = "menu"; a.tab.name = "tab";
        a.game.sized = new Runnable() { public void run() { a.gameSized(); } };
        a.topPane.addView(a.menu);
        if (mode >= 0) a.prefs.putInt("screenMode", mode);
        a.arrangeViews();
        settings(a);
        return a;
    }

    /** applySettings' part of it. */
    static void settings(Act a) { a.applyWide(); a.arrangeViews(); pass(a); }

    static void play(Act a) { a.started = a.running = true; a.closeMenu(); pass(a); }

    /** Android's layout passes until nothing asks for another. */
    static void pass(Act a) {
        for (int i = 0; i < 10; i++) {
            a.dirty = false;
            boolean row = a.presentation == null, top = a.topPane.vis != View.GONE, low = a.lowPane.vis != View.GONE;
            int w = row && top && low ? a.dw * 2 / 3 : a.dw;
            if (top) one(a.topPane, w, a.dh);
            if (low) one(a.lowPane, row ? (top ? a.dw - w : a.dw) : a.sw, row ? a.dh : a.sh);
            if (!a.dirty) return;
        }
        need(false, "the layout never settles");
    }
    static void one(View v, int w, int h) { v.measure(w, h); v.layout(0, 0, w, h); }

    static boolean shown(View v) { return v.vis == View.VISIBLE && v.parent != null && v.parent.vis == View.VISIBLE && v.r > v.l && v.b > v.t && v.l < v.parent.r && v.r > 0; }
    static String rect(View v) { return shown(v) ? v.parent.name + " " + v.l + "," + v.t + "," + v.r + "," + v.b : "-"; }

    static String line(Act a) {
        StringBuilder s = new StringBuilder();
        for (View v : new View[] { a.game, a.map, a.link, a.tab, a.menu }) s.append(v.name).append(' ').append(rect(v)).append("; ");
        // the order of those seen in one pane
        for (ViewGroup p : new ViewGroup[] { a.topPane, a.lowPane }) {
            s.append(p.name).append(':');
            for (View v : p.kids) if (shown(v)) s.append(' ').append(v.name);
            s.append("; ");
        }
        return s + "wide " + Native.wide + " open " + a.panelOpen + " said " + a.said;
    }

    /** The picture a DS screen's view draws (ScreenView.place): left, top, right, bottom in its pane, and its scale. */
    static float[] picture(Act a, ScreenView v) {
        float sw = v == a.game ? 256 + 2 * Math.max(0, Native.wide) : 256;
        float vw = v.getWidth() - 2 * v.frame, vh = v.getHeight() - 2 * v.frame, s = Math.min(vw / sw, vh / 192f);
        float w = sw * s, h = 192 * s, x = v.l + v.frame + (vw - w) / 2, y = v.t + v.frame + (vh - h) / 2;
        return new float[] { x, y, x + w, y + h, s };
    }

    public static void main(String[] args) {
        if (args.length > 0) dump(); else { off(); dominus(); System.out.println(checks + " checks, " + bad + " failed"); if (bad > 0) System.exit(1); }
    }

    static void dump() {
        for (Object[] d : DEVICES) for (int mode = -1; mode < 5; mode++) for (int swap = 0; swap < 2; swap++) {
            final Act a = open(d, mode);
            final String at = d[0] + " " + (mode < 0 ? "none picked" : MODES[mode]) + (swap > 0 ? " R2" : "") + " ";
            System.out.println(at + "menu: " + line(a));
            play(a);
            if (swap > 0) { a.swapScreens(); pass(a); }
            System.out.println(at + "play: " + line(a));
            android.animation.ValueAnimator.each = new Runnable() { public void run() { pass(a); System.out.println(at + "slide: " + line(a)); } };
            a.setPanel(true); pass(a);
            System.out.println(at + "open: " + line(a));
            a.swapScreens(); pass(a);
            System.out.println(at + "open, R2: " + line(a));
            a.swapScreens(); a.setPanelFull(true); pass(a);
            System.out.println(at + "signing: " + line(a));
            a.setPanelCompact(true); pass(a);
            System.out.println(at + "signed: " + line(a));
            for (int i = 0; i < 3; i++) { a.stepBack(); pass(a); System.out.println(at + "back " + i + ": " + line(a)); }
            android.animation.ValueAnimator.each = null;
        }
    }

    static void off() {
        for (Object[] d : DEVICES) for (int mode = -1; mode < 5; mode++) for (int swap = 0; swap < 2; swap++) {
            final Act a = open(d, mode);
            where = d[0] + " " + (mode < 0 ? "none picked" : MODES[mode]) + (swap > 0 ? " R2" : "");
            play(a);
            if (swap > 0) { a.swapScreens(); pass(a); }
            final String on = state(a);
            // turned off as SETTINGS does it: in the pause menu
            a.openMenu(); a.prefs.putBoolean("linkOn", false); a.said.clear(); settings(a);
            need(!shown(a.tab), "no tab under the menu");
            a.closeMenu(); pass(a);
            boolean single = a.wideSingle();
            a.said.removeIf(s -> s.contains("relayout"));
            need(a.said.isEmpty(), "the page hears nothing: " + a.said);
            shut(a, single);
            final int[] steps = { 0, 0 };
            android.animation.ValueAnimator.each = new Runnable() { public void run() {
                pass(a); steps[0]++;
                View side = a.sideScreen();
                need(!shown(a.link), "the panel never shows while the drawer slides");
                need(!single(a) || a.tab.r == side.l, "the tab rides on the drawer's edge: " + a.tab.r + " " + side.l);
                need(!single(a) || a.map.getWidth() + a.game.getWidth() == steps[1] || steps[1] == 0, "the drawer slides, never resizing");
                steps[1] = a.map.getWidth() + a.game.getWidth();
            } };
            a.setPanel(true); pass(a);
            if (!single) {
                need(steps[0] == 0 && !a.panelOpen && a.panelT == 0, "nothing to open");
                shut(a, false);
            } else {
                need(steps[0] > 0 && a.panelOpen, "the drawer opens");
                drawer(a, a.swapped());
                a.setPanelFull(true); pass(a);                                // a late call of the page's
                need(!a.panelFull, "the page can't open its signing pad");
                a.setPanelCompact(true); pass(a);
                need(!a.panelCompact, "nor make the drawer its small box");
                drawer(a, a.swapped());
                a.swapScreens(); pass(a);                                     // R2 with it open
                need(a.panelOpen, "R2 leaves it open"); drawer(a, a.swapped());
                a.swapScreens(); pass(a); drawer(a, a.swapped());
                a.stepBack(); pass(a);
                need(!a.panelOpen && !a.menuOpen, "BACK shuts it first"); shut(a, true);
                a.setPanel(true); a.openMenu(); pass(a);
                need(!a.panelOpen && !shown(a.sideScreen()) && !shown(a.tab), "the pause menu shuts it");
                a.closeMenu(); pass(a); shut(a, true);
            }
            android.animation.ValueAnimator.each = null;
            need(a.said.stream().allMatch(s -> s.contains("relayout")), "the page heard nothing: " + a.said);
            a.stepBack(); pass(a);
            need(a.menuOpen, "BACK opens the menu");
            // and on again: as if it had never been off
            a.prefs.putBoolean("linkOn", true); settings(a); a.closeMenu(); pass(a);
            need(state(a).equals(on), "on again, as before:\n  " + on + "\n  " + state(a));
        }
        // a second display comes and goes with no layout picked: the drawer doesn't stay open with nothing to shut it
        for (int swap = 0; swap < 2; swap++) {
            where = "a display added, swap " + swap;
            Act a = open(DEVICES[1], -1);
            a.prefs.putBoolean("linkOn", false); settings(a); play(a);
            if (swap > 0) { a.swapScreens(); pass(a); }
            a.setPanel(true); pass(a); drawer(a, swap > 0);
            a.sw = 1280; a.sh = 960; a.presentation = a; a.arrangeViews(); pass(a);
            need(a.screenMode() == 2 && !a.panelOpen, "WIDE, nothing open"); shut(a, false);
            a.stepBack(); need(a.menuOpen, "BACK opens the menu"); a.closeMenu(); pass(a);
            a.sw = 0; a.presentation = null; a.arrangeViews(); pass(a); shut(a, true);
            a.setPanel(true); pass(a); drawer(a, swap > 0);
        }
        // the sizes the notes give
        where = "sizes";
        int[][] want = { { 1920, 1080, 768, 4, 3 }, { 960, 640, 512, 3, 2 }, { 2560, 1440, 1024, 5, 4 } };
        for (int[] q : want) {
            int[] r = Act.sideRect(q[0], q[1], q[2], q[3], 1f);
            need(r[2] - r[0] - 2 * q[3] == 256 * q[4] && r[3] - r[1] - 2 * q[3] == 192 * q[4], q[0] + " x " + q[1] + ": the DS screen at " + q[4] + "x");
        }
    }
    static boolean single(Act a) { return a.wideSingle(); }
    static boolean near(int a, int b, int by) { return Math.abs(a - b) <= by; }

    /** DOMINUS (0.61): the map at the top right, the LINK panel at the bottom right; with LINK PANEL OFF the official
     *  collection's three (game, map, status page), the status page in the panel's place while there is one. */
    static void dominus() {
        for (Object[] d : DEVICES) for (int swap = 0; swap < 2; swap++) {
            Act a = open(d, 3);
            where = d[0] + " DOMINUS" + (swap > 0 ? " R2" : "");
            play(a);
            if (swap > 0) { a.swapScreens(); pass(a); }
            ScreenView big = swap > 0 ? a.map : a.game, small = swap > 0 ? a.game : a.map;
            need(shown(a.link) && shown(big) && shown(small) && !shown(a.tab), "all three, no tab");
            need(big.l == 0 && big.b == a.dh && big.r == small.l && small.l == a.link.l && small.r == a.dw && a.link.r == a.dw, "the large one, then the column");
            need(small.t == 0 && small.b == a.link.t && a.link.b == a.dh, "the small one above the panel, nothing between or left over");
            need(near(small.getHeight(), a.link.getHeight(), 1), "half the column each");
            need(big.getWidth() >= a.dw * 0.59f || big.getWidth() == a.dh * 4 / 3, "the game as large as it was");
            String on = state(a);

            a.prefs.putBoolean("linkOn", false); settings(a);
            need(!shown(a.link), "LINK off, nothing read yet: no page"); shut(a, false);
            a.status.shown = true; a.topPane.requestLayout(); pass(a);       // a game is in play (statusFrame)
            float[] g = picture(a, big), m = picture(a, small);
            need(shown(a.link) && a.link.l == small.l && a.link.r == small.r && near(a.link.getHeight(), small.getHeight(), 1), "the status page under the small screen, its size");
            need(small.b == a.link.t && big.t == small.t && near(big.b, a.link.b, 1), "the three edge to edge, level at the top and the foot");
            need(near(big.getHeight(), 2 * small.getHeight(), 1) && near(big.getWidth(), 2 * small.getWidth(), 2), "half the game's size each");
            need(near(big.l, a.dw - small.r, 1) && near(big.t, a.dh - big.b, 1), "in the middle of the display");
            need(big.l == 0 || big.t == 0, "as large as fits");
            need(near(Math.round(g[2] - g[0]), big.getWidth(), 1) && near(Math.round(m[3] - m[1]), small.getHeight(), 1), "the pictures fill their rectangles");
            String page = rect(a.link);
            a.swapScreens(); pass(a);
            need(rect(a.link).equals(page), "R2 leaves the status page where it is");
            a.swapScreens(); pass(a);
            a.openMenu(); pass(a);
            need(shown(a.link), "the pause menu: as it was, under it"); a.closeMenu(); pass(a);
            a.status.shown = false; a.topPane.requestLayout(); pass(a); shut(a, false);      // the title, another mode
            a.status.shown = true; a.running = false; a.topPane.requestLayout(); pass(a);
            need(!shown(a.link), "no game running: no page"); a.running = true;
            a.prefs.putBoolean("linkOn", true); settings(a);
            need(state(a).equals(on), "the panel on again, as before:\n  " + on + "\n  " + state(a));
            // the page is DOMINUS's alone
            a.prefs.putBoolean("linkOn", false);
            for (int mode : new int[] { 0, 1, 2, 4 }) { a.prefs.putInt("screenMode", mode); settings(a); need(!shown(a.link), "no status page in " + MODES[mode]); }
        }
        where = "sizes";
        int[][] want = { { 1920, 1080, 1280, 960, 640, 480 }, { 960, 640, 640, 480, 320, 240 }, { 2560, 1440, 1706, 1280, 853, 640 } };
        for (int[] q : want) {
            int[][] r = Act.dominusThree(q[0], q[1], true);
            need(near(r[0][2] - r[0][0], q[2], 1) && r[0][3] - r[0][1] == q[3] && near(r[2][2] - r[2][0], q[4], 1) && r[2][3] - r[2][1] == q[5]
                 && near(r[1][2] - r[1][0], q[4], 1) && r[1][3] - r[1][1] == q[5], q[0] + " x " + q[1] + ": " + java.util.Arrays.deepToString(r));
        }
    }

    static String state(Act a) { String s = line(a); return s.substring(0, s.indexOf(" said ")); }

    /** LINK off, in play, nothing slid in. */
    static void shut(Act a, boolean single) {
        need(!shown(a.link), "no LINK panel");
        need(shown(a.tab) == single, "the tab only where there's a drawer");
        if (single) {
            View side = a.sideScreen(), full = side == a.game ? a.map : a.game;
            need(!shown(side) && shown(full), "one DS screen fills the display");
            need(full.getWidth() == a.dw && full.getHeight() == a.dh, "all of it");
            need(a.tab.r == a.dw, "the tab at the right edge");
            return;
        }
        need(shown(a.game) && shown(a.map), "both DS screens shown");
        if (a.dominus()) {
            ScreenView big = a.swapped() ? a.map : a.game, small = a.swapped() ? a.game : a.map;
            need(shown(big) && big.r == small.l && near(big.getWidth(), 2 * small.getWidth(), 2), "DOMINUS, no status page: side by side, one half the other's size");
            need(near(small.t + small.b, a.dh, 2), "DOMINUS, no status page: the small one halfway down");
        } else if (a.game.parent == a.map.parent) need(false, "each in its own pane");
    }

    /** LINK off, WIDE SINGLE SCREEN, the drawer open. */
    static void drawer(Act a, boolean swapped) {
        ScreenView side = swapped ? a.game : a.map, full = swapped ? a.map : a.game;
        need(side == a.sideScreen() && shown(side) && shown(full) && !shown(a.link) && shown(a.tab), "both DS screens and the tab, no LINK panel");
        need(a.topPane.indexOfChild(side) > a.topPane.indexOfChild(full), "the drawer over the other screen");
        need(a.topPane.indexOfChild(a.tab) > a.topPane.indexOfChild(side) && a.topPane.indexOfChild(a.menu) > a.topPane.indexOfChild(side), "the tab and the menu over it");
        need(side.r == a.dw && side.l >= 0 && side.t >= 0 && side.b <= a.dh && Math.abs(side.t + side.b - a.dh) <= 1, "at the right edge, halfway down: " + rect(side));
        need(full.getWidth() == a.dw && full.getHeight() == a.dh, "the other still fills the display");
        need(a.tab.r == side.l, "the tab on its edge");
        float[] p = picture(a, side);
        need(Math.abs(p[0] - side.l - side.frame) < 1.01f && Math.abs(p[1] - side.t - side.frame) < 1.01f, "the picture fills it but for the edge");
        need(Math.abs(p[4] - Math.round(p[4])) < 0.02f, "a whole number of pixels each: " + p[4]);
        need(side.solid && !full.solid && full.frame == 0 && side.frame > 0, "its touches stay on it");
        need(Native.wide == (swapped ? 0 : a.wideFitNow()), "WIDE's width: " + Native.wide);
        need(side.getWidth() <= a.dw * 0.75f, "it leaves the game a quarter of the width or more");
    }
}
