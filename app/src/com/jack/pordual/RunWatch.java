package com.jack.pordual;

import java.util.Arrays;
import java.util.Map;
import java.util.TreeMap;

/** The other modes' run (0.56; the user: "The alt modes unlocked after beating the game with certain requirements all
 *  don't have items drops, talk mechanic, mastery, etc. Would it be possible to switch over LINK to a timer and maybe
 *  some other things for those modes?", then "Go ahead with alt modes"): when each boss fell on the game's own clock,
 *  and the best run of each mode, for the panel's RUN page (LinkBridge.run). Plain Java, no Android: tested on the PC's
 *  JVM (tests/altmode, RunWatchTest). Read on the game's frames, so it goes on with the panel shut.
 *
 *  The mode is a byte (MODE): 0 Jonathan and Charlotte, 1 Richter and Maria, 2 the Sisters, 3 Old Axe Armor, 4 Boss Rush.
 *
 *  Modes 1-3: the game keeps the play time (60 a second) and a bit per boss beaten. A bit that was clear at the last
 *  read and is set now, the time having run on from there, is a boss beaten now: its split. Anything else (a state
 *  loaded, a rewind, the title, another file) records nothing. A file is told by its mode and its slot on SELECT DATA
 *  (SLOT), and its splits are kept by those; a file at its first seconds with no boss beaten is a new one, and starts
 *  clean. What is shown is only what agrees with the memory: a boss whose bit is set, at a time not after now. True
 *  Dracula's bit (FINAL) ends the run (the epilogue clears it and the pair's about 1,400 frames later).
 *
 *  Boss Rush: its clock (RUSH_CLOCK, 60 a second from the first room) and the room you're in, by the game's own tables: a
 *  course is a sector of area 10, a fight a room, with an empty room at each end. Going on to the next room is a split,
 *  coming into the last one (where the game stops the clock) the end. It takes any file, so its bests are per who plays too
 *  (MODE + 1, the file's: 0 Jonathan and Charlotte, 1 the Sisters, 2 Richter and Maria, 3 Old Axe Armor).
 *
 *  The best run is kept per mode and difficulty, and per course, with its splits; never from a run with a DEV option on.
 *  Europe's addresses are `shift` (0x3520) on, as BossWatch's; the area table is in the program, at AREA_LIST. */
final class RunWatch {
    interface Ram { byte[] read(int addr, int len); }

    static final int STATE = 0x020F6284, MODE = 0x02111F51, SLOT = 0x02111746, BITS = 0x021119DC, ROOM = 0x02111768,
            RUSH_CLOCK = 0x020FC514;
    /** The program's table of areas (por.js REGIONS areaList), USA and Europe: not moved by `shift`. */
    static final int[] AREA_LIST = { 0x020DF36C, 0x020E2288 };
    static final int EU_SHIFT = 0x3520;
    static final int MAIN = 0, RICHTER = 1, SISTERS = 2, AXE = 3, RUSH = 4;
    /** True Dracula's bit: the run is over. */
    static final int FINAL = 18;
    /** Bits of BITS that are bosses a run can meet; a new file has none of them. */
    static final int BOSSES = 0x03FFFFFE;
    /** Each course's rooms, the empty first and last ones too (read off both ROMs: tests/altmode). */
    static final int[] ROOMS = { 8, 10, 12 };
    static final int BOSS_RUSH_AREA = 10;

    static final int READ_EVERY = 2;        // frames
    static final int MAX_STEP = 300;        // the clock's longest step between two reads of one run going on, 5 s
    static final int NEW_FILE = 600;        // a file with no boss beaten this early (10 s) is a new one
    static final int LOAD_FRAMES = 60;      // after a load the app makes, as TargetWatch's

    static final int N = 32;

    /** A run's splits: the clock when boss bit b fell (or room b was left), -1 not seen; the total once done. */
    static final class Run {
        final long[] s = new long[N];
        long done = -1;
        /** The best as it was when this run ended, what its page goes on comparing with; null: there was none. */
        Best was;
        Run() { Arrays.fill(s, -1); }
        boolean empty() { if (done >= 0) return false; for (long v : s) if (v >= 0) return false; return true; }
    }
    static final class Best {
        long t;
        final long[] s = new long[N];
        Best() { Arrays.fill(s, -1); }
    }

    /** Set as a game starts: Europe's RAM. */
    int shift;
    /** The last read: the game state, the mode, the character played (MODE + 5: 0 Jonathan, 1 Charlotte, 2 Stella,
     *  3 Loretta, 4 Richter, 5 Maria, 6 Old Axe Armor); -1 not known. */
    int state = -1, mode = -1, lead = -1;
    private int party;

    private final Map<String, Run> runs = new TreeMap<String, Run>();
    private final Map<String, Best> bests = new TreeMap<String, Best>();
    private String key = "";                 // the run being played: "1:3" (mode:slot), "4" for Boss Rush
    private boolean hard;
    private long now = -1;                   // its clock at the last read
    private int bits;                        // its bosses at the last read
    private int course = -1, room = -1;      // Boss Rush: where you are
    private boolean live;                    // the last read was of this run, so the next can be compared with it
    private long frame;
    private int reloadLeft;
    private int[][] rooms;                   // each course's room pointers, once read

    private static boolean ok(byte[] b, int n) { return b != null && b.length >= n; }
    private static long u32(byte[] b, int o) {
        return (b[o] & 0xFFL) | (b[o + 1] & 0xFFL) << 8 | (b[o + 2] & 0xFFL) << 16 | (b[o + 3] & 0xFFL) << 24;
    }

    /** A game starting: nothing known yet of what is in memory. */
    void begin(int shift) {
        this.shift = shift;
        state = mode = lead = -1;
        key = ""; now = -1; course = room = -1; live = false; reloadLeft = 0; rooms = null;
    }

    /** A state loaded by the app: the next reads are not this run going on. */
    void loaded() { live = false; reloadLeft = LOAD_FRAMES; }

    /** The battery save replaced (SAVE FILE): the slots hold other runs now. The bests stay. */
    void forgetRuns() { runs.clear(); live = false; }

    /** Playing one of the other modes (in play, paused, a shop): what hides the main game's things. */
    boolean alt() { return mode > MAIN && mode <= RUSH && inGame(state); }
    /** In play as Stella or Loretta: their own mode, or Boss Rush with their file. What turns SisterCursor on. */
    boolean sisters() { return alt() && state == 2 && (lead == 2 || lead == 3); }
    static boolean inGame(int s) { return s == 2 || s == 7 || s == 8 || s == 9; }

    /** One frame (UI thread, after the frame); dev: a DEV option was used in this game. True: something to keep. */
    boolean frame(Ram ram, boolean dev) {
        byte[] s = ram.read(STATE + shift, 1), m = ram.read(MODE + shift, 6);
        if (!ok(s, 1) || !ok(m, 6)) { state = mode = lead = -1; live = false; return false; }
        state = s[0] & 0xFF; mode = m[0] & 0xFF; lead = m[5] & 0xFF; party = m[1] & 0xFF;
        if (reloadLeft > 0) reloadLeft--;
        if (!alt()) { live = false; return false; }
        if (++frame % READ_EVERY != 0) return false;
        hard = m[4] == 1;
        return mode == RUSH ? rush(ram, dev) : story(ram, dev);
    }

    private boolean story(Ram ram, boolean dev) {
        byte[] sl = ram.read(SLOT + shift, 1), b = ram.read(BITS + shift, 8);
        if (!ok(sl, 1) || !ok(b, 8)) { live = false; return false; }
        String k = mode + ":" + (sl[0] & 0xFF);
        int nb = (int) u32(b, 0);
        long t = u32(b, 4);
        boolean change = false;
        Run r = runs.get(k);
        if (r != null && (nb & BOSSES) == 0 && t < NEW_FILE && !r.empty()) { runs.remove(k); r = null; change = true; }
        if (live && reloadLeft == 0 && k.equals(key) && t >= now && t - now <= MAX_STEP) {
            int fresh = nb & ~bits & BOSSES;
            if (fresh != 0) {
                if (r == null) runs.put(k, r = new Run());
                for (int i = 0; i < N; i++) if ((fresh >> i & 1) != 0) r.s[i] = t;
                if ((fresh >> FINAL & 1) != 0) finish(r, bestKey(0), t, nb, dev);
                change = true;
            }
        }
        key = k; now = t; bits = nb; course = room = -1; live = true;
        return change;
    }

    private boolean rush(Ram ram, boolean dev) {
        byte[] c = ram.read(RUSH_CLOCK + shift, 4), p = ram.read(ROOM + shift, 4);
        if (!ok(c, 4) || !ok(p, 4) || !readRooms(ram)) { live = false; return false; }
        long t = u32(c, 0);
        int at = (int) u32(p, 0), cs = -1, rm = -1;
        for (int i = 0; i < rooms.length; i++) for (int j = 0; j < rooms[i].length; j++) if (rooms[i][j] == at) { cs = i; rm = j; }
        if (cs < 0) { live = false; return false; }
        boolean change = false;
        Run r = runs.get("4");
        if (r == null) runs.put("4", r = new Run());
        // the first room, or another course: a new run. A clock gone back (a state, a rewind) takes what came after with it
        if (rm == 0 || cs != course) {
            if (!r.empty()) { runs.put("4", r = new Run()); change = true; }
        } else if (t < now) {
            for (int i = 0; i < N; i++) if (r.s[i] > t) { r.s[i] = -1; change = true; }
            if (r.done > t) { r.done = -1; r.was = null; }
        }
        if (live && reloadLeft == 0 && cs == course && rm == room + 1 && t >= now && t - now <= MAX_STEP && r.s[room] < 0) {
            r.s[room] = t;
            change = true;
            if (rm == ROOMS[cs] - 1) finish(r, bestKey(cs), t, 0, dev);
        }
        key = "4"; now = t; bits = 0; course = cs; room = rm; live = true;
        return change;
    }

    private boolean readRooms(Ram ram) {
        if (rooms != null) return true;
        byte[] a = ram.read(AREA_LIST[shift == 0 ? 0 : 1] + BOSS_RUSH_AREA * 4, 4);
        if (!ok(a, 4)) return false;
        byte[] secs = ptr(u32(a, 0)) ? ram.read((int) u32(a, 0), ROOMS.length * 4) : null;
        if (!ok(secs, ROOMS.length * 4)) return false;
        int[][] out = new int[ROOMS.length][];
        for (int i = 0; i < ROOMS.length; i++) {
            long q = u32(secs, i * 4);
            byte[] l = ptr(q) ? ram.read((int) q, ROOMS[i] * 4) : null;
            if (!ok(l, ROOMS[i] * 4)) return false;
            out[i] = new int[ROOMS[i]];
            for (int j = 0; j < ROOMS[i]; j++) out[i][j] = (int) u32(l, j * 4);
        }
        rooms = out;
        return true;
    }
    private static boolean ptr(long v) { return v >= 0x02000000L && v < 0x02400000L; }

    private void finish(Run r, String k, long t, int set, boolean dev) {
        r.done = t;
        Best old = bests.get(k);
        r.was = old;
        if (dev || t <= 0 || (old != null && old.t <= t)) return;
        Best b = new Best();
        b.t = t;
        for (int i = 0; i < N; i++) if (r.s[i] <= t && (set == 0 || (set >> i & 1) != 0)) b.s[i] = r.s[i];
        bests.put(k, b);
    }

    private String bestKey(int course) { return mode == RUSH ? "4:" + course + ":" + party : mode + (hard ? "h" : "n"); }

    /** The run for the panel: {"mode","time","s":{"1":12345,...},"done","best","ref","course","room"}, times in frames of
     *  the game's clock (60 a second). s: only what the memory bears out. done: the total once the run is over, else -1.
     *  best: {"t","s"} or null; ref: the best to compare with (as it was before this run, once it's over). */
    String json() {
        if (!alt() || key.length() == 0) return "null";
        Run r = runs.get(key);
        Best best = bests.get(bestKey(course));
        boolean over = r != null && r.done >= 0 && now >= r.done;
        StringBuilder o = new StringBuilder("{\"mode\":").append(mode).append(",\"time\":").append(now).append(",\"s\":{");
        boolean first = true;
        if (r != null) for (int i = 0; i < N; i++) {
            if (r.s[i] < 0 || r.s[i] > now) continue;
            // the epilogue clears the last two bits: a run that is over keeps its splits
            if (mode != RUSH && !over && (bits >> i & 1) == 0) continue;
            if (!first) o.append(',');
            first = false;
            o.append('"').append(i).append("\":").append(r.s[i]);
        }
        o.append("},\"done\":").append(over ? r.done : -1);
        o.append(",\"best\":"); put(o, best);
        o.append(",\"ref\":"); put(o, over ? r.was : best);
        return o.append(",\"course\":").append(course).append(",\"room\":").append(room).append('}').toString();
    }
    private static void put(StringBuilder o, Best b) {
        if (b == null) { o.append("null"); return; }
        o.append("{\"t\":").append(b.t).append(",\"s\":{");
        boolean first = true;
        for (int i = 0; i < N; i++) if (b.s[i] >= 0) {
            if (!first) o.append(',');
            first = false;
            o.append('"').append(i).append("\":").append(b.s[i]);
        }
        o.append("}}");
    }

    // ---- kept across sessions (the activity's preferences): a line each, "B|key|total|1=123,2=456" a best,
    // "R|key|done|splits|" a run, with the best it ended against after it ("total|splits") if it ended against one

    String save() {
        StringBuilder o = new StringBuilder();
        for (Map.Entry<String, Best> e : bests.entrySet()) o.append("B|").append(e.getKey()).append('|').append(e.getValue().t).append('|').append(splits(e.getValue().s)).append('\n');
        for (Map.Entry<String, Run> e : runs.entrySet()) {
            Run r = e.getValue();
            if (r.empty()) continue;
            o.append("R|").append(e.getKey()).append('|').append(r.done).append('|').append(splits(r.s)).append('|');
            if (r.was != null) o.append(r.was.t).append('|').append(splits(r.was.s));
            o.append('\n');
        }
        return o.toString();
    }
    private static String splits(long[] s) {
        StringBuilder o = new StringBuilder();
        for (int i = 0; i < N; i++) if (s[i] >= 0) { if (o.length() > 0) o.append(','); o.append(i).append('=').append(s[i]); }
        return o.toString();
    }
    /** What save() gave; a damaged line is left out. */
    void restore(String text) {
        runs.clear(); bests.clear();
        for (String line : (text == null ? "" : text).split("\n")) {
            String[] f = line.split("\\|", -1);
            try {
                if (f[0].equals("B") && f.length == 4) bests.put(f[1], best(f[2], f[3]));
                else if (f[0].equals("R") && f.length >= 5) {
                    Run r = new Run();
                    r.done = Long.parseLong(f[2]);
                    fill(r.s, f[3]);
                    if (f.length >= 6) r.was = best(f[4], f[5]);
                    runs.put(f[1], r);
                }
            } catch (RuntimeException e) { /* damaged: left out */ }
        }
    }
    private static Best best(String t, String s) {
        Best b = new Best();
        b.t = Long.parseLong(t);
        if (b.t <= 0) throw new IllegalArgumentException(t);
        fill(b.s, s);
        return b;
    }
    private static void fill(long[] s, String text) {
        for (String p : text.split(",")) {
            if (p.length() == 0) continue;
            int q = p.indexOf('=');
            s[Integer.parseInt(p.substring(0, q))] = Long.parseLong(p.substring(q + 1));
        }
    }
}
