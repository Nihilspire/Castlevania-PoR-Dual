package com.jack.pordual;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.Charset;
import java.util.Arrays;

/** The game's battery save (0.37; the user: "Where do i add my save game file", then "Yes, build 0.37"): the
 *  launcher's SAVE FILE page imports one, exports the one in use and puts back one it replaced.
 *
 *  The core keeps it in User/backup/rom.dsv: the EEPROM's 64 KiB (game_database.xml, ACBE and ACBP alike; a USA save
 *  plays in Europe as it is) and DeSmuME's 122-byte footer, which the core writes itself (spi/memory.c
 *  spi_memory_save_file). The core reads it once as a game starts and writes the sectors the game changes while it
 *  runs, so this class touches it only while no game is running.
 *
 *  Plain Java (no Android), tested on the PC's JVM by tests/savefile. */
final class SaveFile {
    private SaveFile() {}

    /** The EEPROM's size. */
    static final int SIZE = 0x10000;
    /** DeSmuME's footer, as the core writes it: this cookie, six words, "|-DESMUME SAVE-|". */
    static final int FOOTER = 122;
    static final String COOKIE = "|<--Snip above here to create a raw sav by excluding this DeSmuME savedata footer:";
    static final String TAIL = "|-DESMUME SAVE-|";
    /** Action Replay DS (.duc): a 500-byte header that starts with ARDS, then the save. */
    static final int ARDS_HEADER = 500;
    /** Every Portrait of Ruin save seen starts with these four bytes (a new game's and a 1000% file's, USA saves
     *  played in Europe too). */
    static final byte[] MAGIC = { 0x64, 0x75, (byte) 0xa3, 0x08 };
    /** A picked file bigger than this isn't read (a ROM picked by mistake is 64 MB). */
    static final int MAX_FILE = 4 << 20;
    /** SELECT DATA's six slots: byte 8 + n is set while slot n + 1 holds a game (found Dec 9: on five saves each flag
     *  matched the game's own SELECT DATA, a game or NEW GAME; a save the game made but never saved a game in has
     *  none, like the .sav another emulator left beside the user's ROM). */
    static final int SLOTS = 6, SLOT_FLAGS = 8;

    static final String CUR = "rom.dsv", TMP = "rom.dsv.tmp", REPLACED = "replaced";
    private static final Charset ASCII = Charset.forName("US-ASCII");

    /** What a picked file holds: the save's 64 KiB, its format and the slots with a game, or why it was refused
     *  (nothing is changed). */
    static final class Read {
        final byte[] raw; final String kind, error;
        Read(byte[] raw, String kind, String error) { this.raw = raw; this.kind = kind; this.error = error; }
        int[] games() { return raw == null ? new int[0] : SaveFile.games(raw); }
    }

    /** The slots (1-6) that hold a game. */
    static int[] games(byte[] raw) {
        int n = 0;
        int[] s = new int[SLOTS];
        for (int i = 0; i < SLOTS && SLOT_FLAGS + i < raw.length; i++) if (raw[SLOT_FLAGS + i] != 0) s[n++] = i + 1;
        return Arrays.copyOf(s, n);
    }

    /** "GAMES IN SLOTS 1, 2 AND 6", "A GAME IN SLOT 3", "GAMES IN ALL SIX SLOTS", "NO GAMES". */
    static String slotWords(int[] s) {
        if (s.length == 0) return "NO GAMES";
        if (s.length == SLOTS) return "GAMES IN ALL SIX SLOTS";
        if (s.length == 1) return "A GAME IN SLOT " + s[0];
        StringBuilder b = new StringBuilder("GAMES IN SLOTS ");
        for (int i = 0; i < s.length; i++) {
            if (i > 0) b.append(i == s.length - 1 ? " AND " : ", ");
            b.append(s[i]);
        }
        return b.toString();
    }

    /** What the save in a kept file (rom.dsv or one replaced) holds, as slotWords says it; "" if unreadable. */
    static String slotWords(File f) {
        try {
            byte[] b = readAll(f, SIZE + FOOTER + 4096);
            return b.length > SLOT_FLAGS + SLOTS ? slotWords(games(b)) : "";
        } catch (IOException e) { return ""; }
    }

    static Read refuse(String why) { return new Read(null, null, why); }

    /** The save in a picked file. Takes a raw .sav (64 KiB, or padded past that with 00 / FF or the save repeated, as
     *  some emulators and flash carts write it), DeSmuME's .dsv (the save, then its footer) and Action Replay's .duc;
     *  the save must start as every Portrait of Ruin save does, not be blank and hold a game in at least one slot. */
    static Read read(byte[] f) {
        if (f == null || f.length == 0) return refuse("THAT FILE IS EMPTY");
        if (starts(f, "NocashGbaBackupMediaSavDataFile".getBytes(ASCII)))
            return refuse("THAT IS A NO$GBA SAVE: SAVE IT AS A RAW .SAV IN NO$GBA FIRST");
        byte[] b = f;
        String kind = "RAW .SAV";
        if (f.length > ARDS_HEADER && starts(f, "ARDS".getBytes(ASCII))) {
            b = Arrays.copyOfRange(f, ARDS_HEADER, f.length);
            kind = "ACTION REPLAY .DUC";
        }
        int cut = find(b, COOKIE.getBytes(ASCII));
        boolean dsv = cut >= 0;
        if (dsv) { b = Arrays.copyOf(b, cut); kind = "DESMUME .DSV"; }
        if (b.length < SIZE) {
            // DeSmuME may stop the save where the game stopped writing; the core reads the rest as blank (FF)
            if (!dsv || b.length == 0) return refuse("THAT FILE IS TOO SMALL FOR A PORTRAIT OF RUIN SAVE");
            int n = b.length;
            b = Arrays.copyOf(b, SIZE);
            Arrays.fill(b, n, SIZE, (byte) 0xff);
        } else if (b.length > SIZE) {
            boolean ff = true, zero = true, again = true;
            for (int i = SIZE; i < b.length; i++) {
                byte x = b[i];
                if (x != (byte) 0xff) ff = false;
                if (x != 0) zero = false;
                if (x != b[i % SIZE]) again = false;
                if (!ff && !zero && !again) return refuse("THAT FILE IS BIGGER THAN A PORTRAIT OF RUIN SAVE");
            }
            b = Arrays.copyOf(b, SIZE);
        }
        boolean blank = true;
        for (byte x : b) if (x != (byte) 0xff && x != 0) { blank = false; break; }
        if (blank) return refuse("THAT SAVE FILE IS BLANK: THE GAME NEVER SAVED IN IT");
        if (!starts(b, MAGIC)) return refuse("THAT IS NOT A PORTRAIT OF RUIN SAVE");
        if (games(b).length == 0) return refuse("THAT SAVE FILE HAS NO GAMES IN IT: EVERY SLOT IS NEW GAME");
        return new Read(b, kind, null);
    }

    /** The save as the core keeps it: the 64 KiB, then DeSmuME's footer exactly as spi_memory_save_file writes it
     *  for this EEPROM (written size, size, type 0, 2 address bytes, memory size, version 0). */
    static byte[] dsv(byte[] raw) {
        byte[] o = Arrays.copyOf(raw, SIZE + FOOTER);
        byte[] c = COOKIE.getBytes(ASCII), t = TAIL.getBytes(ASCII);
        System.arraycopy(c, 0, o, SIZE, c.length);   // 82 bytes
        int p = SIZE + c.length;
        p = le(o, p, SIZE); p = le(o, p, SIZE); p = le(o, p, 0); p = le(o, p, 2); p = le(o, p, SIZE); p = le(o, p, 0);
        System.arraycopy(t, 0, o, p, t.length);
        return o;
    }

    /** The save in use as a raw .sav (what emulators and flash carts take), or null if there's none. The core reads
     *  a short file's missing end as blank (FF). */
    static byte[] export(File dir) throws IOException {
        File f = new File(dir, CUR);
        if (!f.isFile() || f.length() == 0) return null;
        byte[] b = readAll(f, SIZE + FOOTER + 4096);
        int n = Math.min(b.length, SIZE);
        byte[] raw = Arrays.copyOf(b, SIZE);
        Arrays.fill(raw, n, SIZE, (byte) 0xff);
        return raw;
    }

    /** Puts raw in as the save in use, written first beside it and then renamed in place. The save it replaces is
     *  kept in replaced/ (nothing is ever deleted). */
    static void install(File dir, byte[] raw, long now) throws IOException {
        if (raw == null || raw.length != SIZE) throw new IOException("not a save");
        if (!dir.isDirectory() && !dir.mkdirs()) throw new IOException("no folder");
        File tmp = new File(dir, TMP), cur = new File(dir, CUR);
        write(tmp, dsv(raw));
        if (cur.exists()) keep(dir, cur, now);
        if (!tmp.renameTo(cur)) throw new IOException("rename");
    }

    /** The newest save replaced, or null. */
    static File lastReplaced(File dir) {
        File[] fs = new File(dir, REPLACED).listFiles();
        File best = null; long bn = -1;
        if (fs != null) for (File f : fs) {
            long n = stamp(f);
            if (n > bn) { bn = n; best = f; }
        }
        return best;
    }

    /** The newest save replaced back in use; the one in use is kept in its place (so this again swaps back). */
    static void putBack(File dir, long now) throws IOException {
        File last = lastReplaced(dir), cur = new File(dir, CUR);
        if (last == null) throw new IOException("nothing kept");
        if (cur.exists()) keep(dir, cur, now);
        if (!last.renameTo(cur)) throw new IOException("rename");
    }

    /** f into replaced/ as rom-<n>.dsv, n newer than any there; the file keeps its own date (when the game last saved
     *  in it). */
    static void keep(File dir, File f, long now) throws IOException {
        File r = new File(dir, REPLACED);
        if (!r.isDirectory() && !r.mkdirs()) throw new IOException("no folder");
        File last = lastReplaced(dir);
        long n = Math.max(now, last == null ? 0 : stamp(last) + 1);
        File to = new File(r, "rom-" + n + ".dsv");
        if (!f.renameTo(to)) throw new IOException("keep");
    }

    /** n of rom-<n>.dsv, or -1 for anything else. */
    static long stamp(File f) {
        String s = f.getName();
        if (!s.startsWith("rom-") || !s.endsWith(".dsv")) return -1;
        try { return Long.parseLong(s.substring(4, s.length() - 4)); } catch (NumberFormatException e) { return -1; }
    }

    // ---------------------------------------------------------------- bytes

    /** All of a stream, or null if it's longer than max. */
    static byte[] readAll(InputStream in, int max) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] buf = new byte[65536];
        for (int r; (r = in.read(buf)) > 0; ) {
            o.write(buf, 0, r);
            if (o.size() > max) return null;
        }
        return o.toByteArray();
    }

    static byte[] readAll(File f, int max) throws IOException {
        try (InputStream in = new FileInputStream(f)) {
            byte[] b = readAll(in, max);
            if (b == null) throw new IOException("too big");
            return b;
        }
    }

    static void write(File f, byte[] b) throws IOException {
        try (FileOutputStream o = new FileOutputStream(f)) {
            o.write(b);
            o.getFD().sync();
        }
    }

    static boolean starts(byte[] b, byte[] p) {
        if (b.length < p.length) return false;
        for (int i = 0; i < p.length; i++) if (b[i] != p[i]) return false;
        return true;
    }

    static int find(byte[] b, byte[] p) {
        outer:
        for (int i = 0; i + p.length <= b.length; i++) {
            for (int k = 0; k < p.length; k++) if (b[i + k] != p[k]) continue outer;
            return i;
        }
        return -1;
    }

    private static int le(byte[] o, int p, int v) {
        for (int i = 0; i < 4; i++) o[p + i] = (byte) (v >>> (8 * i));
        return p + 4;
    }
}
