package com.jack.pordual;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BooleanSupplier;

/** The app's RetroAchievements (0.28) on the PC: Ra.java and Native.java as they are in the APK, over native/rajni.c +
 *  ra.c + rcheevos built for the PC (with testlib.c standing in for the core), talking HTTP to mockserver.py (never
 *  RA's server). The main thread plays the UI thread. tests/ra/jvm/jvm.sh builds and runs it. 0.29: the ACHIEVEMENTS
 *  page's list (Native.raList, Ra.achievements / achievementsJson) at each step: none, all locked, a recent unlock,
 *  counting, almost there, two unlocked, none for USA, the server's unlocks after a fetch. Also 0.29: RA's pictures
 *  (made-up PNGs from the mock): fetched once at the first load, by plain names from the image host only, kept, on
 *  the cards and the page; a missing one asked for at the next load, a bad answer not kept, a retry after a minute.
 *  0.31 (5b): a save state loaded before its set has come keeps its progress until the set loads.
 *  java -Djava.library.path=LIB com.jack.pordual.RaJniTest URL WORKDIR EU_ROM USA_ROM */
public class RaJniTest {
    static native void host(String url);
    static native void clock(boolean frames);
    static native void live(boolean on);
    static native int pending();
    static native void frames(int n);
    static native void poke(int addr, byte[] b);
    static native void state(boolean load, String path);   // 0.31: a save state written or loaded (the core's hook)

    /** "485/600" -> 485; -1 for none. */
    static int num(String progress) {
        try { return Integer.parseInt(progress.substring(0, progress.indexOf('/'))); } catch (Exception e) { return -1; }
    }

    static int checks, fails;
    static final List<String[]> cards = Collections.synchronizedList(new ArrayList<String[]>());
    static final List<String> says = Collections.synchronizedList(new ArrayList<String>());
    static int refreshes;
    static final Map<String, Object> prefs = new HashMap<String, Object>();
    static Path work;
    static final String PASSWORD = "testpass-not-real";

    static void check(boolean ok, String what) {
        checks++;
        if (!ok) fails++;
        System.out.println((ok ? "PASS " : "FAIL ") + what);
    }

    static final Ra.Core CORE = new Ra.Core() {   // as MainActivity's raCore
        public boolean init() { return Native.raInit(); }
        public void login(byte[] u, byte[] s, boolean token) { Native.raLogin(u, s, token); }
        public void logout() { Native.raLogout(); }
        public void load(String rom) { Native.raLoad(rom); }
        public void unload() { Native.raUnload(); }
        public void reset() { Native.raReset(); }
        public void idle() { Native.raIdle(); }
        public String[] next(int ms) { return Native.raNext(ms); }
        public void reply(int id, int status, byte[] body) { Native.raReply(id, status, body); }
        public byte[] poll() { return Native.raPoll(); }
        public byte[] user() { return Native.raUser(); }
        public byte[] game() { return Native.raGame(); }
        public byte[] list() { return Native.raList(); }
        public String agentClause() { return Native.raUserAgent(); }
    };
    static final Ra.Store STORE = new Ra.Store() {
        public boolean flag(String k) { return Boolean.TRUE.equals(prefs.get(k)); }
        public void flag(String k, boolean v) { prefs.put(k, v); }
        public String str(String k) { Object v = prefs.get(k); return v instanceof String ? (String) v : null; }
        public void str(String k, String v) { if (v == null) prefs.remove(k); else prefs.put(k, v); }
    };
    static final Ra.Ui UI = new Ra.Ui() {
        public void card(String head, String title, String desc, String image) {
            cards.add(new String[] { head, title, desc, image });
            System.out.println("  card: " + head + " | " + title + " | " + desc + (image != null ? " | picture " + image : ""));
        }
        public void say(String m) { says.add(m); System.out.println("  say: " + m); }
        public void refresh() { refreshes++; }
    };

    static Ra ra;

    /** Pumps (and runs frames, `perStep` each 10 ms, 0 = none) until cond or the time is up. */
    static boolean until(BooleanSupplier cond, int ms, int perStep) throws Exception {
        long end = System.currentTimeMillis() + ms;
        while (System.currentTimeMillis() < end) {
            if (perStep > 0) frames(perStep);
            ra.pump();
            if (cond.getAsBoolean()) return true;
            Thread.sleep(10);
        }
        ra.pump();
        return cond.getAsBoolean();
    }

    static boolean hasCard(String head, String title) {
        synchronized (cards) {
            for (String[] c : cards) if (c[0].startsWith(head) && (title == null || c[1].equals(title))) return true;
        }
        return false;
    }

    static String[] lastCard() { synchronized (cards) { return cards.isEmpty() ? null : cards.get(cards.size() - 1); } }

    static String[] cardOf(String title) {
        synchronized (cards) { for (String[] c : cards) if (c[1].equals(title)) return c; }
        return null;
    }

    /** 0.29, RA's pictures: where the test keeps them, a kept one, the GETs for one. */
    static Path badges() { return work.resolve("badges"); }
    static boolean kept(String name) {
        try { Path p = badges().resolve(name); return Files.isRegularFile(p) && Ra.png(Files.readAllBytes(p)); }
        catch (Exception e) { return false; }
    }
    static int gets(String path) {
        try { return count("\"get\": \"" + path + "\""); } catch (Exception e) { return -1; }
    }
    static int tmpFiles() {
        java.io.File[] fs = badges().toFile().listFiles();
        int n = 0;
        if (fs != null) for (java.io.File f : fs) if (f.getName().endsWith(".tmp")) n++;
        return n;
    }

    static List<String> requests() throws Exception {
        Path p = work.resolve("requests.log");
        return Files.exists(p) ? Files.readAllLines(p, StandardCharsets.UTF_8) : new ArrayList<String>();
    }

    static int count(String... parts) throws Exception {
        int n = 0;
        for (String l : requests()) {
            boolean all = true;
            for (String s : parts) all &= l.contains(s);
            if (all) n++;
        }
        return n;
    }

    /** 0.29, the ACHIEVEMENTS page's list: an achievement by id, or null. */
    static Ra.Ach achOf(Ra.AchSet s, long id) {
        if (s != null) for (Ra.Ach a : s.list) if (a.id == id) return a;
        return null;
    }

    static String desc(Ra.Ach a) {
        return a == null ? "none" : a.id + " b" + a.bucket + " " + a.progress + " " + a.percent + "% t" + a.time + " type" + a.type;
    }

    /** The JSON the menu page gets, kept for jvm.sh's check that it parses. */
    static void saveList(String name) throws Exception {
        Files.write(work.resolve(name), ra.achievementsJson().getBytes(StandardCharsets.UTF_8));
    }

    static void sw(String name, boolean on) throws Exception {
        Path p = work.resolve(name);
        if (on) Files.write(p, new byte[0]); else Files.deleteIfExists(p);
    }

    public static void main(String[] a) throws Exception {
        String url = a[0];
        work = Paths.get(a[1]);
        String eu = a[2], usa = a[3];
        ra = new Ra(CORE, STORE, UI, "PoRDual/test (JVM)");
        ra.images(badges().toFile(), url + "/");   // 0.29: pictures from the mock, never RA's
        ra.start();
        host(url);
        clock(true);   // rc_client's retries and pings count frames (60 a second)
        live(true);

        // 1. RETROACHIEVEMENTS OFF (the default): a game starts and nothing is asked for
        check(!ra.on(), "off at first");
        ra.gameStart(eu, "EU:1", true, "");
        frames(30);
        Thread.sleep(400);
        ra.pump();
        check(requests().isEmpty() && pending() == 0, "off: nothing sent at a game's start");
        check(cards.isEmpty(), "off: no cards");
        ra.gameOver();

        // 2. ON with no login: the game says so, nothing sent
        ra.setOn(true);
        ra.gameStart(eu, "EU:1", true, "");
        ra.pump();
        check(hasCard("RETROACHIEVEMENTS", "Not logged in"), "on, no login: 'Not logged in' card");
        check(requests().isEmpty(), "on, no login: nothing sent");
        check("null".equals(ra.achievementsJson()) && Native.raList().length == 0, "no set: no list for ACHIEVEMENTS");
        check(Ra.quote("a\"b\\c\u0001 é").equals("\"a\\\"b\\\\c\\u0001\\u2028é\""), "the page's JSON strings escaped");
        ra.gameOver();

        // 3. LOG IN with the name and password (as the dialog passes them)
        char[] pw = PASSWORD.toCharArray();
        ra.login("TestUser", pw);
        check(new String(pw).equals(new String(new char[pw.length])), "the password's chars wiped after login()");
        check(says.contains("LOGGING IN..."), "menu: LOGGING IN...");
        check(until(() -> ra.user == Ra.USER_IN, 5000, 0), "logged in");
        check(says.contains("LOGGED IN AS TESTUSER"), "menu: LOGGED IN AS TESTUSER");
        check("mocktoken123".equals(prefs.get("raToken")) && "TestUser".equals(prefs.get("raUser")), "the token and name kept");
        boolean pwKept = false;
        for (Object v : prefs.values()) pwKept |= String.valueOf(v).contains(PASSWORD);
        check(!pwKept, "the password not kept");
        check(count("\"r\": \"login2\"", "\"p\": \"" + PASSWORD + "\"") == 1, "one login2 with the password");
        String[] ui = ra.userInfo();
        check(ui != null && ui[0].equals("TestUser"), "userInfo: TestUser");

        // 4. A game: the Europe ROM's set (by rcheevos' hash), a softcore session
        cards.clear();
        check(requests().stream().noneMatch(l -> l.contains("\"get\"")), "no pictures asked for before a set loads");
        ra.gameStart(eu, "EU:1", true, "");
        check(until(() -> ra.game == Ra.GAME_IN, 8000, 1), "the set loaded");
        String[] c = lastCard();
        check(c != null && c[0].equals("RETROACHIEVEMENTS · SOFTCORE") && c[1].equals("MOCK SET (not RA's)")
                && c[2].equals("0 of 3 achievements unlocked."), "card: the set, 0 of 3");
        check(c != null && c[3] == null, "the first load's card: no picture yet");
        check(count("\"r\": \"achievementsets\"", "\"m\": \"9d45cdbb61f211198acce8d2baac379b\"") == 1, "achievementsets by the Europe hash");
        check(count("\"r\": \"startsession\"", "\"h\": \"0\"") == 1, "startsession softcore (h=0)");

        // 4a. RA's pictures (0.29): fetched once the set loads, kept, the menu drawn again
        int refreshed = refreshes;
        check(until(() -> ra.imagesBusy() == 0 && kept("b_90001.png") && kept("b_90003.png") && kept("g_90000.png"), 5000, 0),
                "pictures kept: the two badges and the game's icon");
        check(until(() -> refreshes > refreshed, 3000, 0), "the menu drawn again once they came");
        check(gets("/Badge/90001.png") == 1 && gets("/Badge/90003.png") == 1 && gets("/Images/90000.png") == 1,
                "each asked for once, from the image host by its name (not the set's BadgeURL elsewhere)");
        check(count("\"get\"") == 3, "nothing else asked for (the badge named \"../x\" isn't) (" + count("\"get\"") + ")");
        check(count("\"get\"", "\"ua\": \"PoRDual/test (JVM) rcheevos/") == 3, "the pictures' User-Agent is ours");
        check(tmpFiles() == 0 && badges().toFile().list().length == 3, "only the three files in the pictures' folder");
        check(gets("/Badge/00000.png") == 0, "0.30: the server's warning entries' badge not asked for");

        // 4b. The ACHIEVEMENTS page's list (0.29): the whole set, all locked, the server's types and rarity
        Ra.AchSet as = ra.achievements();
        check(as != null && as.title.equals("MOCK SET (not RA's)") && as.unlocked == 0 && as.total == 3 && as.points == 0
                && as.pointsTotal == 15 && as.unsupported == 0 && as.list.size() == 3, "list: the set, 0 of 3, 0 of 15 points");
        boolean allLocked = as != null;
        if (as != null) for (Ra.Ach x : as.list) allLocked &= x.bucket == Ra.B_LOCKED && x.time == 0;
        check(allLocked && as.list.get(0).id == 900001 && as.list.get(2).id == 900003, "list: all three locked, in the set's order");
        Ra.Ach a1 = achOf(as, 900001), a2 = achOf(as, 900002), a3 = achOf(as, 900003);
        check(a1 != null && a1.title.equals("TEST MOVE") && a1.desc.equals("60 frames with the player moving") && a1.points == 5
                && Math.abs(a1.rarity - 12.5f) < 0.01f && a1.type == Ra.T_STANDARD, "list: TEST MOVE's text, points, rarity 12.5");
        check(a2 != null && a2.type == Ra.T_MISSABLE && a3 != null && a3.type == Ra.T_PROGRESSION, "list: missable and progression");
        check(as != null && as.icon.equals("90000") && a1.badge.equals("90001") && a2.badge.equals("../x") && a3.badge.equals("90003"),
                "list: the icon's and badges' names");
        String js = ra.achievementsJson(), bdir = "file://" + badges().toAbsolutePath();
        check(js.contains("\"icon\":\"" + bdir + "/g_90000.png\"") && js.contains("\"badge\":\"" + bdir + "/b_90001.png\"")
                && js.contains("\"badge\":\"" + bdir + "/b_90003.png\"") && js.contains("\"badge\":\"\""),
                "the page's JSON: the kept pictures as file:// URLs, none for \"../x\"");
        check(achOf(as, 101000001) == null && achOf(as, 101000002) == null && !js.contains("Warning"),
                "0.30: the server's warning entries (by ID, and by title) not on the list or the page");
        saveList("list_loaded.json");

        // 5. An unlock: in play (game state 2) with HP under 16
        poke(0x0F97A4, new byte[] { 2 });
        poke(0x11568C, new byte[] { 10, 0 });
        check(until(() -> hasCard("ACHIEVEMENT UNLOCKED", "TEST LOW HP"), 5000, 1), "unlock card: TEST LOW HP");
        c = lastCard();
        check(c != null && c[0].equals("ACHIEVEMENT UNLOCKED · 5 POINTS") && c[2].equals("HP under 16 in play"), "its head and description");
        check(c != null && c[3] == null, "no picture for a badge that isn't plain (\"../x\")");
        check(until(() -> { try { return count("\"r\": \"awardachievement\"", "\"a\": \"900002\"", "\"h\": \"0\"", "\"answer\": 200") == 1; } catch (Exception e) { return false; } }, 5000, 0),
                "award 900002 sent softcore, answered");
        poke(0x11568C, new byte[] { (byte) 0xE8, 3 });   // HP back to 1000
        as = ra.achievements();
        a2 = achOf(as, 900002);
        a3 = achOf(as, 900003);
        long now = System.currentTimeMillis() / 1000;
        check(a2 != null && a2.bucket == Ra.B_RECENT && Math.abs(a2.time - now) < 120, "list: TEST LOW HP recently unlocked, now (" + desc(a2) + ")");
        check(as != null && as.unlocked == 1 && as.points == 5 && as.list.get(0).id == 900002, "list: 1 of 3, 5 points, the unlock first");
        check(a3 != null && a3.bucket == Ra.B_LOCKED && a3.progress.matches("\\d+/600"), "list: TEST 600 FRAMES counting (" + desc(a3) + ")");
        // counted on to 80%: ALMOST THERE
        boolean almost = false;
        for (int i = 0; i < 80 && !almost; i++) {
            frames(10);
            ra.pump();
            Ra.Ach x = achOf(ra.achievements(), 900003);
            almost = x != null && x.percent >= 80;
        }
        a3 = achOf(ra.achievements(), 900003);
        check(almost && a3.bucket == Ra.B_ALMOST && a3.progress.matches("4[89]\\d/600") && a3.percent < 85,
                "list: TEST 600 FRAMES almost there (" + desc(a3) + ")");
        saveList("list_almost.json");

        // 5b. 0.31: a state that loads before its set has come (CONTINUE at the app's start: the app asks for the set,
        // then the core loads the state at once). Its progress waits and goes in when the set loads, through a fetch
        // that fails and the unload the app does to ask again; a state saved meanwhile gets the same bytes beside it.
        check(until(() -> { try { return count("\"a\": \"101000001\"", "\"answer\": 200") == 1 && count("\"a\": \"101000002\"", "\"answer\": 200") == 1; } catch (Exception e) { return false; } }, 5000, 0),
                "0.31: the warning entries' awards answered before the set is fetched again");
        int p0 = num(achOf(ra.achievements(), 900003).progress);
        Path s1 = work.resolve("s1.dss"), s2 = work.resolve("s2.dss"), s3 = work.resolve("s3.dss");
        state(false, s1.toString());
        Path s1ra = work.resolve("s1.dss.ra");
        byte[] saved = Files.exists(s1ra) ? Files.readAllBytes(s1ra) : new byte[0];
        check(saved.length > 0, "0.31: a state saved with the set loaded: its progress beside it (" + saved.length + " bytes, " + p0 + "/600)");
        ra.gameOver();
        sw("offline_sets", true);
        ra.gameStart(eu, "EU:5b", false, "");    // a new start: the set asked for again (here, dropped)
        state(true, s1.toString());               // the state loads before the set has come
        check(until(() -> ra.game == Ra.GAME_FAILED, 8000, 1), "0.31: the set's fetch dropped");
        state(false, s2.toString());              // saved with no set: the waiting progress beside it, as it was
        Path s2ra = work.resolve("s2.dss.ra");
        check(Files.exists(s2ra) && Arrays.equals(Files.readAllBytes(s2ra), saved),
                "0.31: a state saved before the set: the waiting progress beside it, byte for byte");
        state(true, work.resolve("none.dss").toString());   // a state with no progress: nothing waits
        state(false, s3.toString());
        check(!Files.exists(work.resolve("s3.dss.ra")), "0.31: after a state with no progress, a state saved has none");
        state(true, s2.toString());               // the copy waits now
        sw("offline_sets", false);
        ra.resumed();                             // the app unloads and asks again
        check(until(() -> ra.game == Ra.GAME_IN, 8000, 1), "0.31: after the menu: the set loaded");
        a3 = achOf(ra.achievements(), 900003);
        int p1 = a3 == null ? -1 : num(a3.progress);
        check(p1 >= p0 && p1 <= p0 + 6 && a3.bucket == Ra.B_ALMOST, "0.31: the state's progress put in as the set loaded (" + p0 + " saved, " + desc(a3) + ")");
        check(a3 != null && achOf(ra.achievements(), 900002).time > 0, "0.31: and the server's unlock with it");
        saveList("list_waited.json");

        // 6. Offline: TEST 600 FRAMES unlocks with the server gone; the card at once, OFFLINE, then BACK ONLINE
        sw("offline", true);
        check(until(() -> hasCard("ACHIEVEMENT UNLOCKED", "TEST 600 FRAMES"), 20000, 10), "unlock card offline: TEST 600 FRAMES");
        String[] c6 = cardOf("TEST 600 FRAMES");
        check(c6 != null && badges().resolve("b_90003.png").toAbsolutePath().toString().equals(c6[3]),
                "its card shows its badge, kept (offline: nothing fetched)");
        check(until(() -> hasCard("RETROACHIEVEMENTS", "Offline"), 30000, 10), "card: Offline");
        check(count("\"a\": \"900003\"", "\"answer\": \"dropped\"") >= 2, "the award tried and dropped (" + count("\"a\": \"900003\"", "dropped") + "x)");
        sw("offline", false);
        check(until(() -> hasCard("RETROACHIEVEMENTS", "Back online"), 30000, 10), "card: Back online");
        check(count("\"a\": \"900003\"", "\"h\": \"0\"", "\"answer\": 200") == 1, "award 900003 through once");
        String[] gi = ra.gameInfo();
        check(gi != null && gi[0].equals("MOCK SET (not RA's)") && gi[1].equals("2") && gi[2].equals("3"), "gameInfo: 2 of 3");
        as = ra.achievements();
        check(as != null && as.unlocked == 2 && as.points == 10 && achOf(as, 900003).bucket == Ra.B_RECENT
                && achOf(as, 900003).progress.isEmpty() && achOf(as, 900001).bucket == Ra.B_LOCKED,
                "list: 2 of 3, TEST 600 FRAMES recently unlocked (" + desc(achOf(as, 900003)) + ")");
        // 0.30: by now the warning entries have unlocked themselves (300 and 360 frames) and their unlocks went to
        // the server as rc_client sends them, but no card, and the counts above are the set's own
        check(count("\"r\": \"awardachievement\"", "\"a\": \"101000001\"", "\"answer\": 200") == 1
                && count("\"r\": \"awardachievement\"", "\"a\": \"101000002\"", "\"answer\": 200") == 1,
                "0.30: the warning entries unlocked, their awards sent as rc_client does");
        boolean warnCard = false;
        synchronized (cards) { for (String[] x : cards) warnCard |= String.valueOf(x[1]).startsWith("Warning") || String.valueOf(x[2]).contains("emulator"); }
        check(!warnCard && as.total == 3 && as.list.size() == 3 && as.pointsTotal == 15,
                "0.30: no card for them, still 3 achievements, 15 points");

        // 7. START GAME again on the same ROM: progress reset, the set not fetched again
        ra.gameOver();
        int sets = count("\"r\": \"achievementsets\"");
        ra.gameStart(eu, "EU:5b", true, "");      // the ROM in play since 5b
        ra.pump();
        check(ra.game == Ra.GAME_IN && count("\"r\": \"achievementsets\"") == sets, "same ROM: no new fetch");

        // 8. The USA ROM: no set; the app's hint
        ra.gameOver();
        cards.clear();
        ra.gameStart(usa, "USA:1", false, "HINT FOR USA");
        check(until(() -> ra.game == Ra.GAME_NO_SET, 8000, 1), "USA: no set");
        c = lastCard();
        check(c != null && c[1].equals("No achievements for this ROM") && c[2].equals("HINT FOR USA"), "card: no set, the hint");
        check(count("\"m\": \"75f46c826a984097da34a46cbb09942d\"") == 1, "achievementsets by the USA hash");
        check("null".equals(ra.achievementsJson()) && Native.raList().length == 0, "USA: no list (Europe's put away)");
        ra.resumed();
        ra.pump();
        Thread.sleep(300);
        check(count("\"m\": \"75f46c826a984097da34a46cbb09942d\"") == 1, "USA: not asked again after the menu");

        // 9. Europe again with the set's fetch failing (offline): a card, then asked again after the menu. 0.29: one
        // badge gone from the folder and the image host answering a page that isn't a PNG
        ra.gameOver();
        cards.clear();
        Files.delete(badges().resolve("b_90001.png"));
        sw("imagesbad", true);
        sw("offline_sets", true);
        ra.gameStart(eu, "EU:2", false, "");
        check(until(() -> ra.game == Ra.GAME_FAILED, 8000, 1), "fetch dropped: failed");
        check(hasCard("RETROACHIEVEMENTS", "Could not load the achievements"), "card: could not load");
        sw("offline_sets", false);
        ra.resumed();
        check(until(() -> ra.game == Ra.GAME_IN, 8000, 1), "after the menu: loaded");
        check(lastCard() != null && lastCard()[2].equals("2 of 3 achievements unlocked."), "card: 2 of 3 (the server's unlocks)");
        as = ra.achievements();
        Ra.Ach r2 = achOf(as, 900002), r3 = achOf(as, 900003);
        check(r2 != null && r2.bucket == Ra.B_UNLOCKED && r2.time == 1767268800L && r3 != null && r3.bucket == Ra.B_UNLOCKED
                && r3.time == 1767268800L, "list after a refetch: the server's two unlocks at its time (" + desc(r2) + ")");
        check(as.list.get(0).id == 900001 && as.list.get(0).bucket == Ra.B_LOCKED, "list: the locked one first, then the unlocked");
        // 0.29: the set's card now has the game's icon; only the missing badge asked for again, and not a PNG: not kept
        String[] c9 = lastCard();
        check(c9 != null && badges().resolve("g_90000.png").toAbsolutePath().toString().equals(c9[3]),
                "the set's card shows the game's icon, kept the first time");
        check(until(() -> ra.imagesBusy() == 0 && gets("/Badge/90001.png") == 2, 5000, 0) && !kept("b_90001.png") && tmpFiles() == 0,
                "the missing badge asked for at the load; an answer that isn't a PNG not kept");
        check(gets("/Badge/90003.png") == 1 && gets("/Images/90000.png") == 1, "the kept ones not asked for again");
        saveList("list_refetch.json");
        sw("imagesbad", false);
        ra.achievementsJson();   // the page opened within a minute of the failure: not asked again
        Thread.sleep(300);
        check(gets("/Badge/90001.png") == 2, "not asked again within a minute of failing");
        Ra.imageRetryMs = 0;     // ... and after it
        ra.achievementsJson();
        check(until(() -> ra.imagesBusy() == 0 && kept("b_90001.png"), 5000, 0) && gets("/Badge/90001.png") == 3,
                "asked again when the page opens later: kept");
        check(ra.achievementsJson().contains("\"badge\":\"" + bdir + "/b_90001.png\""), "and on the page");
        Ra.imageRetryMs = 60000;

        // 10. The app started again: the token logs in (no password sent)
        ra.gameOver();
        int pwLogins = count(PASSWORD);
        ra = new Ra(CORE, STORE, UI, "PoRDual/test (JVM)");
        ra.start();
        check(until(() -> ra.user == Ra.USER_IN, 5000, 0), "token login at start");
        check(count("\"r\": \"login2\"", "\"t\": \"mocktoken123\"") == 1 && count(PASSWORD) == pwLogins, "login2 by token, no password");

        // 11. The token refused (expired): forgotten, the player asked to log in again
        sw("badtoken", true);
        says.clear();
        ra = new Ra(CORE, STORE, UI, "PoRDual/test (JVM)");
        ra.start();
        check(until(() -> ra.user != Ra.USER_LOGGING_IN, 5000, 0) && ra.user == Ra.USER_NONE, "expired token: logged out");
        check(prefs.get("raToken") == null, "expired token: forgotten");
        check(!says.isEmpty() && says.get(says.size() - 1).contains("LOG IN AGAIN"), "menu: LOG IN AGAIN");
        sw("badtoken", false);

        // 12. LOG OUT
        ra.login("TestUser", PASSWORD.toCharArray());
        check(until(() -> ra.user == Ra.USER_IN, 5000, 0), "logged in again");
        ra.logout();
        check(ra.user == Ra.USER_NONE && prefs.get("raToken") == null && prefs.get("raUser") == null, "LOG OUT: nothing kept");
        check(says.get(says.size() - 1).equals("LOGGED OUT"), "menu: LOGGED OUT");

        // 13. Ra.send itself: statuses, no answer, nowhere to connect
        int[] st = new int[1];
        byte[] b = Ra.send(url.replace("/dorequest.php", "") + "/nothing", "r=x", null, "PoRDual/test", st);
        check(st[0] == 404 && b != null && new String(b, StandardCharsets.UTF_8).contains("no such page"), "send: 404 and its body");
        sw("status503", true);
        b = Ra.send(url + "/dorequest.php", "r=ping", null, "PoRDual/test", st);
        check(st[0] == 503, "send: 503");
        sw("status503", false);
        sw("offline", true);
        b = Ra.send(url + "/dorequest.php", "r=ping", null, "PoRDual/test", st);
        check(st[0] == -2 && b == null, "send: dropped = -2");
        sw("offline", false);
        b = Ra.send("http://127.0.0.1:1/dorequest.php", "r=ping", null, "PoRDual/test", st);
        check(st[0] == -2 && b == null, "send: refused = -2");

        // 14. Over everything sent
        List<String> all = requests();
        int h1 = 0, badUa = 0, pwElsewhere = 0, ctype = 0, getsElsewhere = 0, tokenInGets = 0;
        for (String l : all) {
            if (l.contains("\"h\": \"1\"")) h1++;
            if (l.contains("\"r\": \"") && !l.contains("\"ua\": \"PoRDual/test (JVM) rcheevos/") && !l.contains("\"ua\": \"PoRDual/test\"")) badUa++;
            if (l.contains(PASSWORD) && !l.contains("\"r\": \"login2\"")) pwElsewhere++;
            if (l.contains("\"r\": \"") && !l.contains("\"ctype\": \"application/x-www-form-urlencoded")) ctype++;
            if (l.contains("\"get\"") && !l.matches(".*\"get\": \"/(Badge|Images)/[0-9]+\\.png\".*")) getsElsewhere++;
            if (l.contains("\"get\"") && l.contains("mocktoken123")) tokenInGets++;
        }
        check(getsElsewhere == 0 && tokenInGets == 0, "pictures: only /Badge/ and /Images/ by plain names, no token");
        check(h1 == 0, "no request asks for hardcore (h=1) (" + all.size() + " requests)");
        check(badUa == 0, "every request's User-Agent is ours with rcheevos' clause");
        check(pwElsewhere == 0, "the password only in login2");
        check(ctype == 0, "every request form-encoded");

        System.out.println(fails == 0 ? "ALL PASS (" + checks + " checks)" : fails + " of " + checks + " FAILED");
        System.exit(fails == 0 ? 0 : 1);
    }
}
