package com.jack.pordual;

import android.view.KeyEvent;

import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** SETTINGS > CONTROLLER BUTTONS (0.21): app/src/.../Keymap.java on the PC (keymap.sh compiles it against
 *  android.jar for KeyEvent's constants, which javac copies in, and runs it on the plain JVM).
 *  The defaults are exactly 0.20's fixed keys; a used key swaps; a keyboard key leaves the pad key; BACK is
 *  never bound; the pref round-trips and anything unreadable gives the defaults; and in 20000 random rebinds
 *  no function is left without a key. */
public class KeymapTest {
    static int fails = 0;

    static void check(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("FAIL: " + what); }
    }

    /** 0.20's MainActivity: dsBit plus the keys it handled before dsBit. */
    static final int[][] OLD = {
            { KeyEvent.KEYCODE_DPAD_UP, Keymap.UP }, { KeyEvent.KEYCODE_DPAD_DOWN, Keymap.DOWN },
            { KeyEvent.KEYCODE_DPAD_LEFT, Keymap.LEFT }, { KeyEvent.KEYCODE_DPAD_RIGHT, Keymap.RIGHT },
            { KeyEvent.KEYCODE_BUTTON_A, Keymap.A }, { KeyEvent.KEYCODE_BUTTON_B, Keymap.B },
            { KeyEvent.KEYCODE_BUTTON_X, Keymap.X }, { KeyEvent.KEYCODE_BUTTON_Y, Keymap.Y },
            { KeyEvent.KEYCODE_BUTTON_L1, Keymap.L }, { KeyEvent.KEYCODE_BUTTON_R1, Keymap.R },
            { KeyEvent.KEYCODE_BUTTON_START, Keymap.START }, { KeyEvent.KEYCODE_ENTER, Keymap.START },
            { KeyEvent.KEYCODE_BUTTON_SELECT, Keymap.SELECT },
            { KeyEvent.KEYCODE_BUTTON_MODE, Keymap.MENU }, { KeyEvent.KEYCODE_ESCAPE, Keymap.MENU },
            { KeyEvent.KEYCODE_BUTTON_L2, Keymap.PANEL }, { KeyEvent.KEYCODE_BUTTON_R2, Keymap.SWAP },
            { KeyEvent.KEYCODE_BUTTON_THUMBL, Keymap.QSAVE }, { KeyEvent.KEYCODE_BUTTON_THUMBR, Keymap.QLOAD },
    };

    public static void main(String[] a) {
        Keymap k = new Keymap();

        // the defaults: 0.20's keys, nothing else
        for (int[] o : OLD) check(k.function(o[0]) == o[1], "default " + o[0] + " -> " + k.function(o[0]) + ", want " + o[1]);
        check(k.function(KeyEvent.KEYCODE_BACK) == -1, "BACK bound by default");
        check(k.function(KeyEvent.KEYCODE_A) == -1, "keyboard A bound by default");
        int n = 0;
        for (int f = 0; f < Keymap.COUNT; f++) n += k.keys(f).size();
        check(n == OLD.length, "default key count " + n + ", want " + OLD.length);
        check(Keymap.NAMES.length == Keymap.COUNT, "a name per function");
        int[] ds = { Ds.UP, Ds.DOWN, Ds.LEFT, Ds.RIGHT, Ds.A, Ds.B, Ds.X, Ds.Y, Ds.L, Ds.R, Ds.START, Ds.SELECT };
        check(Arrays.equals(Keymap.DS, ds), "DS buttons in function order");
        for (int f = 0; f < Keymap.COUNT; f++) check(!k.keys(f).isEmpty(), "function " + Keymap.NAMES[f] + " has no default key");

        // an unused pad key replaces the function's pad key
        k.assign(KeyEvent.KEYCODE_BUTTON_C, Keymap.A);
        check(k.function(KeyEvent.KEYCODE_BUTTON_C) == Keymap.A && k.function(KeyEvent.KEYCODE_BUTTON_A) == -1
                && k.keys(Keymap.A).equals(Arrays.asList(KeyEvent.KEYCODE_BUTTON_C)), "unused pad key replaces: " + k.keys(Keymap.A));

        // a used key swaps
        k.defaults();
        k.assign(KeyEvent.KEYCODE_BUTTON_B, Keymap.A);
        check(k.function(KeyEvent.KEYCODE_BUTTON_B) == Keymap.A && k.function(KeyEvent.KEYCODE_BUTTON_A) == Keymap.B,
                "used key swaps: B->" + k.function(KeyEvent.KEYCODE_BUTTON_B) + " A->" + k.function(KeyEvent.KEYCODE_BUTTON_A));
        // L2 (the panel) onto QUICK SAVE: L3 goes to the panel
        k.defaults();
        k.assign(KeyEvent.KEYCODE_BUTTON_L2, Keymap.QSAVE);
        check(k.function(KeyEvent.KEYCODE_BUTTON_L2) == Keymap.QSAVE && k.function(KeyEvent.KEYCODE_BUTTON_THUMBL) == Keymap.PANEL,
                "L2 onto QUICK SAVE swaps with L3");

        // a keyboard key is added beside the pad key
        k.defaults();
        k.assign(KeyEvent.KEYCODE_Z, Keymap.A);
        check(k.keys(Keymap.A).containsAll(Arrays.asList(KeyEvent.KEYCODE_BUTTON_A, KeyEvent.KEYCODE_Z)), "keyboard key beside pad key: " + k.keys(Keymap.A));
        // a keyboard key in use (ENTER, START) onto A: START keeps its pad key
        k.defaults();
        k.assign(KeyEvent.KEYCODE_ENTER, Keymap.A);
        check(k.function(KeyEvent.KEYCODE_ENTER) == Keymap.A && k.function(KeyEvent.KEYCODE_BUTTON_START) == Keymap.START
                && !k.keys(Keymap.START).isEmpty(), "ENTER onto A: START keeps a key " + k.keys(Keymap.START));

        // no-ops and refusals
        k.defaults();
        String before = k.save();
        k.assign(KeyEvent.KEYCODE_BUTTON_A, Keymap.A);
        k.assign(KeyEvent.KEYCODE_BACK, Keymap.A);
        k.assign(KeyEvent.KEYCODE_BUTTON_C, -1);
        k.assign(KeyEvent.KEYCODE_BUTTON_C, Keymap.COUNT);
        k.assign(0, Keymap.A);
        check(k.save().equals(before), "same key, BACK, bad index or key 0 changed the map");

        // the pref
        k.defaults();
        k.assign(KeyEvent.KEYCODE_BUTTON_B, Keymap.A);
        k.assign(KeyEvent.KEYCODE_F5, Keymap.QSAVE);
        String s = k.save();
        Keymap k2 = new Keymap();
        k2.load(s);
        check(k2.save().equals(s), "round trip: " + s + " / " + k2.save());
        String def = new Keymap().save();
        for (String bad : new String[] { "", null, "garbage", "4:4", "96:99", "x:1,2", "96", ":" }) {
            Keymap k3 = new Keymap();
            k3.assign(KeyEvent.KEYCODE_BUTTON_C, Keymap.A);
            k3.load(bad);
            check(k3.save().equals(def), "load(" + bad + ") should give the defaults, gave " + k3.save());
        }
        // BACK and bad entries dropped, the rest kept
        Keymap k4 = new Keymap();
        k4.load("4:4,96:5,97:4,200:99");
        check(k4.function(KeyEvent.KEYCODE_BACK) == -1 && k4.function(96) == Keymap.B && k4.function(97) == Keymap.A,
                "load keeps good entries, drops BACK and bad: " + k4.save());
        // an older map without the last functions: they get their default keys where free
        StringBuilder older = new StringBuilder();
        for (int[] o : OLD) if (o[1] < Keymap.PANEL) older.append(older.length() > 0 ? "," : "").append(o[0]).append(':').append(o[1]);
        Keymap k5 = new Keymap();
        k5.load(older.toString());
        check(k5.save().equals(def), "older map grows the new functions' defaults: " + k5.save());
        // ...but not onto a key the player gave to something else
        Keymap k6 = new Keymap();
        k6.load(older + "," + KeyEvent.KEYCODE_BUTTON_L2 + ":" + Keymap.A);
        check(k6.function(KeyEvent.KEYCODE_BUTTON_L2) == Keymap.A && k6.keys(Keymap.PANEL).isEmpty(),
                "a key the player bound stays theirs: " + k6.save());

        // the page's list
        k.defaults();
        k.assign(KeyEvent.KEYCODE_F5, Keymap.QSAVE);
        String d = k.describe(new Keymap.Namer() { public String name(int c) { return c == KeyEvent.KEYCODE_F5 ? "F5" : null; } });
        check(d.startsWith("[{\"name\":\"UP\",\"keys\":[\"D-PAD UP\"]},{\"name\":\"DOWN\""), "describe starts: " + d.substring(0, Math.min(80, d.length())));
        check(d.contains("{\"name\":\"QUICK SAVE\",\"keys\":[\"L3\",\"F5\"]}"), "describe QUICK SAVE: " + d);
        check(d.contains("{\"name\":\"PAUSE MENU\",\"keys\":[\"MODE\",\"ESC\"]}"), "describe PAUSE MENU (keys in code order): " + d);
        check(d.split("\"name\"").length - 1 == Keymap.COUNT, "describe has every function");
        check(Keymap.quote("a\"b\\c\n").equals("\"a\\\"b\\\\c \""), "quote escapes");

        // pad and keyboard
        check(Keymap.isPadKey(KeyEvent.KEYCODE_BUTTON_A) && Keymap.isPadKey(KeyEvent.KEYCODE_DPAD_UP)
                && Keymap.isPadKey(KeyEvent.KEYCODE_BUTTON_MODE) && Keymap.isPadKey(KeyEvent.KEYCODE_BUTTON_16), "pad keys");
        check(!Keymap.isPadKey(KeyEvent.KEYCODE_A) && !Keymap.isPadKey(KeyEvent.KEYCODE_ENTER)
                && !Keymap.isPadKey(KeyEvent.KEYCODE_ESCAPE) && !Keymap.isPadKey(KeyEvent.KEYCODE_BACK), "keyboard keys");

        // 20000 random rebinds: every function keeps a key, nothing out of range, BACK never bound
        int[] pool = { 19, 20, 21, 22, 23, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 188, 189, 190,
                KeyEvent.KEYCODE_A, KeyEvent.KEYCODE_S, KeyEvent.KEYCODE_Z, KeyEvent.KEYCODE_X, KeyEvent.KEYCODE_ENTER,
                KeyEvent.KEYCODE_ESCAPE, KeyEvent.KEYCODE_SPACE, KeyEvent.KEYCODE_BACK };
        Random r = new Random(21);
        Keymap kf = new Keymap();
        int bad = 0;
        for (int i = 0; i < 20000 && bad < 5; i++) {
            if (r.nextInt(500) == 0) kf.load(kf.save());
            kf.assign(pool[r.nextInt(pool.length)], r.nextInt(Keymap.COUNT));
            for (int f = 0; f < Keymap.COUNT; f++) if (kf.keys(f).isEmpty()) { bad++; check(false, "step " + i + ": " + Keymap.NAMES[f] + " has no key: " + kf.save()); }
            if (kf.function(KeyEvent.KEYCODE_BACK) != -1) { bad++; check(false, "step " + i + ": BACK bound"); }
        }
        List<Integer> all = new java.util.ArrayList<Integer>();
        for (int f = 0; f < Keymap.COUNT; f++) all.addAll(kf.keys(f));
        System.out.println("after 20000 rebinds: " + all.size() + " keys over " + Keymap.COUNT + " functions");

        System.out.println(fails == 0 ? "PASS" : fails + " FAILED");
        System.exit(fails == 0 ? 0 : 1);
    }
}
