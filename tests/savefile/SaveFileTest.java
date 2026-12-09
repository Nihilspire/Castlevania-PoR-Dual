package com.jack.pordual;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** 0.37: SaveFile (the launcher's SAVE FILE page) on the PC's JVM.
 *
 *  java SaveFileTest CORE_DSV...        the checks; each CORE_DSV is a rom.dsv the core wrote itself
 *  java SaveFileTest convert IN DIR     read IN as the app does and install it in DIR (prints what it found)
 *  java SaveFileTest export DIR OUT     the save in DIR as a raw .sav, as EXPORT SAVE FILE writes it */
public class SaveFileTest {
    static int pass, fail;

    static void check(boolean ok, String what) {
        if (ok) pass++; else { fail++; System.out.println("FAIL " + what); }
    }

    static byte[] cat(byte[]... parts) {
        int n = 0; for (byte[] p : parts) n += p.length;
        byte[] o = new byte[n]; int at = 0;
        for (byte[] p : parts) { System.arraycopy(p, 0, o, at, p.length); at += p.length; }
        return o;
    }

    static byte[] fill(int n, int v) { byte[] b = new byte[n]; Arrays.fill(b, (byte) v); return b; }

    static byte[] bytes(File f) throws IOException { return Files.readAllBytes(f.toPath()); }

    /** The save's raw bytes in a file of the store (the 64 KiB before the footer). */
    static String key(File f) throws IOException { return Arrays.toString(Arrays.copyOf(bytes(f), 16)) + Arrays.hashCode(Arrays.copyOf(bytes(f), SaveFile.SIZE)); }
    static String key(byte[] raw) { return Arrays.toString(Arrays.copyOf(raw, 16)) + Arrays.hashCode(raw); }

    /** Every save in the store: the one in use and all those kept. */
    static Set<String> all(File dir) throws IOException {
        Set<String> s = new HashSet<String>();
        File cur = new File(dir, SaveFile.CUR);
        if (cur.exists()) s.add(key(cur));
        File[] fs = new File(dir, SaveFile.REPLACED).listFiles();
        if (fs != null) for (File f : fs) s.add(key(f));
        return s;
    }

    static int kept(File dir) { File[] fs = new File(dir, SaveFile.REPLACED).listFiles(); return fs == null ? 0 : fs.length; }

    static void expectOk(byte[] f, byte[] raw, String kind, String what) {
        SaveFile.Read r = SaveFile.read(f);
        check(r.error == null, what + ": refused (" + r.error + ")");
        if (r.error != null) return;
        check(Arrays.equals(r.raw, raw), what + ": the save read differs");
        check(kind.equals(r.kind), what + ": kind " + r.kind + ", not " + kind);
    }

    static void expectNo(byte[] f, String word, String what) {
        SaveFile.Read r = SaveFile.read(f);
        check(r.error != null && r.raw == null, what + ": taken");
        if (r.error != null) check(r.error.contains(word), what + ": said '" + r.error + "', expected " + word);
    }

    static File tmpDir() throws IOException { return Files.createTempDirectory("savefile").toFile(); }

    public static void main(String[] a) throws Exception {
        if (a.length == 3 && a[0].equals("convert")) {
            SaveFile.Read r = SaveFile.read(Files.readAllBytes(new File(a[1]).toPath()));
            if (r.error != null) { System.out.println("REFUSED " + r.error); System.exit(1); }
            SaveFile.install(new File(a[2]), r.raw, System.currentTimeMillis());
            System.out.println("IMPORTED " + r.kind);
            return;
        }
        if (a.length == 3 && a[0].equals("export")) {
            byte[] raw = SaveFile.export(new File(a[1]));
            if (raw == null) { System.out.println("NO SAVE"); System.exit(1); }
            Files.write(new File(a[2]).toPath(), raw);
            System.out.println("EXPORTED " + raw.length);
            return;
        }
        if (a.length == 2 && a[0].equals("slots")) { System.out.println(SaveFile.slotWords(new File(a[1]))); return; }
        if (a.length == 0) { System.out.println("usage: SaveFileTest CORE_DSV... | convert IN DIR | export DIR OUT | slots FILE"); System.exit(2); }

        // 1. the core's own files: what it wrote must be exactly what dsv() writes, and read() must take them
        List<byte[]> raws = new ArrayList<byte[]>();
        for (String p : a) {
            byte[] core = bytes(new File(p));
            check(core.length == SaveFile.SIZE + SaveFile.FOOTER, p + ": not 64 KiB + footer (" + core.length + ")");
            byte[] raw = Arrays.copyOf(core, SaveFile.SIZE);
            check(Arrays.equals(SaveFile.dsv(raw), core), p + ": dsv() is not byte for byte the core's own file");
            if (SaveFile.games(raw).length > 0) {
                expectOk(core, raw, "DESMUME .DSV", p + " as .dsv");
                expectOk(raw, raw, "RAW .SAV", p + " as raw");
            } else {   // the game's own save before any game was saved in it (a new game's): refused, nothing in it
                expectNo(core, "NO GAMES", p + " (no games) as .dsv");
                expectNo(raw, "NO GAMES", p + " (no games) as raw");
            }
            raws.add(raw);
        }
        byte[] A = raws.get(0), B = raws.size() > 1 ? raws.get(1) : A.clone();
        if (raws.size() < 2) B[100] ^= 1;
        byte[] C = A.clone(); C[SaveFile.SIZE - 1] ^= 0x55; C[8] ^= 1;

        // 2. the formats taken
        byte[] ards = cat("ARDS000000000001".getBytes("US-ASCII"), new byte[SaveFile.ARDS_HEADER - 16], A);
        expectOk(ards, A, "ACTION REPLAY .DUC", "Action Replay .duc");
        expectOk(cat(A, fill(SaveFile.SIZE, 0xff)), A, "RAW .SAV", "raw padded to 128 KiB with FF");
        expectOk(cat(A, fill(7 * SaveFile.SIZE, 0)), A, "RAW .SAV", "raw padded to 512 KiB with 00");
        expectOk(cat(A, A, A, A), A, "RAW .SAV", "raw repeated to 256 KiB");
        expectOk(cat(A, fill(SaveFile.FOOTER, 0xff)), A, "RAW .SAV", "raw with 122 FF after it (no footer)");
        byte[] shortA = Arrays.copyOf(A, 40000);
        byte[] shortExpect = A.clone(); Arrays.fill(shortExpect, 40000, SaveFile.SIZE, (byte) 0xff);
        byte[] shortDsv = cat(shortA, Arrays.copyOfRange(SaveFile.dsv(A), SaveFile.SIZE, SaveFile.SIZE + SaveFile.FOOTER));
        expectOk(shortDsv, shortExpect, "DESMUME .DSV", ".dsv whose save stops at 40000 (the rest blank)");
        expectOk(cat(ards, Arrays.copyOfRange(SaveFile.dsv(A), SaveFile.SIZE, SaveFile.SIZE + SaveFile.FOOTER)), A, "DESMUME .DSV", ".duc with a footer");

        // 3. the files refused
        expectNo(new byte[0], "EMPTY", "an empty file");
        expectNo(new byte[1000], "SMALL", "1000 bytes");
        expectNo(Arrays.copyOf(A, SaveFile.SIZE - 1), "SMALL", "one byte short of 64 KiB");
        expectNo(fill(SaveFile.SIZE, 0xff), "BLANK", "64 KiB of FF");
        expectNo(fill(SaveFile.SIZE, 0), "BLANK", "64 KiB of 00");
        byte[] rnd = new byte[SaveFile.SIZE]; new Random(37).nextBytes(rnd); rnd[0] = 0x12;
        expectNo(rnd, "NOT A PORTRAIT OF RUIN", "64 KiB of noise");
        byte[] other = A.clone(); other[1] = 0;
        expectNo(other, "NOT A PORTRAIT OF RUIN", "a save without Portrait of Ruin's first bytes");
        expectNo(cat(A, rnd), "BIGGER", "a save with something else after it");
        byte[] mixed = cat(A, fill(SaveFile.SIZE, 0xff)); mixed[SaveFile.SIZE + 5] = 0;
        expectNo(mixed, "BIGGER", "a tail of FF with one 00 in it");
        expectNo(cat("NocashGbaBackupMediaSavDataFile".getBytes("US-ASCII"), new byte[33], A), "NO$GBA", "a NO$GBA save");
        expectNo(cat(fill(SaveFile.SIZE, 0xff), Arrays.copyOfRange(SaveFile.dsv(A), SaveFile.SIZE, SaveFile.SIZE + SaveFile.FOOTER)), "BLANK", "a blank .dsv");
        byte[] none = A.clone(); Arrays.fill(none, SaveFile.SLOT_FLAGS, SaveFile.SLOT_FLAGS + SaveFile.SLOTS, (byte) 0);
        expectNo(none, "NO GAMES", "a save with every slot NEW GAME");

        // 3b. which slots hold a game (SELECT DATA's flags), as the menu says it
        byte[] one = none.clone(); one[SaveFile.SLOT_FLAGS + 2] = 1;
        expectOk(one, one, "RAW .SAV", "a save with a game in slot 3 only");
        check(SaveFile.slotWords(SaveFile.games(one)).equals("A GAME IN SLOT 3"), "one slot: " + SaveFile.slotWords(SaveFile.games(one)));
        byte[] two = none.clone(); two[SaveFile.SLOT_FLAGS + 1] = 1; two[SaveFile.SLOT_FLAGS + 4] = 1;   // as save18639
        check(SaveFile.slotWords(SaveFile.games(two)).equals("GAMES IN SLOTS 2 AND 5"), "two slots: " + SaveFile.slotWords(SaveFile.games(two)));
        byte[] five = A.clone(); five[SaveFile.SLOT_FLAGS + 5] = 0;   // as save21719
        check(SaveFile.slotWords(SaveFile.games(five)).equals("GAMES IN SLOTS 1, 2, 3, 4 AND 5"), "five slots: " + SaveFile.slotWords(SaveFile.games(five)));
        check(SaveFile.slotWords(SaveFile.games(A)).equals(SaveFile.games(A).length == 6 ? "GAMES IN ALL SIX SLOTS" : SaveFile.slotWords(SaveFile.games(A))), "all six");
        check(SaveFile.slotWords(new int[0]).equals("NO GAMES"), "none");
        File sw = tmpDir();
        check(SaveFile.slotWords(new File(sw, "missing.dsv")).equals(""), "a missing file's slots");
        Files.write(new File(sw, "two.dsv").toPath(), SaveFile.dsv(two));
        check(SaveFile.slotWords(new File(sw, "two.dsv")).equals("GAMES IN SLOTS 2 AND 5"), "a kept file's slots");
        byte[] big = new byte[SaveFile.MAX_FILE + 1];
        check(SaveFile.readAll(new ByteArrayInputStream(big), SaveFile.MAX_FILE) == null, "a stream over the cap is read whole");
        check(Arrays.equals(SaveFile.readAll(new ByteArrayInputStream(A), SaveFile.MAX_FILE), A), "readAll lost bytes");

        // 4. the store: import, put back, export; nothing is ever lost
        File d = tmpDir();
        check(SaveFile.export(d) == null, "export with no save gave one");
        check(SaveFile.lastReplaced(d) == null, "a kept save with none kept");
        SaveFile.install(d, A, 1000);
        File cur = new File(d, SaveFile.CUR);
        check(Arrays.equals(bytes(cur), SaveFile.dsv(A)), "install: the file in use isn't the core's format of A");
        check(kept(d) == 0, "install over nothing kept something");
        check(Arrays.equals(SaveFile.export(d), A), "export isn't A");
        check(!new File(d, SaveFile.TMP).exists(), "the temporary file was left");
        long old = 1700000000000L;
        check(cur.setLastModified(old), "setLastModified");
        SaveFile.install(d, B, 2000);
        check(Arrays.equals(bytes(cur), SaveFile.dsv(B)), "install B: not in use");
        check(kept(d) == 1, "install B: A not kept (" + kept(d) + ")");
        File last = SaveFile.lastReplaced(d);
        check(last != null && Arrays.equals(bytes(last), SaveFile.dsv(A)), "install B: the kept file isn't A");
        check(last != null && Math.abs(last.lastModified() - old) < 2000, "the kept save lost its own date");
        Set<String> want = new HashSet<String>(Arrays.asList(key(A), key(B)));
        check(all(d).equals(want), "after install B: saves lost or made up");
        SaveFile.putBack(d, 3000);
        check(Arrays.equals(SaveFile.export(d), A), "put back: A not back");
        check(Arrays.equals(bytes(SaveFile.lastReplaced(d)), SaveFile.dsv(B)), "put back: B not the newest kept");
        check(kept(d) == 1 && all(d).equals(want), "put back: saves lost or made up");
        SaveFile.putBack(d, 3000);   // the same moment again: still swaps, names stay apart
        check(Arrays.equals(SaveFile.export(d), B), "put back twice: B not back");
        SaveFile.install(d, C, 3000);
        want.add(key(C));
        check(Arrays.equals(SaveFile.export(d), C), "install C: not in use");
        check(kept(d) == 2 && all(d).equals(want), "install C: saves lost or made up (" + kept(d) + ")");
        check(Arrays.equals(bytes(SaveFile.lastReplaced(d)), SaveFile.dsv(B)), "install C: B not the newest kept");
        SaveFile.putBack(d, 4000);
        check(Arrays.equals(SaveFile.export(d), B) && all(d).equals(want), "put back after C");
        // the game writes into the file in use (the core rewrites sectors, keeps the footer): export follows it
        byte[] played = bytes(cur); played[0x2000] ^= 0x7f; Files.write(cur.toPath(), played);
        check(Arrays.equals(SaveFile.export(d), Arrays.copyOf(played, SaveFile.SIZE)), "export doesn't follow the game's writes");
        // a file in use without a footer yet, or short: as the core reads it
        Files.write(cur.toPath(), A);
        check(Arrays.equals(SaveFile.export(d), A), "export of a raw 64 KiB file in use");
        Files.write(cur.toPath(), Arrays.copyOf(A, 40000));
        check(Arrays.equals(SaveFile.export(d), shortExpect), "export of a short file in use isn't padded with FF");
        // a temporary file left by a write that died doesn't get in the way
        Files.write(new File(d, SaveFile.TMP).toPath(), new byte[] { 1, 2, 3 });
        SaveFile.install(d, A, 5000);
        check(Arrays.equals(SaveFile.export(d), A) && !new File(d, SaveFile.TMP).exists(), "install over a dead temporary file");
        // a wrong length is refused before anything moves
        Set<String> before = all(d);
        boolean threw = false;
        try { SaveFile.install(d, new byte[10], 6000); } catch (IOException e) { threw = true; }
        check(threw && all(d).equals(before) && Arrays.equals(SaveFile.export(d), A), "a wrong length changed the store");
        // a put back with nothing kept
        File e = tmpDir(); threw = false;
        try { SaveFile.putBack(e, 1); } catch (IOException x) { threw = true; }
        check(threw && !new File(e, SaveFile.CUR).exists(), "put back with nothing kept");
        // round trip: what EXPORT writes, IMPORT takes back as the same save
        expectOk(SaveFile.export(d), A, "RAW .SAV", "an exported save imported again");
        // only rom-<n>.dsv files count as kept
        Files.write(new File(new File(d, SaveFile.REPLACED), "notes.txt").toPath(), new byte[] { 1 });
        check(SaveFile.stamp(new File("rom-12.dsv")) == 12 && SaveFile.stamp(new File("notes.txt")) == -1 && SaveFile.stamp(new File("rom-x.dsv")) == -1, "stamp");
        check(SaveFile.lastReplaced(d) != null && SaveFile.stamp(SaveFile.lastReplaced(d)) >= 0, "a stray file taken as kept");

        System.out.println((fail == 0 ? "PASS " : "FAIL ") + pass + " of " + (pass + fail) + " checks");
        System.exit(fail == 0 ? 0 : 1);
    }
}
