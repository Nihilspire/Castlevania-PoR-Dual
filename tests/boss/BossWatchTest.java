package com.jack.pordual;

import java.io.File;
import java.nio.file.Files;
import java.util.Arrays;

/** BossWatch (0.38, BOSS HP) on the PC's JVM over 4 MiB main RAM dumps of every boss fight, made in the desktop driver
 *  (tests/boss/mkdumps.py: the 1000% file, the boss's beaten bit cleared, warped in, GOD and PHASE, Y tapped at the
 *  boss; dumps 3, 30 and 60 polls in). Each dump read alone must give the bars below, written from what the driver
 *  showed of each slot (tests/boss/README.md); then sequences (full HP kept, order kept, the slot rules on made-up
 *  memory), Europe's dumps with its shift, and every dump of the endings (no bars).
 *  Usage: BossWatchTest DUMPS [ENDING_DUMPS...] */
public class BossWatchTest {
    static int checks, fails;

    static void check(String what, Object got, Object want) {
        checks++;
        if (String.valueOf(got).equals(String.valueOf(want))) return;
        fails++;
        System.out.println("FAIL " + what + ": got [" + got + "], want [" + want + "]");
    }

    static BossWatch.Ram ram(final byte[] d) {
        return new BossWatch.Ram() {
            public byte[] read(int addr, int len) {
                int o = addr - 0x02000000;
                return o < 0 || o + len > d.length ? null : Arrays.copyOfRange(d, o, o + len);
            }
        };
    }

    /** The bars as "key:hp/max", space apart (keys in hex: 194 is the second 0x94). */
    static String bars(BossWatch w) {
        StringBuilder b = new StringBuilder();
        for (int j = 0; j < w.keys.length; j++)
            b.append(j > 0 ? " " : "").append(Integer.toHexString(w.keys[j])).append(':').append(w.hp[j]).append('/').append(w.max[j]);
        return b.toString();
    }

    static String one(byte[] d, int shift) { BossWatch w = new BossWatch(shift); w.frame(ram(d)); return bars(w); }

    // each dump alone: the bars it must give ("" none: no fight flag, or no boss left in the room)
    static final String[][] WANT = {
        {"abaddon_t03", "85:4298/5000"},   // the locusts (type 1, 1 HP each) left out
        {"abaddon_t30", ""}, {"abaddon_t60", ""},
        {"aguni_t03", "84:3793/4000"}, {"aguni_t30", "84:1516/4000"}, {"aguni_t60", ""},
        {"astarte_t03", "8d:915/1500"}, {"astarte_t30", ""}, {"astarte_t60", ""},
        {"balore_t03", "81:3000/3000"}, {"balore_t30", "81:3000/3000"}, {"balore_t60", "81:3000/3000"},   // his parts: arm9 code
        {"behemoth1_t03", "8b:236/800"}, {"behemoth1_t30", ""}, {"behemoth1_t60", ""},
        {"brauner_t03", "93:5646/6000"}, {"brauner_t30", "93:3522/6000"}, {"brauner_t60", "93:1870/6000"},
        {"creature2_t03", "94:3685/4000 194:3475/4000"}, {"creature2_t30", "94:640/4000 194:955/4000"}, {"creature2_t60", ""},
        // the room just entered (flags 0x83, the fight bit among them): the bar is up before the fight starts
        {"creature_t03", "94:4000/4000"}, {"creature_t30", "94:1375/4000"}, {"creature_t60", ""},
        {"dagon_t03", "8f:1800/1800"}, {"dagon_t30", "8f:1800/1800"}, {"dagon_t60", "8f:1800/1800"},
        {"death_t03", "90:3333/3333"}, {"death_t30", "90:3333/3333"}, {"death_t60", "90:3333/3333"},   // the Tower: 3333
        {"doppel_t03", "86:3514/4000"}, {"doppel_t30", "86:598/4000"}, {"doppel_t60", ""},
        {"dracula_t60", "90:4444/4444 99:6666/6666"},   // Death beside him is type 1, alone: counted; full 4444 here
        {"dullahan_t03", "8a:600/600"}, {"dullahan_t30", ""}, {"dullahan_t60", ""},   // not his armour's pieces
        {"gergoth_t03", "82:3182/3800"}, {"gergoth_t30", ""}, {"gergoth_t60", ""},
        {"keremet_t03", "8c:666/666"}, {"keremet_t30", "8c:666/666"}, {"keremet_t60", "8c:666/666"},
        {"legion_t03", "8e:2000/2000"}, {"legion_t30", ""}, {"legion_t60", ""},   // the core, not the shell's 500s
        {"medusa_t03", ""}, {"medusa_t30", ""}, {"medusa_t60", ""},
        {"mummy_t03", "97:4500/4500"}, {"mummy_t30", "97:1575/4500"}, {"mummy_t60", ""},
        {"sisters_t60", "91:1960/2500 92:1564/2500"},   // the Master's Keep: Stella's full 2500
        {"stella_t03", "91:1335/1875"}, {"stella_t30", ""}, {"stella_t60", ""},
        {"trio_t03", "87:3800/3800 88:3500/3500 89:3200/3200"},
        {"trio_t30", "87:2766/3800 88:2330/3500 89:2264/3200"},
        {"trio_t60", "87:1638/3800 88:926/3500 89:392/3200"},
        {"werewolf_t03", "95:4149/4500"}, {"werewolf_t30", "95:990/4500"}, {"werewolf_t60", "95:0/4500"},   // dying: 0
        {"whip_t03", ""}, {"whip_t30", ""}, {"whip_t60", ""},
        {"zephyr_t03", "83:2901/3210"}, {"zephyr_t30", "83:17/3210"}, {"zephyr_t60", ""},
    };
    static final String[][] WANT_EU = {   // the Europe ROM's 1000% file (shift 0x3520)
        {"eu_dullahan_t02", "8a:600/600"}, {"eu_keremet_t02", "8c:666/666"}, {"eu_death_t02", "90:3333/3333"},
    };

    static byte[] load(File dir, String name) throws Exception {
        File f = new File(dir, name + ".bin");
        if (!f.isFile()) throw new IllegalStateException("missing dump " + f);
        return Files.readAllBytes(f.toPath());
    }

    static void poke16(byte[] d, int addr, int v) { d[addr - 0x02000000] = (byte) v; d[addr - 0x02000000 + 1] = (byte) (v >> 8); }
    static void poke32(byte[] d, int addr, int v) { for (int i = 0; i < 4; i++) d[addr - 0x02000000 + i] = (byte) (v >> (8 * i)); }
    static int peek32(byte[] d, int addr) { return BossWatch.u32(d, addr - 0x02000000); }
    static int slot(int s) { return BossWatch.ENTS + s * BossWatch.SIZE; }

    public static void main(String[] a) throws Exception {
        // --json DUMP...: each dump's reading as the panel gets it (Native.boss), "name json" a line, for
        // tests/boss/bosspage.py (a fresh reader each, USA addresses; eu_* dumps with Europe's)
        if (a.length > 0 && a[0].equals("--json")) {
            for (int i = 1; i < a.length; i++) {
                File f = new File(a[i]);
                BossWatch w = new BossWatch(f.getName().startsWith("eu_") ? BossWatch.EU_SHIFT : 0);
                w.frame(ram(Files.readAllBytes(f.toPath())));
                System.out.println(f.getName().replace(".bin", "") + " " + w.json());
            }
            return;
        }
        File dir = new File(a[0]);
        // 1. every dump alone
        for (String[] w : WANT) check(w[0], one(load(dir, w[0]), 0), w[1]);
        for (String[] w : WANT_EU) check(w[0] + " (Europe)", one(load(dir, w[0]), BossWatch.EU_SHIFT), w[1]);
        check("eu_keremet read as USA", one(load(dir, "eu_keremet_t02"), 0), "");

        // 2. a fight in order: full HP kept as HP falls; changed only on a change; cleared when the fight flag goes
        BossWatch w = new BossWatch(0);
        check("doppel t03 changed", w.frame(ram(load(dir, "doppel_t03"))), true);
        check("doppel t03 again unchanged", w.frame(ram(load(dir, "doppel_t03"))), false);
        check("doppel t30 changed", w.frame(ram(load(dir, "doppel_t30"))), true);
        check("doppel t30 bars", bars(w), "86:598/4000");
        check("doppel t60 (fight over) changed", w.frame(ram(load(dir, "doppel_t60"))), true);
        check("doppel t60 bars", bars(w), "");
        check("doppel t60 again unchanged", w.frame(ram(load(dir, "doppel_t60"))), false);
        // 0.56: its full HP is 2000 and twice the player's max HP (the driver: 680 gives 3360, 900 gives 3800, 100 gives 2200)
        for (int[] p : new int[][] { { 680, 3360 }, { 665, 3330 }, { 900, 3800 }, { 100, 3514 } }) {
            byte[] d = load(dir, "doppel_t03").clone();   // at 3514 HP, so never less full than that
            d[0x11216E] = (byte) p[0]; d[0x11216F] = (byte) (p[0] >> 8);
            check("doppel against " + p[0], one(d, 0), "86:3514/" + Math.max(p[1], 3514));
            d = load(dir, "doppel_t30").clone();
            d[0x11216E] = (byte) p[0]; d[0x11216F] = (byte) (p[0] >> 8);
            check("doppel late against " + p[0], one(d, 0), "86:598/" + (2000 + 2 * p[0]));
        }

        // 3. two alike: their keys and names kept through the fight; the JSON
        w = new BossWatch(0);
        w.frame(ram(load(dir, "creature2_t03")));
        check("creature2 names", String.join(",", w.names()), "THE CREATURE 1,THE CREATURE 2");
        check("creature2 json", w.json(), "[{\"id\":148,\"n\":0,\"hp\":3685,\"max\":4000},{\"id\":148,\"n\":1,\"hp\":3475,\"max\":4000}]");
        w.frame(ram(load(dir, "creature2_t30")));
        check("creature2 t30 after t03", bars(w), "94:640/4000 194:955/4000");
        w.frame(ram(load(dir, "trio_t03")));
        check("trio names", String.join(",", w.names()), "FAKE TREVOR,FAKE GRANT,FAKE SYPHA");

        // 4. full HP: the highest seen when a boss starts above its ROM HP (the Boss Rush, untested), kept as it falls,
        // forgotten once the fight is over
        byte[] b = load(dir, "balore_t03");
        int bal = slot(0x32);
        w = new BossWatch(0);
        poke16(b, bal + 0x128, 3500); w.frame(ram(b));
        check("above the ROM's HP", bars(w), "81:3500/3500");
        poke16(b, bal + 0x128, 1000); w.frame(ram(b));
        check("highest seen kept", bars(w), "81:1000/3500");
        int fl = peek32(b, BossWatch.FLAGS);
        poke32(b, BossWatch.FLAGS, fl & ~BossWatch.FIGHT); w.frame(ram(b));
        check("no fight flag", bars(w), "");
        poke32(b, BossWatch.FLAGS, fl); w.frame(ram(b));
        check("a new fight forgets it", bars(w), "81:1000/3000");

        // 5. the order: bosses already shown keep their place
        b = load(dir, "trio_t03");
        int[] trio = {slot(0x33), slot(0x34), slot(0x35)};
        int[] flags = new int[3];
        for (int i = 0; i < 3; i++) flags[i] = BossWatch.u16(b, trio[i] + 0x120 - 0x02000000);
        w = new BossWatch(0);
        poke16(b, trio[0] + 0x120, 0); poke16(b, trio[1] + 0x120, 0); w.frame(ram(b));
        check("Sypha alone", bars(w), "89:3200/3200");
        poke16(b, trio[0] + 0x120, flags[0]); poke16(b, trio[1] + 0x120, flags[1]); w.frame(ram(b));
        check("Sypha keeps the first place", bars(w), "89:3200/3200 87:3800/3800 88:3500/3500");

        // 6. at most three bars: a fourth boss (Dullahan's id put on a spare slot, overlay code, alive) left out
        b = load(dir, "trio_t03");
        int sp = slot(0x40);
        for (int i = 0; i < BossWatch.SIZE; i++) b[sp - 0x02000000 + i] = b[trio[0] - 0x02000000 + i];
        b[sp + 0x132 - 0x02000000] = (byte) 0x8A;
        check("a fourth boss left out", one(b, 0), "87:3800/3800 88:3500/3500 89:3200/3200");
        b[sp + 0x132 - 0x02000000] = (byte) 0x87;   // a second Fake Trevor with the same code: two of him
        check("two alike, the second after the first", one(b, 0), "87:3800/3800 187:3800/3800 88:3500/3500");
        poke32(b, sp, peek32(b, trio[0]) + 0x40);   // other code: one boss's parts, the lowest HP
        poke16(b, sp + 0x128, 1234);
        check("one boss's parts", one(b, 0), "87:1234/3800 88:3500/3500 89:3200/3200");
        b[sp + 0x133 - 0x02000000] = 1;             // a part of type 1 beside type 0: not counted
        check("type 1 beside type 0", one(b, 0), "87:3800/3800 88:3500/3500 89:3200/3200");
        poke32(b, sp, 0x0201291C); b[sp + 0x133 - 0x02000000] = 0;   // arm9 code (Dullahan's pieces): not a boss
        check("arm9 code", one(b, 0), "87:3800/3800 88:3500/3500 89:3200/3200");
        b = load(dir, "trio_t03");
        poke16(b, trio[2] + 0x120, 0x43); poke16(b, trio[2] + 0x128, 0);   // dying (0x40, 0x80 gone)
        check("dying", one(b, 0), "87:3800/3800 88:3500/3500 89:0/3200");
        poke16(b, trio[2] + 0x120, 0x03);                                  // gone
        check("gone", one(b, 0), "87:3800/3800 88:3500/3500");
        // slots past 0x80 are never read (what bosses throw or call up)
        b = load(dir, "trio_t03");
        int far = BossWatch.ENTS + 0x81 * BossWatch.SIZE;
        for (int i = 0; i < BossWatch.SIZE; i++) b[far - 0x02000000 + i] = b[trio[0] - 0x02000000 + i];
        b[far + 0x132 - 0x02000000] = (byte) 0x8A;
        check("slot 0x81 not read", one(b, 0), "87:3800/3800 88:3500/3500 89:3200/3200");
        // Dullahan's armour pieces, alive: still not bosses (arm9 code)
        b = load(dir, "dullahan_t03");
        for (int s = 0x34; s < 0x81; s++) {
            int o = slot(s);
            if ((b[o + 0x132 - 0x02000000] & 0xFF) == 0x8A) { poke16(b, o + 0x120, 0x80); poke16(b, o + 0x128, 1); }
        }
        check("Dullahan's pieces alive", one(b, 0), "8a:600/600");

        // 7. no RAM (the game not running): nothing, no error
        w = new BossWatch(0);
        w.frame(ram(load(dir, "trio_t03")));
        check("no RAM clears", w.frame(new BossWatch.Ram() { public byte[] read(int x, int n) { return null; } }) + " " + bars(w), "true ");
        check("short RAM", w.frame(new BossWatch.Ram() { public byte[] read(int x, int n) { return new byte[1]; } }) + " " + bars(w), "false ");

        // 8. the endings' dumps (tests/endcard: the epilogue, the credits, the title after): never a bar
        int ends = 0;
        for (int i = 1; i < a.length; i++) {
            File[] fs = new File(a[i]).listFiles();
            if (fs == null) { System.out.println("skip " + a[i]); continue; }
            Arrays.sort(fs);
            for (File f : fs) {
                if (!f.getName().endsWith(".bin")) continue;
                byte[] d = Files.readAllBytes(f.toPath());
                if (d.length < 0x400000) continue;
                check(f.getParentFile().getParentFile().getName() + "/" + f.getName(), one(d, 0), "");
                ends++;
            }
        }
        System.out.println("BossWatch: " + (checks - fails) + " of " + checks + " checks passed (" + WANT.length + " fight dumps, "
                           + WANT_EU.length + " Europe, " + ends + " from the endings)");
        System.exit(fails == 0 ? 0 : 1);
    }
}
