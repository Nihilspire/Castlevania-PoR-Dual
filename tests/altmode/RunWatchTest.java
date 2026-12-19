package com.jack.pordual;

import java.io.File;
import java.nio.file.Files;

/** RunWatch (0.56, the other modes' run) on the PC's JVM: made-up memory driven through runs, loads, files and courses, on
 *  USA and Europe, then the real tables of both ROMs' RAM dumps. Modes: (none) the checks, args DUMPS_DIR [EU_DUMP];
 *  --json DUMP [EU]: what the app would say of a dump. --seq DIR...: the dumps of a run in order (mkend.py's real endings), what
 *  it said at each change, and the checks on how it ended. Run by altmode.sh. */
public final class RunWatchTest {
    static int n, bad;
    static void ok(boolean c, String what) { n++; if (!c) { bad++; System.out.println("FAIL " + what); } }
    static void has(String s, String part, String what) { ok(s.contains(part), what + ": " + part + " not in " + s); }
    static void hasNot(String s, String part, String what) { ok(!s.contains(part), what + ": " + part + " in " + s); }

    static final class Mem implements RunWatch.Ram {
        final byte[] b;
        int shift;
        Mem(byte[] b, int shift) { this.b = b; this.shift = shift; }
        public byte[] read(int a, int len) { byte[] o = new byte[len]; System.arraycopy(b, a - 0x02000000, o, 0, len); return o; }
        void u32(int a, long v) { for (int i = 0; i < 4; i++) b[a - 0x02000000 + i] = (byte) (v >> 8 * i); }
        void u8(int a, int v) { b[a - 0x02000000] = (byte) v; }
        void who(int party, int lead) { u8(RunWatch.MODE + shift + 1, party); u8(RunWatch.MODE + shift + 5, lead); }
        void state(int v) { u8(RunWatch.STATE + shift, v); }
        void mode(int m, boolean hard) { u8(RunWatch.MODE + shift, m); u8(RunWatch.MODE + shift + 4, hard ? 1 : 0); }
        void slot(int s) { u8(RunWatch.SLOT + shift, s); }
        void bits(int v) { u32(RunWatch.BITS + shift, v); }
        void time(long t) { u32(RunWatch.BITS + shift + 4, t); }
        void clock(long t) { u32(RunWatch.RUSH_CLOCK + shift, t); }
        void room(int p) { u32(RunWatch.ROOM + shift, p); }
    }
    static Mem m;
    static RunWatch w;
    static long t;
    static int bits, saves;
    static void run(int frames) { run(frames, false); }
    static void run(int frames, boolean dev) {
        for (int i = 0; i < frames; i++) { m.time(++t); if (w.frame(m, dev)) saves++; }
    }
    static void beat(int bit) { bits |= 1 << bit; m.bits(bits); }
    static void file(int slot, long time, int b) { m.slot(slot); t = time; m.time(t); bits = b; m.bits(b); }

    static void story(int shift) {
        String where = shift == 0 ? "usa " : "europe ";
        m = new Mem(new byte[0x400000], shift);
        w = new RunWatch();
        w.begin(shift);
        ok(!w.frame(m, false) && !w.alt() && w.json().equals("null"), where + "nothing at the title");
        m.state(2); m.mode(0, false); file(0, 0, 0); run(100);
        ok(!w.alt() && w.json().equals("null"), where + "the main game is not a run");

        // a run as Richter in slot 3: three bosses, the pair, the end
        m.mode(1, false); file(3, 0, 0); run(1000);
        ok(w.alt(), where + "Richter's mode");
        beat(1); run(2);
        has(w.json(), "\"s\":{\"1\":100", where + "Dullahan's split");
        long t1 = t;
        run(5000); beat(2); beat(5); run(2); run(500);
        has(w.json(), "\"2\":60", where + "two at once, one"); has(w.json(), "\"5\":60", where + "two at once, the other");
        // paused, then the title and back: a bit that came on out of sight is no split
        m.state(7); run(50); m.state(5); run(50); beat(3); m.state(2); run(10);
        hasNot(w.json(), "\"3\":", where + "a boss beaten out of sight has no time");
        // a state loaded: its boss not yet beaten; then beaten again, at the new time
        w.loaded(); t = 1200; bits = 1 << 1; m.bits(bits); run(200);
        hasNot(w.json(), "\"2\":", where + "after a load back the later split is gone");
        has(w.json(), "\"1\":100", where + "the earlier one stays");
        beat(2); run(2);
        has(w.json(), "\"2\":140", where + "beaten again, its new time");
        // a jump ahead (a later state by the game's own means): not beaten now
        t += 5000; beat(4); run(4);
        hasNot(w.json(), "\"4\":", where + "a jump is not a split");
        // a load right before the next read counts nothing either
        w.loaded(); beat(6); run(30);
        hasNot(w.json(), "\"6\":", where + "nothing just after a load");
        run(100); beat(17); run(400);
        ok(w.json().contains("\"done\":-1") && w.json().contains("\"best\":null"), where + "the pair is not the end");
        beat(18); run(2);
        long end = t;
        String j = w.json();
        has(j, "\"done\":" + (end % 2 == 0 ? end : end - 1), where + "the end");
        has(j, "\"best\":{\"t\":", where + "a best");
        has(j, "\"ref\":null", where + "nothing to compare with");
        // the epilogue clears the last two bits: the splits stay
        run(1400); bits &= ~(3 << 17); m.bits(bits); run(50);
        has(w.json(), "\"18\":", where + "the last split stays after the epilogue");
        long best = Long.parseLong(w.json().replaceAll(".*\"best\":\\{\"t\":(\\d+).*", "$1"));

        // kept and brought back
        String text = w.save();
        RunWatch v = new RunWatch();
        v.restore(text);
        ok(v.save().equals(text), where + "save and restore");
        v.restore("R|x\nB|1n|abc|\nB|1n|5000|1=7,zz\n" + text + "junk");
        ok(v.save().equals(text), where + "damaged lines left out");
        v.restore(null); v.restore("");
        ok(v.save().isEmpty(), where + "nothing to restore");

        // a new file in the same slot: clean, with the best to beat
        m.state(5); run(10); m.state(2); file(3, 0, 0); run(20);
        j = w.json();
        has(j, "\"s\":{},\"done\":-1", where + "a new file starts clean");
        has(j, "\"ref\":{\"t\":" + best, where + "compared with the best");
        // a faster run: the new best, compared with the old one
        run(900); beat(1); run(100); beat(18); run(4);
        j = w.json();
        has(j, "\"ref\":{\"t\":" + best, where + "the run over is still compared with the old best");
        long b2 = Long.parseLong(j.replaceAll(".*\"best\":\\{\"t\":(\\d+).*", "$1"));
        ok(b2 < best, where + "the best is the faster");
        // a slower one changes nothing, nor one with DEV used, however fast
        m.state(5); run(4); m.state(2); file(4, 0, 0); run(50000); beat(18); run(4);
        has(w.json(), "\"best\":{\"t\":" + b2, where + "a slower run is no best");
        m.state(5); run(4); m.state(2); file(0, 0, 0); run(50, true); beat(18); run(4, true);
        has(w.json(), "\"best\":{\"t\":" + b2, where + "a DEV run is no best");
        has(w.json(), "\"done\":5", where + "its end is shown");
        // hard, and another mode: bests of their own
        m.mode(1, true); run(4); has(w.json(), "\"best\":null", where + "hard has its own best");
        m.mode(2, false); m.state(2); file(2, 0, 0); run(100); has(w.json(), "\"best\":null", where + "the Sisters have their own");
        ok(w.mode == RunWatch.SISTERS && w.state == 2, where + "the Sisters in play");
        for (int lead = 0; lead < 7; lead++) { m.who(1, lead); run(1); ok(w.sisters() == (lead == 2 || lead == 3), where + "the cursor's turn, played by " + lead); }
        m.who(1, 3); m.state(7); run(1); ok(!w.sisters(), where + "no cursor while paused"); m.state(2); run(1); ok(w.sisters(), where + "and back");
        // two files of one mode side by side
        beat(1); run(2); long a = t;
        m.state(0x12); run(5); m.state(2); file(5, 4000, 0); run(40); beat(1); run(2);
        m.state(0x12); run(5); m.state(2); file(2, a + 100, 1 << 1); run(4);
        has(w.json(), "\"s\":{\"1\":" + (a % 2 == 0 ? a : a - 1), where + "each file keeps its own");
        w.forgetRuns(); run(4);
        has(w.json(), "\"s\":{}", where + "a save replaced: its runs forgotten");
        m.mode(1, false); run(4); has(w.json(), "\"best\":{\"t\":" + b2, where + "the bests kept");
        // unreadable memory
        ok(!w.frame(new RunWatch.Ram() { public byte[] read(int x, int l) { return null; } }, false) && !w.alt(), where + "no memory");
    }

    /** Boss Rush on a real dump's tables: course c played room by room. */
    static void rush(byte[] dump, int shift, String where) {
        m = new Mem(dump.clone(), shift);
        w = new RunWatch(); w.begin(shift);
        int list = RunWatch.AREA_LIST[shift == 0 ? 0 : 1], secs = at(dump, at0(dump, list + 40));
        for (int c = 0; c < 3; c++) {
            int rooms = at0(dump, at0(dump, list + 40) + c * 4), len = RunWatch.ROOMS[c];
            m.state(2); m.mode(4, false); m.who(0, 0); t = 0;
            for (int pass = 0; pass < 2; pass++) {
                long clock = 0;
                boolean back = false;
                int step = pass == 0 ? 600 : 400;
                for (int r = 0; r < len; r++) {
                    m.room(at0(dump, rooms + r * 4));
                    for (int i = 0; i < (r == len - 1 ? 60 : step); i++) { if (r < len - 1) clock++; m.clock(clock); w.frame(m, false); }
                    if (r == 3 && pass == 0 && !back) {   // back two rooms, as a state loaded, and on again slower
                        back = true;
                        String before = w.json();
                        has(before, "\"2\":", where + "course " + c + " room 2's split");
                        clock -= step * 2 - 100; m.room(at0(dump, rooms + 4)); m.clock(clock);
                        for (int i = 0; i < 20; i++) { m.clock(++clock); w.frame(m, false); }
                        hasNot(w.json(), "\"2\":", where + "course " + c + " gone back: its split gone");
                        r = 1;
                        for (int i = 0; i < 900; i++) { m.clock(++clock); w.frame(m, false); }
                    }
                }
                String j = w.json();
                has(j, "\"course\":" + c + ",\"room\":" + (len - 1), where + "course " + c + " at its end");
                hasNot(j, "\"done\":-1", where + "course " + c + " done");
                for (int r = 0; r < len - 1; r++) has(j, "\"" + r + "\":", where + "course " + c + " split " + r);
                if (pass == 0) has(j, "\"ref\":null", where + "course " + c + " first time");
                else { hasNot(j, "\"ref\":null", where + "course " + c + " against the first");
                       long d = num(j, "done"), b = Long.parseLong(j.replaceAll(".*\"best\":\\{\"t\":(\\d+).*", "$1"));
                       ok(d == b && d <= 400 * (len - 1), where + "course " + c + " the faster is the best: " + d); }
            }
            // another file's characters: a best of their own, and the first one's still there
            m.who(1, 3); m.room(at0(dump, rooms)); m.clock(0); run2(4);
            has(w.json(), "\"best\":null", where + "course " + c + " the Sisters have their own best");
            ok(w.sisters(), where + "course " + c + " the Sisters have the cursor in Boss Rush");
            m.who(0, 0); run2(4);
            hasNot(w.json(), "\"best\":null", where + "course " + c + " Jonathan's kept");
            ok(!w.sisters(), where + "course " + c + " no cursor for Jonathan");
        }
    }
    static void run2(int frames) { for (int i = 0; i < frames; i++) w.frame(m, false); }
    static long num(String j, String k) { return Long.parseLong(j.replaceAll(".*\"" + k + "\":(-?\\d+).*", "$1")); }
    /** A real ending, dump by dump: the pair's split and True Dracula's as their bits came on, the end kept through the epilogue
     *  (which clears the bits) and the credits, nothing once at the title. */
    static void seq(File dir) throws Exception {
        File[] f = dir.listFiles();
        java.util.Arrays.sort(f);
        RunWatch r = new RunWatch(); r.begin(0);
        String was = "", last = "";
        long t17 = -1, t18 = -1; int b0 = 0;
        for (File d : f) {
            Mem x = new Mem(Files.readAllBytes(d.toPath()), 0);
            int b = at0(x.b, RunWatch.BITS); long tm = at0(x.b, RunWatch.BITS + 4);
            if (t17 < 0 && (b >> 17 & 1) != 0) t17 = tm;
            if (t18 < 0 && (b >> 18 & 1) != 0) t18 = tm;
            for (int i = 0; i < 2; i++) r.frame(x, false);
            String j = r.json(), k = j.replaceAll("\"time\":\\d+,", "");
            if (!k.equals(was)) System.out.println("  " + dir.getName() + "/" + d.getName() + " state " + r.state + " bits " + Integer.toHexString(b) + " " + j);
            was = k;
            if (!j.equals("null")) last = j;
        }
        ok(t17 > 0 && t18 > t17, dir.getName() + " has both falls");
        has(last, "\"17\":" + t17, dir.getName() + ": the pair's split");
        has(last, "\"18\":" + t18, dir.getName() + ": True Dracula's split");
        has(last, "\"done\":" + t18, dir.getName() + ": the end");
        has(last, "\"best\":{\"t\":" + t18, dir.getName() + ": a best");
        ok(r.json().equals("null") && !r.alt(), dir.getName() + ": nothing at the title");
    }
    static int at0(byte[] d, int a) { int o = a - 0x02000000; return (d[o] & 0xFF) | (d[o + 1] & 0xFF) << 8 | (d[o + 2] & 0xFF) << 16 | (d[o + 3] & 0xFF) << 24; }
    static int at(byte[] d, int a) { return at0(d, a); }

    public static void main(String[] a) throws Exception {
        if (a.length > 1 && a[0].equals("--json")) {
            byte[] d = Files.readAllBytes(new File(a[1]).toPath());
            RunWatch r = new RunWatch(); r.begin(a.length > 2 ? RunWatch.EU_SHIFT : 0);
            for (int i = 0; i < 4; i++) r.frame(new Mem(d, 0), false);
            System.out.println(r.json());
            return;
        }
        if (a.length > 1 && a[0].equals("--seq")) {
            for (int i = 1; i < a.length; i++) seq(new File(a[i]));
            System.out.println("RunWatch over the real endings: " + (n - bad) + " of " + n + " checks pass");
            if (bad > 0) System.exit(1);
            return;
        }
        story(0); story(RunWatch.EU_SHIFT);
        rush(Files.readAllBytes(new File(a[0], "rush.bin").toPath()), 0, "usa ");
        if (a.length > 1) rush(Files.readAllBytes(new File(a[1]).toPath()), RunWatch.EU_SHIFT, "europe ");
        for (String[] p : new String[][] { { "jon", "null" }, { "richter", "\"mode\":1" }, { "sisters", "\"mode\":2" }, { "axe", "\"mode\":3" }, { "rush", "\"mode\":4" } }) {
            RunWatch r = new RunWatch(); r.begin(0);
            Mem d = new Mem(Files.readAllBytes(new File(a[0], p[0] + ".bin").toPath()), 0);
            for (int i = 0; i < 4; i++) r.frame(d, false);
            has(r.json(), p[1], "the dump " + p[0]);
        }
        System.out.println("RunWatch: " + (n - bad) + " of " + n + " checks pass");
        if (bad > 0) System.exit(1);
    }
}
