package com.jack.pordual;

import java.io.File;
import java.nio.file.Files;
import java.util.Arrays;

/** BossBars (0.38, BOSS HP's bars over the game) on the PC's JVM, with made-up time: the pop-up and fill, the pale
 *  stretch after hits, HP going up, DEFEATED and not coming back, fading when gone, where the bars go across each
 *  WIDE fit; then real fights read by BossWatch from the dumps (tests/boss), a reading every 33 ms.
 *  Usage: BossBarsTest DUMPS */
public class BossBarsTest {
    static int checks, fails;

    static void check(String what, Object got, Object want) {
        checks++;
        if (String.valueOf(got).equals(String.valueOf(want))) return;
        fails++;
        System.out.println("FAIL " + what + ": got [" + got + "], want [" + want + "]");
    }
    static void near(String what, double got, double want) {
        checks++;
        if (Math.abs(got - want) < 0.01) return;
        fails++;
        System.out.println("FAIL " + what + ": got " + got + ", want " + want);
    }

    static void one(BossBars bb, int key, int hp, int max, long t) {
        bb.set(new int[] { key }, new int[] { hp }, new int[] { max }, new String[] { "DULLAHAN" }, t);
    }
    static void none(BossBars bb, long t) { bb.set(null, null, null, null, t); }
    static String keys(BossBars bb) {
        StringBuilder s = new StringBuilder();
        for (BossBars.Bar b : bb.bars) s.append(s.length() > 0 ? " " : "").append(Integer.toHexString(b.key)).append(':').append(b.label());
        return s.toString();
    }

    static BossWatch.Ram ram(final byte[] d) {
        return new BossWatch.Ram() {
            public byte[] read(int addr, int len) {
                int o = addr - 0x02000000;
                return o < 0 || o + len > d.length ? null : Arrays.copyOfRange(d, o, o + len);
            }
        };
    }

    public static void main(String[] a) throws Exception {
        // 1. pops up and fills
        BossBars bb = new BossBars();
        one(bb, 0x8A, 450, 600, 0);
        BossBars.Bar b = bb.bars.get(0);
        near("alpha at 0", b.alpha(0), 0); near("alpha at 100", b.alpha(100), 0.5); near("alpha at 200", b.alpha(200), 1);
        near("grow at 0", b.grow(0), 0); near("grow at 350", b.grow(350), 0.75); near("grow at 700", b.grow(700), 1);
        near("hp share at 700", b.hpShare(700), 0.75);
        check("label", b.label(), "450");

        // 2. a hit: the lost stretch stays pale, then drains; a second hit inside the wait keeps the first's start
        bb = new BossBars();
        one(bb, 0x8A, 600, 600, 0);
        b = bb.bars.get(0);
        one(bb, 0x8A, 450, 600, 1000);
        near("trail after a hit", b.trail, 600);
        bb.tick(1300);
        near("still pale inside the wait", b.trail, 600);
        one(bb, 0x8A, 400, 600, 1300);
        near("second hit keeps the stretch", b.trail, 600);
        bb.tick(1700);
        near("still inside the second hit's wait", b.trail, 600);
        bb.tick(1800);   // 500 ms after the second hit; 100 ms since the last tick: 600 * 0.6 * 0.1 = 36
        near("draining", b.trail, 564);
        for (long t = 1816; t < 3000; t += 16) bb.tick(t);
        near("drained to the HP", b.trail, 400);
        near("trail share = hp share", b.trailShare(3000), b.hpShare(3000));
        // HP up (a state loaded, a new phase): at once, no pale stretch
        one(bb, 0x8A, 600, 600, 3100);
        near("HP up: no stretch", b.trail, 600);
        check("same bar", bb.size() + " " + (bb.bars.get(0) == b), "1 true");

        // 3. DEFEATED: shown, fading at the end, gone, and not back while the boss is still there at 0
        one(bb, 0x8A, 0, 600, 4000);
        check("DEFEATED", b.label(), "DEFEATED");
        near("full while it says so", b.alpha(5000), 1);
        near("fading at the end", b.alpha(4000 + 2200 - 250), 0.5);
        for (long t = 4000; t <= 9000; t += 33) one(bb, 0x8A, 0, 600, t);
        check("gone after DEFEATED, not back", bb.size(), 0);
        none(bb, 9100);
        one(bb, 0x8A, 0, 600, 9200);   // the room again with the boss lying there (a state): DEFEATED once more
        check("a dead boss seen anew", keys(bb), "8a:DEFEATED");
        one(bb, 0x8A, 300, 600, 9300); // back to life (a state loaded mid-fight)
        check("back to life", keys(bb), "8a:300");
        near("no fade", bb.bars.get(0).alpha(9500), 1);

        // 4. gone: fades out in FADE_MS; back inside it, the same bar on
        bb = new BossBars();
        one(bb, 0x8A, 300, 600, 0);
        b = bb.bars.get(0);
        none(bb, 1000);
        near("fading", b.alpha(1000 + 175), 0.5);
        one(bb, 0x8A, 300, 600, 1100);
        check("back while fading: the same bar", bb.size() + " " + (bb.bars.get(0) == b), "1 true");
        near("back while fading: shown", b.alpha(1200), 1);
        none(bb, 2000);
        bb.tick(2000 + BossBars.FADE_MS + 1);
        check("faded out", bb.size(), 0);

        // 5. several: kept in their order, a new one after them; one going leaves the others
        bb = new BossBars();
        bb.set(new int[] { 0x91, 0x92 }, new int[] { 2500, 2500 }, new int[] { 2500, 2500 }, new String[] { "STELLA", "LORETTA" }, 0);
        bb.set(new int[] { 0x92 }, new int[] { 2000 }, new int[] { 2500 }, new String[] { "LORETTA" }, 100);
        bb.tick(100 + BossBars.FADE_MS + 1);
        check("one left", keys(bb), "92:2000");

        // 6. across the picture: right of the partner's portrait, at most 124 wide (DS px)
        int[] fits = { 0, 16, 26, 32, 43 };
        String[] want = { "184-252", "200-284", "210-304", "216-316", "227-338" };
        for (int i = 0; i < fits.length; i++) {
            float[] lr = BossBars.across(256 + 2 * fits[i]);
            check("across at " + fits[i] + " a side", (int) lr[0] + "-" + (int) lr[1], want[i]);
        }
        check("OSD under the bars", BossBars.osdTop(0) + " " + BossBars.osdTop(1) + " " + BossBars.osdTop(2) + " " + BossBars.osdTop(3),
              "36.0 36.0 46.0 65.0");

        // 7. real fights, a reading every 33 ms (BossWatch reads every other frame), each dump held a while
        File dir = new File(a[0]);
        String[][] fights = {
            { "werewolf_t03", "werewolf_t30", "werewolf_t60" },    // ends dying at 0 with the fight flag still on
            { "creature2_t03", "creature2_t30", "creature2_t60" }, // two alike, then the fight over
            { "trio_t03", "trio_t30", "trio_t60" },
        };
        String[][] seen = {
            { "95:4149", "95:990", "95:DEFEATED", "" },
            { "94:3685 194:3475", "94:640 194:955", "", "" },
            { "87:3800 88:3500 89:3200", "87:2766 88:2330 89:2264", "87:1638 88:926 89:392", "87:1638 88:926 89:392" },
        };
        for (int f = 0; f < fights.length; f++) {
            BossWatch w = new BossWatch(0);
            bb = new BossBars();
            long t = 0;
            for (int i = 0; i <= fights[f].length; i++) {
                byte[] d = Files.readAllBytes(new File(dir, fights[f][Math.min(i, fights[f].length - 1)] + ".bin").toPath());
                for (int k = 0; k < 120; k++, t += 33) {   // 4 s of each
                    w.frame(ram(d));
                    bb.set(w.keys, w.hp, w.max, w.names(), t);
                    bb.tick(t);
                    if (k == 30) check(fights[f][0] + " step " + i, keys(bb), seen[f][i]);
                }
            }
        }

        System.out.println("BossBars: " + (checks - fails) + " of " + checks + " checks passed");
        System.exit(fails == 0 ? 0 : 1);
    }
}
