package com.jack.pordual;

import android.view.KeyEvent;

import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** SETTINGS > CONTROLLER BUTTONS (0.21): app/src/.../Keymap.java on the PC (keymap.sh compiles it against
 *  android.jar for KeyEvent's constants, which javac copies in, and runs it on the plain JVM).
 *  The defaults are exactly 0.20's fixed keys; a used key swaps; a keyboard key leaves the pad key; BACK is
 *  never bound; the pref round-trips and anything unreadable gives the defaults; and in 20000 random rebinds
 *  no function is left without a key (but by a swap with keyless FAST FORWARD).
 *  0.23: FAST FORWARD (keyless at first) and the combos: the COMBO KEY (L3), SAVE SLOT 1 (L1), LOAD SLOT 1 (L2),
 *  FAST FORWARD (R1); their swaps, refusals and pref; every combo always keeps a key.
 *  0.24: REWIND, a function with no key at first and a fourth combo (L3 & X), stored at the end; 0.23's combo
 *  pref grows it. */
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
        for (int f = 0; f < Keymap.COUNT; f++)
            if (f != Keymap.FAST && f != Keymap.REWIND) check(!k.keys(f).isEmpty(), "function " + Keymap.NAMES[f] + " has no default key");
        // 0.23: FAST FORWARD has no key of its own at first (every pad button is taken); its combo is L3 and R1
        check(Keymap.FAST == 17 && k.keys(Keymap.FAST).isEmpty(), "FAST FORWARD keyless, index 17");
        // 0.24: REWIND (held) the same, at the end
        check(Keymap.REWIND == 18 && Keymap.COUNT == 19 && k.keys(Keymap.REWIND).isEmpty(), "REWIND keyless, index 18");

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
        check(d.split("\"name\"").length - 1 == Keymap.ROWS, "describe has every function and combo row");
        check(d.contains("{\"name\":\"FAST FORWARD\",\"keys\":[]},{\"name\":\"REWIND\",\"keys\":[]},{\"name\":\"COMBO KEY\",\"head\":\"COMBOS\",\"keys\":[\"L3\"]}"),
                "describe: FAST FORWARD and REWIND keyless, then the COMBO KEY under COMBOS: " + d);
        check(d.endsWith("{\"name\":\"SAVE SLOT 1\",\"keys\":[\"L3 & L1\"]},{\"name\":\"LOAD SLOT 1\",\"keys\":[\"L3 & L2\"]},"
                + "{\"name\":\"FAST FORWARD\",\"keys\":[\"L3 & R1\"]},{\"name\":\"REWIND\",\"keys\":[\"L3 & X\"]}]"), "describe: the combos as L3 & key: " + d);
        check(Keymap.quote("a\"b\\c\n").equals("\"a\\\"b\\\\c \""), "quote escapes");

        // a function given a key from one that had none: the other is left with none (the swap has nothing to give)
        k.defaults();
        k.assign(KeyEvent.KEYCODE_BUTTON_THUMBR, Keymap.FAST);
        check(k.function(KeyEvent.KEYCODE_BUTTON_THUMBR) == Keymap.FAST && k.keys(Keymap.QLOAD).isEmpty(),
                "R3 onto FAST FORWARD: QUICK LOAD has none: " + k.save());
        // ...and a keyboard key for FAST FORWARD keeps every pad key where it was
        k.defaults();
        k.assign(KeyEvent.KEYCODE_TAB, Keymap.FAST);
        check(k.keys(Keymap.FAST).equals(Arrays.asList(KeyEvent.KEYCODE_TAB)) && k.keys(Keymap.QLOAD).size() == 1, "TAB for FAST FORWARD");

        // ---- the combos (0.23)
        k.defaults();
        check(k.comboKey() == KeyEvent.KEYCODE_BUTTON_THUMBL, "COMBO KEY L3 by default");
        check(k.comboOf(KeyEvent.KEYCODE_BUTTON_L1) == Keymap.C_SAVE1 && k.comboOf(KeyEvent.KEYCODE_BUTTON_L2) == Keymap.C_LOAD1
                && k.comboOf(KeyEvent.KEYCODE_BUTTON_R1) == Keymap.C_FAST && k.comboOf(KeyEvent.KEYCODE_BUTTON_X) == Keymap.C_REWIND,
                "combo defaults L1 save, L2 load, R1 fast, X rewind");
        check(k.comboOf(KeyEvent.KEYCODE_BUTTON_THUMBL) == -1 && k.comboOf(KeyEvent.KEYCODE_BUTTON_A) == -1, "no combo on L3 or A");
        check(Keymap.COMBO_KEY == Keymap.COUNT && Keymap.COMBO_FIRST == Keymap.COUNT + 1
                && Keymap.ROWS == Keymap.COMBO_FIRST + Keymap.COMBO_NAMES.length, "row indices");
        // a combo given an unused key: its old key of that kind let go
        check(k.assignRow(KeyEvent.KEYCODE_BUTTON_THUMBR, Keymap.COMBO_FIRST + Keymap.C_FAST), "assign R3 to the FAST combo");
        check(k.comboOf(KeyEvent.KEYCODE_BUTTON_THUMBR) == Keymap.C_FAST && k.comboOf(KeyEvent.KEYCODE_BUTTON_R1) == -1,
                "R3 makes FAST, R1 none: " + k.saveCombos());
        check(k.function(KeyEvent.KEYCODE_BUTTON_THUMBR) == Keymap.QLOAD, "a combo leaves the key's own function alone");
        // a combo given another combo's key: they swap
        k.defaults();
        k.assignRow(KeyEvent.KEYCODE_BUTTON_R1, Keymap.COMBO_FIRST + Keymap.C_SAVE1);
        check(k.comboOf(KeyEvent.KEYCODE_BUTTON_R1) == Keymap.C_SAVE1 && k.comboOf(KeyEvent.KEYCODE_BUTTON_L1) == Keymap.C_FAST,
                "R1 onto SAVE SLOT 1 swaps with L1: " + k.saveCombos());
        // the COMBO KEY moved onto a combo's key: the old COMBO KEY makes that combo
        k.defaults();
        check(k.assignRow(KeyEvent.KEYCODE_BUTTON_L1, Keymap.COMBO_KEY), "assign L1 as the COMBO KEY");
        check(k.comboKey() == KeyEvent.KEYCODE_BUTTON_L1 && k.comboOf(KeyEvent.KEYCODE_BUTTON_THUMBL) == Keymap.C_SAVE1
                && k.comboOf(KeyEvent.KEYCODE_BUTTON_L1) == -1, "L1 the COMBO KEY, L3 saves slot 1: " + k.saveCombos());
        // ...onto a free key: the combos stay
        k.defaults();
        k.assignRow(KeyEvent.KEYCODE_BUTTON_SELECT, Keymap.COMBO_KEY);
        check(k.comboKey() == KeyEvent.KEYCODE_BUTTON_SELECT && k.comboKeys(Keymap.C_SAVE1).equals(Arrays.asList(KeyEvent.KEYCODE_BUTTON_L1)),
                "SELECT the COMBO KEY: " + k.saveCombos());
        // refusals: a combo's key the COMBO KEY itself (a combo is two keys), BACK, key 0, a bad row
        k.defaults();
        String cb = k.saveCombos(), kb = k.save();
        check(!k.assignRow(KeyEvent.KEYCODE_BUTTON_THUMBL, Keymap.COMBO_FIRST + Keymap.C_FAST), "the COMBO KEY refused as a combo's key");
        check(!k.assignRow(KeyEvent.KEYCODE_BACK, Keymap.COMBO_KEY) && !k.assignRow(KeyEvent.KEYCODE_BACK, Keymap.COMBO_FIRST)
                && !k.assignRow(0, Keymap.COMBO_KEY) && !k.assignRow(KeyEvent.KEYCODE_BUTTON_C, Keymap.ROWS)
                && !k.assignRow(KeyEvent.KEYCODE_BUTTON_C, -1), "BACK, key 0 and bad rows refused");
        check(k.saveCombos().equals(cb) && k.save().equals(kb), "refusals changed nothing");
        // a function row through assignRow is assign
        k.assignRow(KeyEvent.KEYCODE_BUTTON_B, Keymap.A);
        check(k.function(KeyEvent.KEYCODE_BUTTON_B) == Keymap.A && k.function(KeyEvent.KEYCODE_BUTTON_A) == Keymap.B, "assignRow on a function swaps");
        // the combos' pref
        k.defaults();
        String cdef = k.saveCombos();
        check(cdef.equals(KeyEvent.KEYCODE_BUTTON_THUMBL + "|" + KeyEvent.KEYCODE_BUTTON_X + ":3," + KeyEvent.KEYCODE_BUTTON_L1 + ":0," + KeyEvent.KEYCODE_BUTTON_R1 + ":2,"
                + KeyEvent.KEYCODE_BUTTON_L2 + ":1"), "combo pref: " + cdef);
        k.assignRow(KeyEvent.KEYCODE_BUTTON_SELECT, Keymap.COMBO_KEY);
        k.assignRow(KeyEvent.KEYCODE_BUTTON_THUMBR, Keymap.COMBO_FIRST + Keymap.C_LOAD1);
        String cs = k.saveCombos();
        Keymap kc = new Keymap();
        kc.loadCombos(cs);
        check(kc.saveCombos().equals(cs), "combo round trip: " + cs + " / " + kc.saveCombos());
        // the key pref loaded after the combos leaves them be
        kc.load(kc.save());
        check(kc.saveCombos().equals(cs), "load() keeps the combos");
        for (String bad : new String[] { "", null, "garbage", "4", "|", "x|1:0", "106|x:1", "4|96:0", "0|96:0" }) {
            Keymap k7 = new Keymap();
            k7.assignRow(KeyEvent.KEYCODE_BUTTON_SELECT, Keymap.COMBO_KEY);
            k7.loadCombos(bad);
            check(k7.saveCombos().equals(cdef), "loadCombos(" + bad + ") should give the defaults, gave " + k7.saveCombos());
        }
        // entries for unknown combos, BACK or the COMBO KEY dropped; a combo with no key gets its default where free
        Keymap k8 = new Keymap();
        k8.loadCombos(KeyEvent.KEYCODE_BUTTON_THUMBL + "|" + KeyEvent.KEYCODE_BUTTON_X + ":0,4:1," + KeyEvent.KEYCODE_BUTTON_THUMBL
                + ":1,97:9");
        check(k8.comboOf(KeyEvent.KEYCODE_BUTTON_X) == Keymap.C_SAVE1 && k8.comboOf(4) == -1 && k8.comboOf(97) == -1
                && k8.comboKeys(Keymap.C_LOAD1).equals(Arrays.asList(KeyEvent.KEYCODE_BUTTON_L2))
                && k8.comboKeys(Keymap.C_FAST).equals(Arrays.asList(KeyEvent.KEYCODE_BUTTON_R1))
                && k8.comboKeys(Keymap.C_SAVE1).equals(Arrays.asList(KeyEvent.KEYCODE_BUTTON_X))
                && k8.comboKeys(Keymap.C_REWIND).isEmpty(), "loadCombos keeps good entries (REWIND's X the player's SAVE): " + k8.saveCombos());
        // 0.23's combo pref (no REWIND): kept, and REWIND gets X
        Keymap k12 = new Keymap();
        String old23 = KeyEvent.KEYCODE_BUTTON_THUMBL + "|" + KeyEvent.KEYCODE_BUTTON_L1 + ":0," + KeyEvent.KEYCODE_BUTTON_R1 + ":2," + KeyEvent.KEYCODE_BUTTON_L2 + ":1";
        k12.loadCombos(old23);
        check(k12.saveCombos().equals(cdef) && k12.comboOf(KeyEvent.KEYCODE_BUTTON_X) == Keymap.C_REWIND, "0.23's combos grow REWIND on X: " + k12.saveCombos());
        // 0.22's key pref (no FAST FORWARD): loads as before, FAST FORWARD keyless
        Keymap k9 = new Keymap();
        k9.load(def);
        check(k9.save().equals(def) && k9.keys(Keymap.FAST).isEmpty(), "0.22's pref loads as is");
        // a later version's function or combo (index past ours) is dropped, not refused whole
        Keymap k10 = new Keymap();
        k10.load(def + ",61:" + Keymap.COUNT);
        check(k10.save().equals(def), "a later function dropped: " + k10.save());
        Keymap k11 = new Keymap();
        k11.loadCombos(cdef + ",99:" + Keymap.COMBO_NAMES.length);
        check(k11.saveCombos().equals(cdef), "a later combo dropped: " + k11.saveCombos());
        // BACK TO DEFAULTS puts the combos back too
        k11.assignRow(KeyEvent.KEYCODE_BUTTON_SELECT, Keymap.COMBO_KEY);
        k11.defaults();
        check(k11.saveCombos().equals(cdef), "defaults() resets the combos");

        // pad and keyboard
        check(Keymap.isPadKey(KeyEvent.KEYCODE_BUTTON_A) && Keymap.isPadKey(KeyEvent.KEYCODE_DPAD_UP)
                && Keymap.isPadKey(KeyEvent.KEYCODE_BUTTON_MODE) && Keymap.isPadKey(KeyEvent.KEYCODE_BUTTON_16), "pad keys");
        check(!Keymap.isPadKey(KeyEvent.KEYCODE_A) && !Keymap.isPadKey(KeyEvent.KEYCODE_ENTER)
                && !Keymap.isPadKey(KeyEvent.KEYCODE_ESCAPE) && !Keymap.isPadKey(KeyEvent.KEYCODE_BACK), "keyboard keys");

        // 20000 random rebinds: every function keeps a key, nothing out of range, BACK never bound
        int[] pool = { 19, 20, 21, 22, 23, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 188, 189, 190,
                KeyEvent.KEYCODE_A, KeyEvent.KEYCODE_S, KeyEvent.KEYCODE_Z, KeyEvent.KEYCODE_X, KeyEvent.KEYCODE_ENTER,
                KeyEvent.KEYCODE_ESCAPE, KeyEvent.KEYCODE_SPACE, KeyEvent.KEYCODE_BACK };
        // 0.23: over every row (functions, the COMBO KEY, the combos). A function keeps a key unless it gave its key
        // away in a swap with one that had none; each combo always has a key; the COMBO KEY never makes a combo
        Random r = new Random(21);
        Keymap kf = new Keymap();
        int bad = 0, refused = 0;
        for (int i = 0; i < 20000 && bad < 5; i++) {
            if (r.nextInt(500) == 0) { kf.load(kf.save()); kf.loadCombos(kf.saveCombos()); }
            int code = pool[r.nextInt(pool.length)], row = r.nextInt(Keymap.ROWS);
            boolean[] had = new boolean[Keymap.COUNT];
            for (int f = 0; f < Keymap.COUNT; f++) had[f] = !kf.keys(f).isEmpty();
            int prev = kf.function(code);
            boolean rowHad = row < Keymap.COUNT && had[row];
            if (!kf.assignRow(code, row)) refused++;
            for (int f = 0; f < Keymap.COUNT; f++)
                if (had[f] && kf.keys(f).isEmpty() && !(f == prev && row < Keymap.COUNT && !rowHad)) {
                    bad++; check(false, "step " + i + ": " + Keymap.NAMES[f] + " lost its key: " + kf.save());
                }
            for (int c = 0; c < Keymap.COMBO_NAMES.length; c++)
                if (kf.comboKeys(c).isEmpty()) { bad++; check(false, "step " + i + ": combo " + Keymap.COMBO_NAMES[c] + " has no key: " + kf.saveCombos()); }
            boolean ckCombo = kf.comboOf(kf.comboKey()) != -1;
            for (int c = 0; c < Keymap.COMBO_NAMES.length; c++) ckCombo |= kf.comboKeys(c).contains(kf.comboKey());
            if (ckCombo) { bad++; check(false, "step " + i + ": the COMBO KEY makes a combo: " + kf.saveCombos()); }
            if (kf.function(KeyEvent.KEYCODE_BACK) != -1 || kf.comboKey() == KeyEvent.KEYCODE_BACK
                    || kf.comboOf(KeyEvent.KEYCODE_BACK) != -1) { bad++; check(false, "step " + i + ": BACK bound"); }
        }
        List<Integer> all = new java.util.ArrayList<Integer>();
        for (int f = 0; f < Keymap.COUNT; f++) all.addAll(kf.keys(f));
        System.out.println("after 20000 rebinds: " + all.size() + " keys over " + Keymap.COUNT + " functions, "
                + refused + " refused; combos " + kf.saveCombos());

        System.out.println(fails == 0 ? "PASS" : fails + " FAILED");
        System.exit(fails == 0 ? 0 : 1);
    }
}
