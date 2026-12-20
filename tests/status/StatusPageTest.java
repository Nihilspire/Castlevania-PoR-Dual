package com.jack.pordual;

import java.io.File;
import java.nio.file.Files;

/** StatusPage (0.61: SELECT's status page always up beside the map) on the PC's JVM. Modes: (none) made-up memory, USA and
 *  Europe; --seq SHIFT DUMP...: the keys it gives the game over the driver's dumps in order, a frame each ("-" none, "S" SELECT), and
 *  whether there's a page to show. Run by status.sh. */
public final class StatusPageTest {
    static int n, bad;
    static void ok(boolean c, String what) { n++; if (!c) { bad++; System.out.println("FAIL " + what); } }

    static final class Mem implements StatusPage.Ram {
        final byte[] b;
        boolean gone;
        int reads;
        Mem(byte[] b) { this.b = b; }
        public byte[] read(int a, int len) {
            reads += len;
            if (gone) return new byte[0];
            byte[] o = new byte[len]; System.arraycopy(b, a - 0x02000000, o, 0, len); return o;
        }
        void u8(int a, int v) { b[a - 0x02000000] = (byte) v; }
        void u32(int a, int v) { for (int i = 0; i < 4; i++) u8(a + i, v >> 8 * i); }
    }

    static void run(int shift) {
        String who = shift == 0 ? "USA: " : "Europe: ";
        Mem m = new Mem(new byte[0x400000]);
        StatusPage s = new StatusPage();
        s.shift = shift;
        int ST = StatusPage.STATE + shift, MD = StatusPage.MODE + shift, PG = StatusPage.PAGE + shift, FL = StatusPage.FLAGS + shift;
        int held = Ds.SELECT | Ds.A | Ds.LEFT;
        // the title: nothing to show, every key the game's
        m.u8(ST, 0);
        ok(s.frame(m, held) == held && !s.shown, who + "the title: no page, SELECT the game's");
        // play
        m.u8(ST, 2);
        ok(s.frame(m, held) == (Ds.A | Ds.LEFT) && s.shown, who + "play: the page, SELECT kept from the game, the rest its own");
        for (int i = 0; i < 300; i++) ok(s.frame(m, 0) == 0, who + "the map up: nothing pressed");
        // menus and shops keep SELECT and the page
        for (int st : new int[] { 7, 8, 9 }) { m.u8(ST, st); ok(s.frame(m, held) == held && s.shown, who + "state " + st + ": SELECT the game's, the page stays"); }
        // between rooms, then out
        m.u8(ST, 4);
        for (int i = 0; i < StatusPage.GONE; i++) ok(s.frame(m, held) == held && s.shown, who + "a moment out of play: it stays");
        s.frame(m, 0);
        ok(!s.shown, who + "out of the game: it goes");
        m.u8(ST, 2); s.frame(m, 0);
        ok(s.shown, who + "and comes back");
        // the game on its status page: the app's SELECT, held HOLD frames, again only after AGAIN
        m.u8(PG, 1);
        int down = 0, first = -1, second = -1;
        for (int i = 0; i < 2 * (StatusPage.AGAIN + StatusPage.HOLD); i++) {
            int k = s.frame(m, held);
            ok((k & ~Ds.SELECT) == (Ds.A | Ds.LEFT), who + "the player's keys go on");
            if ((k & Ds.SELECT) != 0) { down++; if (first < 0) first = i; else if (i > first + StatusPage.HOLD && second < 0) second = i; }
        }
        ok(first == 0, who + "pressed at once: " + first);
        ok(second - first >= StatusPage.AGAIN && second - first <= StatusPage.AGAIN + StatusPage.HOLD + 1, who + "again after a second: " + (second - first));
        ok(down == 2 * StatusPage.HOLD, who + "held " + StatusPage.HOLD + " frames each: " + down);
        m.u8(PG, 0);
        for (int i = 0; i < 200; i++) { int k = s.frame(m, 0); if (i > StatusPage.HOLD) ok(k == 0, who + "on the map again: no more"); }
        // not while the game wouldn't take it
        m.u8(PG, 1);
        for (int b = 0; b < 32; b++) if ((StatusPage.BUSY >>> b & 1) != 0) {
            m.u32(FL, 1 << b);
            for (int i = 0; i < 5; i++) ok((s.frame(m, 0) & Ds.SELECT) == 0, who + "busy (bit " + b + "): it waits");
        }
        m.u32(FL, ~StatusPage.BUSY);
        ok((s.frame(m, 0) & Ds.SELECT) != 0, who + "any other flag: it presses");
        // the app's press ends with play
        m.u8(ST, 7);
        ok(s.frame(m, 0) == 0, who + "a menu opening ends the press");
        m.u8(ST, 2);
        // the other modes: no page, SELECT the game's
        for (int mode = 1; mode <= 4; mode++) { m.u8(MD, mode); ok(s.frame(m, held) == held && !s.shown, who + "mode " + mode + ": no page"); }
        m.u8(MD, 0); s.frame(m, 0); ok(s.shown, who + "the main mode: the page");
        // no memory (a game closing)
        m.gone = true; ok(s.frame(m, held) == held && !s.shown, who + "no memory: no page"); m.gone = false;
        m.reads = 0; s.frame(m, 0); ok(m.reads < 16, who + "a few bytes a frame: " + m.reads);
        // the other release's memory says nothing here
        StatusPage o = new StatusPage(); o.shift = shift == 0 ? RunWatch.EU_SHIFT : 0;
        ok(o.frame(m, held) == held && !o.shown, who + "read at the other release's addresses: nothing");
    }

    public static void main(String[] a) throws Exception {
        if (a.length > 0 && a[0].equals("--seq")) {
            StatusPage s = new StatusPage();
            s.shift = Integer.decode(a[1]);
            StringBuilder keys = new StringBuilder();
            for (int i = 2; i < a.length; i++) keys.append((s.frame(new Mem(Files.readAllBytes(new File(a[i]).toPath())), 0) & Ds.SELECT) != 0 ? 'S' : '-');
            System.out.println(keys + " " + (s.shown ? "page" : "none"));
            return;
        }
        run(0); run(RunWatch.EU_SHIFT);
        System.out.println("StatusPage: " + n + " checks, " + bad + " failed");
        if (bad > 0) System.exit(1);
    }
}
