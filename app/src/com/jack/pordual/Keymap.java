package com.jack.pordual;

import android.view.KeyEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** SETTINGS > CONTROLLER BUTTONS (0.21, the user's ask: "a remap buttons option in the launcher"): which key does
 *  what. Dual Playbook 05 "Controls": any key; a key already in use swaps with the one it replaces; pad and
 *  keyboard keys are separate (a keyboard key added to a function leaves its pad key); BACK is never bound (it
 *  always opens the menu, closes the panel, goes back and cancels a rebind).
 *
 *  Plain Java: only KeyEvent's constants, which javac copies in, so tests/keymap runs it on the PC.
 *  Functions by index; the indices are stored (pref "keyBinds", "code:index,..."), so new ones go at the end. */
final class Keymap {
    static final int UP = 0, DOWN = 1, LEFT = 2, RIGHT = 3, A = 4, B = 5, X = 6, Y = 7, L = 8, R = 9,
            START = 10, SELECT = 11, MENU = 12, PANEL = 13, SWAP = 14, QSAVE = 15, QLOAD = 16, COUNT = 17;
    static final String[] NAMES = { "UP", "DOWN", "LEFT", "RIGHT", "A", "B", "X", "Y", "L", "R", "START", "SELECT",
            "PAUSE MENU", "LINK PANEL", "SWAP SCREENS", "QUICK SAVE", "QUICK LOAD" };
    /** The DS button each of the first twelve presses. */
    static final int[] DS = { Ds.UP, Ds.DOWN, Ds.LEFT, Ds.RIGHT, Ds.A, Ds.B, Ds.X, Ds.Y, Ds.L, Ds.R, Ds.START, Ds.SELECT };

    /** 0.1-0.20's fixed keys: face buttons by label, as SeedlessDS maps them. */
    static final int[][] DEFAULTS = {
            { KeyEvent.KEYCODE_DPAD_UP, UP }, { KeyEvent.KEYCODE_DPAD_DOWN, DOWN },
            { KeyEvent.KEYCODE_DPAD_LEFT, LEFT }, { KeyEvent.KEYCODE_DPAD_RIGHT, RIGHT },
            { KeyEvent.KEYCODE_BUTTON_A, A }, { KeyEvent.KEYCODE_BUTTON_B, B },
            { KeyEvent.KEYCODE_BUTTON_X, X }, { KeyEvent.KEYCODE_BUTTON_Y, Y },
            { KeyEvent.KEYCODE_BUTTON_L1, L }, { KeyEvent.KEYCODE_BUTTON_R1, R },
            { KeyEvent.KEYCODE_BUTTON_START, START }, { KeyEvent.KEYCODE_ENTER, START },
            { KeyEvent.KEYCODE_BUTTON_SELECT, SELECT },
            { KeyEvent.KEYCODE_BUTTON_MODE, MENU }, { KeyEvent.KEYCODE_ESCAPE, MENU },
            { KeyEvent.KEYCODE_BUTTON_L2, PANEL }, { KeyEvent.KEYCODE_BUTTON_R2, SWAP },
            { KeyEvent.KEYCODE_BUTTON_THUMBL, QSAVE }, { KeyEvent.KEYCODE_BUTTON_THUMBR, QLOAD },
    };

    private final TreeMap<Integer, Integer> map = new TreeMap<Integer, Integer>();

    Keymap() { defaults(); }

    synchronized void defaults() {
        map.clear();
        for (int[] d : DEFAULTS) map.put(d[0], d[1]);
    }

    /** From the pref; anything unreadable gives the defaults. A function the stored map has no key for (one
     *  added in a later version) gets its default keys, where they're free. */
    synchronized void load(String s) {
        defaults();
        if (s == null || s.isEmpty()) return;
        TreeMap<Integer, Integer> m = new TreeMap<Integer, Integer>();
        try {
            for (String part : s.split(",")) {
                if (part.isEmpty()) continue;
                String[] kv = part.split(":");
                int code = Integer.parseInt(kv[0].trim()), f = Integer.parseInt(kv[1].trim());
                if (code <= 0 || code == KeyEvent.KEYCODE_BACK || f < 0 || f >= COUNT) continue;
                m.put(code, f);
            }
        } catch (Exception e) { return; }
        if (m.isEmpty()) return;
        map.clear();
        map.putAll(m);
        for (int[] d : DEFAULTS)
            if (!map.containsValue(d[1]) && !map.containsKey(d[0])) map.put(d[0], d[1]);
    }

    synchronized String save() {
        StringBuilder b = new StringBuilder();
        for (Map.Entry<Integer, Integer> e : map.entrySet()) {
            if (b.length() > 0) b.append(',');
            b.append(e.getKey()).append(':').append(e.getValue());
        }
        return b.toString();
    }

    /** The function a key does, or -1. */
    synchronized int function(int code) {
        Integer f = map.get(code);
        return f == null ? -1 : f;
    }

    synchronized List<Integer> keys(int f) {
        List<Integer> k = new ArrayList<Integer>();
        for (Map.Entry<Integer, Integer> e : map.entrySet()) if (e.getValue() == f) k.add(e.getKey());
        return k;
    }

    /** The key pressed for function f. If the key already does something, the two swap: the other function gets
     *  f's old key of the same kind (pad or keyboard). Otherwise f's old keys of that kind are let go. Either
     *  way every function that had a key still has one. */
    synchronized void assign(int code, int f) {
        if (code <= 0 || code == KeyEvent.KEYCODE_BACK || f < 0 || f >= COUNT) return;
        Integer p = map.get(code);
        int prev = p == null ? -1 : p;
        if (prev == f) return;
        List<Integer> same = new ArrayList<Integer>();
        for (Map.Entry<Integer, Integer> e : map.entrySet())
            if (e.getValue() == f && isPadKey(e.getKey()) == isPadKey(code)) same.add(e.getKey());
        if (prev >= 0) {
            // swap, so the other function keeps a key (one of the other kind if f has none of this one)
            List<Integer> give = same.isEmpty() ? keys(f) : same;
            if (!give.isEmpty()) map.put(give.get(0), prev);
        } else {
            for (int k : same) map.remove(k);
        }
        map.put(code, f);
    }

    /** A controller's key (the D-pad and gamepad buttons), not a keyboard's. */
    static boolean isPadKey(int k) {
        return (k >= KeyEvent.KEYCODE_DPAD_UP && k <= KeyEvent.KEYCODE_DPAD_CENTER)
                || (k >= KeyEvent.KEYCODE_BUTTON_A && k <= KeyEvent.KEYCODE_BUTTON_MODE)
                || (k >= KeyEvent.KEYCODE_BUTTON_1 && k <= KeyEvent.KEYCODE_BUTTON_16);
    }

    /** What the page shows for a key, or null for one the app names from Android (KeyEvent.keyCodeToString). */
    static String keyName(int k) {
        switch (k) {
            case KeyEvent.KEYCODE_DPAD_UP: return "D-PAD UP";
            case KeyEvent.KEYCODE_DPAD_DOWN: return "D-PAD DOWN";
            case KeyEvent.KEYCODE_DPAD_LEFT: return "D-PAD LEFT";
            case KeyEvent.KEYCODE_DPAD_RIGHT: return "D-PAD RIGHT";
            case KeyEvent.KEYCODE_DPAD_CENTER: return "D-PAD CENTRE";
            case KeyEvent.KEYCODE_BUTTON_A: return "A";
            case KeyEvent.KEYCODE_BUTTON_B: return "B";
            case KeyEvent.KEYCODE_BUTTON_C: return "C";
            case KeyEvent.KEYCODE_BUTTON_X: return "X";
            case KeyEvent.KEYCODE_BUTTON_Y: return "Y";
            case KeyEvent.KEYCODE_BUTTON_Z: return "Z";
            case KeyEvent.KEYCODE_BUTTON_L1: return "L1";
            case KeyEvent.KEYCODE_BUTTON_R1: return "R1";
            case KeyEvent.KEYCODE_BUTTON_L2: return "L2";
            case KeyEvent.KEYCODE_BUTTON_R2: return "R2";
            case KeyEvent.KEYCODE_BUTTON_THUMBL: return "L3";
            case KeyEvent.KEYCODE_BUTTON_THUMBR: return "R3";
            case KeyEvent.KEYCODE_BUTTON_START: return "START";
            case KeyEvent.KEYCODE_BUTTON_SELECT: return "SELECT";
            case KeyEvent.KEYCODE_BUTTON_MODE: return "MODE";
            case KeyEvent.KEYCODE_ENTER: return "ENTER";
            case KeyEvent.KEYCODE_ESCAPE: return "ESC";
            case KeyEvent.KEYCODE_SPACE: return "SPACE";
            default:
                if (k >= KeyEvent.KEYCODE_BUTTON_1 && k <= KeyEvent.KEYCODE_BUTTON_16)
                    return "BUTTON " + (k - KeyEvent.KEYCODE_BUTTON_1 + 1);
                if (k >= KeyEvent.KEYCODE_A && k <= KeyEvent.KEYCODE_Z) return "KEY " + (char) ('A' + k - KeyEvent.KEYCODE_A);
                if (k >= KeyEvent.KEYCODE_0 && k <= KeyEvent.KEYCODE_9) return "KEY " + (char) ('0' + k - KeyEvent.KEYCODE_0);
                return null;
        }
    }

    interface Namer { String name(int code); }

    /** The menu page's list: [{"name":"UP","keys":["D-PAD UP"]}, ...], in function order. */
    synchronized String describe(Namer fallback) {
        StringBuilder b = new StringBuilder("[");
        for (int f = 0; f < COUNT; f++) {
            if (f > 0) b.append(',');
            b.append("{\"name\":").append(quote(NAMES[f])).append(",\"keys\":[");
            List<Integer> ks = keys(f);
            for (int i = 0; i < ks.size(); i++) {
                String n = keyName(ks.get(i));
                if (n == null) n = fallback != null ? fallback.name(ks.get(i)) : null;
                if (n == null) n = "KEY " + ks.get(i);
                if (i > 0) b.append(',');
                b.append(quote(n));
            }
            b.append("]}");
        }
        return b.append(']').toString();
    }

    static String quote(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '"' || c == '\\') b.append('\\').append(c);
            else if (c < 0x20) b.append(' ');
            else b.append(c);
        }
        return b.append('"').toString();
    }
}
