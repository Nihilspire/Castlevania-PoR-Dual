package com.jack.pordual;

import java.io.File;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.Random;

/** PLANNER (0.47) on the PC's JVM: TargetWatch (the count) on made-up memory and on the desktop driver's RAM dumps of
 *  real kills (tests/lastkill's), and BossBars' place for the pin under the boss bars (the user: "Check to see
 *  interaction when a boss HP bar is also up").
 *    java com.jack.pordual.TargetWatchTest [LASTKILL_DUMPS [BOSS_DUMPS]]
 *    java com.jack.pordual.TargetWatchTest --held DUMP   (what heldOf answers for every item and skill, as JSON) */
public class TargetWatchTest {
    static int checks, fails;

    static void check(String name, boolean ok, Object got) {
        checks++;
        if (!ok) { fails++; System.out.println("FAIL " + name + (got != null ? ": " + got : "")); }
        else System.out.println("ok   " + name);
    }

    static final int BASE = 0x02000000;

    /** Main RAM, 4 MB, with the game's addresses (USA's, or Europe's `shift` on). */
    static final class Mem implements TargetWatch.Ram {
        final byte[] m;
        final int shift;
        int reads;
        Mem(int shift) { this(new byte[0x400000], shift); }
        Mem(byte[] m, int shift) { this.m = m; this.shift = shift; state(2); }
        public byte[] read(int a, int n) {
            reads++;
            int o = a - BASE;
            return o < 0 || o + n > m.length ? null : Arrays.copyOfRange(m, o, o + n);
        }
        int u16(int a) { int o = a + shift - BASE; return (m[o] & 0xFF) | (m[o + 1] & 0xFF) << 8; }
        void u16(int a, int v) { int o = a + shift - BASE; m[o] = (byte) v; m[o + 1] = (byte) (v >> 8); }
        void state(int s) { m[TargetWatch.STATE + shift - BASE] = (byte) s; }
        void kill(int id, int by) { u16(TargetWatch.KILLS + id * 2, u16(TargetWatch.KILLS + id * 2) + by); }
        void nibble(int a, int i, int v) { int o = a + shift - BASE + (i >> 1), sh = (i & 1) * 4; m[o] = (byte) ((m[o] & ~(15 << sh)) | (v & 15) << sh); }
        void bag(int g, int n) {
            for (int[] k : TargetWatch.HELD) { int i = g - k[0]; if (i >= 0 && i < k[1]) nibble(TargetWatch.ITEMS + k[2], i, n); }
        }
        void skill(int s, int v) { nibble(TargetWatch.OWNED, s, v); }
        void wear(int player, int slot, int v) { u16((player == 0 ? TargetWatch.EQUIP1 : TargetWatch.EQUIP2) + slot * 2, v); }
    }

    /** One read: READ_EVERY frames; answers the last frame's (the read's) change. */
    static boolean read(TargetWatch w, TargetWatch.Ram m) {
        boolean ch = false;
        for (int i = 0; i < TargetWatch.READ_EVERY; i++) ch |= w.frame(m);
        return ch;
    }

    static String st(TargetWatch w) { return "kills " + w.kills + " held " + w.held + " got " + w.got + " now " + w.heldNow; }

    public static void main(String[] a) throws Exception {
        if (a.length == 2 && a[0].equals("--held")) { held(a[1]); return; }
        if (a.length >= 3 && a[0].equals("--seq")) { seq(a); return; }
        if (a.length == 1 && a[0].equals("--pinframes")) { pinFrames(); return; }
        made();
        pins();
        if (a.length > 0) dumps(a[0], a.length > 1 ? a[1] : null);
        System.out.println(checks + " checks, " + fails + " failed");
        System.exit(fails == 0 ? 0 : 1);
    }

    // ---------------------------------------------------------------- the count on made-up memory
    static void made() {
        final int G = 5, A = 71, B = 68, OTHER = 20;
        Mem m = new Mem(0);
        m.u16(TargetWatch.KILLS + A * 2, 10); m.u16(TargetWatch.KILLS + B * 2, 3); m.u16(TargetWatch.KILLS + OTHER * 2, 100);
        TargetWatch w = new TargetWatch();
        int r0 = m.reads;
        for (int i = 0; i < 12; i++) w.frame(m);
        check("no target: nothing read", m.reads == r0 && !w.frame(m), m.reads - r0);

        w.set(G, new int[] { A, B }, 0);
        read(w, m);
        check("picked: the first read takes the counts, 0 kills", w.kills == 0 && w.held == 0 && w.got == -1 && w.heldNow == 0, st(w));
        m.kill(A, 1);
        for (int i = 0; i < TargetWatch.READ_EVERY - 1; i++) w.frame(m);
        check("a kill: not before the read (every " + TargetWatch.READ_EVERY + " frames)", w.kills == 0, st(w));
        check("a kill of its enemy: 1, a change", w.frame(m) && w.kills == 1, st(w));
        m.kill(OTHER, 1); read(w, m);
        check("another enemy's kill: still 1", w.kills == 1, st(w));
        m.kill(A, 1); m.kill(B, 2); read(w, m);
        check("both its enemies in one read: 4", w.kills == 4, st(w));
        m.kill(OTHER, -1); m.kill(A, 1); read(w, m);
        check("a count down (a state loaded): nothing counted", w.kills == 4, st(w));
        m.kill(OTHER, 9); m.kill(A, 1); read(w, m);
        check("all up by more than 8 (another file, a load): nothing counted", w.kills == 4, st(w));
        m.kill(OTHER, 4); m.kill(A, 4); read(w, m);
        check("up by 8 in all, 4 its enemy's (a spell through a crowd): counted", w.kills == 8, st(w));

        m.bag(G, 1);
        check("a copy comes: a change, GOT ONE AFTER 8", read(w, m) && w.got == 8 && w.held == 0 && w.heldNow == 1, st(w));
        m.kill(A, 2); read(w, m);
        check("kills after it go on counting, GOT ONE kept", w.kills == 10 && w.got == 8, st(w));
        m.kill(OTHER, -1); read(w, m);
        check("a load still holding the copy: GOT ONE kept", w.got == 8 && w.held == 0, st(w));
        m.bag(G, 0); read(w, m);
        check("the copy spent: counting goes on (got cleared, the start kept)", w.got == -1 && w.held == 0 && w.kills == 10, st(w));
        m.bag(G, 1); read(w, m);
        check("another copy: GOT ONE AFTER 10", w.got == 10, st(w));
        m.bag(G, 0); m.kill(A, -1); read(w, m);
        check("a load to before it: got cleared, held 0, kills kept", w.got == -1 && w.held == 0 && w.kills == 10, st(w));
        m.bag(G, 2); m.kill(OTHER, -1); read(w, m);
        check("a load into a state holding 2, none got: that's the start", w.held == 2 && w.got == -1, st(w));
        m.bag(G, 1); read(w, m);
        check("one spent: the start goes down to 1", w.held == 1 && w.got == -1, st(w));

        // the app's loads: reads for LOAD_FRAMES frames count nothing
        w.loaded();
        m.kill(A, 1); read(w, m);
        check("loaded(): a kill in the next reads isn't counted", w.kills == 10, st(w));
        for (int i = 0; i < TargetWatch.LOAD_FRAMES; i++) w.frame(m);
        m.kill(A, 1); read(w, m);
        check("loaded(): after " + TargetWatch.LOAD_FRAMES + " frames counted again", w.kills == 11, st(w));

        // not in a game: no reads, the first read back takes the counts
        m.state(5); r0 = m.reads; read(w, m);
        check("the title: only the state byte read", m.reads - r0 == 1, m.reads - r0);
        m.kill(A, 3); m.kill(OTHER, 50); read(w, m);
        m.state(0x12); read(w, m);
        m.state(2); read(w, m);
        check("back in play from the title: the jump isn't counted", w.kills == 11, st(w));
        m.kill(A, 1); read(w, m);
        check("and the next kill is", w.kills == 12, st(w));
        for (int s : new int[] { 7, 8, 9 }) {
            m.state(s); m.kill(A, 1); read(w, m);
        }
        check("pause, a shop, the quest menu are in a game (3 kills)", w.kills == 15, st(w));
        m.state(6); m.kill(A, 1); read(w, m); m.state(2); read(w, m);
        check("GAME OVER isn't (a kill there not counted)", w.kills == 15, st(w));

        w.reset();
        check("RESET: 0, what's held the start", w.kills == 0 && w.got == -1 && w.held == 1, st(w));
        m.kill(B, 1); read(w, m);
        check("counting after RESET", w.kills == 1, st(w));

        // restored from the preferences (a restart)
        TargetWatch r = new TargetWatch();
        m.bag(G, 3);
        r.restore(G, new int[] { A, B }, 7, 1, -1); read(r, m);
        check("restored, more held than saved, none got: the start (a state from the launcher)", r.kills == 7 && r.held == 3 && r.got == -1, st(r));
        r.restore(G, new int[] { A, B }, 7, 1, 5); m.bag(G, 2); read(r, m);
        check("restored with a copy got, still more held: GOT ONE kept (CONTINUE)", r.got == 5 && r.held == 1, st(r));
        r.restore(G, new int[] { A, B }, 7, 2, -1); m.bag(G, 0); read(r, m);
        check("restored, fewer held (an earlier state): the start", r.held == 0 && r.got == -1, st(r));
        r.begin(); m.kill(A, 1); read(r, m);
        check("begin(): the first read takes the counts", r.kills == 7, st(r));
        m.kill(A, 1); read(r, m);
        check("then counts", r.kills == 8, st(r));
        check("the enemies saved", r.enemies().equals(A + ";" + B + ";"), r.enemies());
        r.set(-1, new int[] { A }, 0);
        check("STOP (-1): no enemies, nothing read", r.g == -1 && r.enemies().isEmpty() && !read(r, m), r.enemies());

        // what's held: the bag, both players' equipment, a skill
        Mem h = new Mem(0);
        int wpn = 96 + 5, body = 169 + 3, ring = 294 + 0x0E, skill = 41;
        check("nothing held: 0", TargetWatch.heldOf(h, wpn, 0) == 0, TargetWatch.heldOf(h, wpn, 0));
        h.wear(0, 0, 5);
        check("a weapon P1 wears: 1", TargetWatch.heldOf(h, wpn, 0) == 1, TargetWatch.heldOf(h, wpn, 0));
        h.wear(1, 0, 5); h.bag(wpn, 2);
        check("worn by both and 2 in the bag: 4", TargetWatch.heldOf(h, wpn, 0) == 4, TargetWatch.heldOf(h, wpn, 0));
        h.wear(0, 1, 5); h.wear(1, 1, 5);
        check("the sub-weapon slot (a skill) isn't an item", TargetWatch.heldOf(h, wpn, 0) == 4, TargetWatch.heldOf(h, wpn, 0));
        h.wear(0, 2, 3);
        check("body armour worn: 1", TargetWatch.heldOf(h, body, 0) == 1, TargetWatch.heldOf(h, body, 0));
        h.wear(0, 5, 0x0E); h.wear(0, 6, 0x0E);
        check("two Master Rings on P1: 2", TargetWatch.heldOf(h, ring, 0) == 2, TargetWatch.heldOf(h, ring, 0));
        h.bag(3, 9);
        check("a consumable: the bag's 9, nothing worn", TargetWatch.heldOf(h, 3, 0) == 9, TargetWatch.heldOf(h, 3, 0));
        check("a skill not owned: 0", TargetWatch.heldOf(h, TargetWatch.SKILL0 + skill, 0) == 0, null);
        h.skill(skill, 2);
        check("a skill owned (any count): 1", TargetWatch.heldOf(h, TargetWatch.SKILL0 + skill, 0) == 1, TargetWatch.heldOf(h, TargetWatch.SKILL0 + skill, 0));
        check("the neighbouring skill isn't", TargetWatch.heldOf(h, TargetWatch.SKILL0 + skill - 1, 0) == 0, null);

        // Europe: every address 0x3520 on
        Mem eu = new Mem(0x3520);
        TargetWatch we = new TargetWatch();
        we.shift = 0x3520;
        eu.u16(TargetWatch.KILLS + A * 2, 4);
        we.set(G, new int[] { A }, 0); read(we, eu);
        eu.kill(A, 2); read(we, eu);
        check("Europe's addresses: 2 kills", we.kills == 2, st(we));
        eu.bag(G, 1); read(we, eu);
        check("Europe's bag: GOT ONE AFTER 2", we.got == 2, st(we));
        Mem us = new Mem(eu.m, 0);   // the same memory read at USA's addresses: the state byte isn't there
        TargetWatch wu = new TargetWatch();
        wu.set(G, new int[] { A }, 0); read(wu, us); eu.kill(A, 1); read(wu, us);
        check("Europe's memory read at USA's addresses: nothing counted", wu.kills == 0, st(wu));
    }

    // ---------------------------------------------------------------- the pin and the boss bars
    static boolean meets(float t1, float b1, float t2, float b2) { return Math.min(b1, b2) - Math.max(t1, t2) > 0.01f; }

    /** The pin's box against every bar shown whole (alpha 1), the OSD's top under it, the pin inside the picture. */
    static String pinFault(BossBars bb, long now) {
        float pt = bb.pinTop(now), pb = pt + BossBars.PIN;
        for (int i = 0; i < bb.bars.size(); i++) {
            float bt = BossBars.TOP + (BossBars.ROW + BossBars.GAP) * i;
            if (bb.bars.get(i).alpha(now) >= 1f && meets(pt, pb, bt, bt + BossBars.ROW)) return "pin " + pt + "-" + pb + " meets bar " + i + " " + bt;
        }
        if (BossBars.osdTop(bb.size(), true) < pb + BossBars.GAP - 0.01f) return "OSD at " + BossBars.osdTop(bb.size(), true) + " over the pin's foot " + pb;
        if (pt > BossBars.pinLowest(bb.size()) + 0.01f) return "pin at " + pt + " below its lowest " + BossBars.pinLowest(bb.size());
        if (pb > 192f) return "pin past the picture's foot";
        return null;
    }

    static void pins() {
        final float ROWS = BossBars.ROW + BossBars.GAP;
        BossBars bb = new BossBars();
        check("no bars: the pin at the top (" + BossBars.TOP + ")", bb.pinTop(0L) == BossBars.TOP, bb.pinTop(0L));
        int[] k1 = { 1 }, h1 = { 600 }, m1 = { 600 };
        String[] n1 = { "Dullahan" };
        bb.set(k1, h1, m1, n1, 1000);
        check("a bar popping up: the pin still at the top at its first frame", Math.abs(bb.pinTop(1000L) - BossBars.TOP) < 0.01f, bb.pinTop(1000L));
        float half = bb.pinTop(1000 + BossBars.POP_MS / 2);
        check("halfway through the pop: halfway down", Math.abs(half - (BossBars.TOP + ROWS / 2)) < 0.6f, half);
        check("popped up: under the bar, " + ROWS + " lower", Math.abs(bb.pinTop(1000 + BossBars.POP_MS) - (BossBars.TOP + ROWS)) < 0.01f, bb.pinTop(1300L));
        check("the pin's box clear of the bar", pinFault(bb, 1300) == null, pinFault(bb, 1300));

        BossBars three = new BossBars();
        three.set(new int[] { 1, 2, 3 }, new int[] { 100, 100, 100 }, new int[] { 100, 100, 100 }, new String[] { "Sypha", "Grant", "Trevor" }, 0);
        check("three bars: the pin under all three (TOP + 3 rows)", Math.abs(three.pinTop(500L) - (BossBars.TOP + 3 * ROWS)) < 0.01f, three.pinTop(500L));
        check("three bars: clear of each, the OSD under it", pinFault(three, 500) == null, pinFault(three, 500));
        // the bottom one (Trevor) beaten: DEFEATED for DEAD_MS, then fades: the pin stays, then slides up a row
        three.set(new int[] { 1, 2, 3 }, new int[] { 100, 100, 0 }, new int[] { 100, 100, 100 }, null, 1000);
        float during = three.pinTop(1000 + BossBars.DEAD_MS - BossBars.FADE_DEAD_MS - 10);
        check("DEFEATED shown: the pin stays under it", Math.abs(during - (BossBars.TOP + 3 * ROWS)) < 0.01f, during);
        float prev = 1e9f, jump = 0;
        String fault = null;
        for (long t = 1000; t <= 1000 + BossBars.DEAD_MS + 100; t += 16) {
            three.tick(t);
            float p = three.pinTop(t);
            if (prev < 1e8f) jump = Math.max(jump, Math.abs(p - prev));
            prev = p;
            if (fault == null) fault = pinFault(three, t);
        }
        check("DEFEATED fading: the pin slides up a row, at most " + String.format("%.2f", jump) + " DS px a frame", jump < 1f && Math.abs(prev - (BossBars.TOP + 2 * ROWS)) < 0.01f, prev + " jump " + jump);
        check("and never over a bar shown whole", fault == null, fault);
        // the top one leaves (a state loaded? a boss gone) while the others stay: the pin keeps its row until it's dropped
        three.set(new int[] { 2 }, new int[] { 100 }, new int[] { 100 }, null, 5000);
        check("the top bar fading, one below still shown: the pin keeps its row", Math.abs(three.pinTop(5000 + BossBars.FADE_MS / 2) - (BossBars.TOP + 2 * ROWS)) < 0.01f, three.pinTop(5200L));
        three.tick(5000 + BossBars.FADE_MS + 20);
        check("the top bar dropped: the one left moves up a row, the pin with it (a jump, as the bar's)", Math.abs(three.pinTop(5400L) - (BossBars.TOP + ROWS)) < 0.01f, three.pinTop(5400L));
        three.set(null, null, null, null, 6000);
        float mid = three.pinTop(6000 + BossBars.FADE_MS / 2);
        three.tick(6000 + BossBars.FADE_MS + 20);
        check("the fight over: the pin slides back to the top as the last bar fades",
              mid > BossBars.TOP + 1 && mid < BossBars.TOP + ROWS - 1 && Math.abs(three.pinTop(6400L) - BossBars.TOP) < 0.01f && three.isEmpty(), mid);

        // random fights: bars coming, hit, beaten, going, at 60 frames a second for 10 minutes of fights
        Random rnd = new Random(47);
        BossBars f = new BossBars();
        int n = 0, frames = 0;
        long t = 0;
        fault = null;
        int[] hp = new int[3];
        boolean[] on = new boolean[3];
        for (int step = 0; step < 36000; step++, t += 16) {
            if (rnd.nextInt(40) == 0) {
                int k = rnd.nextInt(3);
                on[k] = !on[k] || rnd.nextInt(3) == 0;
                if (on[k] && hp[k] <= 0) hp[k] = 100;
            }
            for (int k = 0; k < 3; k++) if (on[k] && rnd.nextInt(10) == 0) hp[k] = Math.max(0, hp[k] - rnd.nextInt(30));
            int c = 0;
            for (int k = 0; k < 3; k++) if (on[k]) c++;
            int[] ks = new int[c], hs = new int[c], ms = new int[c];
            String[] ns = new String[c];
            for (int k = 0, i = 0; k < 3; k++) if (on[k]) { ks[i] = k + 1; hs[i] = hp[k]; ms[i] = 100; ns[i] = "B" + k; i++; }
            if ((step & 1) == 0) f.set(c == 0 ? null : ks, c == 0 ? null : hs, c == 0 ? null : ms, c == 0 ? null : ns, t);
            f.tick(t);
            frames++;
            if (!f.isEmpty()) n++;
            String e = pinFault(f, t);
            if (e != null && fault == null) fault = "frame " + frames + ": " + e;
        }
        check("random fights (" + frames + " frames, " + n + " with bars): the pin never over a bar shown whole, the OSD always under it", fault == null, fault);

        // its column at each WIDE width (BossBars.across): 4:3, 3:2, 16:10, 5:3, 16:9
        StringBuilder s = new StringBuilder();
        boolean ok = true;
        for (int w : new int[] { 256, 288, 308, 320, 342 }) {
            float[] lr = BossBars.across(w);
            s.append(w).append(": ").append(lr[0]).append('-').append(lr[1]).append(" (").append(lr[1] - lr[0]).append(")  ");
            ok &= lr[1] - lr[0] >= 48 && lr[1] <= w - 4 && lr[0] >= Math.round((w - 256) / 2f) + 184;
        }
        System.out.println("     the pin's column, DS px: " + s);
        check("the pin's column right of the partner's portrait, 48 px or more, at every width", ok, s);
    }

    // ---------------------------------------------------------------- the desktop driver's dumps of real kills
    static byte[] load(File f) throws Exception { return Files.readAllBytes(f.toPath()); }

    static void dumps(String dir, String bossDir) throws Exception {
        File d = new File(dir);
        byte[][] k = new byte[31][];
        for (int i = 0; i <= 30; i++) k[i] = load(new File(d, String.format("k%02d.bin", i)));
        int state0 = k[0][TargetWatch.STATE - BASE] & 0xFF, stateF = load(new File(d, "forest.bin"))[TargetWatch.STATE - BASE] & 0xFF;
        check("the game state in the 1000% save's play and the new game's forest: in a game (" + state0 + ", " + stateF + ")",
              TargetWatch.inGame(state0) && TargetWatch.inGame(stateF), state0 + " " + stateF);
        // each enemy killed in the run (tests/lastkill: 71 between k05 and k06, 68 between k13 and k14, 67 by k20 and
        // k30), counted by a watcher for it, a read per dump
        int[] ids = { 71, 68, 67 };
        for (int id : ids) {
            TargetWatch w = new TargetWatch();
            w.set(0, new int[] { id }, -1);
            StringBuilder at = new StringBuilder();
            for (int i = 0; i <= 30; i++) {
                int before = w.kills;
                read(w, new Ram0(k[i]));
                if (w.kills != before) at.append(" k").append(String.format("%02d", i - 1)).append("-k").append(String.format("%02d", i)).append(" +").append(w.kills - before);
            }
            int want = u16(k[30], TargetWatch.KILLS + id * 2) - u16(k[0], TargetWatch.KILLS + id * 2);
            check("the run's kills of enemy " + id + " counted (" + want + " in the game's own count):" + at, w.kills == want && want > 0, w.kills);
        }
        TargetWatch w = new TargetWatch();
        w.set(0, new int[] { 71 }, -1);
        read(w, new Ram0(k[5]));
        read(w, new Ram0(load(new File(d, "forest.bin"))));
        read(w, new Ram0(k[6]));
        check("k05, then the new game's forest, then k06: two loads, the kill between not counted", w.kills == 0, st(w));
        if (bossDir != null) {
            File[] fs = new File(bossDir).listFiles();
            int n = 0, in = 0;
            if (fs != null) for (File f : fs) {
                if (!f.getName().endsWith(".bin")) continue;
                n++;
                byte[] b = load(f);
                if (TargetWatch.inGame(b[TargetWatch.STATE + (f.getName().startsWith("eu") ? 0x3520 : 0) - BASE] & 0xFF)) in++;
            }
            check("the boss fight dumps: all in a game by the state byte (" + in + " of " + n + ")", n > 0 && in == n, in + " of " + n);
        }
    }

    static int u16(byte[] b, int a) { int o = a - BASE; return (b[o] & 0xFF) | (b[o + 1] & 0xFF) << 8; }

    /** A dump as it is. */
    static final class Ram0 implements TargetWatch.Ram {
        final byte[] m;
        Ram0(byte[] m) { this.m = m; }
        public byte[] read(int a, int n) { int o = a - BASE; return o < 0 || o + n > m.length ? null : Arrays.copyOfRange(m, o, o + n); }
    }

    /** --seq G ID,ID,... DUMP...: a watcher for target G (its enemies the ids) reading each dump in turn, one read each
     *  (plantest.py's check of the page's own count against this): JSON [[kills, held, got, heldNow], ...]. A dump
     *  named "-" is a read outside a game (the title). */
    static void seq(String[] a) throws Exception {
        String[] p = a[2].isEmpty() ? new String[0] : a[2].split(",");
        int[] ids = new int[p.length];
        for (int i = 0; i < p.length; i++) ids[i] = Integer.parseInt(p[i].trim());
        TargetWatch w = new TargetWatch();
        w.set(Integer.parseInt(a[1]), ids, -1);
        StringBuilder s = new StringBuilder("[");
        for (int i = 3; i < a.length; i++) {
            byte[] m;
            if (a[i].equals("-")) { m = new byte[0x400000]; m[TargetWatch.STATE - BASE] = 5; }
            else m = load(new File(a[i]));
            read(w, new Ram0(m));
            s.append(i > 3 ? "," : "").append('[').append(w.kills).append(',').append(w.held).append(',').append(w.got)
             .append(',').append(w.heldNow).append(']');
        }
        System.out.println(s.append(']'));
    }

    /** --pinframes: moments of a made-up fight as the real BossBars has them, for pinrender.py: JSON
     *  [{"name", "bars": [[name, label, hpShare, trailShare, alpha], ...], "pin": pinTop, "osd": osdTop with the pin}]. */
    static void pinFrames() {
        StringBuilder s = new StringBuilder("[");
        BossBars b = new BossBars();
        String[] n3 = { "BOSS A", "BOSS B", "BOSS C" };
        int[] k3 = { 1, 2, 3 }, m3 = { 1200, 900, 900 };
        Object[][] steps = {
            { "no fight", null, null, 0L, 0L },
            { "a boss appears", new int[] { 1 }, new int[] { 1200 }, 0L, 100L },
            { "one boss", null, null, 0L, 800L },
            { "one boss, hit", new int[] { 1 }, new int[] { 780 }, 1000L, 1150L },
            { "three bosses", new int[] { 1, 2, 3 }, new int[] { 780, 900, 900 }, 2000L, 2600L },
            { "the third DEFEATED", new int[] { 1, 2, 3 }, new int[] { 700, 650, 0 }, 3000L, 3400L },
            { "DEFEATED fading", null, null, 0L, 3000L + BossBars.DEAD_MS - BossBars.FADE_DEAD_MS / 2 },
            { "two left", null, null, 0L, 3000L + BossBars.DEAD_MS + 50 },
        };
        for (int i = 0; i < steps.length; i++) {
            Object[] st = steps[i];
            int[] hp = (int[]) st[2];
            if (st[1] != null) {
                int n = hp.length;
                b.set(Arrays.copyOf(k3, n), hp, Arrays.copyOf(m3, n), Arrays.copyOf(n3, n), (Long) st[3]);
            }
            long t = (Long) st[4];
            b.tick(t);
            s.append(i > 0 ? "," : "").append("{\"name\":\"").append(st[0]).append("\",\"bars\":[");
            for (int j = 0; j < b.bars.size(); j++) {
                BossBars.Bar x = b.bars.get(j);
                s.append(j > 0 ? "," : "").append("[\"").append(x.name).append("\",\"").append(x.label()).append("\",")
                 .append(x.hpShare(t)).append(',').append(x.trailShare(t)).append(',').append(x.alpha(t)).append(']');
            }
            s.append("],\"pin\":").append(b.pinTop(t)).append(",\"osd\":").append(BossBars.osdTop(b.size(), true)).append('}');
        }
        System.out.println(s.append(']'));
    }

    /** --held DUMP: heldOf for every item and skill (0 .. SKILL0 + 0x60), JSON {g: n} for the nonzero ones. */
    static void held(String path) throws Exception {
        Ram0 r = new Ram0(load(new File(path)));
        StringBuilder s = new StringBuilder("{");
        for (int g = 0; g < TargetWatch.SKILL0 + 0x60; g++) {
            int n = TargetWatch.heldOf(r, g, 0);
            if (n != 0) s.append(s.length() > 1 ? "," : "").append('"').append(g).append("\":").append(n);
        }
        System.out.println(s.append('}'));
    }
}
