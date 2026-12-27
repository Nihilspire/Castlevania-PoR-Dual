package com.jack.pordual;

import java.io.File;
import java.nio.file.Files;
import java.util.Arrays;

/** The 0.64 patch notes' TRACK (tests/sizzle, panel.py): the app's own TargetWatch over a take's RAM from the moment the
 *  panel hands it a target, as MainActivity.planSetNow and planFrame run it. RAW_DIR has game.py's d%04d.bin (RAM from
 *  0x020F0000, every 4th film frame); TargetWatch reads every READ_EVERY frames, so each is given that many times over.
 *  Usage: PlanFilm RAW_DIR ITEM ENEMY,ENEMY,... FIRST_DUMP END   (prints "DUMP {state}" lines, Native.plan()'s JSON) */
public class PlanFilm {
    public static void main(String[] a) throws Exception {
        final byte[] mem = new byte[0x400000];
        TargetWatch.Ram ram = new TargetWatch.Ram() {
            public byte[] read(int addr, int len) {
                int o = addr - 0x02000000;
                return o < 0 || o + len > mem.length ? null : Arrays.copyOfRange(mem, o, o + len);
            }
        };
        int g = Integer.parseInt(a[1]), first = Integer.parseInt(a[3]), end = Integer.parseInt(a[4]);
        String[] s = a[2].split(",");
        int[] ids = new int[s.length];
        for (int i = 0; i < s.length; i++) ids[i] = Integer.parseInt(s[i]);
        TargetWatch w = new TargetWatch();
        for (int f = first; f < end; f += 4) {
            File d = new File(a[0], String.format("d%04d.bin", f));
            if (!d.exists()) break;
            byte[] b = Files.readAllBytes(d.toPath());
            System.arraycopy(b, 0, mem, 0xF0000, b.length);
            if (f == first) w.set(g, ids, TargetWatch.heldOf(ram, g, 0));
            for (int k = 0; k < TargetWatch.READ_EVERY; k++) w.frame(ram);
            System.out.println(f + " {\"g\":" + w.g + ",\"kills\":" + w.kills + ",\"held\":" + w.held + ",\"got\":" + w.got
                               + ",\"heldNow\":" + w.heldNow + "}");
        }
    }
}
