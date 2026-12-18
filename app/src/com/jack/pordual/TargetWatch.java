package com.jack.pordual;

/** PLANNER's target (0.47; Dawn of Sorrow Dual 0.4's and Order of Ecclesia Dual 0.18's PLANNER, the user: "Let's add
 *  the planner tab from Dawn of Sorrow and OoE to this game", then "let it start by tapping on a drop listed in the DROP
 *  tab instead of its own tab"): the kills of the target's enemies since it was picked, how many of it you hold, and the
 *  count when a copy came. Counted here, on the game's frames, so it goes on while the panel's page is hidden (a hidden
 *  WebView's timers may be slowed); the panel reads it (LinkBridge.plan) and the pin over the game shows it
 *  (ScreenView.setPin). Plain Java, no Android: tested on the PC's JVM (tests/planner, TargetWatchTest).
 *
 *  Portrait of Ruin keeps each enemy's kills (0x02111D76, 155 u16, the bestiary's; app.js killWatch), so this needs no
 *  entity slots, unlike Ecclesia's (one total there). Every READ_EVERY frames it reads them and what you hold of the
 *  target (heldNow): the bag (a 4-bit count per item in each kind's block from 0x02111BF8, app.js `have`) and what
 *  both players wear (0x0211217C, 0x021121E8, app.js WORN), or for a skill (global id SKILL0 + its index: sub-weapons
 *  and spells some enemies drop) 1 once it's owned (0x02111A6C). The target's enemies' counts going up are its kills,
 *  unless any count of the 155 went down or all of them together went up by more than MAX_RISE since the last read: a
 *  state loaded, a rewind, a new game or another file. That counts nothing and takes what you hold then as the start
 *  (the kills so far kept, and GOT ONE kept while you still hold more than at the start), as does a load the app
 *  reports (loaded(): every read for LOAD_FRAMES frames, as the core loads at its next frame boundary). A copy more
 *  than at the start: GOT ONE AFTER the count then; that copy gone again (spent, sold), counting goes on. Fewer than at
 *  the start: that is the start. Reads happen only in a game (the game state 0x020F6284: play, pause, a shop, the
 *  quest menu); at the title, the file menus, GAME OVER, the credits and the core's boot (memory not yet the file's)
 *  none, and the first read back takes the counts as they are. Bosses are never the target's enemies (the panel leaves
 *  them out). Europe's addresses are `shift` (0x3520) on, as BossWatch's and the panel's. */
final class TargetWatch {
    interface Ram { byte[] read(int addr, int len); }

    static final int STATE = 0x020F6284;
    static boolean inGame(int s) { return s == 2 || s == 7 || s == 8 || s == 9; }
    static final int LOAD_FRAMES = 60;
    static final int KILLS = 0x02111D76, ENEMIES = 155;
    static final int ITEMS = 0x02111BF8, EQUIP1 = 0x0211217C, EQUIP2 = 0x021121E8, OWNED = 0x02111A6C;
    static final int SKILL0 = 0x150;
    /** Each kind's block of held counts: {first global id, count, offset from ITEMS} (app.js HELD). */
    static final int[][] HELD = { { 0, 96, 0x00 }, { 96, 73, 0x34 }, { 169, 58, 0x5C }, { 227, 38, 0x7C }, { 265, 29, 0x90 }, { 294, 42, 0xA0 } };
    /** What a player wears, u16 x 7: {slot, the kind's first global id}; slot 1 is the sub-weapon, a skill (app.js WORN). */
    static final int[][] WORN = { { 0, 96 }, { 2, 169 }, { 3, 227 }, { 4, 265 }, { 5, 294 }, { 6, 294 } };
    static final int READ_EVERY = 4, MAX_RISE = 8;

    /** Europe's RAM: 0x3520 on (BossWatch.EU_SHIFT). Set as a game starts. */
    int shift;
    /** The target's global id (POR.items' order, skills from SKILL0; -1: none) and its enemies' ids. */
    int g = -1;
    private int[] ids = new int[0];
    /** Kills since picked, the count held then, the kill count when a copy came (-1 not yet), held at the last read. */
    int kills, held, got = -1, heldNow = -1;

    private long frame;
    private int[] last;          // the 155 counts at the last read; null: none yet (the next read takes them)
    private int reloadLeft;      // frames left in which a read is a load (loaded())

    /** A new target (g -1: none), its count from 0; heldNow: the copies held now (-1 not known: taken at the next read). */
    void set(int g, int[] ids, int heldNow) {
        restore(g, ids, 0, Math.max(0, heldNow), -1);
        this.heldNow = heldNow;
    }

    /** The target as saved (the activity's preferences): counting goes on from there. */
    void restore(int g, int[] ids, int kills, int held, int got) {
        this.g = g;
        this.ids = ids == null || g < 0 ? new int[0] : ids.clone();
        this.kills = kills; this.held = held; this.got = got;
        heldNow = -1;
        last = null;
        reloadLeft = 0;
    }

    /** RESET: the count from 0, what you hold now the start. */
    void reset() {
        kills = 0; got = -1;
        if (heldNow >= 0) held = heldNow;
        else last = null;   // not read yet: the first read takes it
    }

    /** A state loaded as the app does it (a slot, QUICK LOAD): reads for the next LOAD_FRAMES frames count nothing. */
    void loaded() { reloadLeft = LOAD_FRAMES; }

    /** A game starting (START GAME, CONTINUE, a state from the launcher): the first read in it takes the counts. */
    void begin() { last = null; reloadLeft = 0; }

    /** The enemies' ids for the save the activity keeps: "id;id;..." */
    String enemies() {
        StringBuilder s = new StringBuilder();
        for (int id : ids) s.append(id).append(';');
        return s.toString();
    }

    private static int u16(byte[] b, int o) { return (b[o] & 0xFF) | (b[o + 1] & 0xFF) << 8; }
    private static boolean ok(byte[] b, int n) { return b != null && b.length >= n; }

    /** How many of item g you hold: in the bag and worn by either player; a skill 1 once owned. -1: not readable. */
    static int heldOf(Ram ram, int g, int shift) {
        if (g < 0) return 0;
        if (g >= SKILL0) {
            int s = g - SKILL0;
            byte[] b = ram.read(OWNED + shift + (s >> 1), 1);
            if (!ok(b, 1)) return -1;
            return ((b[0] >> ((s & 1) * 4)) & 15) != 0 ? 1 : 0;
        }
        int n = 0;
        boolean known = false;
        for (int[] k : HELD) {
            int i = g - k[0];
            if (i < 0 || i >= k[1]) continue;
            byte[] b = ram.read(ITEMS + shift + k[2] + (i >> 1), 1);
            if (!ok(b, 1)) return -1;
            n += (b[0] >> ((i & 1) * 4)) & 15;
            known = true;
        }
        if (!known) return 0;
        if (g >= 96) {   // equipment: what either player wears too
            for (int base : new int[] { EQUIP1, EQUIP2 }) {
                byte[] eq = ram.read(base + shift, 14);
                if (!ok(eq, 14)) return -1;
                for (int[] w : WORN) { int v = u16(eq, w[0] * 2); if (v > 0 && w[1] + v == g) n++; }
            }
        }
        return n;
    }

    /** One frame (UI thread, after the frame): answers whether anything the panel or the pin shows changed. */
    boolean frame(Ram ram) {
        if (g < 0) return false;
        boolean reload = reloadLeft > 0;
        if (reload) reloadLeft--;
        if (++frame % READ_EVERY != 0) return false;
        byte[] st = ram.read(STATE + shift, 1);
        if (!ok(st, 1)) return false;
        if (!inGame(st[0] & 0xFF)) { last = null; return false; }   // the title, the file menus, the boot: no file yet
        byte[] k = ram.read(KILLS + shift, ENEMIES * 2);
        int h = heldOf(ram, g, shift);
        if (!ok(k, ENEMIES * 2) || h < 0) return false;
        int[] now = new int[ENEMIES];
        for (int e = 0; e < ENEMIES; e++) now[e] = u16(k, e * 2);
        boolean ch = h != heldNow;
        heldNow = h;
        if (last == null) {
            // the first read in a game since the target was set or restored, the game started or the title: fewer than
            // at the start (an earlier state), or more with no copy counted yet (a state loaded from the launcher, or
            // held not known when it was set), is the start
            if (h < held || (h > held && got < 0)) { held = h; got = -1; ch = true; }
            last = now;
            return ch;
        }
        boolean load = reload;
        int rise = 0, mine = 0;
        for (int e = 0; e < ENEMIES && !load; e++) {
            int d = now[e] - last[e];
            if (d < 0) load = true;
            else rise += d;
        }
        if (rise > MAX_RISE) load = true;
        if (!load) for (int id : ids) if (id >= 0 && id < ENEMIES) mine += now[id] - last[id];
        last = now;
        if (mine > 0) { kills += mine; ch = true; }
        if (load) {
            // a load: what you hold now is the start, unless a copy got still shows (more than at the start)
            if (!(got >= 0 && h > held)) { if (h != held || got >= 0) ch = true; held = h; got = -1; }
        } else if (h < held) { held = h; got = -1; ch = true; }
        else if (h > held && got < 0) { got = kills; ch = true; }
        else if (h <= held && got >= 0) { got = -1; ch = true; }   // the copy got is gone again: counting goes on
        return ch;
    }
}
